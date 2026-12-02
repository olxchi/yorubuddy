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
            if eyes == "sad":  # heavy lids, brows rising toward the middle
                inner, outer = (cx + 7, cx - 8) if cx < 48 else (cx - 7, cx + 8)
                s += (f'<path d="M{cx-7} 23 a7 7 0 0 1 14 0 z" fill="{leg}"></path>'
                      f'<path d="M{outer} 15 L{inner} 9" stroke="#1F2A2E" stroke-width="3" stroke-linecap="round"></path>')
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
    elif eyes == "dead":
        s += '<path d="M82.5 29.5 l7 7 M89.5 29.5 l-7 7" stroke="#1F2A2E" stroke-width="2.2" stroke-linecap="round"></path>'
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


def tall_tree(far=False):
    """A tall tree. far=True keeps the trunk going down past the picture (for pages high up)."""
    trunk = 440 + (FAR if far else 0)
    return 260, 520, (f'<rect x="104" y="80" width="56" height="{trunk}" rx="10" fill="#7E5236"></rect>'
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


def splash(color="#6FB3D2", light="#A9D6EA"):
    """Water thrown up out of the river: the river's own colour, with its light wave lines.
    The bottom edge is wide and flat so it sits on the water and blends into it."""
    return 160, 110, (f'<path d="M0 110 Q22 100 26 74 Q34 46 50 72 Q58 16 80 62 Q102 10 110 72 Q126 46 134 74 Q138 100 160 110 Z" fill="{color}"></path>'
                      f'<circle cx="30" cy="34" r="7" fill="{color}"></circle><circle cx="132" cy="28" r="6" fill="{color}"></circle>'
                      f'<circle cx="80" cy="10" r="5" fill="{color}"></circle><circle cx="108" cy="26" r="3.5" fill="{color}"></circle>'
                      f'<path d="M58 66 q4 -14 12 -22 M96 64 q2 -12 -2 -22" stroke="{light}" stroke-width="3" fill="none" stroke-linecap="round"></path>')


def bubbles():
    return 70, 140, tap_area(70, 140) + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#DFF1F8" stroke-width="3"></circle>'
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


def tap_area(w, h, x=0, y=0):
    """An invisible box that still catches taps: for pieces drawn with thin lines (arrows,
    bubbles), so they can be tapped anywhere inside, not only on the lines."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="transparent"></rect>'


def arrows_up():
    return 60, 130, (tap_area(60, 130) + '<path d="M10 40 L30 14 L50 40 M10 80 L30 54 L50 80 M10 120 L30 94 L50 120" stroke="#FFFFFF" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"></path>')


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
    """A shrew's tail on its own. An invisible wide band along it makes it easy to tap."""
    d = "M38 8 C20 10 8 18 4 30"
    return 40, 34, (f'<path d="{d}" stroke="transparent" stroke-width="16" fill="none" stroke-linecap="round"></path>'
                    f'<path d="{d}" stroke="#B4948A" stroke-width="4" fill="none" stroke-linecap="round"></path>')


def ripple():
    return 200, 50, '<path d="M10 30 q30 -16 60 0 t60 0 t60 0" stroke="#A9D6EA" stroke-width="6" fill="none" stroke-linecap="round"></path>'


def beak():
    return 28, 24, '<path d="M2 6 q20 2 14 16 q-6 -8 -14 -8 z" fill="#F2B531"></path>'


def sky_region():
    """The top of the sky, as a big tappable area. It's see-through but still catches taps."""
    return PIC_W, 300, f'<rect x="0" y="0" width="{PIC_W}" height="300" fill="transparent"></rect>'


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


def room(far=False):
    """Inside the hole: a round wooden chamber with roots and a curved floor.
    far=True keeps the floor going left, right and down past the picture, to fill the screen
    (the dark earth around the chamber is the scene's background colour)."""
    if far:
        floor = (f'<path d="M{-FAR} 420 L0 420 Q640 384 1280 420 L{PIC_W + FAR} 420 L{PIC_W + FAR} {PIC_H + FAR} '
                 f'L{-FAR} {PIC_H + FAR} Z" fill="#7E5236"></path>'
                 f'<path d="M{-FAR} 420 L0 420 Q640 384 1280 420 L{PIC_W + FAR} 420" stroke="#6B4A30" stroke-width="8" fill="none"></path>')
    else:
        floor = ('<path d="M0 420 Q640 384 1280 420 V520 H0 Z" fill="#7E5236"></path>'
                 '<path d="M0 420 Q640 384 1280 420" stroke="#6B4A30" stroke-width="8" fill="none"></path>')
    roots = "".join(f'<path d="M{x} 0 q{d} {h/2} 0 {h}" stroke="#6B4A30" stroke-width="6" fill="none" stroke-linecap="round"></path>'
                    for x, d, h in [(140, 14, 70), (330, -12, 46), (520, 10, 84), (760, -14, 60), (900, 12, 40)])
    grain = "".join(f'<path d="M{x} {y} q60 -26 120 0" stroke="#9A6B43" stroke-width="4" fill="none" stroke-linecap="round"></path>'
                    for x, y in [(80, 140), (300, 90), (620, 120), (860, 200), (200, 260)])
    return PIC_W, PIC_H, ('<rect x="0" y="0" width="1280" height="520" fill="#5C3D26"></rect>'
                          '<ellipse cx="620" cy="290" rx="700" ry="300" fill="#A87A50"></ellipse>'
                          '<ellipse cx="560" cy="250" rx="500" ry="210" fill="#B48557"></ellipse>'
                          f'{grain}{roots}{floor}')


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


def far_water(top, color="#4F97BC", band=None):
    """Water from height `top` down, as far as the screen goes in every direction (not clickable).
    band: the colour of a thin light line along the surface, if the water up close has one."""
    water = f'<rect x="{-FAR}" y="{top}" width="{PIC_W + 2 * FAR}" height="{PIC_H - top + FAR}" fill="{color}"></rect>'
    if band:
        water += f'<rect x="{-FAR}" y="{top}" width="{PIC_W + 2 * FAR}" height="10" fill="{band}"></rect>'
    return PIC_W, PIC_H, water


def far_ground(top, color):
    """Ground (or a riverbed) from height `top` down, as far as the screen goes (not clickable)."""
    return far_water(top, color)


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


# ---- Pieces added for pages 8-18 ----


def shrew_tail():
    """Just the shrew's tail and knot, in the shrew sprite's own box (120 x 64): placed exactly
    like the shrew, it lies on top of his tail, so the tail can be tapped and lit on its own."""
    return 120, 64, ('<path d="M24 46 C10 48 4 54 3 62" stroke="#B4948A" stroke-width="3" fill="none" stroke-linecap="round"></path>'
                     '<path d="M24 46 C10 48 4 54 3 62" stroke="transparent" stroke-width="14" fill="none"></path>'
                     '<circle cx="4" cy="61" r="3.6" fill="#C9A26B" stroke="#8A6A3E" stroke-width="1.2"></circle>')


UPRIGHT_KNOT = (62, 197)   # the knot at the tip of shrew_upright()'s tail


def shrew_upright(part="body"):
    """The shrew upright in the water, splashing: arms up, scared, tail hanging down with the knot.
    part="body" is everything but the tail; part="tail" is only the tail and knot, in the same
    box, so the tail can be its own tappable object placed exactly over him."""
    body, head, dark = "#8B7765", "#9A8574", "#5E4E42"
    if part == "tail":
        return 120, 200, ('<path d="M60 148 C46 166 72 180 62 197" stroke="#B4948A" stroke-width="4" fill="none" stroke-linecap="round"></path>'
                          '<path d="M60 148 C46 166 72 180 62 197" stroke="transparent" stroke-width="16" fill="none"></path>'
                          '<circle cx="62" cy="196" r="4.5" fill="#C9A26B" stroke="#8A6A3E" stroke-width="1.4"></circle>')
    return 120, 200, (
        # arms flailing: one up and out to the left, one out to the right under his snout
        f'<path d="M40 86 Q20 70 14 46" stroke="{body}" stroke-width="8" fill="none" stroke-linecap="round"></path>'
        f'<circle cx="14" cy="44" r="5.5" fill="{dark}"></circle>'
        f'<path d="M82 92 Q102 98 114 84" stroke="{body}" stroke-width="8" fill="none" stroke-linecap="round"></path>'
        f'<circle cx="115" cy="82" r="5.5" fill="{dark}"></circle>'
        f'<ellipse cx="60" cy="108" rx="30" ry="44" fill="{body}"></ellipse>'
        f'<ellipse cx="62" cy="54" rx="26" ry="22" fill="{head}"></ellipse>'
        f'<path d="M76 44 Q100 48 112 58 Q98 66 78 66 Z" fill="{head}"></path>'
        '<circle cx="111" cy="58" r="3.8" fill="#E39AA0"></circle>'
        '<circle cx="47" cy="36" r="8.5" fill="#A89382"></circle><circle cx="47" cy="36" r="4.2" fill="#E6B8B8"></circle>'
        '<circle cx="70" cy="47" r="5.6" fill="#FFFFFF"></circle><circle cx="71" cy="47" r="2.4" fill="#1F2A2E"></circle>'
        '<path d="M62 38 q7 -6 14 -2" stroke="#4A3B30" stroke-width="2" fill="none" stroke-linecap="round"></path>'
        f'<ellipse cx="94" cy="66" rx="3.2" ry="2.8" fill="{dark}"></ellipse>'
        f'<path d="M100 53 l12 -6 M100 58 l12 4" stroke="{dark}" stroke-width="1.2" stroke-linecap="round"></path>'
        '<path d="M38 22 l-6 -6 M50 14 l-2 -8 M64 12 l2 -8" stroke="#4A5A5E" stroke-width="2" stroke-linecap="round"></path>')


def water_cut(w, h, color="#5DA6C8"):
    """The river from the surface down, close up: no riverbed in view."""
    rings = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#B9E0EF" stroke-width="2"></circle>'
                    for x, y, r in [(120, 140, 7), (150, 100, 4), (1120, 180, 8), (1090, 130, 5), (900, 220, 3)] if y < h)
    return w, h, (f'<rect x="0" y="0" width="{w}" height="{h}" fill="{color}"></rect>'
                  f'<rect x="0" y="0" width="{w}" height="10" fill="#A9D6EA"></rect>{rings}')


def see_through_water(top, color="#5DA6C8", opacity=0.45):
    """A see-through layer of water from the surface down, laid over whatever is half under it."""
    return PIC_W, PIC_H, f'<rect x="0" y="{top}" width="{PIC_W}" height="{PIC_H - top}" fill="{color}" opacity="{opacity}"></rect>'


def hawk_side(legs=True):
    """A hawk gliding, seen from the side, facing left: wings spread back, hooked beak,
    a sharp eye looking down. legs=False leaves out the tucked-up feet (for talons_grip())."""
    brown, dark, wing, cream, gold = "#8B5A2B", "#5E3B1C", "#7A4E25", "#F1E3CC", "#F2B531"
    feet = f'<path d="M118 84 l-5 9 M130 84 l-2 9" stroke="{gold}" stroke-width="3.5" stroke-linecap="round"></path>' if legs else ""
    return 240, 110, (
        f'<path d="M168 56 L232 38 L238 64 L170 72 Z" fill="{dark}"></path>'                       # tail
        f'<path d="M112 52 Q142 0 204 2 Q174 26 152 56 Z" fill="{dark}"></path>'                   # far wing
        f'<ellipse cx="120" cy="62" rx="62" ry="22" fill="{brown}"></ellipse>'
        f'<ellipse cx="110" cy="72" rx="44" ry="10" fill="{cream}"></ellipse>'
        f'<path d="M94 58 Q132 28 200 30 Q180 54 152 74 Q118 82 94 58 Z" fill="{wing}"></path>'   # near wing
        f'<path d="M150 42 l26 -2 M156 52 l30 -4 M160 62 l26 -2" stroke="{dark}" stroke-width="3" stroke-linecap="round"></path>'
        f'{feet}'
        f'<circle cx="56" cy="50" r="21" fill="{brown}"></circle>'
        f'<path d="M37 46 Q16 48 20 66 Q28 58 40 58 Z" fill="{gold}"></path>'                       # hooked beak
        '<circle cx="50" cy="46" r="5.8" fill="#FFFFFF"></circle><circle cx="48.6" cy="49" r="2.8" fill="#1F2A2E"></circle>'
        f'<path d="M41 37 L59 42" stroke="{dark}" stroke-width="3.5" stroke-linecap="round"></path>')


def talons_grip():
    """The hawk's two legs reaching down, long curved claws closing around something below."""
    gold, claw = "#F2B531", "#3A2A1C"
    leg = lambda x: (f'<path d="M{x} 0 L{x} 58" stroke="{gold}" stroke-width="7" stroke-linecap="round"></path>'
                     f'<path d="M{x} 58 q-16 2 -18 20 M{x} 58 q0 10 -2 24 M{x} 58 q16 2 18 20" stroke="{gold}" stroke-width="5" fill="none" stroke-linecap="round"></path>'
                     f'<path d="M{x-18} 78 l-1 7 M{x-2} 82 l0 7 M{x+18} 78 l1 7" stroke="{claw}" stroke-width="4" stroke-linecap="round"></path>')
    return 90, 92, tap_area(90, 62) + leg(24) + leg(66)      # the legs and the gap between them


def lift_lines():
    """Short streaks either side of something being yanked upwards."""
    return 160, 90, ('<path d="M10 80 v-44 M26 70 v-56 M134 70 v-56 M150 80 v-44" stroke="#FFFFFF" stroke-width="5" '
                     'stroke-linecap="round" opacity="0.85"></path>')


HAWK_HOLD = (22, 88)   # in hawk_perched("holding"): the knot on the tail tip hanging from his beak


def hawk_perched(head="up"):
    """The side-view hawk (as on pages 12-14) standing on a branch: wings folded, facing left.
    His feet are at the bottom (y 166), to stand on whatever is under him.
        head="up"      looking ahead
        head="hungry"  head turned down to the left, beak open: eyeing something below
        head="eat"     hunched over, head down between his feet, beak open over what he holds"""
    brown, dark, wing, cream, gold = "#8B5A2B", "#5E3B1C", "#7A4E25", "#F1E3CC", "#F2B531"
    feet = (f'<path d="M68 160 q-10 0 -12 6 M68 160 q2 4 0 7 M88 160 q-10 0 -12 6 M88 160 q2 4 0 7" '
            f'stroke="{gold}" stroke-width="4" fill="none" stroke-linecap="round"></path>')
    if head == "eat":
        return 150, 170, (
            f'<path d="M100 92 L146 64 L150 88 L104 110 Z" fill="{dark}"></path>'                 # tail, raised
            f'<path d="M76 126 L68 160 M94 124 L88 160" stroke="{gold}" stroke-width="6" stroke-linecap="round"></path>' + feet +
            f'<ellipse cx="88" cy="102" rx="46" ry="30" fill="{brown}" transform="rotate(-18 88 102)"></ellipse>'
            f'<path d="M64 84 Q106 62 142 78 Q120 104 82 108 Z" fill="{wing}"></path>'
            f'<path d="M96 76 l16 8 M104 88 l16 8" stroke="{dark}" stroke-width="3" stroke-linecap="round"></path>'
            f'<ellipse cx="58" cy="110" rx="18" ry="16" fill="{brown}"></ellipse>'                 # neck, bent down
            f'<circle cx="44" cy="124" r="20" fill="{brown}"></circle>'
            f'<path d="M30 126 Q18 140 26 156 Q30 144 40 138 Z" fill="{gold}"></path>'             # beak open,
            f'<path d="M38 140 Q34 150 38 158 Q44 150 48 140 Z" fill="#D99A22"></path>'           # over the shrew
            '<circle cx="40" cy="117" r="5.2" fill="#FFFFFF"></circle><circle cx="38.5" cy="120" r="2.6" fill="#1F2A2E"></circle>'
            f'<path d="M30 108 L48 113" stroke="{dark}" stroke-width="3.5" stroke-linecap="round"></path>')
    if head == "holding":
        # Beak shut on the last of the shrew: only the tip of his tail hangs out, with the knot
        # (at HAWK_HOLD) where the rope is tied. His eye is on the frog below.
        face = (f'<circle cx="52" cy="46" r="22" fill="{brown}"></circle>'
                '<path d="M24 60 C18 70 28 78 22 88" stroke="#B4948A" stroke-width="3" fill="none" stroke-linecap="round"></path>'
                '<circle cx="22" cy="88" r="3.8" fill="#C9A26B" stroke="#8A6A3E" stroke-width="1.2"></circle>'
                f'<path d="M34 44 Q12 48 16 66 Q24 58 36 56 Z" fill="{gold}"></path>'                # upper beak
                f'<path d="M32 56 Q24 60 22 64 Q32 64 40 58 Z" fill="#D99A22"></path>'               # lower beak, shut
                '<circle cx="44" cy="44" r="6" fill="#FFFFFF"></circle><circle cx="41.5" cy="47" r="3" fill="#1F2A2E"></circle>'
                f'<path d="M34 32 L54 40" stroke="{dark}" stroke-width="4" stroke-linecap="round"></path>')
    elif head == "hungry":
        face = (f'<circle cx="52" cy="46" r="22" fill="{brown}"></circle>'
                f'<path d="M34 44 Q12 48 16 66 Q24 56 36 54 Z" fill="{gold}"></path>'                # upper beak
                f'<path d="M32 58 Q26 68 32 74 Q38 66 42 58 Z" fill="#D99A22"></path>'               # lower beak, open
                '<path d="M30 60 q-5 4 -3 9" stroke="#E27D8C" stroke-width="3" fill="none" stroke-linecap="round"></path>'
                '<circle cx="44" cy="44" r="6" fill="#FFFFFF"></circle><circle cx="41.5" cy="47" r="3" fill="#1F2A2E"></circle>'
                f'<path d="M34 32 L54 40" stroke="{dark}" stroke-width="4" stroke-linecap="round"></path>')
    else:
        face = (f'<circle cx="58" cy="40" r="22" fill="{brown}"></circle>'
                f'<path d="M40 36 Q18 38 22 56 Q30 48 42 48 Z" fill="{gold}"></path>'               # hooked beak
                '<circle cx="52" cy="36" r="5.6" fill="#FFFFFF"></circle><circle cx="50.5" cy="38" r="2.6" fill="#1F2A2E"></circle>'
                f'<path d="M43 27 L61 32" stroke="{dark}" stroke-width="3.5" stroke-linecap="round"></path>')
    return 150, 170, (
        f'<path d="M94 112 L136 166 L114 170 L80 122 Z" fill="{dark}"></path>'                     # tail
        f'<ellipse cx="80" cy="94" rx="34" ry="50" fill="{brown}" transform="rotate(22 80 94)"></ellipse>'
        f'<ellipse cx="68" cy="102" rx="17" ry="34" fill="{cream}" transform="rotate(22 68 102)"></ellipse>'
        f'<path d="M86 58 Q126 84 120 144 Q96 128 76 96 Z" fill="{wing}"></path>'                 # folded wing
        f'<path d="M96 84 l14 12 M98 100 l14 14 M100 116 l12 12" stroke="{dark}" stroke-width="3" stroke-linecap="round"></path>'
        f'<path d="M72 136 L68 160 M90 134 L88 160" stroke="{gold}" stroke-width="6" stroke-linecap="round"></path>' + feet + face)


SHREW_REAR_KNOT = (56, 8)    # in shrew_rear(): the knot at the tip of the tail


FROG_REAR_FOOT = (22, 10)    # in frog_rear(): the left foot, where the rope is tied


def shrew_rear():
    """The shrew going head first into a hole: only his back end shows, hind feet and tail up,
    the tail tip knotted."""
    body, dark = "#8B7765", "#6E5D4F"
    return 90, 200, (f'<path d="M44 52 C40 34 62 26 56 8" stroke="#B4948A" stroke-width="3.5" fill="none" stroke-linecap="round"></path>'
                     f'<path d="M18 200 L18 96 A26 44 0 0 1 70 96 L70 200 Z" fill="{body}"></path>'
                     f'<ellipse cx="30" cy="54" rx="6" ry="9" fill="{dark}" transform="rotate(-20 30 54)"></ellipse>'
                     f'<ellipse cx="58" cy="54" rx="6" ry="9" fill="{dark}" transform="rotate(20 58 54)"></ellipse>'
                     '<circle cx="56" cy="8" r="4" fill="#C9A26B" stroke="#8A6A3E" stroke-width="1.2"></circle>')


def frog_rear():
    """The toad going head first into a hole: only his back end shows, legs kicking up."""
    body, leg = "#5BAF4A", "#4C9A3C"
    return 110, 210, (f'<path d="M36 70 Q14 50 22 14 M74 70 Q96 50 88 14" stroke="{leg}" stroke-width="12" fill="none" stroke-linecap="round"></path>'
                      f'<ellipse cx="20" cy="10" rx="12" ry="6" fill="{leg}" transform="rotate(-20 20 10)"></ellipse>'
                      f'<ellipse cx="90" cy="10" rx="12" ry="6" fill="{leg}" transform="rotate(20 90 10)"></ellipse>'
                      f'<path d="M19 210 L19 104 A36 46 0 0 1 91 104 L91 210 Z" fill="{body}"></path>'
                      '<path d="M35 210 L35 112 A20 30 0 0 1 75 112 L75 210 Z" fill="#8FCB7A"></path>')


def pit_front(ground="#C9B27A"):
    """Everything of pit() in front of its opening, in the same box: the front of the rim and
    the ground below it. Drawn over whatever is going into the pit, so it disappears down
    inside past the pit's front edge."""
    # Taller than pit() (to y 200) so the ground in front also hides things as they fall further.
    return 320, 200, (f'<path d="M0 64 L28 64 A132 42 0 0 0 292 64 L320 64 L320 200 L0 200 Z" fill="{ground}"></path>'
                      '<path d="M4 60 A156 52 0 0 0 316 60 L292 64 A132 42 0 0 1 28 64 Z" fill="#8A5A3B"></path>')
