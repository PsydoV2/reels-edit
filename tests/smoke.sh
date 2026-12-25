#!/bin/bash
# smoke.sh <part>: runs the installed skills on a made-up clip. Run install.sh first. GitHub runs it on Linux and Windows.
#   parts: engine  looks  cards  glass  speaker  board  stage  podcast  faceless  youtube  long
# Keeps going after a failure and lists what failed at the end. Results: $REELS_HOME, logs: $REELS_HOME/_smoke
cd "$(dirname "$0")"; T=$PWD; K=~/.claude/skills; PY=~/.cache/reels-edit/venv/bin/python; B=${REELS_HOME:-$HOME/reels}; L=$B/_smoke; mkdir -p "$L"; FAILED=""
case "$(uname)" in MINGW*|MSYS*) export PATH="$HOME/.cache/reels-edit/win:$PATH:/c/Program Files/Tesseract-OCR" PYTHONUTF8=1 npm_config_cache="$(cygpath -m ~/.npm)"; WIN=1;; *) WIN=0;; esac
t() { local n=$1 s=$SECONDS; shift; if "$@" > "$L/$n.log" 2>&1; then echo "ok    $n  $((SECONDS - s))s"; else echo "FAIL  $n  $((SECONDS - s))s"; tail -${TAIL:-14} "$L/$n.log" | cut -c1-600 | sed 's/^/      | /'; FAILED="$FAILED $n"; fi; }
has() { for f in "$@"; do [ -s "$f" ] || { echo "missing or empty: $f"; return 1; }; done; }

SAY="If your oven is not hot by six, people will buy their morning bread next door. You get a message within seconds of the dough being ready. Then they come in, they buy a loaf, and they tell a friend about it on the way home."
if [ ! -s "$L/talk.mp4" ]; then
  curl -fsSL --retry 6 --retry-all-errors -o "$L/face.png" https://raw.githubusercontent.com/scikit-image/scikit-image/v0.24.0/skimage/data/astronaut.png
  if [ $WIN = 1 ]; then powershell -NoProfile -Command "Add-Type -AssemblyName System.Speech; \$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; \$s.SetOutputToWaveFile('$(cygpath -w "$L/voice.wav")'); \$s.Speak('$SAY'); \$s.Dispose()"
  else espeak-ng -s 150 -w "$L/voice.wav" "$SAY"; fi
  mv "$L/voice.wav" "$L/raw.wav"; ffmpeg -v error -y -i "$L/raw.wav" -af silenceremove=stop_periods=-1:stop_duration=0.28:stop_threshold=-45dB "$L/voice.wav"      # a cut clip: no long pauses
  t clip-wide "$PY" make_clip.py "$L/face.png" "$L/voice.wav" "$L/talk.mp4" 1920 1080
  t clip-tall "$PY" make_clip.py "$L/face.png" "$L/voice.wav" "$L/tall.mp4" 1080 1920
  t words "$PY" "$K"/reels-shared/tools/transcribe.py "$L/talk.mp4" -o "$L/words.json"
  [ -z "$FAILED" ] || exit 1
fi

engine() {
  local X=$B/_tools D=$L/engine; mkdir -p "$D/gfx" "$D/reels/01-x"
  t setup-youtube bash "$K"/youtube-full-edit/scripts/setup.sh; t setup-reels bash "$K"/long-video-to-reels/scripts/setup.sh
  echo '{"segments":[[10,60],[90,130]]}' > "$D/edl.json"
  echo '{"zooms":[{"t":0.3,"s":1.2,"dur":0.4}],"sfx":[{"t":0.5,"kind":"whoosh"}],"sections":[{"name":"a","start":0,"end":1.5,"layout":"FULL"},{"name":"b","start":1.5,"end":3,"layout":"SPLIT","kind":"opaque"}]}' > "$D/plan.json"; cp "$D/plan.json" "$D/reels/01-x/"
  ffmpeg -v error -y -f lavfi -i color=white:s=1920x1080:r=30000/1001:d=2 -pix_fmt yuv420p "$D/gfx/b.mp4"
  t audio "$X/audio" "$L/talk.mp4" "$D/a.wav" "$D/env.txt"; t cutdiff "$X/cutdiff" "$L/talk.mp4" "$D/edl.json"
  t compositor "$X/render" "$L/talk.mp4" "$D/edl.json" "$D/out.mp4" "$D"; t reel-cut "$X/render_reel" "$L/talk.mp4" "$D/edl.json" "$D/reel.mp4" "$D/reels/01-x"
  t isolate "$X/isolate" "$D/a.wav" "$D/iso.wav"; t transcribe-stt2 "$X/stt2" "$D/a.wav" "$D/words.json"
  t heard grep -qi oven "$L/words.json"
  printf '<h1>Pricing for teams</h1><p style="width:300px">Start free and pay only when you grow. Cancel at any time.</p>' > "$D/page.html"
  local U="file://$D/page.html"; [ $WIN = 1 ] && U="file:///$(cygpath -m "$D/page.html")"
  t capture-youtube node "$K"/youtube-full-edit/scripts/capture.mjs "$U" "$D/cap.png" --find "when you grow"; t capture-reels node "$K"/long-video-to-reels/scripts/capture.mjs "$U" "$D/cap2.png"
  t ocr "$X/ocr" "$D/cap.png" "$D/ocr.json" --find "Cancel at any time"; t ocr-found grep -q Pricing "$D/ocr.json"; t phone-shot bash "$K"/feature-news-reel/scripts/shoot.sh "$D/shot.png" "$U"
  t grid "$X/grid" "$D/grid.jpg" 2 400 "$D/cap.png" "$D/cap2.png"; t vgrid "$X/vgrid" "$D/vgrid.jpg" 2 300 "$D/shot.png"; t phoneview "$PY" "$K"/reels-shared/tools/phoneview.py "$D/reel.mp4" -o "$D/phone.jpg"
  t files has "$D/out.mp4" "$D/reel.mp4" "$D/iso.wav" "$D/words.json" "$D/env.txt" "$D/grid.jpg" "$D/shot.png"
  t ingest "$PY" "$K"/long-video-to-reels/scripts/ingest.py "$L/talk.mp4" --help
}
HF="npx --yes hyperframes@0.10.41"
# clip <seconds>: the start of the talk, with its words
clip() { C=$L/clip$1; ffmpeg -v error -y -t $1 -i "$L/talk.mp4" -c:v libx264 -preset veryfast -crf 16 -c:a aac "$C.mp4"; "$PY" -c 'import json, sys; w = json.load(open(sys.argv[1])); json.dump([x for x in w if x["e"] < float(sys.argv[3])], open(sys.argv[2], "w"))' "$L/words.json" "$C.json" $1; }
look() {     # look <style> <scaffold script>: scaffold, mattes and bake as the style's SKILL.md says
  local s=$1 P=$B/$1; t $s-new "$PY" "$K"/$s/tools/$2 "$P" --clip "$C.mp4" --words "$C.json"; t $s-prep "$PY" "$K"/$s/tools/prep.py "$P"
  if [ -f "$K"/$s/tools/bake.py ]; then t $s-look "$PY" "$K"/$s/tools/bake.py "$P" --at 1; t $s-bake "$PY" "$K"/$s/tools/bake.py "$P"; else t $s-bake "$PY" "$K"/$s/tools/cutout.py "$P"; fi
}
looks() {
  clip 5.2; look glowing-keywords new_film.py; t glowing-freeze "$PY" "$K"/glowing-keywords/tools/bake.py "$B/glowing-keywords" --freeze 80; t glowing-finish "$K"/glowing-keywords/tools/finish.sh "$B/glowing-keywords"; t glowing-file has "$B/glowing-keywords/renders/final.mp4"
  clip 10.4; look chrome-serif-text new_chrome.py; P=$B/chrome-serif-text; t chrome-build "$PY" "$K"/chrome-serif-text/tools/build.py "$P"; t chrome-mix "$PY" "$K"/chrome-serif-text/tools/mix.py "$P"; t chrome-build2 "$PY" "$K"/chrome-serif-text/tools/build.py "$P"
  t chrome-snap "$K"/chrome-serif-text/tools/snap.sh "$P" a 0.5,1.2,2; t chrome-file has "$P/qa/snap/a.jpg"
}
cards() {
  export REELS_FG_MODEL=person           # the object cutout takes a quarter of an hour here; part glass uses it
  clip 12.4; look dark-spotlight-text new_spot.py; look scrapbook-collage new_collage.py
  for s in dark-spotlight-text scrapbook-collage; do t $s-snap "$K"/$s/tools/snap.sh "$B/$s" a 0.5,1.2,2; t $s-file has "$B/$s/qa/snap/a.jpg"; done
}
glass() {
  clip 7.4; look flower-collage-intro new_intro.py; look glass-ui-graphics new_reel.py
  for s in flower-collage-intro glass-ui-graphics; do cd "$B/$s" && t $s-snap $HF snapshot --at 0.5,1.5 --no-end -o qa/snap; done
  t cutout-shared "$PY" "$K"/reels-shared/tools/cutout.py "$L/talk.mp4" 0.5 1.2 "$L/person.webm" --kind person
  echo '{"total":2.5,"cuts":[1.0]}' > "$L/cuts.json"; t faces "$PY" "$K"/youtube-split-captions/tools/faces.py "$L/talk.mp4" "$L/cuts.json" "$L/faces.json"
}
speaker() {
  local R=$K/giant-text-behind-head/tools/reel
  t giant-new "$R" new giant "$L/talk.mp4"; t giant-listen "$R" listen giant; t giant-cut "$R" cut giant; t giant-build "$R" build giant; t giant-snap "$R" snap giant 1,2; t giant-render "$R" render giant; t giant-file has "$B/giant/renders/final.mp4"
  R=$K/stacked-word-captions/tools/tight; t stacked-new "$R" new stacked "$L/talk.mp4" --broll "$L/tall.mp4"; t stacked-listen "$R" listen stacked; t stacked-broll "$R" broll stacked
  t stacked-plan "$PY" "$T/plan.py" stacked "$B/stacked/reel.json" "$L/words.json"; t stacked-cut "$R" cut stacked; t stacked-build "$R" build stacked; t stacked-sheet "$R" sheet stacked; t stacked-render "$R" render stacked
}
board() {
  local R=$K/gradient-backdrop-explainer/tools/backdrop
  t backdrop-new "$R" new backdrop "$L/talk.mp4"; t backdrop-listen "$R" listen backdrop; t backdrop-plan "$PY" "$T/plan.py" backdrop "$B/backdrop/film.json" "$L/words.json"; t backdrop-cut "$R" cut backdrop; t backdrop-matte "$R" matte backdrop; t backdrop-build "$R" build backdrop; t backdrop-snap "$R" snap backdrop 1,2
  R=$K/numbered-list-overlay/tools/list; t list-new "$R" new list "$L/tall.mp4"; t list-listen "$R" listen list; t list-plan "$PY" "$T/plan.py" list "$B/list/reel.json" "$L/words.json"; t list-cut "$R" cut list; t list-plan2 "$PY" "$T/plan.py" cards "$B/list/reel.json" "$L/words.json"; t list-cards "$R" cards list; t list-look "$R" look list; t list-render "$R" render list
  R=$K/split-screen-whiteboard/tools/board; t board-new "$R" new board "$L/tall.mp4"; t board-listen "$R" listen board; t board-plan "$PY" "$T/plan.py" board "$B/board/reel.json" "$L/words.json"; t board-cut "$R" cut board; t board-build "$R" build board; t board-sheet "$R" sheet board
}
stage() {
  local R=$K/black-stage-pop-out/tools/stage
  t stage-new "$R" new stage "$L/talk.mp4"; t stage-listen "$R" listen stage; t stage-plan "$PY" "$T/plan.py" stage "$B/stage/reel.json" "$L/words.json"; t stage-cut "$R" cut stage; t stage-matte "$R" matte stage
  t stage-build "$R" build stage; t stage-check "$R" check stage; t stage-snap "$R" snap stage A 1,3; t stage-sheet "$R" sheet stage; t stage-render "$R" render stage; t stage-verify "$R" verify stage; sed -i 's/"close_ups"/"no_close_ups"/' "$B/stage/reel.json"; t stage-verify-plain "$R" verify stage; t stage-file has "$B/stage/renders/A.mp4"
}
podcast() {
  cd "$K"/podcast-clip-styles; t podcast-doctor python3 clip.py doctor; t podcast-new python3 clip.py new pod --src "$L/talk.mp4" --from 0 --to 6 --aspect 9:16; t podcast-snap python3 clip.py snap pod --at 1,2; t podcast-draft python3 clip.py render pod --draft
}
faceless() {
  local R=$K/dreamy-landscape-explainer/tools/dream
  t dream-new "$R" new dream --example; t dream-build "$R" build dream; t dream-check "$R" check dream; t dream-sheet "$R" sheet dream
  cd "$K"/museum-poster-reel; t poster-new "$PY" tools/make.py new poster; t poster-sheets "$PY" tools/make.py build poster
  cd "$K"/paper-cutout-explainer; t paper-new "$PY" tools/make.py new paper; t paper-render bash tools/render.sh paper --fast; t paper-file has "$B/paper/renders/fast.mp4"
  cd "$K"/faceless-broll-reel; t broll-new "$PY" tools/make.py new broll --broll "$L/talk.mp4"; t broll-build "$PY" tools/make.py build broll; t broll-file has "$B/broll/final/final.mp4"
  for s in clean-grey-explainer product-launch-promo; do cd "$K"/$s; t $s-doctor python3 reel.py doctor; t $s-new python3 reel.py new $s --example; t $s-draft python3 reel.py draft --run $s; t $s-snap python3 reel.py snap 1,3,6 --run $s; done
  t narrated-new "$PY" "$K"/narrated-motion-graphics/scripts/new_project.py narrated --style loud; cd "$B/narrated" && { t narrated-voice "$PY" src/voice.py --draft; t narrated-build "$PY" src/build.py; t narrated-snap "$PY" tools/snap.py first 0.8,2.6; }
  t news-new "$PY" "$K"/feature-news-reel/scripts/new_reel.py news --example assistant-shop-pages; cd "$B/news" && { t news-build "$PY" src/build.py; t news-check bash "$K"/feature-news-reel/scripts/check.sh; }
  t saas-new "$PY" "$K"/saas-product-demo/scripts/new_teaser.py saas --name Product; cd "$B/saas" && t saas-check npx --yes hyperframes@0.10.41 check
}
youtube() {
  t setup bash "$K"/youtube-full-edit/scripts/setup.sh; t yt-flow python3 "$K"/youtube-full-edit/scripts/flow_template.py --snap 1,3; t yt-hook python3 "$K"/youtube-hook-intro/scripts/hook_template.py --snap 1.5,11
  t yt-simple python3 "$K"/youtube-simple-cuts/scripts/raw_template.py --snap; t yt-broll python3 "$K"/youtube-broll-edit/scripts/broll_template.py --snap
  t yt-split-intro python3 "$K"/youtube-split-captions/examples/coffee-shop/intro.py; t yt-split-body python3 "$K"/youtube-split-captions/examples/coffee-shop/body.py
}
long() {
  local S=$K/long-video-to-reels/scripts W=$B/long X=$B/_tools D=$B/long/reels/01-oven; mkdir -p "$D" "$B/long/reels/02-paper"
  t long-setup bash "$S/setup.sh"; t long-ingest "$PY" "$S/ingest.py" "$L/talk.mp4" "$W"; t long-moments "$PY" "$S/moments.py" "$W"
  "$PY" -c 'import json, sys; n = sum(1 for l in open(sys.argv[1], encoding="utf-8") if l.strip()); [json.dump({"keep": [[0, n - 1]]}, open(p, "w")) for p in sys.argv[2:]]' "$W/words.jsonl" "$D/keep.json" "$W/reels/02-paper/keep.json"
  t long-cut "$PY" "$S/reel_cut.py" "$W" "$D"; cat "$L/long-cut.log"
  printf 'import os, sys\nsys.path.insert(0, os.path.expanduser("~/.claude/skills/long-video-to-reels/scripts"))\nfrom reelkit import Reel\nr = Reel(sys.argv[1], sys.argv[2], keywords=["oven", "message"], face=(0.5, 0.45))\nr.layout(0, "split"); r.layout(4, "full"); r.auto_punch(0.12); r.hook("A hot oven", "by six", until=2.5, y=350); r.counter(60, 0.0, 1.2, 2.5, label="minutes", y=620)\nr.build()\n' > "$D/reel.py"
  t long-build "$PY" "$D/reel.py" "$D" "$D/video"; t long-base "$X/render_reel" "$L/talk.mp4" "$D/edl.json" "$D/video/base.mp4" "$D"
  cd "$D/video" && { t long-snap $HF snapshot --at 0.5,1.5,5 --no-end -o qa/snap; t long-render $HF render . --format mp4 --quality draft --fps 30000/1001 -o video.mp4; t long-finish bash "$S/finish.sh" "$D/video" "$D" "$W/final/oven.mp4"; }
  D=$W/reels/02-paper; t paper-cut "$PY" "$S/reel_cut.py" "$W" "$D"; sed -e 's/long-video-to-reels\/scripts/paper-pop-out\/scripts/' -e 's/from reelkit import Reel/from paperkit import PaperReel as Reel/' -e 's/r.hook(.*/r.number(0.5, 2.5, 60, frm=1, label="MINUTES", land=1.5)/' "$W/reels/01-oven/reel.py" > "$D/reel.py"
  mkdir -p "$D/video"; t paper-base "$X/render_reel" "$L/talk.mp4" "$D/edl.json" "$D/video/base.mp4" "$D"; t paper-build "$PY" "$D/reel.py" "$D" "$D/video"; cd "$D/video" && t paper-snap $HF snapshot --at 0.5,1.5,5 --no-end -o qa/snap
  clip 10.4; t bigword-new "$PY" "$K"/big-word-app-cards/tools/new_preview.py "$B/bigword" --clip "$C.mp4" --words "$C.json"; cd "$B/bigword" && t bigword-snap $HF snapshot --at 0.5,2,5 --no-end -o qa/snap
  mkdir -p "$B/ontop"; cd "$B/ontop"; "$PY" -c 'import json, sys; json.dump({"parts": {"a": {"video": sys.argv[1]}}, "segs": [["a", 0.1, 9.0, "x"]], "tail": 0.2}, open("spec.json", "w"))' "$C.mp4"
  t ontop-cut "$PY" "$K"/video-on-top-reaction/tools/cutreel.py spec.json cut/; t ontop-new "$PY" "$K"/video-on-top-reaction/tools/new_reel.py reel/ cut/; cd reel && { t ontop-check "$PY" build/check.py; t ontop-pic "$PY" build/pic.py --at 0,33,138 qa/a.jpg 6; }
}
"$1"
if [ -n "$SMOKE_SHOW" ]; then      # a small picture of the results in the log, for looking at them without a download
  find "$B" \( -path "*/qa/*" -o -path "*/snaps/*" \) -name "*.jpg" -newer "$L/face.png" | grep -vE "/(bake|frames)/" | head -${SHOW_MAX:-24} | { [ $WIN = 1 ] && cygpath -m -f - || cat; } > "$L/show.txt"; "$PY" "$T/show.py" "$L/show.txt"
fi
[ -z "$FAILED" ] || { echo; echo "failed:$FAILED"; exit 1; }
