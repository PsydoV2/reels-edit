"""Small pieces of board markup. In a reel's scenes.py: from parts import *"""
TICK='<div class="tick"><svg viewBox="0 0 34 34"><path pathLength="1" d="M10 17.5l5 5 9-10" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg></div>'
# any svg in assets/logos: logo("claude",42)
logo=lambda n,h:f'<img src="assets/logos/{n}.svg" height="{h}" width="{h}">'
step=lambda n:f'<div class="step" id="st{n}">Step {n}</div>'
dots='<div class="dot" style="left:24px;top:24px;background:#ec6a5e"></div><div class="dot" style="left:50px;top:24px;background:#f4bf4f"></div><div class="dot" style="left:76px;top:24px;background:#61c554"></div>'
node=lambda i,x,y,w=230,h=74:f'<div class="node" id="{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{logo("claude",42)}Claude</div>'
# square white tile with a logo in it
tile=lambda i,x,y,name,size=72,box=128:f'<div class="abs tile" id="{i}" style="left:{x}px;top:{y}px;width:{box}px;height:{box}px">{logo(name,size)}</div>'
# lines between things: wires(["M540 350 V432", ...], "name") gives a black line .name-w and an orange one .name-h on top, both ready for draw()
wires=lambda paths,n:'<svg class="abs" width="1080" height="860" style="left:0;top:0"><g fill="none" stroke="#202020" stroke-width="3">'+"".join(f'<path class="{n}-w" pathLength="1" d="{p}"/>' for p in paths)+'</g><g fill="none" stroke="#e8501f" stroke-width="5">'+"".join(f'<path class="{n}-h" pathLength="1" d="{p}"/>' for p in paths)+'</g></svg>'
