#!/usr/bin/env python3
"""The Swift helpers of these skills, for Linux and WSL. tools/swiftc writes launchers that call this file:

    run.py --identify SRC.swift      prints the tool and its fixed arguments
    run.py TOOL [ARGS]               runs it

matte, fgmatte, pmatte_raw, pmatte_pipe, lift, face  -> vision.py   (Apple Vision)
audio, render, render_reel                           -> audio.py, render.py   (AVFoundation, Core Image)
cutdiff, grid, vgrid, ocr, isolate                   -> media.py
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def identify(path):
    s, name = open(path, encoding="utf-8").read(), os.path.splitext(os.path.basename(path))[0]
    m = re.search(r"let W = (\d+), H = (\d+)\n", s) or re.search(r'"--size"\) \?\? "(\d+)x(\d+)"', s)
    size = f"{m[1]}x{m[2]}" if m else "1080x1920"
    if "VNDetectFaceRectanglesRequest" in s:
        if " x=%.0f" in s: return "face named"
        if "* 2560" in s: return "face 2560"
        return "face unit"
    if "VNGenerateForegroundInstanceMaskRequest()" in s:
        return "lift" if "readFrame" in s else f"fgmatte {size}"
    if "VNGeneratePersonSegmentationRequest()" in s:
        if "fread(" in s: return "pmatte_pipe"
        return f"pmatte_raw {size}" if "FileHandle(forWritingAtPath" in s else f"matte {size}"
    if name in ("audio", "render", "render_reel", "cutdiff", "grid", "vgrid", "ocr", "isolate"): return name
    sys.exit(f"{path}: no Linux port of this Swift helper")


def main():
    if sys.argv[1] == "--identify": print(identify(sys.argv[2])); return
    tool, args = sys.argv[1], sys.argv[2:]
    if tool in ("matte", "fgmatte", "pmatte_raw", "pmatte_pipe", "lift", "face"): import vision as m
    elif tool == "audio": import audio as m
    elif tool in ("render", "render_reel"): import render as m
    else: import media as m
    getattr(m, tool)(args)


if __name__ == "__main__":
    try: main()
    except BrokenPipeError: sys.exit(1)
