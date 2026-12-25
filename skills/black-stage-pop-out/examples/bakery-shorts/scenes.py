"""Markup for a made-up bakery reel. One block a scene; write graphics on x 100-980, y 440-1230 under the title."""
import math
from parts import *


# ---------- drawn pictures, so the example runs without any photos: a loaf, a cup, an oven, a person ----------
BACK = ["#8a5a34", "#4b6157", "#94573a", "#4d5470", "#7b5a49", "#5a6847"]
SHAPE = ['<path d="M22 62a14 14 0 0 1 6-26h44a14 14 0 0 1 6 26v14H22z" fill="#d99a55"/><path d="M38 44l6 12M50 44l6 12M62 44l6 12" stroke="#fffaf0" stroke-width="4" stroke-linecap="round"/>',
         '<path d="M28 40h38v22a14 14 0 0 1-14 14H42a14 14 0 0 1-14-14z" fill="#fffaf0"/><path d="M66 46h6a8 8 0 0 1 0 16h-6" fill="none" stroke="#fffaf0" stroke-width="5"/><path d="M40 32c0-6 6-6 6-12M54 32c0-6 6-6 6-12" fill="none" stroke="#fffaf0" stroke-width="3" stroke-linecap="round"/>',
         '<rect x="22" y="24" width="56" height="52" rx="6" fill="#2b2622"/><rect x="30" y="42" width="40" height="26" rx="4" fill="#f0a04b"/><path d="M30 34h26" stroke="#fffaf0" stroke-width="4" stroke-linecap="round"/>',
         '<circle cx="50" cy="40" r="15" fill="#e9c9a8"/><path d="M34 34a16 15 0 0 1 32 0z" fill="#fffaf0"/><path d="M20 100a30 36 0 0 1 60 0z" fill="#26231f"/>']


def pic(i, w, h, kind=None, css=""):
    """Picture i, drawn: swap for <img src="assets/img/oven.jpg"> in a real reel."""
    k = i % 4 if kind is None else kind
    return f'<svg style="display:block;{css}" width="{w}" height="{h}" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice"><rect x="-200" y="-200" width="500" height="500" fill="{BACK[i % 6]}"/><rect x="-200" y="76" width="500" height="224" fill="#000" opacity=".14"/>{SHAPE[k]}</svg>'


def short(w, h, head="Sourdough", sub="in 3 folds", cap="fold it"):
    """A finished short, drawn: title card on top, caption, the baker below."""
    return (f'<svg style="display:block" width="{w}" height="{h}" viewBox="0 0 400 711" preserveAspectRatio="xMidYMid slice"><rect width="400" height="711" fill="#f6f1e7"/><rect x="30" y="46" width="340" height="150" rx="18" fill="#fff"/>'
            f'<text x="50" y="100" font-family="Grot" font-weight="740" font-size="42" letter-spacing="-2" fill="#1b1b1b">{head}</text><text x="50" y="146" font-family="Lockit" font-style="italic" font-size="42" fill="#cf420f">{sub}</text>'
            f'<svg x="262" y="78" width="96" height="86" viewBox="16 26 68 56">{SHAPE[0]}</svg><text x="200" y="281" text-anchor="middle" font-family="Grot" font-weight="720" font-size="38" letter-spacing="-1.5" fill="#1b1b1b">{cap}</text>'
            f'<rect y="370" width="400" height="341" fill="#8a5a34"/><svg y="370" width="400" height="341" viewBox="8 14 84 72" preserveAspectRatio="xMidYMid slice">{SHAPE[3]}</svg></svg>')


WALL = "".join(f'<div class="abs" style="left:{i % 15 * 58.4:.1f}px;top:{i // 15 * 162}px">{pic(i * 7 + i // 15, 54, 154, (i * 5 + i // 15) % 4, "border-radius:6px")}</div>' for i in range(60))
LOAF = f'<svg width="{{w}}" height="{{h}}" viewBox="16 30 68 52">{SHAPE[0]}</svg>'


def scenes(v, at):
    P = 'style="left:0;top:0"'; svg = lambda inner: f'<svg class="abs" {P} width="1080" height="1920" viewBox="0 0 1080 1920">{inner}</svg>'
    path = lambda c, d, i="": f'<path {f"id={i} " if i else ""}class="{c}" pathLength="1" d="{d}"/>'
    pill = lambda i, x, y, t, c="": f'<div class="pill {c}" id="{i}" style="left:{x}px;top:{y}px">{t}</div>'
    link = '<svg width="34" height="34" viewBox="0 0 34 34" fill="none" stroke="#fff" stroke-width="3.6"><rect x="12" y="3" width="10" height="15" rx="5"/><rect x="12" y="16" width="10" height="15" rx="5"/></svg>'
    H = ""
    # hook: Claude, the shorts round it, all sixty, this one
    orb = "".join(f'<div class="abs orb" id="o{k}" style="left:540px;top:830px"><div class="card" style="left:-82px;top:-146px;width:164px;height:292px">{pic(k, 164, 292)}</div></div>' for k in range(5))
    H += f'''<div class="scene" id="a">{title("aT", (["Claude ", ("Edited",)], ""), (["Our Last 60 Shorts"], "under"))}
{svg(f'<circle id="ring" class="hot" pathLength="1" cx="540" cy="830" r="305" style="stroke-width:5"/>')}{orb}{burst("aB", 540, 830, 176)}
<div class="box" id="wall" style="left:72px;top:474px;width:936px;height:706px"><div class="abs" style="left:28px;top:28px;width:874px;height:644px;overflow:hidden;border-radius:6px">{WALL}</div><div class="abs" id="dim" style="inset:0;background:#060606;border-radius:18px"></div></div>
<div class="abs" id="ph">{phone("aP", 330, 440, 420, short(390, 694, "Rye loaf", "in one bowl", "no knead"))}</div>
<div class="num free" id="vw" style="left:128px;top:1010px;height:150px;padding:0 40px 0 34px;font-size:118px"><span class="m"></span>{LOAF.format(w=128, h=98)}<span id="vn" style="min-width:210px">0</span><span>loaves</span></div></div>'''
    # step 1
    tabs = pill("p1", 270, 860, "Chat") + pill("p2", 404, 860, "Cowork") + pill("p3", 594, 860, '<svg width="34" height="26" viewBox="0 0 34 26" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M10 4L2 13L10 22M24 4L32 13L24 22"/></svg>Code', "code")
    files = "".join(f'<div class="abs fl" style="left:{60+i*200}px;top:92px;width:170px"><div class="att" style="position:relative;width:170px;height:112px">{h}</div><div style="text-align:center;font:500 24px Grot;margin-top:10px;color:#d9d7cd">{n}</div></div>' for i, (h, n) in enumerate([(pic(0, 170, 112), "rye.mov"), (pic(2, 170, 112), "oven.mov"), (f'<svg width="170" height="108" viewBox="0 0 170 108">{"".join(f"<rect x={14+k*12} y={54-q} width=6 height={2*q} rx=3 fill=#d97757 />" for k,q in enumerate([8,18,30,14,36,22,40,16,28,10,20,8]))}</svg>', "voice.wav"), (pic(1, 170, 112), "recipe.txt")]))
    H += f'''<div class="scene" id="b">{title("bT", (["Step 1"], ""), (["Open Claude ", ("Code",)], "bar"))}
{wordmark("bW", 384, 474, 88)}{composer("bC", 100, 610, 880, 220, '<div class="in" id="bI" style="top:36px;color:#a5a399">How can I help you today?</div>' + "".join(f'<div class="att bA" style="left:{34+i*150}px;top:26px;width:130px;height:92px">{pic(k, 130, 92)}</div>' for i, k in enumerate([0, 2, 1])))}{tabs}
{svg("".join(path("hot bL", f"M{245+i*200} 1010C{245+i*200} 930 {165+i*150} 930 {165+i*150} 850") for i in range(3)))}
<div class="box" id="bF" style="left:100px;top:950px;width:880px;height:290px"><div class="abs" style="left:48px;top:34px;font-size:34px;font-weight:680;letter-spacing:-.03em">The bakery folder</div>{files}</div></div>'''
    # step 2: one map, three stops
    T = [(200, "openai-w", "Whisper"), (540, "ffmpeg", "FFmpeg"), (880, "hyperframes", "HyperFrames")]
    wave = "".join(f'<rect class="wv" x="{i*21}" y="{70-q}" width="11" height="{2*q}" rx="5.5" fill="#6a6a6a"/>' for i, q in enumerate([12, 26, 44, 60, 38, 20, 48, 66, 40, 22, 54, 34, 62, 44, 24, 50, 30, 58, 36, 18, 42, 26, 12]))
    H += f'''<div class="scene" id="c">{title("cT", (["Step 2"], ""), (["Three ", ("Free",), " Tools"], "under"))}
{svg(path("wire cw0", "M540 590V760") + "".join(path("wire cw", f"M540 760L{x} 1000") for x, _, _ in T) + "".join(path(f"hot ch{i}", f"M540 760L{x} 1000") for i, (x, _, _) in enumerate(T)))}
{tile("cC", 540, 560, 170, '<img src="assets/logos/claude-white.svg" width="112" alt="">', "#d97757")}<div class="hub" id="cH" style="left:509px;top:729px">{link}</div>
{"".join(tile(f"c{i}", x, 1010, 164, f'<img src="assets/logos/{l}.svg" width="96" height="96" alt="">', "#141414", n, "tool") for i, (x, l, n) in enumerate(T))}
<div class="free abs" id="d0">{label("l0", 440, 610, (["Writes Down"], ""), ([("Every Word",)], "bar"), size=78)}<svg class="abs" style="left:452px;top:800px" width="490" height="140">{wave}</svg>
<div class="abs" style="left:452px;top:962px;width:540px;font-size:50px;font-weight:700;letter-spacing:-.04em">{"".join(f'<span class="wd">{w} </span>' for w in ["each", "word", "you", "say"])}</div></div>
<div class="free abs" id="d1">{label("l1", 440, 610, (["Makes All"], ""), (["The ", ("Cuts",)], "bar"), size=78)}{"".join(f'<div class="card ck{i}" style="left:{452+i*180}px;top:810px;width:168px;height:150px">{pic(3 + i * 4, 168, 150, 3)}<div class="tint b"></div></div>' for i in range(3))}{svg(path("hot cx", "M614 790V980") + path("hot cx", "M794 790V980"))}</div>
<div class="free abs" id="d2">{label("l2", 440, 610, (["Draws The"], ""), ([("Graphics",)], "bar"), size=78)}<div class="abs" style="left:452px;top:800px;width:500px;height:230px;border:3px solid #777;border-radius:18px"></div>
{svg("".join(f'<rect class="gb" x="{500+i*84}" y="{1000-h}" width="52" height="{h}" rx="8" fill="{c}"/>' for i, (h, c) in enumerate([(50, "#6a6a6a"), (84, "#6a6a6a"), (70, "#6a6a6a"), (120, "#6a6a6a"), (164, "var(--acc)")])) + path("hot gl2", "M526 930L610 896L694 910L778 856L862 818"))}</div></div>'''
    # step 3
    H += f'''<div class="scene" id="d">{title("dT", (["Show It What"], ""), ([("Good",), " Looks Like"], "bar"))}
{wordmark("dW", 384, 474, 88)}{composer("dC", 100, 610, 880, 220, '<div class="in" id="dI" style="top:36px;color:#a5a399">How can I help you today?</div>' + f'<div class="att dA" style="left:34px;top:22px;width:62px;height:104px">{short(62, 104)}</div><div class="att dA" style="left:114px;top:22px;width:176px;height:104px">{pic(2, 176, 104)}</div>')}
<div class="abs" id="dR">{'<div class="card" style="left:170px;top:880px;width:204px;height:356px;border-radius:20px">' + short(199, 351) + "</div>"}<div class="tile" style="left:334px;top:858px;width:74px;height:74px;background:#fff">{logo("instagram", 46)}</div></div>
<div class="abs" id="dY"><div class="card" style="left:462px;top:930px;width:450px;height:254px;border-radius:20px">{pic(2, 445, 249)}</div><div class="tile" style="left:872px;top:902px;width:74px;height:74px;background:#fff">{logo("youtube", 50)}</div></div></div>'''
    H += f'''<div class="scene" id="e">{title("eT", (["What Claude"], ""), ([("Studies",)], "under"))}
{phone("eP", 130, 452, 430, short(400, 711))}<div class="abs" id="scan" style="left:148px;top:470px;width:394px;height:150px;background:linear-gradient(transparent,rgba(232,80,31,.75));border-bottom:5px solid #ff7a45"></div>
{svg('<rect class="hot bx" pathLength="1" x="160" y="1120" width="370" height="64" rx="14"/><rect class="hot bx" pathLength="1" x="236" y="702" width="218" height="66" rx="14"/><rect class="hot bx" pathLength="1" x="160" y="486" width="370" height="166" rx="18"/>' + path("hot by", "M530 1152H640") + path("hot by", "M454 735L640 860") + path("hot by", "M530 570H640"))}
<div class="abs" style="left:176px;top:1146px;width:338px;height:12px;border-radius:6px;background:#777"><div id="pb" style="width:338px;height:12px;border-radius:6px;background:#fff;transform-origin:0 50%"></div></div>
{label("e0", 640, 1113, (["Pace"], "bar"), size=76)}{label("e1", 640, 821, (["Captions"], "bar"), size=76)}{label("e2", 640, 531, (["Layout"], "bar"), size=76)}</div>'''
    # step 4: bad takes go
    tk = [1, 0, 1, 1, 0, 1, 1, 1, 0]
    H += f'''<div class="scene" id="f">{title("fT", (["Claude Cuts"], ""), (["The Bad ", ("Takes",)], "bar"))}
<div class="box" style="left:72px;top:500px;width:936px;height:640px"><div class="abs" style="inset:0">{"".join(f'<div class="card tk {"bad" if b else "ok"}" style="left:{40+i%3*288}px;top:{42+i//3*188}px;width:270px;height:172px">{pic(i, 265, 167, 3)}<div class="tint {"b" if b else "g"}"></div></div>' for i, b in enumerate(tk))}</div></div></div>'''
    # step 5
    H += f'''<div class="scene" id="g">{title("gT", (["Step 5"], ""), (["Drop The ", ("File",), " In"], "under"))}
{wordmark("gW", 384, 474, 88)}{composer("gC", 100, 610, 880, 270, '<div class="in" id="gI" style="top:44px;color:#a5a399">How can I help you today?</div><div class="in" id="gK" style="top:174px;left:112px;font-size:32px;color:#c9c7bd"></div>')}
{pill("g1", 270, 910, "Chat")}{pill("g2", 404, 910, "Cowork")}{pill("g3", 594, 910, '<svg width="34" height="26" viewBox="0 0 34 26" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M10 4L2 13L10 22M24 4L32 13L24 22"/></svg>Code', "code")}
<div class="abs" id="mov" style="left:134px;top:636px;transform-origin:0 0"><div class="att" style="left:0;top:0;width:214px;height:120px">{pic(0, 214, 120, 3)}</div><div class="abs" style="left:232px;top:30px;width:400px;font:600 36px Grot;color:#f5f4ee">rye-loaf.mov<div style="font-weight:400;font-size:27px;color:#a5a399;margin-top:4px">7 minutes of baking</div></div></div></div>'''
    N = [(560, "Voice", '<svg width="92" height="70" viewBox="0 0 92 70">' + "".join(f'<rect x="{4+i*13}" y="{35-q}" width="7" height="{2*q}" rx="3.5" fill="#fff"/>' for i, q in enumerate([10, 24, 34, 16, 30, 20, 8])) + "</svg>"), (810, "Footage", f'<div style="width:148px;height:148px;border-radius:32px;overflow:hidden">{pic(0, 148, 148, 3)}</div>'),
         (1060, "Graphics", '<svg width="90" height="80" viewBox="0 0 90 80"><rect x="6" y="44" width="18" height="32" rx="4" fill="#fff"/><rect x="36" y="26" width="18" height="50" rx="4" fill="#fff"/><rect x="66" y="6" width="18" height="70" rx="4" fill="var(--acc)"/></svg>')]
    H += f'''<div class="scene" id="h">{title("hT", (["Builds ", ("The Scene",)], ""), (["Right When You Say It"], "bar"))}
{svg("".join(path("wire hw", f"M300 {y-20}C430 {y-20} 420 810 530 810") for y, _, _ in N) + "".join(path("hot hh", f"M300 {y-20}C430 {y-20} 420 810 530 810") for y, _, _ in N))}
{"".join(tile(f"h{i}", 214, y - 20, 156, s, "#141414", n, "src") for i, (y, n, s) in enumerate(N))}
{phone("hP", 540, 452, 410, f'<div class="abs" style="inset:0;background:#141414"></div><div class="abs" id="hv" style="inset:0">{short(380, 676)}</div>')}<div class="abs" id="hs" style="left:556px;top:466px;width:378px;height:6px;background:#ff7a45;box-shadow:0 0 30px 8px rgba(232,80,31,.8)"></div></div>'''
    H += f'''<div class="scene" id="i">{title("iT", (["You Tell It"], ""), (["What To ", ("Fix",)], "under"))}
{phone("iP", 400, 436, 280, short(250, 444))}<div class="abs" style="left:424px;top:880px;width:232px;height:9px;border-radius:5px;background:rgba(255,255,255,.35)"><div id="ib" style="width:232px;height:9px;border-radius:5px;background:#fff;transform-origin:0 50%"></div></div>
{composer("iC", 100, 978, 880, 214, '<div class="in" id="iK" style="top:40px;font-size:44px" data-text="Make the captions bigger."></div>')}</div>'''
    # call to action
    H += f'''<div class="scene" id="j">{title("jT", (["Comment “", ("LOAF",), "”"], ""), (["And We’ll Send The Recipe"], "under"))}
<div class="abs" id="jB" style="left:150px;top:500px;width:780px;height:150px;border-radius:75px;background:#1c1c1c;border:3px solid rgba(255,255,255,.8);box-shadow:0 0 60px rgba(255,255,255,.12)"><div class="abs" style="left:26px;top:24px;width:96px;height:96px;border-radius:50%;background:#444;overflow:hidden"><svg width="96" height="96"><circle cx="48" cy="38" r="17" fill="#aaa"/><ellipse cx="48" cy="88" rx="33" ry="27" fill="#aaa"/></svg></div><div class="abs" id="jK" style="left:152px;top:34px;font-size:72px;line-height:78px;font-weight:740;letter-spacing:-.03em" data-text="LOAF"></div></div>
<div class="doc" id="jG" style="left:270px;top:720px;width:540px;height:500px;box-shadow:0 0 90px rgba(217,119,87,.4)"><div class="abs" style="left:44px;top:42px">{LOAF.format(w=110, h=84)}</div><div class="abs" style="left:44px;top:150px;font-family:Grot;font-weight:740;font-size:66px;line-height:62px;letter-spacing:-.045em">Country loaf<br>at home</div>
<div class="abs" style="left:44px;top:300px;font-size:32px;color:#6b6a63">Free recipe card</div>{"".join(f'<div class="abs gl" style="left:44px;top:{366+i*32}px;width:{w}px;height:12px;border-radius:6px;background:#dcdad2;transform-origin:0 50%"></div>' for i, w in enumerate([450, 400, 430, 290]))}</div></div>'''
    return H
