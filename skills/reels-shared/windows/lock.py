"""lock.py FILE COMMAND... : runs COMMAND while holding a lock on FILE, so one heavy job runs at a time (lockf on Windows)."""
import msvcrt, os, subprocess, sys, tempfile, time


def main(a):
    if a[:1] == ["-k"]: a = a[1:]
    p = os.path.join(tempfile.gettempdir(), a[0][5:]) if a[0].startswith("/tmp/") else a[0]
    with open(p, "a+") as f:
        while True:
            try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); break
            except OSError: time.sleep(.5)
        try: return subprocess.call(a[1:])
        finally: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
