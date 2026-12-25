#!/usr/bin/env python3
"""The models the Linux and Windows ports use. They are downloaded once into ~/.cache/reels-edit/models, not shipped with the repo.

    models.py            download all of them (install.sh does this)

rvm         Robust Video Matting, MobileNetV3 (GPL-3.0)   15 MB   the person cutout
isnet       IS-Net general use, from rembg (Apache-2.0)  179 MB   the subject cutout: the speaker plus the mic they hold
deepfilter  DeepFilterNet 3 command line (MIT/Apache-2.0) 37 MB   voice isolation
"""
import hashlib, os, platform, sys, tempfile, urllib.request

DIR = os.path.expanduser(os.environ.get("REELS_MODELS") or "~/.cache/reels-edit/models")
_GH = "https://github.com"
_ARM = platform.machine() in ("aarch64", "arm64")
_DF = (("deep-filter.exe", "x86_64-pc-windows-msvc.exe", "75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915") if sys.platform == "win32" else
       ("deep-filter", "aarch64-unknown-linux-gnu", "14e02a1c0028f3ca0bdf83b62b3336e56ba0556894ef295a95e8573f06557166") if _ARM else
       ("deep-filter", "x86_64-unknown-linux-musl", "70775e251eee44c0f2451a1e833326cf8bcbbe304d3e7cd12851e6fce72ef7da"))
MODELS = {
    "rvm": ("rvm_mobilenetv3_fp32.onnx", f"{_GH}/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx",
            "88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828"),
    "isnet": ("isnet-general-use.onnx", f"{_GH}/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx",
              "60920e99c45464f2ba57bee2ad08c919a52bbf852739e96947fbb4358c0d964a"),
    "deepfilter": (_DF[0], f"{_GH}/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-{_DF[1]}", _DF[2]),
}


def get(name):
    """the model's path; downloads it and checks its hash the first time"""
    fn, url, sha = MODELS[name]
    p = os.path.join(DIR, fn)
    if os.path.exists(p): return p
    os.makedirs(DIR, exist_ok=True)
    print(f"downloading {fn} (once)", file=sys.stderr, flush=True)
    fd, tmp = tempfile.mkstemp(dir=DIR); h = hashlib.sha256()
    try:
        with urllib.request.urlopen(url, timeout=60) as r, os.fdopen(fd, "wb") as f:
            while b := r.read(1 << 20): f.write(b); h.update(b)
        if h.hexdigest() != sha: raise SystemExit(f"{fn}: the download does not match its checksum, not using it")
        os.chmod(tmp, 0o755 if name == "deepfilter" else 0o644); os.replace(tmp, p)
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    return p


if __name__ == "__main__":
    for n in MODELS: print(get(n))
