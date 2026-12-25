"""Lets the skills' Python run on Windows as it was written for a Mac. install.sh loads it into the reels-edit Python
environment only (site-packages/reels_win.pth); nothing else on the computer sees it.

- subprocess: Windows can't start scripts or npx by name. Scripts run with Git's bash or this Python, npx and npm with node.
- os.exec*: on Windows these return to the shell at once. Here they wait and pass the exit code on.
- cv2 and mediapipe: work in folders with an umlaut or an accent in the name.
- os.path in the skills' own files gives forward slashes, which Windows accepts and ffmpeg filters and HTML need.
"""
import functools, os, shlex, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); LINUX = os.path.join(os.path.dirname(HERE), "linux")
LIMIT = 30000                                    # Windows allows 32767 characters in a command


def git_bash():
    """Git's bash, never System32's, which is WSL"""
    if os.environ.get("REELS_BASH"): return os.environ["REELS_BASH"]
    tries = [os.path.join(os.environ.get(k, ""), d) for k, d in (("PROGRAMFILES", "Git"), ("LOCALAPPDATA", "Programs/Git"), ("PROGRAMFILES(X86)", "Git"))]
    git = shutil.which("git")
    if git: tries.append(os.path.dirname(os.path.dirname(git)))
    for t in tries:
        if os.path.isfile(os.path.join(t, "bin", "bash.exe")): return os.path.join(t, "bin", "bash.exe")
    raise FileNotFoundError("Git Bash not found: install Git for Windows (winget install Git.Git), or set REELS_BASH to its bash.exe")


def chrome():
    r = _run([shutil.which("node") or "node", "-p", "require(process.argv[1])()", os.path.join(os.path.dirname(HERE), "tools", "find_chrome.cjs")], capture_output=True, text=True)
    if not r.stdout.strip(): raise FileNotFoundError("no Chrome found: run  npx --yes hyperframes@0.10.41 browser ensure  or set CHROME to its path")
    return r.stdout.strip()


def script(p, rest):
    """how to start a file that begins with #!, or None when it is not one"""
    with open(p, "rb") as f: head = f.read(4096)
    if not head.startswith(b"#!"): return None
    lines = head.decode("utf-8", "replace").splitlines(); name = os.path.basename(p)
    if "python" in lines[0]: return [sys.executable, p, *rest]
    if "node" in lines[0]: return [shutil.which("node") or "node", p, *rest]
    if len(lines) > 2 and lines[1].startswith("# Linux port of"):        # written by tools/swiftc: start the port itself
        spec = shlex.split(lines[2])[3:-1]; return [sys.executable, os.path.join(LINUX, "run.py"), *spec, *rest]
    if name == "lockf": return [sys.executable, os.path.join(HERE, "lock.py"), *rest]
    if name == "chrome": return [chrome(), *rest]
    return [git_bash(), p, *rest]


def command(args, cwd=None):
    a = [os.fsdecode(x) if isinstance(x, (bytes, os.PathLike)) else str(x) for x in args]
    if not a: return a
    exe, rest = a[0], a[1:]; low = exe.replace("\\", "/").lower()
    if low.endswith("reels-edit/venv/bin/python") or low in ("python", "python3"): return [sys.executable, *rest]
    if low in ("npx", "npm"):
        w = shutil.which(low); cli = os.path.join(os.path.dirname(w or ""), "node_modules", "npm", "bin", f"{low}-cli.js")
        if os.path.isfile(cli): return [shutil.which("node") or "node", cli, *rest]
        return [w or exe, *rest]
    if low in ("bash", "sh", "zsh"): return [git_bash(), *rest]
    if low == "cp": return [sys.executable, "-c", COPY, *(x for x in rest if not x.startswith("-"))]
    if "/" in low:
        p = exe if os.path.isabs(exe) or not cwd else os.path.join(os.fspath(cwd), exe)
        if not os.path.isfile(p) and not low.endswith(".exe") and os.path.isfile(p + ".exe"): p += ".exe"
        if os.path.isfile(p):
            if os.path.splitext(p)[1].lower() not in (".exe", ".com", ".cmd", ".bat"): return script(p, rest) or a
            a[0] = p
    if "ffmpeg" in low and sum(len(x) + 3 for x in a) > LIMIT: a = long_filter(a)
    return a


COPY = """import os, shutil, sys
*src, dst = sys.argv[1:]
for s in src:
    s = s.rstrip("/"); d = os.path.join(dst, os.path.basename(s)) if os.path.isdir(dst) else dst
    shutil.copytree(s, d, dirs_exist_ok=True) if os.path.isdir(s) else shutil.copy2(s, d)"""


def long_filter(a):
    """a filter too long for a Windows command goes in a file (ffmpeg 7 and newer read -/filter_complex FILE)"""
    i = max((k for k in range(1, len(a)) if a[k - 1] in ("-filter_complex", "-lavfi", "-vf", "-af")), key=lambda k: len(a[k]), default=0)
    if not i: return a
    fd, p = tempfile.mkstemp(suffix=".txt", prefix="reels-filter-")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f: f.write(a[i])
    return a[:i - 1] + ["-/" + a[i - 1][1:], p] + a[i + 1:]


_init = subprocess.Popen.__init__; _run = subprocess.run


def _popen(self, args, *a, **k):
    if not k.get("shell") and not isinstance(args, (str, bytes, os.PathLike)) and k.get("executable") is None: args = command(args, k.get("cwd"))
    return _init(self, args, *a, **k)


def _exec(path, args, env=None):
    sys.stdout.flush(); sys.stderr.flush()
    raise SystemExit(subprocess.call([path, *list(args)[1:]], env=env))


def _ours(f):
    n = f.f_code.co_filename.replace("\\", "/").lower()
    return "site-packages" not in n and "/lib/" not in n and not n.startswith("<frozen")


def _slashes(fn):
    @functools.wraps(fn)
    def g(*a, **k):
        r = fn(*a, **k)
        return r.replace("\\", "/") if isinstance(r, str) and not r.startswith("\\\\") and _ours(sys._getframe(1)) else r
    return g


class _After:
    """runs a fix right after a module is loaded"""
    def __init__(self, fixes): self.fixes = fixes

    def find_spec(self, name, path=None, target=None):
        fix = self.fixes.pop(name, None)
        if not fix: return None
        import importlib.util
        spec = importlib.util.find_spec(name)
        if spec and spec.loader:
            run = spec.loader.exec_module
            def exec_module(m): run(m); fix(m)
            spec.loader.exec_module = exec_module
        return spec


def _mediapipe(base):
    """MediaPipe can't open its models in a folder with an umlaut or an accent either: give it a copy in C:/ProgramData."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(base.__file__))))
    if root.isascii(): return
    import zlib
    home = os.path.join(os.environ.get("PROGRAMDATA") or "C:\\ProgramData", "reels-edit"); new = os.path.join(home, "mediapipe-%08x" % zlib.crc32(root.encode())); m = os.path.join("mediapipe", "modules")
    if not os.path.isdir(os.path.join(new, m)):
        os.makedirs(home, exist_ok=True); t = tempfile.mkdtemp(dir=home); shutil.copytree(os.path.join(root, m), os.path.join(t, m), ignore=shutil.ignore_patterns("*.py", "__pycache__"))
        try: os.rename(t, new)
        except OSError: shutil.rmtree(t, ignore_errors=True)          # another process was quicker
    base.__file__ = os.path.join(new, "mediapipe", "python", "solution_base.py").replace("/", "\\")


def _pictures(cv2):
    """OpenCV on Windows can't read or write a picture when the path has an umlaut or an accent. This lets it."""
    import numpy as np
    read, write = cv2.imread, cv2.imwrite

    def imread(p, *a, **k):
        p = os.fspath(p)
        if p.isascii(): return read(p, *a, **k)
        try: b = np.fromfile(p, np.uint8)
        except OSError: return None
        return cv2.imdecode(b, *(a or (k.get("flags", cv2.IMREAD_COLOR),))) if b.size else None

    def imwrite(p, im, *a, **k):
        p = os.fspath(p)
        if p.isascii(): return write(p, im, *a, **k)
        ok, b = cv2.imencode(os.path.splitext(p)[1], im, *a, **k)
        if ok:
            try: b.tofile(p)
            except OSError: return False
        return ok
    cv2.imread, cv2.imwrite = imread, imwrite


def install():
    sys.meta_path.insert(0, _After({"cv2": _pictures, "mediapipe.python.solution_base": _mediapipe}))
    os.environ["PYTHONUTF8"] = "1"                 # for every Python started from here
    home = os.path.expanduser("~").replace("\\", "/"); os.environ.setdefault("npm_config_cache", home + "/.npm")          # where the styles look for the renderer
    tess = os.path.join(os.environ.get("PROGRAMFILES", ""), "Tesseract-OCR")
    if os.path.isdir(tess) and not shutil.which("tesseract"): os.environ["PATH"] += os.pathsep + tess
    subprocess.Popen.__init__ = _popen
    os.execv = os.execvp = _exec; os.execve = os.execvpe = _exec
    for n in ("join", "abspath", "realpath", "expanduser", "normpath", "relpath", "dirname"): setattr(os.path, n, _slashes(getattr(os.path, n)))
    os.getcwd = _slashes(os.getcwd)


if sys.platform == "win32": install()
