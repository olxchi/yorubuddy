"""The drawing pieces every story's pictures are made from.

Each function returns (width, height, inner SVG markup), drawn in its own little
box from (0, 0) to (width, height). A scene (scene.py) places, sizes, turns and
mirrors them. Nothing here knows about any story: a new story reuses these, and
a new kind of thing (a lion, a boat) is one new function here that every later
story can use too.
"""

PIC_W, PIC_H = 1280, 520   # every picture's size, in picture units
SKY = {"morning": "#F6DCCB", "day": "#CDE7F0", "afternoon": "#BFE0EF", "evening": "#F4C59A", "high": "#B8DCF0"}
GROUND = "#A9CF8F"
GROUND_EDGE = "#93BE77"
FAR = 4000   # how far backgrounds keep going past the picture's edges, so they fill the whole screen


def frog(eyes="open", mouth="smile", arm=False):
    body = "#5BAF4A"
    leg = "#4C9A3C"
    s = (f'<ellipse cx="18" cy="60" rx="16" ry="8" fill="{leg}"></ellipse>'
         f'<ellipse cx="78" cy="60" rx="16" ry="8" fill="{leg}"></ellipse>'
         f'<ellipse cx="48" cy="46" rx="34" ry="22" fill="{body}"></ellipse>'
         f'<ellipse cx="48" cy="52" rx="20" ry="11" fill="#8FCB7A"></ellipse>'
         f'<circle cx="34" cy="24" r="11" fill="{body}"></circle><circle cx="62" cy="24" r="11" fill="{body}"></circle>')
    for cx in (34, 62):
        if eyes == "closed":
            s += f'<path d="M{cx-6} 24 q6 4 12 0" stroke="#1F2A2E" stroke-width="2.5" fill="none" stroke-linecap="round"></path>'
        elif eyes == "wide":
            s += f'<circle cx="{cx}" cy="23" r="7.5" fill="#FFFFFF"></circle><circle cx="{cx}" cy="23" r="2.4" fill="#1F2A2E"></circle>'
        else:
            s += f'<circle cx="{cx}" cy="23" r="6" fill="#FFFFFF"></circle><circle cx="{cx+1}" cy="24" r="3" fill="#1F2A2E"></circle>'
            if eyes == "tired":
                s += f'<path d="M{cx-7} 23 a7 7 0 0 1 14 0 z" fill="{leg}"></path>'
            if eyes == "smug":
                s += f'<path d="M{cx-7} 22 a7 6 0 0 1 14 0 z" fill="{leg}"></path>'
            if eyes == "angry":  # brows slanting down toward the middle
                inner, outer = (cx + 7, cx - 8) if cx < 48 else (cx - 7, cx + 8)
                s += f'<path d="M{outer} 11 L{inner} 17" stroke="#1F2A2E" stroke-width="3.5" stroke-linecap="round"></path>'
    m = {
        "smile": '<path d="M38 50 q10 7 20 0" stroke="#2F6B25" stroke-width="2.5" fill="none" stroke-linecap="round"></path>',
        "frown": '<path d="M38 55 q10 -7 20 0" stroke="#2F6B25" stroke-width="2.5" fill="none" stroke-linecap="round"></path>',
        "flat": '<path d="M39 52 h18" stroke="#2F6B25" stroke-width="2.5" stroke-linecap="round"></path>',
        "o": '<ellipse cx="48" cy="52" rx="5" ry="4.5" fill="#2F6B25"></ellipse>',
        "smirk": '<path d="M40 51 q10 5 18 -3" stroke="#2F6B25" stroke-width="2.5" fill="none" stroke-linecap="round"></path>',
    }[mouth]
    s += m
    if arm:
        s += (f'<path d="M74 42 q12 -8 11 -26" stroke="{leg}" stroke-width="7" fill="none" stroke-linecap="round"></path>'
              f'<circle cx="85" cy="12" r="6" fill="{body}"></circle>')
    return 96, 72, s


def shrew(eyes="open", mouth="smile", tail=True, knot=False):
    body, head = "#8B7765", "#9A8574"
    s = ""
    if tail:
        s += '<path d="M24 46 C10 48 4 54 3 62" stroke="#B4948A" stroke-width="3" fill="none" stroke-linecap="round"></path>'
    if knot:
        s += '<circle cx="4" cy="61" r="3.6" fill="#C9A26B" stroke="#8A6A3E" stroke-width="1.2"></circle>'
    s += (f'<ellipse cx="40" cy="58" rx="7" ry="3.5" fill="#6E5D4F"></ellipse>'
          f'<ellipse cx="64" cy="58" rx="7" ry="3.5" fill="#6E5D4F"></ellipse>'
          f'<ellipse cx="50" cy="42" rx="32" ry="17" fill="{body}"></ellipse>'
          f'<path d="M64 25 Q96 27 115 39 Q96 51 64 55 Z" fill="{head}"></path>'
          f'<circle cx="114" cy="39" r="3.6" fill="#E39AA0"></circle>'
          f'<circle cx="70" cy="24" r="7.5" fill="#A89382"></circle><circle cx="70" cy="24" r="3.8" fill="#E6B8B8"></circle>'
          f'<path d="M104 36 l12 -6 M104 41 l12 4" stroke="#5E4E42" stroke-width="1.2" stroke-linecap="round"></path>')
    if eyes == "closed":
        s += '<path d="M82 34 q4 3 8 0" stroke="#1F2A2E" stroke-width="2" fill="none" stroke-linecap="round"></path>'
    elif eyes == "wide":
        s += '<circle cx="86" cy="33" r="4.5" fill="#FFFFFF"></circle><circle cx="86" cy="33" r="2" fill="#1F2A2E"></circle>'
    elif eyes == "scared":
        s += ('<circle cx="86" cy="33" r="5.2" fill="#FFFFFF"></circle><circle cx="87" cy="33" r="2.2" fill="#1F2A2E"></circle>'
              '<path d="M79 25 q7 -6 13 -2" stroke="#4A3B30" stroke-width="2" fill="none" stroke-linecap="round"></path>'
              '<path d="M100 18 l4 -7 M107 22 l7 -4 M96 16 l0 -7" stroke="#4A5A5E" stroke-width="1.8" stroke-linecap="round"></path>')
    else:
        s += '<circle cx="86" cy="33" r="2.8" fill="#1F2A2E"></circle>'
    s += {
        "smile": '<path d="M92 45 q6 3 11 -1" stroke="#5E4E42" stroke-width="1.8" fill="none" stroke-linecap="round"></path>',
        "o": '<ellipse cx="97" cy="46" rx="3" ry="2.6" fill="#5E4E42"></ellipse>',
        "flat": '<path d="M92 46 h9" stroke="#5E4E42" stroke-width="1.8" stroke-linecap="round"></path>',
        "wobbly": '<path d="M90 47 q2.5 -3 5 0 t5 0 t4 0" stroke="#5E4E42" stroke-width="1.8" fill="none" stroke-linecap="round"></path>',
    }[mouth]
    return 120, 64, s


def tree(w=300, h=360):
    return 300, 360, ('<rect x="118" y="120" width="64" height="240" rx="10" fill="#8A5A3B"></rect>'
                      '<circle cx="150" cy="105" r="100" fill="#4E8F4A"></circle>'
                      '<circle cx="80" cy="140" r="55" fill="#5A9C52"></circle>'
                      '<circle cx="225" cy="135" r="60" fill="#5A9C52"></circle>')


def tall_tree():
    return 260, 520, ('<rect x="104" y="80" width="56" height="440" rx="10" fill="#7E5236"></rect>'
                      '<circle cx="132" cy="70" r="70" fill="#4E8F4A"></circle>'
                      '<circle cx="80" cy="170" r="46" fill="#5A9C52"></circle>'
                      '<circle cx="190" cy="230" r="52" fill="#5A9C52"></circle>'
                      '<circle cx="90" cy="300" r="40" fill="#4E8F4A"></circle>')


def branch():
    return 300, 60, ('<path d="M300 34 C220 30 120 26 8 18" stroke="#7E5236" stroke-width="16" fill="none" stroke-linecap="round"></path>'
                     '<ellipse cx="40" cy="12" rx="22" ry="10" fill="#5A9C52"></ellipse>'
                     '<ellipse cx="120" cy="16" rx="18" ry="8" fill="#5A9C52"></ellipse>')


def hole():
    return 40, 52, '<ellipse cx="20" cy="26" rx="18" ry="24" fill="#3B2516"></ellipse>'


def pond_round():
    """A whole pond, every edge inside the picture."""
    return 360, 140, ('<ellipse cx="180" cy="70" rx="176" ry="66" fill="#6FB3D2"></ellipse>'
                      '<ellipse cx="180" cy="70" rx="176" ry="66" fill="none" stroke="#5A9FC0" stroke-width="4"></ellipse>'
                      '<path d="M70 52 q20 -10 40 0 t40 0 M190 88 q20 -10 40 0 t40 0 M120 104 q16 -8 32 0 t32 0" '
                      'stroke="#A9D6EA" stroke-width="4" fill="none" stroke-linecap="round"></path>')


def crack_v():
    """A crack running down the whole picture, splitting it in two."""
    d = "M30 0 L18 60 L40 120 L20 190 L42 260 L22 330 L40 400 L24 460 L32 520"
    return 60, 520, (f'<path d="{d}" stroke="transparent" stroke-width="26" fill="none"></path>'
                     f'<path d="{d}" stroke="#3B2516" stroke-width="8" fill="none" stroke-linejoin="round" stroke-linecap="round"></path>')


def pond(deep=False):
    c = "#4F97BC" if deep else "#6FB3D2"
    return 620, 150, (f'<ellipse cx="380" cy="75" rx="400" ry="70" fill="{c}"></ellipse>'
                      '<path d="M120 60 q20 -10 40 0 t40 0 M300 90 q20 -10 40 0 t40 0 M200 110 q20 -10 40 0 t40 0" '
                      'stroke="#A9D6EA" stroke-width="4" fill="none" stroke-linecap="round"></path>')


def river(w, h):
    waves = "".join(f'<path d="M{x} {y} q20 -10 40 0 t40 0" stroke="#A9D6EA" stroke-width="4" fill="none" stroke-linecap="round"></path>'
                    for x, y in [(60, 40), (300, 70), (560, 35), (820, 80), (1000, 45), (180, 110), (700, 120)] if x < w - 60 and y < h - 10)
    return w, h, f'<rect x="0" y="0" width="{w}" height="{h}" rx="0" fill="#6FB3D2"></rect>{waves}'


def underwater(w, h):
    """A cut-through of the river: water from the surface down, sand at the bottom."""
    bubbles = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#B9E0EF" stroke-width="2"></circle>'
                      for x, y, r in [(90, 120, 6), (110, 90, 4), (1180, 160, 7), (1160, 120, 4), (980, 60, 3)])
    weeds = "".join(f'<path d="M{x} {h} q-14 -40 0 -80 q14 -40 0 -80" stroke="#3E8A5A" stroke-width="7" fill="none" stroke-linecap="round"></path>'
                    for x in (60, 1220, 1100))
    return w, h, (f'<rect x="0" y="0" width="{w}" height="{h}" fill="#5DA6C8"></rect>'
                  f'<rect x="0" y="0" width="{w}" height="10" fill="#A9D6EA"></rect>'
                  f'<rect x="0" y="{h-40}" width="{w}" height="40" fill="#D9C9A0"></rect>{weeds}{bubbles}')


def sun(color="#FFE08A"):
    return 90, 90, f'<circle cx="45" cy="45" r="45" fill="{color}"></circle>'


def cloud(w=180, color="#FFFFFF"):
    return 180, 70, (f'<ellipse cx="60" cy="44" rx="50" ry="24" fill="{color}"></ellipse>'
                     f'<ellipse cx="108" cy="34" rx="44" ry="30" fill="{color}"></ellipse>'
                     f'<ellipse cx="140" cy="48" rx="36" ry="20" fill="{color}"></ellipse>')


def hawk(pose="fly"):
    brown, dark, cream, gold = "#8B5A2B", "#5E3B1C", "#F1E3CC", "#F2B531"
    if pose == "perch":
        return 100, 130, (f'<path d="M50 112 l-8 18 M50 112 l8 18" stroke="{dark}" stroke-width="5" stroke-linecap="round"></path>'
                          f'<ellipse cx="50" cy="74" rx="30" ry="42" fill="{brown}"></ellipse>'
                          f'<ellipse cx="50" cy="82" rx="18" ry="30" fill="{cream}"></ellipse>'
                          f'<path d="M22 60 Q8 100 34 116 Z" fill="{dark}"></path><path d="M78 60 Q92 100 66 116 Z" fill="{dark}"></path>'
                          f'<circle cx="50" cy="30" r="22" fill="{brown}"></circle>'
                          f'<circle cx="58" cy="26" r="5" fill="#FFFFFF"></circle><circle cx="59" cy="26" r="2.5" fill="#1F2A2E"></circle>'
                          f'<path d="M68 30 q14 2 8 14 q-4 -6 -10 -6 z" fill="{gold}"></path>')
    wings = (f'<path d="M70 44 Q40 0 2 6 Q30 26 44 52 Z" fill="{brown}"></path>'
             f'<path d="M90 44 Q120 0 158 6 Q130 26 116 52 Z" fill="{brown}"></path>'
             f'<path d="M2 6 Q16 10 22 18 M158 6 Q144 10 138 18" stroke="{dark}" stroke-width="5" fill="none" stroke-linecap="round"></path>')
    if pose == "dive":
        wings = (f'<path d="M70 44 Q50 20 20 2 Q36 34 52 56 Z" fill="{brown}"></path>'
                 f'<path d="M90 44 Q110 20 140 2 Q124 34 108 56 Z" fill="{brown}"></path>')
    return 160, 100, (wings +
                      f'<path d="M66 70 L80 96 L94 70 Z" fill="{dark}"></path>'
                      f'<ellipse cx="80" cy="54" rx="20" ry="24" fill="{brown}"></ellipse>'
                      f'<ellipse cx="80" cy="60" rx="11" ry="15" fill="{cream}"></ellipse>'
                      f'<circle cx="80" cy="28" r="14" fill="{brown}"></circle>'
                      f'<circle cx="86" cy="25" r="3.6" fill="#FFFFFF"></circle><circle cx="87" cy="25" r="1.8" fill="#1F2A2E"></circle>'
                      f'<path d="M92 28 q10 1 6 10 q-3 -4 -8 -4 z" fill="{gold}"></path>')


def talons():
    return 50, 36, ('<path d="M10 4 v14 q0 10 -8 14 M25 4 v16 q0 10 -6 14 M40 4 v14 q0 10 6 14" '
                    'stroke="#F2B531" stroke-width="5" fill="none" stroke-linecap="round"></path>')


def heart(color="#E46A6A"):
    return 60, 54, f'<path d="M30 52 C-6 28 4 -2 30 14 C56 -2 66 28 30 52 Z" fill="{color}"></path>'


def thought(w, h, content=""):
    """A thought cloud w x h with two small puffs trailing to the bottom-left."""
    return w, h + 40, (f'<circle cx="16" cy="{h+32}" r="7" fill="#FFFFFF"></circle>'
                       f'<circle cx="38" cy="{h+12}" r="11" fill="#FFFFFF"></circle>'
                       f'<ellipse cx="{w/2}" cy="{h/2}" rx="{w/2}" ry="{h/2}" fill="#FFFFFF"></ellipse>'
                       f'<g transform="translate({w*0.18} {h*0.16})">{content}</g>')


def seesaw():
    return 260, 110, ('<path d="M130 70 L104 108 L156 108 Z" fill="#8A5A3B"></path>'
                      '<rect x="8" y="58" width="244" height="12" rx="6" fill="#C98B4B" transform="rotate(-12 130 64)"></rect>'
                      '<path d="M222 24 C200 10 206 -4 222 6 C238 -4 244 10 222 24 Z" fill="#E46A6A" transform="translate(-14 28)"></path>')


def lilypad():
    return 140, 56, ('<path d="M70 28 m-64 0 a64 22 0 1 0 128 0 a64 22 0 1 0 -128 0 M70 28 L130 22 L130 34 Z" fill="#3E8A5A"></path>'
                     '<circle cx="54" cy="20" r="9" fill="#F4A6C1"></circle><circle cx="54" cy="20" r="3.5" fill="#FFE08A"></circle>')


def splash():
    return 160, 110, ('<path d="M20 100 Q30 40 50 70 Q60 10 80 64 Q100 6 110 70 Q130 40 140 100 Z" fill="#A9D6EA"></path>'
                      '<circle cx="30" cy="30" r="7" fill="#A9D6EA"></circle><circle cx="130" cy="24" r="6" fill="#A9D6EA"></circle>'
                      '<circle cx="80" cy="8" r="5" fill="#A9D6EA"></circle>')


def bubbles():
    return 70, 140, "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#DFF1F8" stroke-width="3"></circle>'
                            for x, y, r in [(30, 120, 12), (48, 84, 9), (24, 56, 7), (44, 28, 5), (30, 8, 4)])


def wind():
    return 220, 130, ('<path d="M10 30 q60 -20 120 0 t80 -10 M30 70 q60 -20 120 0 M10 110 q50 -16 100 0 t70 -6" '
                      'stroke="#FFFFFF" stroke-width="6" fill="none" stroke-linecap="round"></path>')


def alert():
    return 48, 48, ('<circle cx="24" cy="24" r="22" fill="#FFD447"></circle>'
                    '<path d="M24 11 v16" stroke="#1F2A2E" stroke-width="5" stroke-linecap="round"></path>'
                    '<circle cx="24" cy="35" r="3.2" fill="#1F2A2E"></circle>')


def darkcloud():
    return cloud(color="#6B7780")


def crack():
    return 220, 40, '<path d="M4 20 L40 10 L62 28 L96 8 L124 30 L160 12 L184 28 L216 18" stroke="#5E3B1C" stroke-width="6" fill="none" stroke-linejoin="round" stroke-linecap="round"></path>'


def hammock():
    return 240, 90, ('<path d="M6 10 Q120 110 234 10" stroke="#C98B4B" stroke-width="5" fill="none"></path>'
                     '<path d="M14 18 Q120 96 226 18 L226 24 Q120 104 14 24 Z" fill="#E7B76C"></path>')


def plate():
    return ('<ellipse cx="60" cy="40" rx="44" ry="20" fill="#EEF4F5" stroke="#9AA7AA" stroke-width="3"></ellipse>'
            '<ellipse cx="60" cy="38" rx="22" ry="9" fill="#D6C2A8"></ellipse>'
            '<path d="M120 14 v40 M114 14 v12 q6 6 12 0 v-12" stroke="#7A8A8E" stroke-width="3" fill="none" stroke-linecap="round"></path>')


def trap_drawing():
    return ('<path d="M10 60 L110 60" stroke="#8A5A3B" stroke-width="4" stroke-linecap="round"></path>'
            '<path d="M24 58 L54 8 L104 20 L86 58" fill="#C98B4B" stroke="#8A5A3B" stroke-width="3"></path>'
            '<path d="M70 58 L66 22" stroke="#5E3B1C" stroke-width="4" stroke-linecap="round"></path>'
            '<path d="M66 22 Q90 30 112 52" stroke="#9AA7AA" stroke-width="2" fill="none"></path>')


def africa():
    return 120, 130, ('<path d="M42 4 L62 6 L70 14 L86 16 L100 34 L112 38 L104 52 L92 64 L90 80 L78 96 L68 118 L56 124 L50 110 L46 90 L40 72 L32 64 L16 60 L4 48 L2 32 L14 16 L28 8 Z" fill="#C98B4B"></path>'
                      '<ellipse cx="104" cy="100" rx="5" ry="12" fill="#C98B4B" transform="rotate(20 104 100)"></ellipse>')


def pit():
    return 320, 130, ('<ellipse cx="160" cy="60" rx="156" ry="52" fill="#8A5A3B"></ellipse>'
                      '<ellipse cx="160" cy="64" rx="132" ry="42" fill="#3B2516"></ellipse>'
                      '<ellipse cx="160" cy="76" rx="90" ry="26" fill="#1F140C"></ellipse>')


def shovel():
    return 70, 160, ('<path d="M35 6 v110" stroke="#8A5A3B" stroke-width="8" stroke-linecap="round"></path>'
                     '<path d="M22 6 h26" stroke="#8A5A3B" stroke-width="8" stroke-linecap="round"></path>'
                     '<path d="M14 112 h42 v22 q-21 26 -42 0 z" fill="#9AA7AA"></path>')


def mound():
    return 200, 70, '<path d="M0 70 Q60 0 120 20 Q170 30 200 70 Z" fill="#8A5A3B"></path>'


def arrows_up():
    return 60, 130, ('<path d="M10 40 L30 14 L50 40 M10 80 L30 54 L50 80 M10 120 L30 94 L50 120" stroke="#FFFFFF" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"></path>')


def banner():
    return 280, 80, ('<rect x="10" y="8" width="260" height="64" rx="10" fill="#FFF3D6" stroke="#C98B4B" stroke-width="4"></rect>'
                     '<path d="M44 26 q-12 8 -2 20 M60 26 q-12 8 -2 20 M236 54 q12 -8 2 -20 M220 54 q12 -8 2 -20" stroke="#8A5A3B" stroke-width="5" fill="none" stroke-linecap="round"></path>'
                     '<path d="M84 34 h112 M84 48 h88" stroke="#C9B48E" stroke-width="5" stroke-linecap="round"></path>')


def footprints(n=6, gap=48):
    dots = "".join(f'<ellipse cx="{10 + i*gap}" cy="{10 + (i % 2)*12}" rx="7" ry="4" fill="#7FA866"></ellipse>' for i in range(n))
    return 10 + n * gap, 32, dots


def zzz():
    return 70, 60, ('<text x="4" y="54" font-family="Inter, sans-serif" font-weight="600" font-size="18" fill="#4A5A5E">z</text>'
                    '<text x="22" y="36" font-family="Inter, sans-serif" font-weight="600" font-size="24" fill="#4A5A5E">z</text>'
                    '<text x="44" y="22" font-family="Inter, sans-serif" font-weight="600" font-size="30" fill="#4A5A5E">Z</text>')


def leg_spot():
    """Just the frog's back leg, to make it clickable on its own."""
    return 36, 20, '<ellipse cx="18" cy="10" rx="16" ry="8" fill="#4C9A3C"></ellipse>'


def frog_hand():
    return 26, 44, ('<path d="M4 40 q12 -8 11 -26" stroke="#4C9A3C" stroke-width="7" fill="none" stroke-linecap="round"></path>'
                    '<circle cx="15" cy="10" r="7" fill="#5BAF4A"></circle>')


def tail_piece():
    return 40, 34, '<path d="M38 8 C20 10 8 18 4 30" stroke="#B4948A" stroke-width="4" fill="none" stroke-linecap="round"></path>'


def ripple():
    return 200, 50, '<path d="M10 30 q30 -16 60 0 t60 0 t60 0" stroke="#A9D6EA" stroke-width="6" fill="none" stroke-linecap="round"></path>'


def beak():
    return 28, 24, '<path d="M2 6 q20 2 14 16 q-6 -8 -14 -8 z" fill="#F2B531"></path>'


def sky_region():
    return PIC_W, 300, ""


def line(x1, y1, x2, y2, cx=None, cy=None, color="#C9A26B", width=4, dash=None):
    """A rope or line between two points in scene coordinates. Returns (x, y, sprite)."""
    if cx is None:
        cx, cy = (x1 + x2) / 2, max(y1, y2) + 30
    pad = 14
    minx, maxx = min(x1, x2, cx) - pad, max(x1, x2, cx) + pad
    miny, maxy = min(y1, y2, cy) - pad, max(y1, y2, cy) + pad
    w, h = maxx - minx, maxy - miny
    d = f"M{x1-minx} {y1-miny} Q{cx-minx} {cy-miny} {x2-minx} {y2-miny}"
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    inner = (f'<path d="{d}" stroke="transparent" stroke-width="20" fill="none"></path>'
             f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none" stroke-linecap="round"{dash_attr}></path>')
    return minx, miny, (w, h, inner)


def shrew_head():
    """Just the head and front paws, for peeking out of the hole."""
    return 70, 48, ('<path d="M4 6 Q38 8 60 22 Q38 36 4 40 Z" fill="#9A8574"></path>'
                    '<circle cx="59" cy="22" r="3.6" fill="#E39AA0"></circle>'
                    '<circle cx="12" cy="8" r="7.5" fill="#A89382"></circle><circle cx="12" cy="8" r="3.8" fill="#E6B8B8"></circle>'
                    '<circle cx="30" cy="16" r="2.8" fill="#1F2A2E"></circle>'
                    '<path d="M36 28 q6 3 11 -1" stroke="#5E4E42" stroke-width="1.8" fill="none" stroke-linecap="round"></path>'
                    '<path d="M50 19 l12 -6 M50 24 l12 4" stroke="#5E4E42" stroke-width="1.2" stroke-linecap="round"></path>'
                    '<ellipse cx="22" cy="43" rx="7" ry="4" fill="#6E5D4F"></ellipse><ellipse cx="40" cy="43" rx="7" ry="4" fill="#6E5D4F"></ellipse>')


def room():
    """Inside the hole: a round wooden chamber with roots and a curved floor."""
    roots = "".join(f'<path d="M{x} 0 q{d} {h/2} 0 {h}" stroke="#6B4A30" stroke-width="6" fill="none" stroke-linecap="round"></path>'
                    for x, d, h in [(140, 14, 70), (330, -12, 46), (520, 10, 84), (760, -14, 60), (900, 12, 40)])
    grain = "".join(f'<path d="M{x} {y} q60 -26 120 0" stroke="#9A6B43" stroke-width="4" fill="none" stroke-linecap="round"></path>'
                    for x, y in [(80, 140), (300, 90), (620, 120), (860, 200), (200, 260)])
    return PIC_W, PIC_H, ('<rect x="0" y="0" width="1280" height="520" fill="#5C3D26"></rect>'
                          '<ellipse cx="620" cy="290" rx="700" ry="300" fill="#A87A50"></ellipse>'
                          '<ellipse cx="560" cy="250" rx="500" ry="210" fill="#B48557"></ellipse>'
                          f'{grain}{roots}'
                          '<path d="M0 420 Q640 384 1280 420 V520 H0 Z" fill="#7E5236"></path>'
                          '<path d="M0 420 Q640 384 1280 420" stroke="#6B4A30" stroke-width="8" fill="none"></path>')


def doorway():
    """The round way out of the hole, with daylight, grass and a bit of pond outside."""
    return 200, 300, ('<ellipse cx="100" cy="150" rx="100" ry="150" fill="#6B4A30"></ellipse>'
                      '<ellipse cx="100" cy="150" rx="84" ry="134" fill="#CDE7F0"></ellipse>'
                      '<path d="M22 200 L178 200 A84 134 0 0 1 22 200 Z" fill="#A9CF8F"></path>'
                      '<ellipse cx="128" cy="214" rx="34" ry="8" fill="#6FB3D2"></ellipse>'
                      '<circle cx="132" cy="80" r="18" fill="#FFE08A"></circle>')


def leafbed():
    leaves = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="16" fill="{c}" transform="rotate({r} {x} {y})"></ellipse>'
                     for x, y, rx, c, r in [(60, 60, 60, "#6FA35A", -8), (150, 52, 70, "#5A9C52", 4), (240, 62, 58, "#7FB066", 10),
                                            (100, 72, 70, "#4E8F4A", 2), (200, 74, 72, "#5A9C52", -4)])
    return 300, 90, leaves


def bank_land(e=520, far=False):
    """A high grassy bank on the left, dropping to the water on the right. e = where the edge starts.
    far=True keeps the bank going left and down past the picture, to fill the screen."""
    left, bottom = (-FAR, 520 + FAR) if far else (0, 520)
    # Below the picture the cliff keeps the same slope it ends on.
    drop = (f"L{e+120} 520 L{round(e + 120 + 0.19 * FAR)} {bottom}" if far else f"L{e+120} 520")
    inner_drop = (f"L{round(e + 40 + 0.19 * FAR)} {bottom} L{e+40} 520" if far else f"L{e+40} 520")
    return PIC_W, PIC_H, (f'<path d="M{left} 300 L{e} 300 Q{e+80} 300 {e+92} 370 {drop} L{left} {bottom} Z" fill="#A9CF8F"></path>'
                          f'<path d="M{e} 300 Q{e+80} 300 {e+92} 370 {drop} {inner_drop} Q{e+50} 400 {e} 300 Z" fill="#9A7651"></path>'
                          f'<path d="M{left} 300 L{e} 300 Q{e+80} 300 {e+92} 370" stroke="#93BE77" stroke-width="12" fill="none"></path>')


def far_water(top, color="#4F97BC"):
    """Water from height `top` down, as far as the screen goes in every direction (not clickable)."""
    return PIC_W, PIC_H, f'<rect x="{-FAR}" y="{top}" width="{PIC_W + 2 * FAR}" height="{PIC_H - top + FAR}" fill="{color}"></rect>'


def frog_dive():
    """The frog from the side, stretched out mid-dive: legs back, arms forward, one arm waving."""
    body, leg = "#5BAF4A", "#4C9A3C"
    return 170, 80, (f'<path d="M64 38 L10 26 M64 46 L8 58" stroke="{leg}" stroke-width="9" fill="none" stroke-linecap="round"></path>'
                     f'<ellipse cx="8" cy="25" rx="8" ry="4" fill="{leg}"></ellipse><ellipse cx="6" cy="59" rx="8" ry="4" fill="{leg}"></ellipse>'
                     f'<ellipse cx="86" cy="42" rx="42" ry="19" fill="{body}"></ellipse>'
                     f'<ellipse cx="90" cy="52" rx="30" ry="8" fill="#8FCB7A"></ellipse>'
                     f'<path d="M112 54 L160 60" stroke="{leg}" stroke-width="7" fill="none" stroke-linecap="round"></path>'
                     f'<path d="M100 30 Q96 10 82 6" stroke="{leg}" stroke-width="7" fill="none" stroke-linecap="round"></path>'
                     f'<circle cx="80" cy="6" r="5.5" fill="{body}"></circle>'
                     f'<ellipse cx="130" cy="38" rx="24" ry="15" fill="{body}"></ellipse>'
                     f'<circle cx="128" cy="25" r="9" fill="{body}"></circle>'
                     '<circle cx="130" cy="24" r="5" fill="#FFFFFF"></circle><circle cx="132" cy="24" r="2.5" fill="#1F2A2E"></circle>'
                     '<path d="M138 45 q9 0 15 -6" stroke="#2F6B25" stroke-width="2.5" fill="none" stroke-linecap="round"></path>')


def river_c(w, h, color):
    w_, h_, inner = river(w, h)
    return w_, h_, inner.replace('fill="#6FB3D2"', f'fill="{color}"', 1)


def cord(x1, y1, x2, y2):
    return line(x1, y1, x2, y2, (x1 + x2) / 2, (y1 + y2) / 2, color="#6B4A30", width=4)
