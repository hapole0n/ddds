"""Draws docs/assets/scheme.svg: what already worked live, and what is only planned. python tools/scheme.py [pl]"""

import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs/assets"
W, H = 840, 640
TEXT = {
    "en": {
        "live": "worked live at the demonstrations", "plan": "planned, not built yet",
        "drone": "drone", "mics": ["4 to 8 microphones", "on one laptop"], "spec": ["spectrogram", "of the sound"],
        "net": ["neural network:", "drone, wind, car, generator"], "tdoa": ["differences of", "arrival times"], "dir": ["direction", "to the drone"],
        "screen": ["radar on the screen,", "map with a simulation"], "nodes": ["cheap nodes,", "each calculates by itself"], "mesh": ["mesh network", "without the internet"],
        "radio": ["radio scanner", "next to the sound"], "pos": ["position from", "several nodes"],
        "rank": ["ranking: value of the place,", "time left, confidence"], "op": ["alert to", "an operator"],
    },
    "pl": {
        "live": "działało na żywo na pokazach", "plan": "plan, jeszcze nie zbudowane",
        "drone": "dron", "mics": ["od 4 do 8 mikrofonów", "przy jednym laptopie"], "spec": ["spektrogram", "dźwięku"],
        "net": ["sieć neuronowa:", "dron, wiatr, auto, agregat"], "tdoa": ["różnice czasu", "dotarcia dźwięku"], "dir": ["kierunek", "do drona"],
        "screen": ["radar na ekranie,", "mapa z symulacją"], "nodes": ["tanie węzły,", "każdy liczy u siebie"], "mesh": ["sieć mesh", "bez internetu"],
        "radio": ["skaner radiowy", "obok dźwięku"], "pos": ["pozycja z kilku", "węzłów"],
        "rank": ["ranking: wartość miejsca,", "czas, pewność"], "op": ["alert dla", "operatora"],
    },
}


def window(x, y, w, h, title, colour="#000080"):
    p = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#c0c0c0"/>',
         f'<path d="M{x},{y + h} V{y} H{x + w}" fill="none" stroke="#fff" stroke-width="2"/>',
         f'<path d="M{x},{y + h} H{x + w} V{y}" fill="none" stroke="#000" stroke-width="2"/>',
         f'<rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="26" fill="{colour}"/>',
         f'<text x="{x + 14}" y="{y + 22}" font-size="16" font-weight="bold" fill="#fff">{title}</text>']
    for i in range(3):
        bx = x + w - 26 - i * 22
        p.append(f'<rect x="{bx}" y="{y + 8}" width="18" height="18" fill="#c0c0c0" stroke="#000"/>')
        if i == 0:
            p.append(f'<path d="M{bx + 5},{y + 13} l8,8 m0,-8 l-8,8" stroke="#000" stroke-width="2"/>')
        else:
            p.append(f'<path d="M{bx + 5},{y + 21} h8" stroke="#000" stroke-width="2"/>')
    return p


def box(x, y, w, lines, dashed=False, delay=None):
    h = 58
    style = 'stroke-dasharray="7 5"' if dashed else ""
    p = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{"#efefef" if dashed else "#ffffff"}" stroke="{"#606060" if dashed else "#000080"}" stroke-width="2" {style}/>']
    if delay is not None:
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f2b233" class="lit" style="animation-delay:{delay}s"/>')
    for i, t in enumerate(lines):
        p.append(f'<text x="{x + w / 2}" y="{y + 25 + i * 20}" font-size="16" text-anchor="middle" fill="#000">{t}</text>')
    return p


def arrow(points, dashed=False):
    d = "M" + " L".join(f"{x},{y}" for x, y in points)
    return [f'<path d="{d}" fill="none" stroke="{"#606060" if dashed else "#000080"}" stroke-width="2.5" class="flow" marker-end="url(#{"g" if dashed else "b"})"/>']


def draw(lang: str) -> str:
    t = TEXT[lang]
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Liberation Sans, Arial, Helvetica, sans-serif" role="img">',
         f"<title>DDDS: {t['live']}; {t['plan']}</title>",
         """<style>
.flow{stroke-dasharray:9 6;animation:f 1s linear infinite}@keyframes f{to{stroke-dashoffset:-15}}
.lit{opacity:0;animation:l 6s linear infinite}@keyframes l{0%,14%{opacity:.75}20%,100%{opacity:0}}
.wave{fill:none;stroke:#d02020;stroke-width:3;opacity:0;animation:w 3s linear infinite}@keyframes w{0%{opacity:0;transform:translateX(0)}20%{opacity:1}100%{opacity:0;transform:translateX(52px)}}
.rot{animation:r .5s linear infinite;transform-box:fill-box;transform-origin:center}@keyframes r{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>""",
         '<defs><marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10z" fill="#000080"/></marker>'
         '<marker id="g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10z" fill="#606060"/></marker></defs>',
         f'<rect width="{W}" height="{H}" fill="#008080"/>']
    p += window(12, 12, 816, 316, t["live"])
    # the drone
    x, y = 72, 178
    p.append(f'<path d="M{x - 24},{y - 20} L{x + 24},{y + 20} M{x + 24},{y - 20} L{x - 24},{y + 20}" stroke="#000" stroke-width="5"/><rect x="{x - 12}" y="{y - 9}" width="24" height="18" fill="#404040"/>')
    for dx, dy in ((-24, -20), (24, -20), (-24, 20), (24, 20)):
        p.append(f'<g class="rot"><ellipse cx="{x + dx}" cy="{y + dy}" rx="17" ry="4" fill="#d02020"/><ellipse cx="{x + dx}" cy="{y + dy}" rx="4" ry="17" fill="none"/></g>')
    p.append(f'<text x="{x}" y="{y + 62}" font-size="16" font-weight="bold" text-anchor="middle">{t["drone"]}</text>')
    for i in range(3):
        p.append(f'<path class="wave" style="animation-delay:{i}s" d="M112,{y - 24} q14,24 0,48"/>')
    p += box(186, 149, 176, t["mics"], delay=0)
    p += box(412, 62, 150, t["spec"], delay=0.8) + box(600, 62, 214, t["net"], delay=1.6)
    p += box(412, 236, 150, t["tdoa"], delay=0.8) + box(600, 236, 214, t["dir"], delay=1.6)
    p += box(600, 149, 214, t["screen"], delay=2.4)
    p += arrow([(362, 166), (386, 166), (386, 91), (410, 91)]) + arrow([(362, 190), (386, 190), (386, 265), (410, 265)])
    p += arrow([(562, 91), (598, 91)]) + arrow([(562, 265), (598, 265)])
    p += arrow([(707, 120), (707, 147)]) + arrow([(707, 236), (707, 209)])
    p += window(12, 344, 816, 284, t["plan"], "#808080")
    p += box(40, 400, 200, t["nodes"], True) + box(40, 520, 200, t["radio"], True)
    p += box(320, 400, 200, t["mesh"], True) + box(320, 520, 200, t["pos"], True)
    p += box(590, 520, 224, t["rank"], True) + box(590, 400, 224, t["op"], True)
    p += arrow([(140, 520), (140, 460)], True) + arrow([(240, 429), (318, 429)], True) + arrow([(420, 458), (420, 518)], True)
    p += arrow([(520, 549), (588, 549)], True) + arrow([(702, 520), (702, 460)], True)
    return "\n".join([*p, "</svg>"]) + "\n"


if __name__ == "__main__":
    for lang in sys.argv[1:] or TEXT:
        (OUT / ("scheme.svg" if lang == "en" else f"scheme.{lang}.svg")).write_text(draw(lang), encoding="utf-8", newline="\n")
