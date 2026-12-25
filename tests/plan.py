"""plan.py <style> <reel.json> <words.json>: fills in the choices a person or Claude makes, for the smoke test: the first sentence of the test clip, and the rest"""
import json, sys

style, p, words = sys.argv[1:]; d = json.load(open(p, encoding="utf-8")); w = json.load(open(words))
i = next((k for k, x in enumerate(w[:-4]) if x["w"].lower().startswith("door")), len(w) // 3); a, b = [0.0, round((w[i]["e"] + w[i + 1]["s"]) / 2, 2)], [round((w[i]["e"] + w[i + 1]["s"]) / 2, 2), round(w[-1]["e"] + .2, 2)]
c = next(iter(d.get("clips") or d.get("talk") or {"": 0}))
if style == "stacked": d["shots"] = [{"id": "a", "take": [c, *a], "cam": "pull"}, {"id": "b", "take": [c, *b], "over": [next(iter(d["broll"])), .5], "cam": "drift"}]
if style == "backdrop": d["takes"] = [a, b]
if style == "list": d.update(title="2 Ways to Sell More Bread", items=[{"label": "A hot oven", "take": [c, *a]}, {"label": "A message", "take": [c, *b]}])
if style in ("board", "stage"): d.update(takes={"a1": [c, *a], "s1": [c, *b]}, body=["s1"], versions={"A": ["a1"]}, names={"A": "test"})
if style == "cards":
    f = p.replace("reel.json", "cards.py"); t = open(f, encoding="utf-8").read(); open(f, "w", encoding="utf-8").write(t.replace("\n]", '\n    levels([("60", "minutes"), ("1", "message")]),\n]'))
if style == "stage": d["close_ups"] = [["a1", 1.0, "a1", 2.4]]
json.dump(d, open(p, "w", encoding="utf-8"), indent=1); print(json.dumps(d))
