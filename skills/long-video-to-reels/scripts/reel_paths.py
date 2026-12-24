"""Where long-video-to-reels keeps its shared things. Every path can be overridden with an environment variable.

  REELS_HOME   the workspace (default ~/reels)
                 <project>/               one work dir per long video (transcript, envelope, reels/<nn-slug>/, final/)
                 _tools/                  the compiled Swift tools (setup.sh builds them)
                 _graphics/_library/      logos/ and gifs/, shared by every reel
  REELS_GFX    the shared graphics folder (default $REELS_HOME/_graphics; the older names G and HF_ROOT still work)
  REELS_TOOLS  the compiled Swift tools (default $REELS_HOME/_tools)
  SFX_LIB      the sound effects (default the free kit in reels-shared/kit/sfx), see reference/sound.md
  REELS_BURNS  the film burns (default reels-shared/kit/burns)
  REELS_PY     the Python with cv2, mediapipe and faster-whisper (default ~/.cache/reels-edit/venv/bin/python)
"""
import json, os, shutil, sys

_e = os.environ.get
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_beside = os.path.join(os.path.dirname(SKILL), "reels-shared")
SHARED = _beside if os.path.isdir(_beside) else os.path.expanduser("~/.claude/skills/reels-shared")

HOME = os.path.expanduser(_e("REELS_HOME") or "~/reels")
GFX = os.path.expanduser(_e("REELS_GFX") or _e("HF_ROOT") or _e("G") or f"{HOME}/_graphics")
TOOLS = os.path.expanduser(_e("REELS_TOOLS") or f"{HOME}/_tools")
SFX = os.path.expanduser(_e("SFX_LIB") or f"{SHARED}/kit/sfx")
BURNS = os.path.expanduser(_e("REELS_BURNS") or f"{SHARED}/kit/burns")
MUSIC = f"{SHARED}/kit/music"
PY = os.path.expanduser(_e("REELS_PY") or "~/.cache/reels-edit/venv/bin/python")
if not os.path.exists(PY): PY = sys.executable
FFMPEG, FFPROBE = (_e("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"), (_e("FFPROBE") or shutil.which("ffprobe") or "ffprobe")


def source_info(work):
    """the source facts ingest.py wrote for a work dir (display size, aspect, mic channel, language); {} if missing"""
    p = os.path.join(work, "source.json")
    return json.load(open(p)) if os.path.exists(p) else {}


def work_of(reel_dir):
    """a reel dir is <work>/reels/<nn-slug>"""
    return os.path.normpath(os.path.join(reel_dir, "..", ".."))


def video_codec(mac, rate):
    """ffmpeg arguments for a high-quality intermediate: the Mac's hardware encoder (mac: hevc or h264, at rate), x264
    elsewhere (H.264, so Chrome on Linux and Windows can play it)"""
    if sys.platform == "darwin": return ["-c:v", f"{mac}_videotoolbox", "-b:v", rate] + (["-tag:v", "hvc1"] if mac == "hevc" else [])
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14"]
