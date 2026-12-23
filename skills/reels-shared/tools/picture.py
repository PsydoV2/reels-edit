#!/usr/bin/env python3
"""picture.py: make the pictures a video needs with an image model, using your own API key (Google Gemini or OpenAI).

    PY=~/.cache/reels-edit/venv/bin/python;  P=~/.claude/skills/reels-shared/tools/picture.py

    $PY $P check                                         which service is set up (never prints a key)
    $PY $P make "a brass telescope, side view" tele.webp --cutout --rim 10
    $PY $P make "misty hills at sunrise" hills.jpg --shape 9:16 --size 2K
    $PY $P make "the same telescope from the front" tele2.webp --cutout --ref tele.webp
    $PY $P batch pictures.json [--dry-run] [--yes]       a whole video's set, in one look

  --shape   1:1 2:3 3:2 3:4 4:3 4:5 5:4 9:16 16:9 21:9    (default 1:1)
  --size    1K, 2K or 4K                                   (default 2K)
  --cutout  transparent background, empty margins trimmed. Save as .png or .webp
  --rim N   a white paper edge N px wide round a cutout, for collage styles
  --ref F   a picture to follow or change (repeat for more)
  --with    gemini or openai (default: whichever has a key, gemini first).   --model NAME  another model
  --force   replace a file that is already there. Without it the file is kept and nothing is spent

Keys: GEMINI_API_KEY or OPENAI_API_KEY in the environment, or in ~/.config/reels-edit/.env (one KEY=value a line).
Every picture costs money on that account. `batch` prints the list and stops unless --yes is given.

pictures.json:
  {"look": "black and white documentary photo, hard light, film grain", "shape": "3:4", "size": "2K", "folder": "assets/img",
   "pictures": [{"file": "bike.webp", "prompt": "a repair stand holding a road bike", "cutout": true, "rim": 10}, ...]}

What was made, with which prompt and model, is written to credits.json beside the pictures.
"""
import argparse, base64, datetime, io, json, mimetypes, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

SHAPES = "1:1 2:3 3:2 3:4 4:3 4:5 5:4 9:16 16:9 21:9".split()
MODELS = {"gemini": "gemini-nano-banana-3", "openai": "gpt-image-2.6-sunburst"}
KEYS = {"gemini": "GEMINI_API_KEY", "openai": "OPENAI_API_KEY"}
URLS = {"gemini": os.environ.get("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com").rstrip("/") + "/v1beta/interactions",
        "openai": os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/") + "/images/"}
ENV = os.path.expanduser("~/.config/reels-edit/.env")
RULES = " No text, letters, numbers, logos or watermarks. No real, recognisable person."


def key(service):
    v = os.environ.get(KEYS[service], "").strip()
    if not v and os.path.exists(ENV):
        for line in open(ENV):
            k, _, x = line.strip().partition("=")
            if k.replace("export ", "").strip() == KEYS[service]: v = x.strip().strip("'\"")
    return v


def pick(want=None):
    for s in [want] if want else ["gemini", "openai"]:
        if key(s): return s
    sys.exit("No image model is set up. Add GEMINI_API_KEY=... (https://aistudio.google.com/apikey) or OPENAI_API_KEY=... "
             f"(https://platform.openai.com/api-keys) to {ENV}, or use an image tool connected to Claude, your own photos or free stock."
             if not want else f"{KEYS[want]} is not set in the environment or in {ENV}")


def post(service, url, body):
    head = {"Content-Type": "application/json"}
    if service == "gemini": head.update({"x-goog-api-key": key(service), "Api-Revision": "2026-05-20"})
    else: head["Authorization"] = "Bearer " + key(service)
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), head), timeout=300) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            try: text = json.loads(text)["error"]["message"]
            except Exception: pass
            if e.code in (429, 500, 502, 503) and n < 2: time.sleep(5 * 3 ** n); continue
            raise RuntimeError(f"{service} said {e.code}: {text[:400]}")
        except urllib.error.URLError as e: raise RuntimeError(f"could not reach {service}: {e.reason}")


def pixels(shape, size):
    """WIDTHxHEIGHT for OpenAI: multiples of 16, no edge over 3840, 0.66 to 8.29 million pixels."""
    a, b = map(int, shape.split(":")); area = {"1K": 1024 ** 2, "2K": 2048 ** 2, "4K": 8294400}[size]; k = (area / (a * b)) ** .5
    k = min(k, 3840 / max(a, b)); return f"{int(a * k // 16 * 16)}x{int(b * k // 16 * 16)}"


def data(path):
    mime = mimetypes.guess_type(path)[0] or ("image/webp" if path.endswith(".webp") else "image/png")
    return mime, base64.b64encode(open(path, "rb").read()).decode()


def ask(service, model, prompt, shape, size, cutout, refs):
    """One picture from the service, as raw file bytes."""
    if service == "gemini":
        out = {"type": "image", "aspect_ratio": shape, "image_size": size, "background": "transparent" if cutout else "opaque"}
        if cutout: out["mime_type"] = "image/png"
        parts = [{"type": "text", "text": prompt}]
        for r in refs: m, d = data(r); parts.append({"type": "image", "mime_type": m, "data": d})
        res = post(service, URLS[service], {"model": model, "input": parts, "response_format": out})
        found = [c["data"] for s in res.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "image" and c.get("data")]
    else:
        body = {"model": model, "prompt": prompt, "size": pixels(shape, size), "quality": "medium", "output_format": "png", "background": "transparent" if cutout else "opaque"}
        if refs: body["images"] = [{"image_url": "data:%s;base64,%s" % data(r)} for r in refs]
        res = post(service, URLS[service] + ("edits" if refs else "generations"), body)
        found = [d["b64_json"] for d in res.get("data", []) if d.get("b64_json")]
    if not found: raise RuntimeError(f"{service} returned no picture. It may have refused the prompt: reword it and try again.")
    return base64.b64decode(found[-1])


def finish(raw, path, cutout, rim):
    """Trim, add the paper edge, save in the format the file name asks for."""
    from PIL import Image, ImageFilter
    im = Image.open(io.BytesIO(raw)); im.load()
    if cutout:
        im = im.convert("RGBA"); a = im.getchannel("A")
        if a.getextrema()[0] > 8: raise RuntimeError("the picture came back without a transparent background. Try again, or say 'isolated object, nothing behind it' in the prompt")
        box = a.point(lambda v: 255 if v > 8 else 0).getbbox(); im = im.crop(box)
        if rim:
            p = rim + 4; big = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p)); big.paste(im, (p, p)); a = big.getchannel("A").point(lambda v: 255 if v > 100 else 0)
            for _ in range(rim): a = a.filter(ImageFilter.MaxFilter(3))
            a = a.filter(ImageFilter.GaussianBlur(max(2, rim * .45))).point(lambda v: max(0, min(255, (v - 104) * 6)))      # round the corners, as scissors do
            paper = Image.new("RGBA", big.size, (250, 247, 240, 255)); paper.putalpha(a); im = Image.alpha_composite(paper, big)
    ext = path.lower().rsplit(".", 1)[-1]; os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if ext in ("jpg", "jpeg"): im.convert("RGB").save(path, quality=92)
    elif ext == "webp": im.save(path, quality=92, method=5)
    else: im.save(path)
    return im.size


def credit(path, entry):
    f = os.path.join(os.path.dirname(os.path.abspath(path)), "credits.json")
    try: j = json.load(open(f))
    except (OSError, ValueError): j = {}
    if not isinstance(j, dict): j = {"earlier": j}
    j[os.path.basename(path)] = entry; json.dump(j, open(f, "w"), indent=1)


def one(p, service, model):
    """p: file, prompt, look, shape, size, cutout, rim, ref, force. Returns a line to print."""
    f = os.path.expanduser(p["file"])
    if os.path.exists(f) and not p.get("force"): return f, None, "kept, it is already there (--force makes it again)"
    cut = bool(p.get("cutout") or p.get("rim")); text = p["prompt"].strip().rstrip(".") + "."
    if p.get("look"): text += " Look: " + p["look"].strip().rstrip(".") + "."
    if cut: text += " One isolated subject, whole and centred, nothing behind it, no ground, no cast shadow, no outer glow."
    text += "" if p.get("allow_text") else RULES
    size = finish(ask(service, model, text, p.get("shape", "1:1"), p.get("size", "2K"), cut, p.get("ref") or []), f, cut, int(p.get("rim") or 0))
    return f, {"source": "generated", "service": service, "model": model, "prompt": text, "date": datetime.date.today().isoformat()}, "%dx%d" % size


def checked(p):
    ext = p["file"].lower().rsplit(".", 1)[-1]
    if ext not in ("png", "webp", "jpg", "jpeg"): sys.exit(f"{p['file']}: use .jpg, .png or .webp")
    if (p.get("cutout") or p.get("rim")) and ext in ("jpg", "jpeg"): sys.exit(f"{p['file']}: a cutout needs .png or .webp")
    if p.get("shape", "1:1") not in SHAPES: sys.exit(f"{p['file']}: shape must be one of {' '.join(SHAPES)}")
    if p.get("size", "2K") not in ("1K", "2K", "4K"): sys.exit(f"{p['file']}: size must be 1K, 2K or 4K")
    for r in p.get("ref") or []:
        if not os.path.exists(r): sys.exit(f"{p['file']}: no such picture to follow: {r}")
    return p


def run(todo, service, model):
    bad = 0
    def go(p):
        try: return one(p, service, model)
        except Exception as e: return p["file"], None, "FAILED: " + str(e)
    with ThreadPoolExecutor(3) as ex:
        for f, c, msg in ex.map(go, todo):
            if c: credit(f, c)
            bad += msg.startswith("FAILED"); print(f"{f}: {msg}", flush=True)
    if bad: sys.exit(f"{bad} of {len(todo)} failed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check"); m = sub.add_parser("make"); b = sub.add_parser("batch")
    m.add_argument("prompt"); m.add_argument("file"); m.add_argument("--look"); m.add_argument("--shape", default="1:1"); m.add_argument("--size", default="2K")
    m.add_argument("--cutout", action="store_true"); m.add_argument("--rim", type=int, default=0); m.add_argument("--ref", action="append"); m.add_argument("--allow-text", action="store_true")
    b.add_argument("list"); b.add_argument("--yes", action="store_true")
    for x in (m, b): x.add_argument("--with", dest="service", choices=list(MODELS)); x.add_argument("--model"); x.add_argument("--force", action="store_true"); x.add_argument("--dry-run", action="store_true")
    A = ap.parse_args()
    if A.cmd == "check":
        for s in MODELS: print(f"{s}: {'ready, ' + MODELS[s] if key(s) else 'no key (' + KEYS[s] + ')'}")
        return
    if A.cmd == "make": todo = [{k: v for k, v in vars(A).items() if k not in ("cmd", "service", "model", "dry_run")}]
    else:
        j = json.load(open(A.list)); base = os.path.dirname(os.path.abspath(A.list)); folder = os.path.join(base, j.get("folder", "")); todo = []
        for p in j["pictures"]:
            p = {**{k: j[k] for k in ("look", "shape", "size") if k in j}, **p}; p["file"] = os.path.join(folder, p["file"])
            r = p.get("ref") or []; p["ref"] = [os.path.join(base, x) for x in ([r] if isinstance(r, str) else r)]; p["force"] = A.force or p.get("force"); todo.append(p)
    for p in todo: checked(p)
    new = [p for p in todo if p.get("force") or not os.path.exists(os.path.expanduser(p["file"]))]
    if A.dry_run or (A.cmd == "batch" and not A.yes and new):
        for p in todo: print(("make " if p in new else "keep ") + os.path.basename(p["file"]) + f"  {p.get('shape', '1:1')} {p.get('size', '2K')}{' cutout' if p.get('cutout') or p.get('rim') else ''}  {p['prompt'][:90]}")
        print(f"{len(new)} to make. Nothing was sent." + ("" if A.dry_run else " This costs money on your account: run again with --yes.")); return
    if not new: print("nothing to make: every file is already there"); return
    s = pick(A.service); run(todo, s, A.model or MODELS[s])


if __name__ == "__main__": main()
