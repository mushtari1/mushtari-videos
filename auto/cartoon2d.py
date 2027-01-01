"""Mushtari Cartoons 2D cut-out engine (no AI images: characters and rooms are drawn in SVG by code).

Cost per episode = voice only (Laksh). Characters (Ali, Dada Abbu) are original, invented designs.
Usage: python3 auto/cartoon2d.py auto/cartoons2d/<ep>.json out.mp4
Episode json: {"title","sub","ref","lines":[{"text","cap","act"}...]}; act names a scene action handled in ACT below.
"""
import io, json, math, os, re, subprocess, sys, wave
import numpy as np, cairosvg

sys.path.insert(0, os.path.dirname(__file__))
import cinema_engine as C

W, H, FPS = 1080, 1920, 30
OUT = "#2b1d14"  # outline colour
SKIN, SKIN_D = "#f3c9a1", "#e2ad84"

def e(x): return f"{x:.1f}"

# ---------------------------------------------------------------- characters
def arm(px, py, ang, length, width, sleeve, hand_r, finger=False):
    """Arm hanging from shoulder (px,py); ang in degrees, 0 = straight down, + = towards screen-right.
    finger=True adds an index finger pointing along the arm (kalma / shahada gesture, C007)."""
    f = (f'<rect x="{e(-hand_r*0.28)}" y="{e(length+hand_r*0.9)}" width="{e(hand_r*0.56)}" height="{e(hand_r*1.5)}" rx="{e(hand_r*0.28)}" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/>'
         if finger else "")
    return (f'<g transform="translate({e(px)},{e(py)}) rotate({e(-ang)})">'
            f'<rect x="{e(-width/2)}" y="0" width="{e(width)}" height="{e(length)}" rx="{e(width/2)}" fill="{sleeve}" stroke="{OUT}" stroke-width="5"/>'
            + f + f'<circle cx="0" cy="{e(length+hand_r*0.55)}" r="{e(hand_r)}" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/></g>')

def arm2(px, py, a1, a2, l1, l2, width, sleeve, hand_r):
    """Bent arm: upper arm angle a1, forearm absolute angle a2 (degrees, 0 = down, + = towards screen-right)."""
    ex, ey = px + l1 * math.sin(math.radians(a1)), py + l1 * math.cos(math.radians(a1))
    return (f'<g transform="translate({e(px)},{e(py)}) rotate({e(-a1)})"><rect x="{e(-width/2)}" y="0" width="{e(width)}" height="{e(l1+width/2)}" rx="{e(width/2)}" fill="{sleeve}" stroke="{OUT}" stroke-width="5"/></g>'
            f'<g transform="translate({e(ex)},{e(ey)}) rotate({e(-a2)})"><rect x="{e(-width/2)}" y="{e(-width/2)}" width="{e(width)}" height="{e(l2+width/2)}" rx="{e(width/2)}" fill="{sleeve}" stroke="{OUT}" stroke-width="5"/>'
            f'<circle cx="0" cy="{e(l2+hand_r*0.4)}" r="{e(hand_r)}" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/></g>')

def eyes(cx, cy, dx, rx, ry, blink, look, small=False):
    s = ""
    for sx in (-1, 1):
        x = cx + sx * dx; r_y = max(2.5, ry * (1 - blink))
        s += f'<ellipse cx="{e(x)}" cy="{e(cy)}" rx="{e(rx)}" ry="{e(r_y)}" fill="#fff" stroke="{OUT}" stroke-width="4"/>'
        if blink < 0.6:
            pr = rx * (0.55 if not small else 0.6)
            s += (f'<circle cx="{e(x + look*rx*0.35)}" cy="{e(cy+2)}" r="{e(pr)}" fill="#3a2414"/>'
                  f'<circle cx="{e(x + look*rx*0.35 - pr*0.35)}" cy="{e(cy-pr*0.35)}" r="{e(pr*0.32)}" fill="#fff"/>')
    return s

def mouth(cx, cy, w, open_, smile=1.0):
    if open_ < 0.12:
        return f'<path d="M{e(cx-w/2)},{e(cy)} Q{e(cx)},{e(cy+w*0.45*smile)} {e(cx+w/2)},{e(cy)}" fill="none" stroke="{OUT}" stroke-width="6" stroke-linecap="round"/>'
    h = w * (0.25 + 0.55 * min(1, open_))
    return (f'<path d="M{e(cx-w/2)},{e(cy)} Q{e(cx)},{e(cy-h*0.15)} {e(cx+w/2)},{e(cy)} Q{e(cx)},{e(cy+h*1.6)} {e(cx-w/2)},{e(cy)} Z" fill="#8c2a2a" stroke="{OUT}" stroke-width="5"/>'
            f'<ellipse cx="{e(cx)}" cy="{e(cy+h*0.85)}" rx="{e(w*0.22)}" ry="{e(h*0.28)}" fill="#e86f6f"/>')

def cap(cx, top, w, h):
    return (f'<path d="M{e(cx-w/2)},{e(top+h)} Q{e(cx-w/2)},{e(top)} {e(cx)},{e(top)} Q{e(cx+w/2)},{e(top)} {e(cx+w/2)},{e(top+h)} Z" fill="#ffffff" stroke="{OUT}" stroke-width="5"/>'
            f'<path d="M{e(cx-w/2+8)},{e(top+h-14)} L{e(cx+w/2-8)},{e(top+h-14)}" stroke="#d9b45b" stroke-width="6" stroke-dasharray="14 8"/>')

def ali(x, y, st):
    """Ali, a cheerful 7-year-old boy (invented). (x,y) = hip point when sitting, feet when standing."""
    sit, walk = st.get("sit", 1), st.get("walk", 0)
    la, ra = st.get("la", 8), st.get("ra", -8)   # la = Ali's LEFT arm (screen-right), ra = Ali's RIGHT arm (screen-left)
    bob = st.get("bob", 0); y = y + bob
    g = f'<g transform="translate({e(x)},{e(y)})">'
    kurta, shalwar = "#a9d3f2", "#cfe6f7"
    hip = 0 if sit else -190
    if sit:  # folded legs
        g += f'<ellipse cx="0" cy="20" rx="150" ry="52" fill="{shalwar}" stroke="{OUT}" stroke-width="5"/>'
        g += f'<ellipse cx="-118" cy="38" rx="34" ry="20" fill="#5b3a29" stroke="{OUT}" stroke-width="4"/><ellipse cx="118" cy="38" rx="34" ry="20" fill="#5b3a29" stroke="{OUT}" stroke-width="4"/>'
    else:
        for sx, ph in ((-1, 0), (1, math.pi)):
            a = 22 * math.sin(walk + ph)
            g += (f'<g transform="translate({sx*32},{hip}) rotate({e(a)})"><rect x="-26" y="0" width="52" height="185" rx="22" fill="{shalwar}" stroke="{OUT}" stroke-width="5"/>'
                  f'<ellipse cx="8" cy="188" rx="36" ry="17" fill="#5b3a29" stroke="{OUT}" stroke-width="4"/></g>')
    top = hip - 260
    g += arm(-88, top + 18, ra, 175, 46, kurta, 25, st.get("finger", False)) if "eat" not in st else ""
    g += arm(88, top + 18, la, 175, 46, kurta, 25)
    g += (f'<path d="M-92,{top+10} Q0,{top-14} 92,{top+10} L108,{hip+40} Q0,{hip+60} -108,{hip+40} Z" fill="{kurta}" stroke="{OUT}" stroke-width="5"/>'
          f'<path d="M0,{top} L0,{top+90}" stroke="#7fb3dc" stroke-width="5"/><circle cx="0" cy="{top+30}" r="5" fill="#fff"/><circle cx="0" cy="{top+60}" r="5" fill="#fff"/>')
    hc = top - 112
    g += f'<ellipse cx="-104" cy="{hc+8}" rx="20" ry="28" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/><ellipse cx="104" cy="{hc+8}" rx="20" ry="28" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/>'
    g += f'<ellipse cx="0" cy="{hc}" rx="104" ry="112" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/>'
    g += f'<path d="M-100,{hc-30} Q-90,{hc-100} 0,{hc-104} Q90,{hc-100} 100,{hc-30} Q60,{hc-62} 20,{hc-50} Q-30,{hc-70} -100,{hc-30} Z" fill="#1c1410"/>'
    g += cap(0, hc - 150, 196, 78)
    g += f'<path d="M-62,{hc-40} Q-38,{hc-54} -16,{hc-42}" stroke="{OUT}" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M16,{hc-42} Q38,{hc-54} 62,{hc-40}" stroke="{OUT}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    tx = 34 * st.get("turn", 0)  # salaam: + = face turns to screen-right (Ali's LEFT), - = screen-left (Ali's RIGHT)
    g += eyes(tx, hc - 6, 38, 22, 27, st.get("blink", 0), st.get("look", 0))
    g += f'<path d="M{e(tx-6)},{hc+22} Q{e(tx)},{hc+32} {e(tx+6)},{hc+22}" stroke="{SKIN_D}" stroke-width="5" fill="none"/>'
    g += f'<circle cx="{e(tx-62)}" cy="{hc+34}" r="17" fill="#f59a9a" opacity="0.55"/><circle cx="{e(tx+62)}" cy="{hc+34}" r="17" fill="#f59a9a" opacity="0.55"/>'
    ang = st.get("angry", 0)  # C020: 0..1 red cheeks, angry brows, frown; "steam" puffs from the cap
    if ang > 0:
        g += f'<ellipse cx="0" cy="{hc+6}" rx="100" ry="106" fill="#e8553f" opacity="{e(0.38*ang)}"/>'
        g += (f'<path d="M-70,{hc-60} L-18,{e(hc-38+6*ang)}" stroke="{OUT}" stroke-width="9" stroke-linecap="round"/>'
              f'<path d="M18,{e(hc-38+6*ang)} L70,{hc-60}" stroke="{OUT}" stroke-width="9" stroke-linecap="round"/>')
    sad = st.get("sad", 0)  # C024: 0..1 worried brows (inner ends up) + frown
    if sad > 0:
        g += (f'<path d="M-68,{hc-42} L-18,{e(hc-56-10*sad)}" stroke="{OUT}" stroke-width="8" stroke-linecap="round"/>'
              f'<path d="M18,{e(hc-56-10*sad)} L68,{hc-42}" stroke="{OUT}" stroke-width="8" stroke-linecap="round"/>')
    g += mouth(tx, hc + 52, 46, st.get("mouth", 0), 1.0 - 2.0 * ang - 1.8 * sad if st.get("mouth", 0) < 0.12 else 1.0)
    if st.get("steam", 0) > 0:
        for j, sx in enumerate((-70, 0, 70)):
            ph = (st.get("steam_t", 0) * 1.6 + j * 0.33) % 1.0; r = 22 + 26 * ph
            g += f'<circle cx="{e(sx + 18*math.sin(ph*6 + j))}" cy="{e(hc - 170 - 150*ph)}" r="{e(r)}" fill="#ffffff" opacity="{e(st["steam"]*0.85*(1-ph))}" stroke="#cfcfcf" stroke-width="3"/>'
    if "eat" in st:  # Ali's RIGHT hand (screen-left) goes from the plate to his mouth
        u = st["eat"]
        g += arm2(-88, top + 18, 20 + 42 * u, 30 + 148 * u, 95, 105 + 10 * (1 - u), 44, kurta, 24)
    return g + "</g>"

def dada(x, y, st):
    """Dada Abbu, a kind grandfather (invented). Sitting, (x,y) = hip point."""
    la, ra = st.get("la", 10), st.get("ra", -10)
    g = f'<g transform="translate({e(x)},{e(y)})">'
    kurta, vest = "#f4ead2", "#8a5a36"
    g += f'<ellipse cx="0" cy="24" rx="190" ry="60" fill="#efe4cb" stroke="{OUT}" stroke-width="5"/>'
    g += f'<ellipse cx="-150" cy="46" rx="40" ry="22" fill="#5b3a29" stroke="{OUT}" stroke-width="4"/><ellipse cx="150" cy="46" rx="40" ry="22" fill="#5b3a29" stroke="{OUT}" stroke-width="4"/>'
    top = -380
    g += arm(-122, top + 22, ra, 245, 56, kurta, 30)
    g += arm(122, top + 22, la, 245, 56, kurta, 30)
    g += f'<path d="M-124,{top+12} Q0,{top-18} 124,{top+12} L142,50 Q0,74 -142,50 Z" fill="{kurta}" stroke="{OUT}" stroke-width="5"/>'
    g += (f'<path d="M-118,{top+16} L-40,{top+6} L-36,10 L-136,18 Z" fill="{vest}" stroke="{OUT}" stroke-width="5"/>'
          f'<path d="M118,{top+16} L40,{top+6} L36,10 L136,18 Z" fill="{vest}" stroke="{OUT}" stroke-width="5"/>')
    for k in range(4): g += f'<circle cx="-44" cy="{top+60+k*70}" r="6" fill="#e8c36b" stroke="{OUT}" stroke-width="2"/>'
    hc = top - 118
    g += f'<ellipse cx="-98" cy="{hc+6}" rx="18" ry="27" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/><ellipse cx="98" cy="{hc+6}" rx="18" ry="27" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/>'
    g += f'<ellipse cx="0" cy="{hc}" rx="98" ry="114" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/>'
    g += f'<path d="M-98,{hc-20} Q-100,{hc-80} -60,{hc-92} L-60,{hc-40} Z" fill="#d9d9d9"/><path d="M98,{hc-20} Q100,{hc-80} 60,{hc-92} L60,{hc-40} Z" fill="#d9d9d9"/>'
    g += cap(0, hc - 148, 188, 70)
    g += f'<path d="M-64,{hc-44} Q-40,{hc-60} -14,{hc-46}" stroke="#f2f2f2" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M14,{hc-46} Q40,{hc-60} 64,{hc-44}" stroke="#f2f2f2" stroke-width="10" fill="none" stroke-linecap="round"/>'
    g += eyes(0, hc - 14, 38, 15, 17, st.get("blink", 0), st.get("look", 0), True)
    g += f'<circle cx="-38" cy="{hc-14}" r="30" fill="none" stroke="#3b3b3b" stroke-width="6"/><circle cx="38" cy="{hc-14}" r="30" fill="none" stroke="#3b3b3b" stroke-width="6"/><path d="M-8,{hc-16} L8,{hc-16}" stroke="#3b3b3b" stroke-width="6"/>'
    g += f'<path d="M-6,{hc+12} Q4,{hc+34} 10,{hc+20}" stroke="{SKIN_D}" stroke-width="6" fill="none"/>'
    m = st.get("mouth", 0)
    g += (f'<path d="M-92,{hc+10} Q-96,{hc+120} -40,{hc+168} Q0,{hc+196} 40,{hc+168} Q96,{hc+120} 92,{hc+10} Q70,{hc+62} 30,{hc+58} '
          f'Q0,{hc+50} -30,{hc+58} Q-70,{hc+62} -92,{hc+10} Z" fill="#f7f7f7" stroke="{OUT}" stroke-width="5"/>')
    g += mouth(0, hc + 70, 40, m, 0.8)
    g += f'<path d="M-52,{hc+50} Q-24,{hc+34} 0,{hc+46} Q24,{hc+34} 52,{hc+50}" stroke="#ffffff" stroke-width="16" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-52,{hc+50} Q-24,{hc+34} 0,{hc+46} Q24,{hc+34} 52,{hc+50}" stroke="{OUT}" stroke-width="3" fill="none"/>'
    return g + "</g>"


# ---------------------------------------------------------------- Ali side view (namaz poses), same colours/cap/face as ali()
def _dir(a): return math.sin(math.radians(a)), math.cos(math.radians(a))  # 0 = down, 90 = screen-right, 180 = up

def _ik(sx, sy, tx, ty, l1, l2, bend=1):
    """Two-bone IK: elbow/knee point between (sx,sy) and target (tx,ty)."""
    dx, dy = tx - sx, ty - sy; d = max(1e-3, min(l1 + l2 - 1, math.hypot(dx, dy)))
    a = math.atan2(dy, dx); c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d); c = max(-1, min(1, c))
    b = a - bend * math.acos(c)
    ex, ey = sx + l1 * math.cos(b), sy + l1 * math.sin(b)
    r = math.hypot(tx - sx, ty - sy)
    if r > l1 + l2 - 1:  # out of reach: stretch towards target
        tx, ty = sx + (l1 + l2) * math.cos(a), sy + (l1 + l2) * math.sin(a)
    return ex, ey, tx, ty

def _limb(x1, y1, x2, y2, w, fill):
    return f'<path d="M{e(x1)},{e(y1)} L{e(x2)},{e(y2)}" stroke="{OUT}" stroke-width="{e(w+10)}" stroke-linecap="round"/><path d="M{e(x1)},{e(y1)} L{e(x2)},{e(y2)}" stroke="{fill}" stroke-width="{e(w)}" stroke-linecap="round"/>'

# Pose = hip-relative angles; legs: thigh angle, shin angle; torso angle; head tilt; hand target (relative to hip) and foot style
POSES = {
    "stand": dict(th=0, sh=0, to=180, hd=0, ho=0, hand=(14, 40), toes=0),
    "ruku":  dict(th=-4, sh=4, to=92, hd=-4, ho=-2, hand="knee", toes=0),
    "sajda": dict(th=0, sh=-90, to=78, hd=17, ho=25, hand=(196, 100), toes=1),
    "jalsa": dict(th=80, sh=-90, to=178, hd=-4, ho=0, hand=(84, 2), toes=1),
    "qaada": dict(th=80, sh=-90, to=176, hd=-8, ho=0, hand=(90, 4), toes=1),
}
TH, SH, TO, UA, FA = 100, 100, 215, 118, 112

def _lerp_pose(a, b, u):
    u = u * u * (3 - 2 * u); P, Q = POSES[a], POSES[b]; r = {}
    for k in ("th", "sh", "to", "hd", "ho", "toes"): r[k] = P[k] + (Q[k] - P[k]) * u
    r["hand"] = (P["hand"], Q["hand"], u)
    return r

def ali_side(fx, floor, pose, st):
    """Ali seen from the side, facing screen-right (towards the qibla). fx = x of the toes/knee anchor, floor = ground y."""
    if isinstance(pose, str): pose = _lerp_pose(pose, pose, 1)
    kurta, shalwar = "#a9d3f2", "#cfe6f7"
    # joints relative to hip (0,0)
    kx, ky = [v * TH for v in _dir(pose["th"])]
    ax_, ay_ = kx + SH * _dir(pose["sh"])[0], ky + SH * _dir(pose["sh"])[1]
    nx, ny = [v * TO for v in _dir(pose["to"])]
    hdir = pose["to"] + pose["hd"]; hod = pose["to"] + pose["ho"]
    hx, hy = nx + 92 * _dir(hod)[0], ny + 92 * _dir(hod)[1]
    shx, shy = nx * 0.86, ny * 0.86
    def tgt(h):
        return (kx + 6, ky + 16) if h == "knee" else h
    h0, h1, u = pose["hand"]; t0, t1 = tgt(h0), tgt(h1)
    if h0 == "knee" or h1 == "knee": pass
    hxt, hyt = t0[0] + (t1[0] - t0[0]) * (u * u * (3 - 2 * u)), t0[1] + (t1[1] - t0[1]) * (u * u * (3 - 2 * u))
    if st.get("hand") is not None: hxt, hyt = st["hand"]
    # put the lowest point on the floor
    low = max(ay_ + 24, ky + 26)
    ox, oy = fx - ax_ if pose["sh"] < -45 else fx - kx, floor - low
    oy += st.get("bob", 0)
    P = lambda x, y: (ox + x, oy + y)
    g = ""
    # far leg (slightly darker, behind) and near leg
    def leg(dx, col):
        hpx, hpy = P(dx, 0); kpx, kpy = P(kx + dx, ky); apx, apy = P(ax_ + dx, ay_); g = ""
        g += _limb(hpx, hpy, kpx, kpy, 50, col) + _limb(kpx, kpy, apx, apy, 46, col)
        if pose["toes"] > 0.5:  # foot upright, toes bent on the ground (sajda / jalsa)
            g += f'<ellipse cx="{e(apx-6)}" cy="{e(apy-14)}" rx="16" ry="30" fill="{SKIN}" stroke="{OUT}" stroke-width="4"/>'
        else:
            g += f'<ellipse cx="{e(apx+22)}" cy="{e(apy+8)}" rx="40" ry="16" fill="{SKIN}" stroke="{OUT}" stroke-width="4"/>'
        return g
    sitting = pose["th"] > 45
    g += leg(-10, "#b9d9ef") + ("" if sitting else leg(0, shalwar))
    # far arm
    sx_, sy_ = P(shx, shy); txp, typ = P(hxt, hyt)
    ex, ey, tx2, ty2 = _ik(sx_ - 8, sy_, txp - 14, typ, UA, FA, (-1 if pose["to"] > 135 or (pose["to"] > 85 and pose["sh"] > -45) else 1))
    g += _limb(sx_ - 8, sy_, ex, ey, 40, "#94c4e8") + _limb(ex, ey, tx2, ty2, 38, "#94c4e8") + f'<circle cx="{e(tx2)}" cy="{e(ty2)}" r="22" fill="{SKIN_D}" stroke="{OUT}" stroke-width="4"/>'
    # torso (kurta) as a rotated rounded shape from hip to neck, hem below hip
    hpx, hpy = P(0, 0); rot = 180 - pose["to"]; hem = 20 if sitting else 70
    g += (f'<g transform="translate({e(hpx)},{e(hpy)}) rotate({e(rot)})"><path d="M-62,{hem} L-58,{-TO+30} Q0,{-TO-14} 58,{-TO+30} L72,{hem} Q6,{hem+16} -62,{hem} Z" fill="{kurta}" stroke="{OUT}" stroke-width="5"/>'
          f'<path d="M30,{-TO+10} L34,{-TO+90}" stroke="#7fb3dc" stroke-width="5"/><circle cx="33" cy="{-TO+40}" r="5" fill="#fff"/></g>')
    if sitting: g += leg(0, shalwar)
    # head
    hcx, hcy = P(hx, hy); hr = 180 - hdir
    blink = st.get("blink", 0)
    g += f'<g transform="translate({e(hcx)},{e(hcy)}) rotate({e(hr)})">'
    g += f'<ellipse cx="0" cy="0" rx="98" ry="108" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/>'
    g += f'<path d="M-98,10 Q-104,-96 0,-104 Q70,-100 88,-40 Q40,-66 10,-50 Q-20,-40 -40,-20 Q-70,0 -98,10 Z" fill="#1c1410"/>'
    g += f'<ellipse cx="-18" cy="10" rx="20" ry="28" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/>'
    g += cap(-4, -148, 190, 76)
    g += f'<path d="M40,-46 Q58,-56 78,-44" stroke="{OUT}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    ry = max(2.5, 26 * (1 - blink))
    g += f'<ellipse cx="58" cy="-8" rx="17" ry="{e(ry)}" fill="#fff" stroke="{OUT}" stroke-width="4"/>'
    if blink < 0.6: g += f'<circle cx="66" cy="-6" r="10" fill="#3a2414"/><circle cx="63" cy="-10" r="3.5" fill="#fff"/>'
    g += f'<path d="M96,6 Q114,22 98,30" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/>'
    g += f'<circle cx="46" cy="36" r="16" fill="#f59a9a" opacity="0.55"/>'
    m = st.get("mouth", 0)
    if m < 0.12: g += f'<path d="M62,56 Q78,64 90,52" fill="none" stroke="{OUT}" stroke-width="6" stroke-linecap="round"/>'
    else: g += f'<ellipse cx="78" cy="58" rx="13" ry="{e(6+12*min(1,m))}" fill="#8c2a2a" stroke="{OUT}" stroke-width="4"/>'
    g += '</g>'
    # near arm (on top)
    ex, ey, tx2, ty2 = _ik(sx_, sy_, txp, typ, UA, FA, (-1 if pose["to"] > 135 or (pose["to"] > 85 and pose["sh"] > -45) else 1))
    g += _limb(sx_, sy_, ex, ey, 42, kurta) + _limb(ex, ey, tx2, ty2, 40, kurta) + f'<circle cx="{e(tx2)}" cy="{e(ty2)}" r="24" fill="{SKIN}" stroke="{OUT}" stroke-width="5"/>'
    pts = dict(head=P(hx + 92 * _dir(hdir)[0] * 0.9, hy + 92 * _dir(hdir)[1] * 0.9), hand=(tx2, ty2), knee=P(kx, ky), toe=P(ax_, ay_), hip=P(0, 0))
    return g, pts

def prayer_mat(x0=170, x1=1000, y0=1560, y1=1730):
    return (f'<path d="M{x0+40},{y0} L{x1-40},{y0} L{x1},{y1} L{x0},{y1} Z" fill="#2f7d5b" stroke="{OUT}" stroke-width="6"/>'
            f'<path d="M{x0+62},{y0+16} L{x1-62},{y0+16} L{x1-26},{y1-16} L{x0+26},{y1-16} Z" fill="none" stroke="#f2d58a" stroke-width="7" stroke-dasharray="22 12"/>'
            f'<path d="M{x1-150},{y1-24} L{x1-150},{y0+60} Q{x1-110},{y0+24} {x1-70},{y0+60} L{x1-56},{y1-24}" fill="#24664a" stroke="#f2d58a" stroke-width="6"/>')

# ---------------------------------------------------------------- room and props
def room():
    s = '<rect width="1080" height="1250" fill="#f7deb0"/>'
    for i in range(0, 1080, 90): s += f'<rect x="{i}" y="0" width="45" height="1250" fill="#f3d6a3"/>'
    s += '<rect x="0" y="1210" width="1080" height="40" fill="#b77a4b"/><rect y="1250" width="1080" height="670" fill="#c99363"/>'
    for i in range(1290, 1920, 70): s += f'<path d="M0,{i} L1080,{i}" stroke="#b9845a" stroke-width="4"/>'
    # window
    s += ('<rect x="90" y="360" width="340" height="400" rx="16" fill="#ffffff" stroke="#2b1d14" stroke-width="6"/>'
          '<rect x="112" y="382" width="296" height="356" fill="#8fd3ff"/><circle cx="330" cy="460" r="44" fill="#ffd95a"/>'
          '<path d="M150,560 q30,-40 70,-10 q30,-30 60,10 q30,0 30,24 h-180 q-10,-20 20,-24z" fill="#fff"/>'
          '<path d="M260,382 V738 M112,560 H408" stroke="#ffffff" stroke-width="12"/>'
          '<path d="M80,350 Q260,420 440,350 L440,330 L80,330 Z" fill="#e66b5b" stroke="#2b1d14" stroke-width="5"/>')
    # wall frame (mosque silhouette) and plant
    s += ('<rect x="640" y="380" width="300" height="230" rx="10" fill="#2f6f5e" stroke="#c99a3b" stroke-width="12"/>'
          '<path d="M700,580 V520 Q760,450 820,520 V580 Z M850,580 V470 H866 V580 Z M676,580 V490 H690 V580 Z" fill="#f2d58a"/>'
          '<circle cx="760" cy="455" r="10" fill="#f2d58a"/>'
          '<rect x="950" y="1080" width="90" height="130" rx="10" fill="#e07b39" stroke="#2b1d14" stroke-width="5"/>'
          '<path d="M995,1080 q-60,-90 -30,-170 q30,60 30,170 q20,-120 60,-150 q0,90 -60,150" fill="#3f9b52" stroke="#2b1d14" stroke-width="4"/>')
    return s

def street():  # C022: outdoor lane beside a small park: sky, clouds, houses, a tree, a long bench, a grey footpath (no text, no people)
    s = ('<defs><linearGradient id="stsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6ec6ff"/><stop offset="1" stop-color="#cfefff"/></linearGradient></defs>'
         '<rect width="1080" height="1300" fill="url(#stsky)"/><circle cx="880" cy="230" r="80" fill="#ffd95a" stroke="#ff9f1c" stroke-width="6"/>')
    for cx, cy, sc in ((200, 220, 1.0), (620, 150, 0.8)):
        s += (f'<g transform="translate({cx},{cy}) scale({sc})"><ellipse rx="110" ry="46" fill="#fff"/><ellipse cx="-70" cy="12" rx="70" ry="36" fill="#fff"/>'
              f'<ellipse cx="72" cy="10" rx="80" ry="38" fill="#fff"/></g>')
    for x, w, h, col, rf in ((-20, 300, 520, "#f2c4a0", "#c96f4a"), (280, 260, 600, "#cfe3c2", "#5f8f5a"), (540, 280, 480, "#f5e1a4", "#d18b2c"), (820, 290, 560, "#c9d8ef", "#4f6fa8")):
        y = 1260 - h
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" stroke="{OUT}" stroke-width="6"/><rect x="{x-10}" y="{y-26}" width="{w+20}" height="30" fill="{rf}" stroke="{OUT}" stroke-width="6"/>'
        for r in range(2):
            for c in range(2):
                s += f'<rect x="{x+40+c*(w//2)}" y="{y+70+r*170}" width="{w//2-80}" height="110" rx="10" fill="#8fd3ff" stroke="{OUT}" stroke-width="5"/>'
        s += f'<rect x="{x+w//2-45}" y="1110" width="90" height="150" rx="10" fill="#9a5b34" stroke="{OUT}" stroke-width="5"/>'
    s += ('<rect x="0" y="1260" width="1080" height="660" fill="#bdbdbd"/>'
          + "".join(f'<path d="M{x},1260 L{x-60},1920" stroke="#a6a6a6" stroke-width="5"/>' for x in range(60, 1200, 150))
          + '<rect x="0" y="1250" width="1080" height="22" fill="#8f8f8f"/>'
          '<rect x="985" y="900" width="36" height="360" fill="#7a4a22" stroke="#2b1d14" stroke-width="5"/>'
          '<circle cx="1003" cy="860" r="120" fill="#3f9b52" stroke="#2b1d14" stroke-width="6"/><circle cx="930" cy="920" r="80" fill="#4fb062" stroke="#2b1d14" stroke-width="5"/>'
          # long wooden park bench Ali and Dada sit on
          '<rect x="150" y="1530" width="840" height="34" rx="10" fill="#c27a3e" stroke="#2b1d14" stroke-width="6"/>'
          '<rect x="190" y="1560" width="26" height="90" fill="#7a4a22" stroke="#2b1d14" stroke-width="5"/><rect x="924" y="1560" width="26" height="90" fill="#7a4a22" stroke="#2b1d14" stroke-width="5"/>')
    return s

NIGHT_WIN = ('<rect x="112" y="382" width="296" height="356" fill="#1b2a52"/><circle cx="330" cy="470" r="40" fill="#fff4c2"/>'
             '<circle cx="348" cy="458" r="36" fill="#1b2a52"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff4c2"/>'
             for x, y in ((150, 420), (210, 470), (170, 640), (240, 600), (380, 600), (300, 690), (390, 410)))
             + '<path d="M260,382 V738 M112,560 H408" stroke="#ffffff" stroke-width="12"/>')
MORNING_WIN = ('<rect x="112" y="382" width="296" height="356" fill="#ffd9a0"/><rect x="112" y="600" width="296" height="138" fill="#ffc37a"/>'
               '<circle cx="260" cy="640" r="62" fill="#ffb020"/><path d="M260,382 V738 M112,560 H408" stroke="#ffffff" stroke-width="12"/>')

def bistar():  # C009 (sleep): a floor mattress with pillows and a blue blanket, dim night wall
    return ('<rect width="1080" height="1250" fill="#0b1630" opacity="0.28"/>'
            '<rect x="90" y="1470" width="900" height="250" rx="40" fill="#f4f1e8" stroke="#2b1d14" stroke-width="6"/>'
            '<path d="M90,1590 H990 V1700 Q990,1720 970,1720 H110 Q90,1720 90,1700 Z" fill="#4a78c8" stroke="#2b1d14" stroke-width="6"/>'
            '<path d="M140,1630 H940" stroke="#a9c4f0" stroke-width="8" stroke-dasharray="30 18"/>'
            '<rect x="110" y="1440" width="200" height="70" rx="30" fill="#fffdf5" stroke="#2b1d14" stroke-width="5"/>'
            '<rect x="770" y="1440" width="200" height="70" rx="30" fill="#fffdf5" stroke="#2b1d14" stroke-width="5"/>')

def dastarkhwan():
    s = ('<path d="M150,1500 L930,1500 L1030,1760 L50,1760 Z" fill="#d8443b" stroke="#2b1d14" stroke-width="6"/>'
         '<path d="M175,1520 L905,1520 L992,1740 L88,1740 Z" fill="none" stroke="#ffe3a3" stroke-width="8" stroke-dasharray="26 14"/>')
    return s

def spilled_glass(a, w):
    """C011: the water glass tipped over toward Dada. a = tilt 0..1 (0 upright, 1 lying), w = puddle size 0..1."""
    s = (f'<ellipse cx="{e(630)}" cy="1640" rx="{e(95*w)}" ry="{e(22*w)}" fill="#7fc8f0" stroke="#4a9ccc" stroke-width="3" opacity="0.85"/>' if w > 0 else "")
    return s + (f'<g transform="rotate({e(82*a)} 566 1630)"><rect x="520" y="1560" width="46" height="70" rx="6" fill="#cdeefc" stroke="#2b1d14" stroke-width="4" opacity="0.95"/>'
                f'<rect x="524" y="{e(1590+30*a)}" width="38" height="{e(36-30*a)}" fill="#7fc8f0"/></g>')

def food(ali_x, dada_x, glass=True):
    s = ""
    for x, big in ((ali_x, 0), (dada_x, 1)):
        y = 1630
        s += f'<ellipse cx="{x}" cy="{y}" rx="{120+big*20}" ry="40" fill="#ffffff" stroke="#2b1d14" stroke-width="5"/>'
        s += f'<ellipse cx="{x-30}" cy="{y-8}" rx="62" ry="22" fill="#e9c27c" stroke="#a86f2c" stroke-width="4"/>'
        for dx in (-50, -26, -8): s += f'<circle cx="{x+dx}" cy="{y-10}" r="5" fill="#a86f2c"/>'
        s += f'<ellipse cx="{x+60}" cy="{y-6}" rx="42" ry="18" fill="#e3762b" stroke="#2b1d14" stroke-width="4"/>'
    if glass:
        s += ('<rect x="520" y="1560" width="46" height="70" rx="6" fill="#cdeefc" stroke="#2b1d14" stroke-width="4" opacity="0.95"/>'
              '<rect x="524" y="1590" width="38" height="36" fill="#7fc8f0"/>')
    return s

# ---------------------------------------------------------------- text helpers
def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def text(x, y, t, size, fill="#fff", weight=800, anchor="middle", stroke="#2b1d14", sw=8):
    return (f'<text x="{e(x)}" y="{e(y)}" font-family="Poppins" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" paint-order="stroke" stroke-linejoin="round">{esc(t)}</text>')

def pop(t0, t, d=0.35):
    """0 -> 1 with a small overshoot, starting at t0."""
    if t < t0: return 0.0
    u = min(1.0, (t - t0) / d)
    return 1 + 0.18 * math.sin(u * math.pi) if u < 1 else 1.0

def header(ep):
    return ('<rect x="40" y="60" width="1000" height="150" rx="28" fill="#1d2b4a" opacity="0.92"/>'
            + text(540, 132, ep["title"], 60, "#ffd23f", 800, sw=0) + text(540, 188, ep["sub"], 36, "#ffffff", 700, sw=0))

def caption(t):
    if not t: return ""
    return ('<rect x="40" y="1770" width="1000" height="118" rx="30" fill="#000" opacity="0.6"/>' + text(540, 1848, t, 48, "#ffffff", 800, sw=0))

# ---------------------------------------------------------------- audio
def envelope(mp3):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // FPS; n = len(a) // hop
    r = np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop] ** 2)) for i in range(n)])
    r = r / (r.max() + 1e-6)
    return np.clip((r - 0.08) / 0.5, 0, 1), len(a) / 16000


def pose_at(L, lt):
    """Pose of a 'namaz' line at time lt: L["poses"] = [[fraction, pose], ...], each change takes 0.7 s."""
    ps = L["poses"]; cur = ps[0][1]; prev = cur; u = 1.0
    for at, name in ps[1:]:
        t0 = at * L["d"]
        if lt >= t0: prev, cur, u = cur, name, min(1.0, (lt - t0) / 0.7)
    return _lerp_pose(prev, cur, u), (u < 1 and prev != cur)

def card(y, p, txt_, num=None, sub=None, col="#2a9d4b"):
    h = 122 if not sub else 170
    g = (f'<g transform="translate(540,{y}) scale({e(p)})"><rect x="-440" y="-58" width="880" height="{h}" rx="40" fill="#ffffff" stroke="#2b1d14" stroke-width="7"/>')
    if num: g += f'<circle cx="-370" cy="3" r="44" fill="{col}" stroke="#2b1d14" stroke-width="6"/>' + text(-370, 24, num, 58, "#fff", 800, sw=0)
    g += text(40 if num else 0, 24, txt_, 52, "#1d2b4a", 800, sw=0)
    if sub: g += text(40 if num else 0, 84, sub, 40, col, 800, sw=0)
    return g + "</g>"


def side_scene(L, tt, st0):
    pz, st = L["_side"]
    g, pts = ali_side(L.get("ax", 470), 1690, pz, st)
    if L.get("dots"):  # sajda on seven parts: forehead+nose, 2 hands, 2 knees, 2 feet (Sahih Bukhari 812)
        for j, (key, at) in enumerate((("head", 0.45), ("hand", 0.58), ("knee", 0.70), ("toe", 0.82))):
            p = pop(st0 + L["d"] * at, tt)
            if p:
                x, y = pts[key]; r = (34 + 6 * math.sin(tt * 6 + j)) * p
                g += f'<circle cx="{e(x)}" cy="{e(y)}" r="{e(r)}" fill="#ffd23f" opacity="0.55" stroke="#ff8c00" stroke-width="6"/>'
    return g



# ---------------------------------------------------------------- outdoor sky for prayer times (C006, 2026-12-19)
SKY = {  # top colour, horizon colour, sun/moon start -> end position (x, y), kind
    "fajr":    ("#1b2a5a", "#f6a96b", (860, 1330), (860, 1270), "dawn"),
    "zuhr":    ("#3d8fe0", "#bfe6ff", (700, 790), (780, 770), "sun"),
    "asr":     ("#5aa7e2", "#ffe0a0", (840, 900), (880, 990), "sun"),
    "maghrib": ("#3b2a6b", "#ff7a45", (820, 1150), (830, 1290), "set"),
    "isha":    ("#0b1330", "#26346a", (800, 800), (830, 780), "moon"),
}

def sky_scene(L, lt):
    """Outdoor view: sky colour, sun or moon moving for the prayer time, hills, a small masjid (no text, no people)."""
    top, hor, (sx0, sy0), (sx1, sy1), kind = SKY[L.get("time", "zuhr")]
    u = min(1.0, lt / max(1.0, L["d"])); sx, sy = sx0 + (sx1 - sx0) * u, sy0 + (sy1 - sy0) * u
    night = kind in ("moon", "dawn")
    g = (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="0.72" stop-color="{hor}"/></linearGradient>'
         f'<radialGradient id="glow"><stop offset="0" stop-color="#fff6c8" stop-opacity="0.9"/><stop offset="1" stop-color="#fff6c8" stop-opacity="0"/></radialGradient></defs>'
         f'<rect x="-200" y="-200" width="1480" height="2300" fill="url(#sky)"/>')
    if night:
        for j in range(26):
            x = (j * 397) % 1080; y = 120 + (j * 211) % 900
            tw = 0.35 + 0.65 * abs(math.sin(lt * 2.5 + j)) * (0.4 if kind == "dawn" else 1)
            g += f'<circle cx="{x}" cy="{y}" r="{3 + j % 3}" fill="#ffffff" opacity="{e(tw)}"/>'
    if kind == "moon":
        g += (f'<circle cx="{e(sx)}" cy="{e(sy)}" r="150" fill="url(#glow)"/><circle cx="{e(sx)}" cy="{e(sy)}" r="70" fill="#fff4c2"/>'
              f'<circle cx="{e(sx+32)}" cy="{e(sy-14)}" r="62" fill="{top}"/>')
    else:
        rays = "".join(f'<line x1="{e(sx + 105*math.cos(a))}" y1="{e(sy + 105*math.sin(a))}" x2="{e(sx + 140*math.cos(a))}" y2="{e(sy + 140*math.sin(a))}" stroke="#ffd23f" stroke-width="10" stroke-linecap="round"/>'
                       for a in [k * math.pi / 6 + lt * 0.8 for k in range(12)]) if kind == "sun" else ""
        col = "#ffb347" if kind in ("set", "dawn") else "#ffd23f"
        g += f'<circle cx="{e(sx)}" cy="{e(sy)}" r="230" fill="url(#glow)"/>' + rays + f'<circle cx="{e(sx)}" cy="{e(sy)}" r="85" fill="{col}" stroke="#ff8c00" stroke-width="6"/>'
    # clouds drift
    for j, (cx, cy, sc) in enumerate(((180, 560, 1.0), (760, 330, 0.8), (520, 880, 0.7))):
        x = (cx + lt * 22 * (1 + j * 0.3)) % 1300 - 110; op = 0.25 if night else 0.9
        g += (f'<g transform="translate({e(x)},{cy}) scale({sc})" opacity="{op}"><ellipse cx="0" cy="0" rx="110" ry="46" fill="#fff"/>'
              f'<ellipse cx="-70" cy="12" rx="70" ry="36" fill="#fff"/><ellipse cx="72" cy="10" rx="80" ry="38" fill="#fff"/></g>')
    # hills (in front of the setting / rising sun)
    hill1, hill2 = ("#1f3b2c", "#173024") if night else ("#5fb56a", "#3f9a52")
    g += (f'<path d="M-200,1330 Q200,1190 560,1300 Q860,1390 1280,1240 L1280,2100 L-200,2100 Z" fill="{hill1}"/>')
    # small masjid silhouette (dome + minaret, no writing)
    mc = "#2c2140" if night else "#f1e4c8"; win = "#ffd23f" if night else "#7a5a3a"
    g += (f'<g transform="translate(700,1100)"><rect x="0" y="120" width="260" height="170" fill="{mc}" stroke="{OUT}" stroke-width="6"/>'
          f'<path d="M30,122 Q130,-10 230,122 Z" fill="{mc}" stroke="{OUT}" stroke-width="6"/><circle cx="130" cy="32" r="9" fill="#ffd23f"/>'
          f'<rect x="275" y="20" width="46" height="270" fill="{mc}" stroke="{OUT}" stroke-width="6"/><path d="M270,22 L298,-30 L326,22 Z" fill="{mc}" stroke="{OUT}" stroke-width="6"/>'
          f'<path d="M110,290 L110,220 Q130,195 150,220 L150,290 Z" fill="{win}"/>'
          + "".join(f'<rect x="{x}" y="170" width="28" height="40" rx="12" fill="{win}"/>' for x in (40, 192)) + '</g>')
    g += (f'<path d="M-200,1420 Q300,1330 640,1420 Q960,1500 1280,1400 L1280,2100 L-200,2100 Z" fill="{hill2}"/>'
          f'<path d="M250,2100 Q330,1700 460,1450 L520,1450 Q470,1700 600,2100 Z" fill="#e8d3a8" opacity="0.85"/>')
    return g

# ---------------------------------------------------------------- C013: a kitten (invented, cute) and a water bowl
def kitten(x, y, st):
    """Orange kitten seen from the side, facing screen-right. (x,y) = feet line. st: walk (phase), hd (head down 0..1),
    tail (phase), blink, lap (tongue 0..1), flip (True = faces screen-left)."""
    walk, hd = st.get("walk", 0), st.get("hd", 0)
    fur, dark, belly = "#f4a340", "#d9822b", "#ffe2bd"
    g = f'<g transform="translate({e(x)},{e(y)}) scale({e(-st.get("sc", 1) if st.get("flip") else st.get("sc", 1))},{e(st.get("sc", 1))})">'
    sw = 18 * math.sin(st.get("tail", 0))
    g += (f'<path d="M-70,-62 Q-125,{e(-90 - sw)} {e(-110 + sw)},-150" stroke="{OUT}" stroke-width="26" fill="none" stroke-linecap="round"/>'
          f'<path d="M-70,-62 Q-125,{e(-90 - sw)} {e(-110 + sw)},-150" stroke="{fur}" stroke-width="16" fill="none" stroke-linecap="round"/>')
    for k, lx in enumerate((-48, -22, 28, 54)):
        a = (18 * math.sin(walk + (k % 2) * math.pi)) if walk else 0
        g += f'<g transform="translate({lx},-34) rotate({e(a)})"><rect x="-11" y="0" width="22" height="38" rx="10" fill="{fur}" stroke="{OUT}" stroke-width="4"/></g>'
    g += f'<ellipse cx="0" cy="-62" rx="80" ry="44" fill="{fur}" stroke="{OUT}" stroke-width="5"/><ellipse cx="8" cy="-44" rx="50" ry="18" fill="{belly}"/>'
    for sx in (-30, -5, 20): g += f'<path d="M{sx},-102 Q{sx+8},-84 {sx},-70" stroke="{dark}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    hx, hy = 78, -112 + 62 * hd
    g += f'<g transform="translate({hx},{e(hy)}) rotate({e(25 * hd)})">'
    g += (f'<path d="M-40,-24 L-34,-66 L-8,-40 Z" fill="{fur}" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/><path d="M-32,-34 L-30,-54 L-16,-40 Z" fill="#f7b3b3"/>'
          f'<path d="M8,-40 L34,-66 L40,-24 Z" fill="{fur}" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/><path d="M16,-40 L30,-54 L32,-34 Z" fill="#f7b3b3"/>')
    g += f'<ellipse cx="0" cy="0" rx="50" ry="44" fill="{fur}" stroke="{OUT}" stroke-width="5"/><ellipse cx="14" cy="16" rx="26" ry="18" fill="{belly}"/>'
    if st.get("blink", 0) > 0.5 or hd > 0.6:
        g += f'<path d="M-12,-6 Q-4,0 4,-6" stroke="{OUT}" stroke-width="5" fill="none"/><path d="M18,-6 Q26,0 34,-6" stroke="{OUT}" stroke-width="5" fill="none"/>'
    else:
        g += (f'<ellipse cx="-4" cy="-6" rx="9" ry="12" fill="{OUT}"/><ellipse cx="26" cy="-6" rx="9" ry="12" fill="{OUT}"/>'
              f'<circle cx="-1" cy="-10" r="3.5" fill="#fff"/><circle cx="29" cy="-10" r="3.5" fill="#fff"/>')
    g += f'<path d="M8,10 L18,10 L13,17 Z" fill="#f27c8f" stroke="{OUT}" stroke-width="2"/><path d="M13,17 Q8,25 2,22 M13,17 Q18,25 24,22" stroke="{OUT}" stroke-width="3" fill="none"/>'
    for wy in (12, 20): g += f'<path d="M30,{wy} L62,{wy-4}" stroke="{OUT}" stroke-width="2.5"/><path d="M-4,{wy} L-34,{wy-4}" stroke="{OUT}" stroke-width="2.5"/>'
    if st.get("lap", 0) > 0.05: g += f'<ellipse cx="13" cy="{e(26 + 10 * st["lap"])}" rx="7" ry="{e(6 + 6 * st["lap"])}" fill="#f27c8f" stroke="{OUT}" stroke-width="2"/>'
    return g + "</g></g>"

def water_bowl(x, y, full=1.0):
    return (f'<g transform="translate({e(x)},{e(y)})"><path d="M-62,-30 L62,-30 L48,8 Q0,18 -48,8 Z" fill="#3a7bd5" stroke="{OUT}" stroke-width="5"/>'
            f'<ellipse cx="0" cy="-30" rx="62" ry="14" fill="#2c5fa8" stroke="{OUT}" stroke-width="5"/>'
            + (f'<ellipse cx="0" cy="-29" rx="{e(52 * full)}" ry="{e(10 * full)}" fill="#8fd3f5"/>' if full > 0 else "") + '</g>')


# ---------------------------------------------------------------- C014 (safai): paper scraps, banana peel, dustbin, soap bubbles
SCRAPS = [(110, 1655, 0, -20), (470, 1650, 1, 15), (640, 1695, 0, 40), (960, 1660, 1, -30), (245, 1700, 0, 10)]
BIN_X, BIN_Y = 545, 1745

def scrap(x, y, kind, rot, sc=1.0):
    sc = sc * 1.5
    if kind == 0:  # crumpled paper ball
        return (f'<g transform="translate({e(x)},{e(y)}) rotate({e(rot)}) scale({e(sc)})"><path d="M-30,-4 Q-26,-30 2,-30 Q30,-28 30,-2 Q32,26 4,28 Q-28,30 -30,-4 Z" fill="#fbfbf4" stroke="{OUT}" stroke-width="5"/>'
                f'<path d="M-16,-12 L4,-4 L-6,10 M8,-18 L14,4 L-2,18" fill="none" stroke="#9a9a8a" stroke-width="3"/></g>')
    if kind == 2:  # C022: a stone lying on the path
        return (f'<g transform="translate({e(x)},{e(y)}) rotate({e(rot)}) scale({e(sc)})"><path d="M-34,10 Q-38,-18 -10,-26 Q22,-32 34,-8 Q42,14 18,22 Q-20,28 -34,10 Z" fill="#9a9a9a" stroke="{OUT}" stroke-width="5"/>'
                f'<path d="M-14,-14 Q0,-20 12,-14" fill="none" stroke="#d6d6d6" stroke-width="5" stroke-linecap="round"/></g>')
    if kind == 3:  # C022: a thorny branch
        th = "".join(f'<path d="M{x0},{y0} L{x0+dx},{y0+dy}" stroke="{OUT}" stroke-width="4" stroke-linecap="round"/>' for x0, y0, dx, dy in
                     ((-30, -2, -6, -14), (-12, -6, 4, -16), (6, -4, -4, -16), (22, -2, 6, -14), (-20, 4, -4, 14), (12, 4, 6, 14)))
        return (f'<g transform="translate({e(x)},{e(y)}) rotate({e(rot)}) scale({e(sc)})">' + th
                + f'<path d="M-46,4 Q-10,-8 46,0" fill="none" stroke="#7a4a22" stroke-width="10" stroke-linecap="round"/>'
                + f'<path d="M10,-2 Q22,-22 34,-26" fill="none" stroke="#7a4a22" stroke-width="7" stroke-linecap="round"/></g>')
    return (f'<g transform="translate({e(x)},{e(y)}) rotate({e(rot)}) scale({e(sc)})"><path d="M0,-6 Q-40,-36 -46,4 Q-26,-8 -6,8 Z" fill="#ffd23f" stroke="{OUT}" stroke-width="5"/>'
            f'<path d="M0,-6 Q40,-36 46,4 Q26,-8 6,8 Z" fill="#f4c22b" stroke="{OUT}" stroke-width="5"/><path d="M-10,4 Q0,-12 10,4 Q0,14 -10,4 Z" fill="#fff3b0" stroke="{OUT}" stroke-width="4"/>'
            f'<rect x="-5" y="-22" width="10" height="16" rx="3" fill="#7a5a2a" stroke="{OUT}" stroke-width="3"/></g>')

def dustbin(x, y, lid=0.0, sc=1.0):
    sc = sc * 1.2
    return (f'<g transform="translate({e(x)},{e(y)}) scale({e(sc)})"><path d="M-62,-130 L62,-130 L50,0 L-50,0 Z" fill="#2a9d4b" stroke="{OUT}" stroke-width="6"/>'
            f'<path d="M-30,-110 L-26,-20 M0,-110 L0,-20 M30,-110 L26,-20" stroke="#1f7a39" stroke-width="7" stroke-linecap="round"/>'
            f'<g transform="translate(-70,-134) rotate({e(-55 * lid)})"><rect x="0" y="-16" width="140" height="20" rx="8" fill="#38b75c" stroke="{OUT}" stroke-width="6"/>'
            f'<rect x="56" y="-30" width="28" height="16" rx="6" fill="#38b75c" stroke="{OUT}" stroke-width="5"/></g></g>')

def bubbles(cx, cy, tt, n=9):
    out = ""
    for j in range(n):
        ph = (tt * 0.55 + j / n) % 1; x = cx + 120 * math.sin(j * 2.4 + ph * 3); y = cy - ph * 380; r = 14 + 22 * ((j * 7) % 5) / 4
        out += (f'<circle cx="{e(x)}" cy="{e(y)}" r="{e(r)}" fill="#e8f7ff" fill-opacity="0.45" stroke="#7fc8f0" stroke-width="4" opacity="{e(1 - ph)}"/>'
                f'<circle cx="{e(x - r*0.35)}" cy="{e(y - r*0.35)}" r="{e(r*0.22)}" fill="#ffffff" opacity="{e(1 - ph)}"/>')
    return out


# ---------------------------------------------------------------- C015 (mehmaan): Hamid, Ali's cousin (invented guest, same body as Ali, green clothes)
GX, GY = 585, 1495

def hamid(x, y, st):
    return ali(x, y, st).replace("#a9d3f2", "#8fd19a").replace("#cfe6f7", "#e2f3e4").replace("#7fb3dc", "#5fae6c")

# C023 (bado ka adab): Faizan, Ali's little cousin (invented toddler: Ali's body at 0.64 scale, yellow clothes), his ball,
# and a soft cushion that Ali puts behind Dada's back.
FS = 0.64

def faizan(x, y, st, s=FS):
    body = ali(x, y, st).replace("#a9d3f2", "#ffd36b").replace("#cfe6f7", "#fff0bf").replace("#7fb3dc", "#e0a93a")
    tears = ""
    if st.get("cry", 0) > 0:  # tear drops fall from both eyes (local coords of ali())
        hc = (0 if st.get("sit", 1) else -190) - 372
        for sx in (-1, 1):
            for j in range(3):
                ph = (st.get("cry_t", 0) * 1.4 + j / 3) % 1
                tears += (f'<path d="M{e(sx*(44 + 34*ph))},{e(hc + 14 + 150*ph)} q-17,32 0,44 q17,-12 0,-44 z" '
                          f'fill="#7fc8f0" stroke="{OUT}" stroke-width="2" opacity="{e(st["cry"]*(1 - ph*0.7))}"/>')
    return (f'<g transform="translate({e(x)},{e(y)}) scale({s}) translate({e(-x)},{e(-y)})">' + body
            + (f'<g transform="translate({e(x)},{e(y + st.get("bob", 0))})">' + tears + "</g>" if tears else "") + "</g>")

def ball(x, y, rot=0.0, r=42):
    return (f'<g transform="translate({e(x)},{e(y)}) rotate({e(rot)})"><circle r="{r}" fill="#e63946" stroke="{OUT}" stroke-width="5"/>'
            f'<path d="M{-r},0 Q0,{e(-r*0.55)} {r},0 Q0,{e(r*0.55)} {-r},0 Z" fill="#ffd23f"/>'
            f'<path d="M0,{-r} Q{e(r*0.5)},0 0,{r}" fill="none" stroke="#1d5fa8" stroke-width="8"/>'
            f'<circle r="{r}" fill="none" stroke="{OUT}" stroke-width="5"/><circle cx="{e(-r*0.35)}" cy="{e(-r*0.4)}" r="{e(r*0.18)}" fill="#fff" opacity="0.7"/></g>')

# C024 (maaf karna): Faizan's block tower. fall 0..1 knocks it over to the right; up = per-block 0..1 for the rebuild.
TOWER_COLS = ("#e63946", "#f4a261", "#2a9d8f", "#457b9d", "#ffd23f")

def tower(x, fall=0.0, up=None, base=1700):
    s = ""
    for j, col in enumerate(TOWER_COLS):
        lx_, ly_, lr_ = x + 60 + j * 58 - 30 * (j % 2), base + 6 - 20 * (j % 2), 28 * (j - 2) + 18  # where it lies on the floor
        sx_, sy_ = x, base - j * 72
        if up is not None:
            u = up[j]; u = u * u * (3 - 2 * u)
            px, py, r = lx_ + (sx_ - lx_) * u, ly_ + (sy_ - ly_) * u - 170 * math.sin(math.pi * u), lr_ * (1 - u)
        else:
            q = fall * fall
            px, py, r = sx_ + (lx_ - sx_) * q, sy_ + (ly_ - sy_) * q - 40 * j * math.sin(math.pi * fall), lr_ * fall
        s += (f'<g transform="translate({e(px)},{e(py)}) rotate({e(r)})"><rect x="-34" y="-68" width="68" height="68" rx="10" fill="{col}" stroke="{OUT}" stroke-width="5"/>'
              f'<circle cx="0" cy="-34" r="10" fill="#ffffff" opacity="0.6"/></g>')
    return s

def cushion(x, y, sc=1.0):
    return (f'<g transform="translate({e(x)},{e(y)}) scale({e(sc)})"><rect x="-170" y="-150" width="340" height="300" rx="70" fill="#c0392b" stroke="{OUT}" stroke-width="7"/>'
            f'<rect x="-138" y="-118" width="276" height="236" rx="50" fill="none" stroke="#f2d58a" stroke-width="7" stroke-dasharray="20 10"/>'
            + "".join(f'<circle cx="{cx}" cy="{cy}" r="16" fill="#f2d58a" stroke="{OUT}" stroke-width="4"/>' for cx, cy in ((-160, -140), (160, -140), (-160, 140), (160, 140)))
            + "</g>")

def hearts(cx, cy, t, n=6, spread=220, rise=420):
    out = ""
    for j in range(n):
        ph = (t * 0.7 + j / n) % 1
        out += f'<text x="{e(cx + spread * math.sin(j * 2.1 + ph * 2))}" y="{e(cy - ph * rise)}" font-size="{e(50 + 30 * ph)}" opacity="{e(1 - ph)}" text-anchor="middle" fill="#e63950" stroke="#2b1d14" stroke-width="2" font-family="DejaVu Sans">♥</text>'
    return out

def say_bubble(bx, by, bt, p, col="#2a9d4b", fs=60, rot=0.0):
    bw = max(360, int(len(bt) * fs * 0.62) + 90); bx = min(max(bx, bw / 2 + 20), W - bw / 2 - 20)
    return (f'<g transform="translate({e(bx)},{e(by)}) scale({e(p)}) rotate({e(rot)})"><rect x="{-bw/2}" y="-80" width="{bw}" height="150" rx="75" fill="#ffffff" stroke="#2b1d14" stroke-width="8"/>'
            + text(0, 20, bt, fs, col, 800, sw=0) + "</g>")

def ali_hand(ax, ay, bob, la):
    """World point of standing Ali's LEFT hand (screen-right arm) at angle la."""
    shx, shy = ax + 88, ay + bob - 432; Lh = 175 + 25 * 0.55
    return shx + Lh * math.sin(math.radians(la)), shy + Lh * math.cos(math.radians(la))

def guest_plate(x, y):
    return (f'<g transform="translate({e(x)},{e(y)})"><ellipse cx="0" cy="0" rx="78" ry="22" fill="#ffffff" stroke="{OUT}" stroke-width="5"/>'
            f'<circle cx="-30" cy="-10" r="17" fill="#d39b52" stroke="{OUT}" stroke-width="3"/><circle cx="4" cy="-14" r="17" fill="#c98a3e" stroke="{OUT}" stroke-width="3"/>'
            f'<circle cx="-12" cy="-24" r="15" fill="#e0ad65" stroke="{OUT}" stroke-width="3"/>'
            f'<rect x="30" y="-62" width="34" height="56" rx="5" fill="#cdeefc" stroke="{OUT}" stroke-width="4" opacity="0.95"/><rect x="33" y="-38" width="28" height="30" fill="#7fc8f0"/></g>')


# C016 (sharing): laddoos on two plates; Ali gives some to Hamid
def laddoo(x, y, r=30):
    return (f'<circle cx="{e(x)}" cy="{e(y)}" r="{r}" fill="#f4a81d" stroke="{OUT}" stroke-width="4"/>'
            f'<circle cx="{e(x-7)}" cy="{e(y-6)}" r="3" fill="#fff3c4"/><circle cx="{e(x+6)}" cy="{e(y+3)}" r="3" fill="#c97a0e"/>'
            f'<circle cx="{e(x+2)}" cy="{e(y-10)}" r="2.5" fill="#c97a0e"/><circle cx="{e(x-4)}" cy="{e(y+8)}" r="2.5" fill="#fff3c4"/>')

def plate(x, y): return f'<ellipse cx="{e(x)}" cy="{e(y)}" rx="120" ry="32" fill="#ffffff" stroke="{OUT}" stroke-width="5"/>'

SH_A = [(-50, -20), (50, -20), (0, -22), (0, -64)]   # Ali's 4 laddoos (last two are given away)
SH_G = [(-30, -20), (30, -20)]

def share_layer(lines, k, lt, tt, starts, AX, GXe):
    """Plates + laddoos, drawn in front from the first share_think line on."""
    si = next((i for i, x in enumerate(lines) if x.get("act") == "share_think"), None)
    if si is None or k < si: return ""
    gi = next((i for i, x in enumerate(lines) if x.get("act") == "share_give"), None)
    pa, pg = (AX + 25, 1700), (GXe + 10, 1700)
    out = plate(*pa) + plate(*pg)
    eaten = 0.0
    ei = next((i for i, x in enumerate(lines) if x.get("act") == "share_eat"), None)
    if ei is not None and k > ei: eaten = 1.0
    elif ei is not None and k == ei: eaten = min(1.0, lt / max(0.1, lines[ei]["d"] * 0.8))
    keep = 1 if eaten > 0.5 else 2   # each child eats one laddoo during share_eat
    for j, (ox, oy) in enumerate(SH_A[:2]):
        if j < keep: out += laddoo(pa[0] + ox, pa[1] + oy)
    for m in range(2):
        src = SH_A[3 - m]; dst = SH_G[m]
        x0, y0 = pa[0] + src[0], pa[1] + src[1]; x1, y1 = pg[0] + dst[0], pg[1] + dst[1]
        if gi is None or k < gi: v = 0.0
        elif k > gi: v = 1.0
        else:
            at = lines[gi].get("gives", [0.3, 0.55])[m] * lines[gi]["d"]; v = min(1.0, max(0.0, (lt - at) / 0.8))
        v = v * v * (3 - 2 * v)
        x, y = x0 + (x1 - x0) * v, y0 + (y1 - y0) * v - 260 * math.sin(math.pi * v)
        if v >= 1 and m >= keep: continue
        out += laddoo(x, y)
    return out

# ---------------------------------------------------------------- durood guard (user 2026-12-18)
# "Nabi Kareem sallallahu alaihi wasallam ka talaffuz har video mein sahi rakhna, check karke daalna."
# Every line that names the Prophet gets the full durood with aerab, and its voice is checked with ElevenLabs
# speech-to-text. A line whose durood is not heard clearly is voiced again; if it still fails, the build STOPS,
# so a wrong pronunciation can never be posted.
DUROOD = "صَلَّی اللّٰہُ عَلَیْہِ وَسَلَّم"
PROPHET = ("نبی کریم", "رسول اللہ", "نبی پاک", "حضور")

def needs_durood(text): return any(n in text for n in PROPHET)

def add_durood(text):
    if not needs_durood(text) or "صَلَّی" in text: return text
    for n in PROPHET:
        if n in text: return text.replace(n, f"{n}، {DUROOD}،", 1)
    return text

def stt(mp3):
    if C.library.FREE_MODE: return C.free_stt(mp3)  # FREE MODE (user 2026-12-25): no ElevenLabs speech check
    import requests
    with open(mp3, "rb") as f:
        r = requests.post(C.XI + "/v1/speech-to-text", headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY") or "proxy-injected"},
                          data={"model_id": "scribe_v1"}, files={"file": f}, timeout=180,
                          verify=os.environ.get("REQUESTS_CA_BUNDLE") or "/root/.ccr/ca-bundle.crt")
    r.raise_for_status(); return r.json().get("text", "")

def durood_heard(tr):
    t = re.sub(r"[\s\-'’.,،]", "", tr.lower())
    latin = re.search(r"sall?[ae]ll?[ae]h?(u|o)?", t) and re.search(r"w[ae]?sall?[ae]m", t)
    deva = ("सल्लल्लाहु" in t or "सल्लल्ला" in t) and "सल्लम" in t
    urdu = re.search(r"[صس]ل+[یىےح]?ا?لل?[هہ]", t) and re.search(r"و[سص]ل+م", t)  # the free checker (whisper) spells صلی as سلی/صلح/سلے and وسلم as وصلم
    return bool(latin or deva or urdu)

def check_durood(text, mp3, speed, vname="Laksh"):
    for attempt, stab in enumerate((None, 0.6, 0.75, 0.9)):
        if attempt:
            for f in (mp3, mp3 + ".key", mp3 + ".pitched"):
                if os.path.exists(f): os.remove(f)
            C.voice(text, mp3, vname, speed=speed, stability=stab)
        tr = stt(mp3); ok = durood_heard(tr)
        print(f"  durood STT try {attempt + 1}: {'OK' if ok else 'NOT CLEAR'} | {tr}", flush=True)
        if ok: return
    raise SystemExit("DUROOD PRONUNCIATION NOT CLEAR after 4 tries: do NOT post; rewrite the line (e.g. shorter sentence around the durood) and build again")

# ---------------------------------------------------------------- main
WHO_VOICE = {"ali": "cast_ali", "dada": "cast_dada", "guest": "cast_guest"}
EATING = ("share_eat",)

def talk(st, who, me, amp, act):
    """Only the character whose line it is moves his mouth (eating keeps its own mouth)."""
    if not who or (act in EATING and me != who) or "eat" in st: return
    st["mouth"] = amp if me == who else 0

def build(ep_path, out):
    ep = json.load(open(ep_path, encoding="utf-8"))
    work = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache", "c2d-" + os.path.splitext(os.path.basename(ep_path))[0])
    os.makedirs(work, exist_ok=True)
    lines, starts, t = [], [], 0.6
    for i, L in enumerate(ep["lines"]):
        mp3 = os.path.join(work, f"v{i}.mp3")
        L = dict(L, text=add_durood(L["text"]))
        spoken = C.spoken({"text": L["text"], "say": L.get("say")})
        # DIALOGUE (user 2026-12-26: "Ali aur Dada ka bhi… kirdaar ek doosre se baat karein, voice over nahi"): a line with
        # "who": ali | dada | guest is said by that character in his own ElevenLabs voice (children pitched up, free);
        # a line without "who" keeps Laksh.
        vname = WHO_VOICE.get(L.get("who"), "Laksh")
        C.voice(spoken, mp3, vname, speed=ep.get("voice_speed", 1.0))
        if needs_durood(L["text"]): check_durood(spoken, mp3, ep.get("voice_speed", 1.0), vname)
        C.pitch_voice(mp3, vname)
        env, d = envelope(mp3)
        lines.append(dict(L, mp3=mp3, env=env, d=d)); starts.append(t); t += d + 0.5
    total = t + 1.6
    N = int(total * FPS)
    AX, DX, SEATY = 330, 760, 1520
    DX = ep.get("dada_x", DX); GXe = ep.get("guest_x", GX); LX = ep.get("little_x", 600)  # C023: little Faizan sits here  # C015: Dada moves right when a guest sits between
    prayer = ep.get("scene") == "prayer"; night = ep.get("scene") == "night"; plain = ep.get("scene") in ("plain", "street")  # plain (C013): bare floor, no food; street (C022): outdoor lane
    bg = (street() if ep.get("scene") == "street" else room()) + (NIGHT_WIN if night else ""); dk = "" if plain else prayer_mat() if prayer else bistar() if night else dastarkhwan()
    fd = "" if (prayer or night or plain) else food(AX, DX)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", os.path.join(work, "video.mp4")],
                          stdin=subprocess.PIPE)
    for f in range(N):
        tt = f / FPS
        k = max([i for i, s in enumerate(starts) if s <= tt] or [0]); L = lines[k]; lt = tt - starts[k]
        fi = int(lt * FPS); amp = float(L["env"][fi]) if 0 <= fi < len(L["env"]) else 0.0
        blink = lambda off: 1.0 if ((tt + off) % 3.4) < 0.12 else 0.0
        A = dict(sit=1, blink=blink(0), look=0.6, la=8, ra=-8, bob=1.5 * math.sin(tt * 2.2))
        D = dict(blink=blink(1.3), look=-0.6, la=10, ra=-10)
        ax, ay = AX, SEATY
        act, over, cam = L.get("act"), "", (1.0, 540, 1300)
        fdx = fd
        if fd and L.get("spill"): fdx = food(AX, DX, glass=False) + spilled_glass(1, 1)
        if act == "walk_in":
            u = min(1, lt / max(0.1, L["d"] * 0.75))
            if u < 1:
                A.update(sit=0, walk=lt * 9, bob=-abs(math.sin(lt * 9)) * 10, look=0.3, la=14 * math.sin(lt * 9), ra=-14 * math.sin(lt * 9))
                ax, ay = -200 + (AX + 200) * u, 1495
            D["look"] = -1; D["la"] = 10 + 25 * max(0, math.sin(lt * 5)) * (lt > 0.5)
            D["mouth"] = 0
        elif act == "dada_asks":
            D["mouth"] = amp; D["la"] = 25 + 18 * math.sin(lt * 4); A["look"] = 0.9; cam = (1.06, DX, 1250)
        elif act == "ali_bismillah":
            A["mouth"] = amp if lt > L["d"] * 0.35 else 0; A["ra"] = -150 if lt > L["d"] * 0.35 else -8; A["look"] = 0
            D["look"] = -0.9; cam = (1.07, AX, 1300)
            p = pop(starts[k] + L["d"] * 0.38, tt)
            if p:
                over += (f'<g transform="translate({AX+40},700) scale({e(p)})"><rect x="-260" y="-80" width="520" height="150" rx="75" fill="#ffffff" stroke="#2b1d14" stroke-width="8"/>'
                         f'<path d="M-40,66 L-70,130 L20,66 Z" fill="#fff" stroke="#2b1d14" stroke-width="8"/><path d="M-36,62 L16,62" stroke="#fff" stroke-width="12"/>'
                         + text(0, 22, L.get("bubble", "BISMILLAH!"), 76 if len(L.get("bubble", "BISMILLAH!")) < 12 else 58, "#2a9d4b", 800, sw=0) + "</g>")
                for j in range(6):
                    a = j * 1.05 + tt * 2; r = 300 + 20 * math.sin(tt * 6 + j)
                    over += f'<text x="{e(AX+40+r*math.cos(a))}" y="{e(700+r*0.45*math.sin(a))}" font-size="54" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
        elif act == "oops":  # C011: Ali's left hand (screen-right) knocks the water glass over; puddle spreads; "!" marks; Ali surprised
            t0 = L["d"] * L.get("at", 0.35); reach = min(1, lt / max(0.1, t0))
            A["la"] = 8 + 45 * reach if lt < t0 + 0.4 else 8; A["look"] = 0.8
            a = min(1, max(0, (lt - t0) / 0.35)); w = min(1, max(0, (lt - t0 - 0.2) / 0.8))
            fdx = food(AX, DX, glass=False) + spilled_glass(a, w)
            if lt > t0:
                A["mouth"] = 0.8; A["bob"] = 4 * math.sin(lt * 30) * max(0, 1 - (lt - t0) / 0.8); D["look"] = -0.9
                p = pop(starts[k] + t0, tt)
                for j, dx in enumerate((-50, 0, 50)):
                    over += f'<g transform="translate({AX+dx},{e(1010 - 30*(j == 1))}) scale({e(p)})">' + text(0, 0, "!", 90, "#e62117", 800, sw=6) + "</g>"
                for j in range(3):  # splash drops
                    ph = min(1, (lt - t0) / 0.6)
                    if ph < 1: over += f'<circle cx="{e(600 + (j - 1) * 40 * ph + 30)}" cy="{e(1620 - 60 * math.sin(ph * math.pi) * (1 + j * 0.3))}" r="9" fill="#7fc8f0" stroke="#2b1d14" stroke-width="2"/>'
            D["mouth"] = 0
        elif act in ("ali_salaam", "dada_reply"):  # C010: Ali greets (right hand up, bounce) / Dada answers (hand up); auto-width bubble + sparkles
            at = L.get("at", 0.35); on = lt > L["d"] * at
            if act == "ali_salaam":
                A["ra"] = -150 if on else -8; A["look"] = 0.4; A["bob"] = -10 * abs(math.sin(lt * 5)) if on else A["bob"]; A["mouth"] = amp * 0.6 if on else 0
                D["look"] = -0.9; D["mouth"] = 0; cam = (1.06, AX + 60, 1300); bx = AX + 60; bcol = "#2a9d4b"
            else:
                D["mouth"] = amp; D["ra"] = -130 if on else -10; D["la"] = 15 + 8 * math.sin(lt * 3); D["look"] = -0.9
                A["look"] = 0.9; A["bob"] = 5 * abs(math.sin(lt * 3)); cam = (1.06, DX - 60, 1300); bx = DX - 80; bcol = "#1d5fa8"
            p = pop(starts[k] + L["d"] * at, tt)
            if p:
                bt = L.get("bubble", "ASSALAMU ALAIKUM!"); fs = 60; bw = max(420, int(len(bt) * fs * 0.62) + 90); bx = min(max(bx, bw / 2 + 20), W - bw / 2 - 20)
                over += (f'<g transform="translate({e(bx)},700) scale({e(p)})"><rect x="{-bw/2}" y="-80" width="{bw}" height="150" rx="75" fill="#ffffff" stroke="#2b1d14" stroke-width="8"/>'
                         + text(0, 20, bt, fs, bcol, 800, sw=0) + "</g>")
                for j in range(6):
                    a = j * 1.05 + tt * 2; r = 330 + 20 * math.sin(tt * 6 + j)
                    over += f'<text x="{e(bx+r*math.cos(a))}" y="{e(700+r*0.45*math.sin(a))}" font-size="50" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
        elif act == "ali_serves":  # C012: Ali walks over carrying a glass of water in his LEFT hand (screen-right), sets it before Dada; hearts
            t1 = L["d"] * L.get("walk_to", 0.45); t2 = t1 + 0.45
            u = min(1, lt / max(0.1, t1)); x0, x1 = -180, 470
            ax, ay = x0 + (x1 - x0) * u, 1495
            if lt < t1:
                A.update(sit=0, walk=lt * 9, bob=-abs(math.sin(lt * 9)) * 10, look=0.4, ra=-14 * math.sin(lt * 9), la=48)
            else:
                A.update(sit=0, walk=0, look=0.6, ra=-8, bob=-8 * abs(math.sin((lt - t1) * 5)) if lt > t2 else 0,
                         la=48 - 20 * min(1, (lt - t1) / 0.45))
            A["mouth"] = amp * 0.6 if lt > t1 else 0
            sh_x, sh_y = ax + 88, ay + A["bob"] - 190 - 260 + 18; Lh = 175 + 25 * 0.55
            hx, hy = sh_x + Lh * math.sin(math.radians(A["la"])), sh_y + Lh * math.cos(math.radians(A["la"]))
            gx0, gy0 = hx - 23, hy - 62; gx1, gy1 = 640, 1560
            v = 0 if lt < t1 else min(1, (lt - t1) / 0.45); v = v * v * (3 - 2 * v)
            gx, gy = gx0 + (gx1 - gx0) * v, gy0 + (gy1 - gy0) * v
            glass_svg = (f'<rect x="{e(gx)}" y="{e(gy)}" width="46" height="70" rx="6" fill="#cdeefc" stroke="#2b1d14" stroke-width="4" opacity="0.95"/>'
                         f'<rect x="{e(gx+4)}" y="{e(gy+30)}" width="38" height="36" fill="#7fc8f0"/>')
            fdx = food(AX, DX, glass=False)
            L["_glass"] = glass_svg
            D["look"] = -1; D["mouth"] = 0; D["la"] = 12 + 6 * math.sin(lt * 2)
            if lt > t2: D["ra"] = -120 - 10 * math.sin(lt * 6)
            cam = (1.04, 560, 1300)
            p = pop(starts[k] + t1, tt)
            if p and L.get("bubble"):
                bt = L["bubble"]; fs = 60; bw = max(420, int(len(bt) * fs * 0.62) + 90); bx = min(max(ax + 40, bw / 2 + 20), W - bw / 2 - 20)
                over += (f'<g transform="translate({e(bx)},700) scale({e(p)})"><rect x="{-bw/2}" y="-80" width="{bw}" height="150" rx="75" fill="#ffffff" stroke="#2b1d14" stroke-width="8"/>'
                         + text(0, 20, bt, fs, "#2a9d4b", 800, sw=0) + "</g>")
            if lt > t2:
                for j in range(6):
                    ph = ((lt - t2) * 0.7 + j / 6) % 1
                    hx_ = 560 + 260 * math.sin(j * 2.1 + ph * 2); hy_ = 1250 - ph * 420
                    over += f'<text x="{e(hx_)}" y="{e(hy_)}" font-size="{e(50 + 30 * ph)}" opacity="{e(1 - ph)}" text-anchor="middle" fill="#e63950" stroke="#2b1d14" stroke-width="2" font-family="DejaVu Sans">♥</text>'
        elif act in ("kitten_in", "ali_bowl", "kitten_drinks"):  # C013: a thirsty kitten walks in; Ali gives it a bowl of water; it drinks
            KX, KY, BX, BY = 150, 1735, 345, 1735
            kst = dict(tail=tt * 3, blink=blink(0.7), sc=1.3)
            A["look"] = -0.8; D["look"] = -0.9; D["mouth"] = 0
            if act == "kitten_in":
                u = min(1, lt / max(0.1, L["d"] * 0.5)); kx = -160 + (KX + 160) * u
                if u < 1: kst["walk"] = lt * 10
                kst["lap"] = 0.6 * max(0, math.sin(lt * 5)) * (u >= 1)  # panting
                front = kitten(kx, KY, kst); A["mouth"] = 0; cam = (1.15, 330, 1600)
                if u >= 1:
                    p = pop(starts[k] + L["d"] * 0.5, tt)
                    if p: over += f'<g transform="translate({KX-20},1460) scale({e(p)})">' + text(0, 0, L.get("bubble", "MEOW..."), 64, "#e67e22", 800, sw=7) + "</g>"
            elif act == "ali_bowl":
                t1 = L["d"] * L.get("at", 0.4); v = min(1, max(0, (lt - t1) / 0.6)); v = v * v * (3 - 2 * v)
                A["ra"] = -8 - 50 * min(1, lt / max(0.1, t1)) if v < 1 else -58 + 50 * min(1, (lt - t1 - 0.6) / 0.5); A["mouth"] = amp * 0.6
                shx, shy = ax - 88, ay + A["bob"] - 260 + 18; Lh = 175 + 25 * 0.55
                hx, hy = shx + Lh * math.sin(math.radians(A["ra"])), shy + Lh * math.cos(math.radians(A["ra"])) + 20
                bx_, by_ = hx + (BX - hx) * v, hy + (BY - hy) * v
                front = water_bowl(bx_, by_) + kitten(KX, KY, dict(kst, hd=0.0, lap=0.6 * max(0, math.sin(lt * 5))))
                cam = (1.15, 330, 1600)
                if v >= 1:
                    for j in range(5):
                        a = j * 1.26 + tt * 1.8; r = 130 + 10 * math.sin(tt * 5 + j)
                        over += f'<text x="{e(BX + r*math.cos(a))}" y="{e(1690 + r*0.35*math.sin(a))}" font-size="40" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
            else:
                lap = max(0, math.sin(lt * 7)); front = water_bowl(BX, BY, 1 - 0.5 * min(1, lt / max(1, L["d"]))) + kitten(KX + 60, KY, dict(kst, hd=1.0, lap=lap))
                A["mouth"] = amp; A["look"] = -0.6; A["bob"] = 5 * abs(math.sin(lt * 3)); cam = (1.15 + 0.05 * min(1, lt / max(1, L["d"])), 300, 1600)
                for j in range(5):
                    ph = (lt * 0.6 + j / 5) % 1
                    over += f'<text x="{e(110 + 60 * math.sin(j * 2.3 + ph * 2))}" y="{e(1600 - ph * 330)}" font-size="{e(46 + 26 * ph)}" opacity="{e(1 - ph)}" text-anchor="middle" fill="#e63950" stroke="#2b1d14" stroke-width="2" font-family="DejaVu Sans">♥</text>'
            L["_front"] = front
        elif act == "tidy":  # C014: mode messy (scraps pop onto the floor, Dada asks to clean) / clean (Ali throws them in the bin) / wash (soap bubbles)
            mode = L.get("mode", "messy"); front = ""; SC = [tuple(x) for x in ep.get("scraps", SCRAPS)]
            if mode == "messy":
                for j, (sx, sy, kd, rt) in enumerate(SC):
                    p = pop(starts[k] + L["d"] * (0.08 + 0.09 * j), tt)
                    if p: front += scrap(sx, sy + 4 * math.sin(tt * 4 + j), kd, rt + 6 * math.sin(tt * 3 + j), p)
                A["look"] = -0.5; A["mouth"] = 0; A["bob"] = 3 * math.sin(tt * 5)
                on = lt > L["d"] * L.get("at", 0.55)
                D["mouth"] = amp if on else 0; D["look"] = -0.9; D["ra"] = -110 - 15 * math.sin(lt * 4) if on else -10
                cam = (1.08, 520, 1560) if not on else (1.04, 600, 1450)
                if on:
                    p = pop(starts[k] + L["d"] * L.get("at", 0.55), tt)
                    bt = L.get("bubble", "AAO SAFAI KAREIN!"); fs = 56; bw = max(420, int(len(bt) * fs * 0.62) + 90); bx = min(max(DX - 80, bw / 2 + 20), W - bw / 2 - 20)
                    if p: over += (f'<g transform="translate({e(bx)},700) scale({e(p)})"><rect x="{-bw/2}" y="-80" width="{bw}" height="150" rx="75" fill="#ffffff" stroke="#2b1d14" stroke-width="8"/>'
                                   + text(0, 20, bt, fs, "#1d5fa8", 800, sw=0) + "</g>")
                else:
                    for j, (sx, sy, kd, rt) in enumerate(SC[:3]):
                        p = pop(starts[k] + L["d"] * (0.1 + 0.09 * j), tt)
                        if p: over += f'<g transform="translate({e(sx)},{e(sy - 90)}) scale({e(p)})">' + text(0, 0, "!", 70, "#e62117", 800, sw=6) + "</g>"
            elif mode == "clean":
                t0, t1 = L["d"] * 0.12, L["d"] * 0.85; n = len(SC); seg = (t1 - t0) / n
                pb = pop(starts[k], tt); lid = 0.0
                for j, (sx, sy, kd, rt) in enumerate(SC):
                    u = (lt - t0 - j * seg) / (seg * 0.9)
                    if u <= 0: front += scrap(sx, sy, kd, rt)
                    elif u < 1:
                        x = sx + (BIN_X - sx) * u; y = sy + (BIN_Y - 175 - sy) * u - 260 * math.sin(u * math.pi)
                        front += scrap(x, y, kd, rt + 540 * u, 1 - 0.3 * u); lid = 1.0
                    elif u < 1.3: lid = max(lid, 1 - (u - 1) / 0.3)
                front = dustbin(BIN_X, BIN_Y, lid, max(0.01, pb)) + front
                sw = math.sin(lt * 6); A["ra"] = -20 - 45 * max(0, sw); A["la"] = 20 + 30 * max(0, -sw); A["look"] = 0.3
                A["bob"] = -8 * abs(math.sin(lt * 6)); A["mouth"] = amp * 0.5
                D["look"] = -0.8; D["mouth"] = 0; D["la"] = 12 + 6 * math.sin(lt * 2)
                cam = (1.06, 520, 1520)
                if lt > t1:
                    for j in range(7):
                        a = j * 0.9 + tt * 2; r = 300 + 20 * math.sin(tt * 6 + j)
                        over += f'<text x="{e(540+r*math.cos(a))}" y="{e(1450+r*0.4*math.sin(a))}" font-size="54" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
            else:  # wash: Ali rubs his hands, soap bubbles float up
                front = dustbin(BIN_X, BIN_Y) + bubbles(AX, 1380, tt)
                rub = math.sin(lt * 9); A["la"] = 40 + 14 * rub; A["ra"] = -40 + 14 * rub; A["look"] = 0.2
                A["mouth"] = amp * 0.4; A["bob"] = 4 * math.sin(lt * 9)
                D["look"] = -0.9; D["mouth"] = 0; D["ra"] = -10 - 20 * max(0, math.sin(lt * 2))
                cam = (1.12 + 0.04 * min(1, lt / max(1, L["d"])), AX + 40, 1400)
                p = pop(starts[k] + L["d"] * 0.3, tt)
                if p and L.get("bubble"):
                    bt = L["bubble"]; fs = 60; bw = max(420, int(len(bt) * fs * 0.62) + 90); bx = min(max(AX + 60, bw / 2 + 20), W - bw / 2 - 20)
                    over += (f'<g transform="translate({e(bx)},700) scale({e(p)})"><rect x="{-bw/2}" y="-80" width="{bw}" height="150" rx="75" fill="#ffffff" stroke="#2b1d14" stroke-width="8"/>'
                             + text(0, 20, bt, fs, "#2a9d4b", 800, sw=0) + "</g>")
            L["_front"] = front
        elif act == "guest_in":  # C015: doorbell, Hamid walks in from the right; Ali waves with his LEFT hand (screen-right)
            on = lt > L["d"] * 0.6
            A["look"] = 0.9; A["la"] = 150 + 12 * math.sin(lt * 8) if on else 8; A["bob"] = -6 * abs(math.sin(lt * 5)) if on else A["bob"]; A["mouth"] = 0
            D["look"] = 0.6; D["mouth"] = 0; cam = (1.03, 620, 1350)
            p = pop(starts[k] + 0.05, tt)
            if p and lt < L["d"] * 0.6:
                over += f'<g transform="translate(860,700) scale({e(p)})">' + text(0, 0, L.get("bubble", "DING DONG!"), 80, "#e67e22", 800, sw=8) + "</g>"
        elif act == "guest_serve":  # C015: Ali hands a plate (biscuits + water) to Hamid; hearts
            t1 = L["d"] * L.get("at", 0.35); v = min(1, max(0, (lt - t1) / 0.7)); v = v * v * (3 - 2 * v)
            A["la"] = 8 + 62 * min(1, lt / max(0.1, t1)) if v < 1 else 70 - 50 * min(1, (lt - t1 - 0.7) / 0.5); A["look"] = 0.9; A["mouth"] = amp * 0.6
            shx, shy = ax + 88, ay + A["bob"] - 260 + 18; Lh = 189
            hx, hy = shx + Lh * math.sin(math.radians(min(A["la"], 70))), shy + Lh * math.cos(math.radians(min(A["la"], 70)))
            px, py = hx + (GXe - 115 - hx) * v, hy + (1405 - hy) * v
            L["_plate"] = guest_plate(px, py)
            D["look"] = -0.4; D["mouth"] = 0; cam = (1.06, 470, 1350)
            if v >= 1:
                for j in range(6):
                    ph = ((lt - t1 - 0.7) * 0.7 + j / 6) % 1
                    over += f'<text x="{e(460 + 200 * math.sin(j * 2.1 + ph * 2))}" y="{e(1200 - ph * 420)}" font-size="{e(50 + 30 * ph)}" opacity="{e(1 - ph)}" text-anchor="middle" fill="#e63950" stroke="#2b1d14" stroke-width="2" font-family="DejaVu Sans">♥</text>'
        elif act == "share_think":  # C016: Ali looks from his 4 laddoos to Hamid's empty plate; thought cloud with "?"
            A["look"] = 0.9 * math.sin(lt * 2.2); A["mouth"] = 0; A["bob"] = 3 * math.sin(lt * 3)
            D["look"] = -0.8; D["mouth"] = 0; cam = (1.04 + 0.03 * min(1, lt / max(1, L["d"])), 470, 1450)
            p = pop(starts[k] + L["d"] * L.get("at", 0.5), tt)
            if p:
                cx, cy = 300, 880 + 10 * math.sin(tt * 3)
                over += (f'<g transform="translate({e(cx)},{e(cy)}) scale({e(p)})">'
                         f'<circle cx="40" cy="190" r="16" fill="#fff" stroke="{OUT}" stroke-width="5"/><circle cx="15" cy="140" r="26" fill="#fff" stroke="{OUT}" stroke-width="5"/>'
                         f'<ellipse cx="0" cy="0" rx="210" ry="110" fill="#fff" stroke="{OUT}" stroke-width="7"/>'
                         + laddoo(-110, 10, 26) + laddoo(-50, 10, 26) + text(40, 30, "?", 110, "#e67e22", 800, sw=6)
                         + text(140, 30, "?", 80 + 20 * math.sin(tt * 6), "#e67e22", 800, sw=5) + "</g>")
        elif act == "share_give":  # C016: two laddoos fly from Ali's plate to Hamid's, count pops 1, 2; then hearts
            gv = L.get("gives", [0.3, 0.55]); A["look"] = 0.9; A["mouth"] = amp * 0.6
            sw_ = max([math.sin(math.pi * min(1, max(0, (lt - g * L["d"]) / 0.8))) for g in gv])
            A["la"] = 10 + 60 * sw_; A["bob"] = -6 * abs(math.sin(lt * 4))
            D["look"] = -0.7; D["mouth"] = 0; cam = (1.05, 470, 1450)
            for m, g in enumerate(gv):
                p = pop(starts[k] + g * L["d"] + 0.8, tt)
                if p: over += f'<g transform="translate({e(420 + m * 240)},820) scale({e(p)})"><circle cx="0" cy="0" r="80" fill="#2a9d4b" stroke="{OUT}" stroke-width="8"/>' + text(0, 32, str(m + 1), 96, "#fff", 800, sw=0) + "</g>"
            p = pop(starts[k] + L["d"] * L.get("at", 0.15), tt)
            if p and L.get("bubble"):
                bt = L["bubble"]; fs = 60; bw = max(420, int(len(bt) * fs * 0.62) + 90)
                over += (f'<g transform="translate(540,600) scale({e(p)})"><rect x="{-bw/2}" y="-80" width="{bw}" height="150" rx="75" fill="#ffffff" stroke="{OUT}" stroke-width="8"/>'
                         + text(0, 20, bt, fs, "#2a9d4b", 800, sw=0) + "</g>")
            t2 = gv[-1] * L["d"] + 0.9
            if lt > t2:
                for j in range(6):
                    ph = ((lt - t2) * 0.7 + j / 6) % 1
                    over += f'<text x="{e(470 + 220 * math.sin(j * 2.1 + ph * 2))}" y="{e(1250 - ph * 420)}" font-size="{e(50 + 30 * ph)}" opacity="{e(1 - ph)}" text-anchor="middle" fill="#e63950" stroke="#2b1d14" stroke-width="2" font-family="DejaVu Sans">♥</text>'
        elif act == "share_eat":  # C016: both eat one laddoo happily; sparkles around them
            ph = (math.sin(lt * 3.5) + 1) / 2; A["eat"] = ph; A["mouth"] = max(0.45 * ph, amp * 0.3); A["look"] = 0.5
            D["look"] = -0.8; D["la"] = 16 + 8 * math.sin(lt * 2); cam = (1.0 + 0.05 * min(1, lt / max(1, L["d"])), 470, 1400)
            for j in range(7):
                a = j * 0.9 + tt * 1.6; r = 330 + 15 * math.sin(tt * 5 + j)
                over += f'<text x="{e(460+r*math.cos(a))}" y="{e(1000+r*0.4*math.sin(a))}" font-size="46" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
            for n, c in enumerate(L.get("cards", [])):
                p = pop(starts[k] + L["d"] * c[0], tt)
                if p: over += card(390 + n * 150, p, c[1], None)
        elif act == "hadith":
            D["mouth"] = amp; D["la"] = 20 + 14 * math.sin(lt * 3); A["look"] = 0.9
            eat = lt > L["d"] * 0.62
            if eat:  # Ali eats with his RIGHT hand (screen-left arm)
                ph = (math.sin((lt - L["d"] * 0.62) * 3.5) + 1) / 2
                A["eat"] = ph; A["mouth"] = 0.45 * ph
            over += '<rect x="330" y="248" width="420" height="62" rx="31" fill="#2a9d4b" stroke="#2b1d14" stroke-width="5"/>' + text(540, 292, L.get("ref", ep["ref"]), 38, "#ffffff", 800, sw=0)
            cards = [("1", "Bismillah parho", 0.40), ("2", "Seedhe haath se khao", 0.62), ("3", "Apne saamne se khao", 0.80)]
            for n, (num, txt_, at) in enumerate(cards):
                p = pop(starts[k] + L["d"] * at, tt)
                if p:
                    y = 380 + n * 150
                    over += (f'<g transform="translate(540,{y}) scale({e(p)})"><rect x="-440" y="-58" width="880" height="122" rx="40" fill="#ffffff" stroke="#2b1d14" stroke-width="7"/>'
                             f'<circle cx="-370" cy="3" r="44" fill="#2a9d4b" stroke="#2b1d14" stroke-width="6"/>' + text(-370, 24, num, 58, "#fff", 800, sw=0)
                             + text(40, 24, txt_, 56, "#1d2b4a", 800, sw=0) + "</g>")
        elif act == "ali_eats":  # C008: Ali eats happily with his RIGHT hand, Dada smiles, sparkles + one card
            ph = (math.sin(lt * 3.5) + 1) / 2; A["eat"] = ph; A["mouth"] = max(0.45 * ph, amp * 0.3); A["look"] = 0.3
            D["look"] = -0.9; D["la"] = 18 + 10 * math.sin(lt * 2); cam = (1.0 + 0.05 * min(1, lt / max(1, L["d"])), AX, 1350)
            for j in range(5):
                a = j * 1.26 + tt * 1.6; r = 230 + 15 * math.sin(tt * 5 + j)
                over += f'<text x="{e(AX+r*math.cos(a))}" y="{e(1000+r*0.4*math.sin(a))}" font-size="46" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
            for n, c in enumerate(L.get("cards", [])):
                p = pop(starts[k] + L["d"] * c[0], tt)
                if p: over += card(390 + n * 150, p, c[1], str(n + 1))
        elif act in ("sleepy", "wake_up"):  # C009: Ali yawns (zzz) at night / stretches in the morning sun; Dada talks; cards
            if act == "sleepy":
                yawn = max(0, math.sin(min(1, lt / 1.6) * math.pi)); A["mouth"] = 0.9 * yawn; A["ra"] = -60 * yawn - 8; A["look"] = 0.2
                A["blink"] = 1.0 if (lt % 2.2) < 0.5 else A["blink"]
                for j in range(3):
                    ph = ((lt * 0.6 + j / 3) % 1)
                    over += f'<text x="{e(AX+90+ph*120)}" y="{e(1010-ph*220)}" font-size="{e(40+40*ph)}" opacity="{e(1-ph)}" fill="#ffffff" stroke="#2b1d14" stroke-width="3" font-family="DejaVu Sans" font-weight="bold">z</text>'
            else:
                over += '<g>' + MORNING_WIN + '</g>'
                st_ = min(1, lt / 1.2); A["la"] = 8 + 150 * st_; A["ra"] = -8 - 150 * st_; A["mouth"] = 0.3 * st_ if lt < 1.5 else 0; A["look"] = 0
            D["mouth"] = amp; D["la"] = 18 + 10 * math.sin(lt * 2.5); D["look"] = -0.8; cam = (1.0 + 0.04 * min(1, lt / max(1, L["d"])), 540, 1400) if act == "sleepy" else (1.0, 540, 1400)
            if L.get("ref"): over += '<rect x="330" y="248" width="420" height="62" rx="31" fill="#2a9d4b" stroke="#2b1d14" stroke-width="5"/>' + text(540, 292, L["ref"], 38, "#ffffff", 800, sw=0)
            for n, c in enumerate(L.get("cards", [])):
                p = pop(starts[k] + L["d"] * c[0], tt)
                if p: over += card(390 + n * 190, p, c[1], None, c[2] if len(c) > 2 else None)
        elif act == "wave_bye":
            if ep.get("scene") == "night": over += MORNING_WIN  # the night episode ends in the morning
            A["mouth"] = amp; A["la"] = 140 + 20 * math.sin(lt * 8); D["ra"] = -130 - 20 * math.sin(lt * 7); A["look"] = 0; D["look"] = 0
            p = pop(starts[k] + L["d"] * 0.45, tt)
            if p:
                over += (f'<g transform="translate(540,560) scale({e(p)})"><rect x="-330" y="-90" width="660" height="170" rx="40" fill="#e62117" stroke="#2b1d14" stroke-width="8"/>'
                         + text(0, 30, "SUBSCRIBE", 96, "#ffffff", 800, sw=0) + "</g>"
                         + text(540, 730, "@MUSHTARICARTOONS", 54, "#ffffff", 800, sw=8))
        elif act == "namaz":  # Ali (side view) on the prayer mat; step label, recitation cards, body dots
            pz, moving = pose_at(L, lt)
            side_st = dict(blink=blink(0), bob=0 if moving else 1.2 * math.sin(tt * 2.4))
            if L.get("cards") and any(lt >= c[0] * L["d"] for c in L["cards"]) and not moving:
                side_st["mouth"] = 0.3 * abs(math.sin(lt * 7))
            zoom = 1.28 + 0.08 * min(1, lt / max(1, L["d"]))
            cam = (zoom, 560, 1640)
            p = pop(starts[k] + 0.05, tt)
            if p and L.get("label"):
                over += (f'<g transform="translate(540,330) scale({e(p)}) rotate({e(3*math.sin(tt*3))})"><rect x="-300" y="-70" width="600" height="130" rx="65" fill="#ffd23f" stroke="#2b1d14" stroke-width="8"/>'
                         + text(0, 26, L["label"], 74, "#1d2b4a", 800, sw=0) + "</g>")
            for n, c in enumerate(L.get("cards", [])):
                p = pop(starts[k] + L["d"] * c[0], tt)
                if p: over += card(520 + n * 200, p, c[1], None, c[2] if len(c) > 2 else None)
            L["_side"] = (pz, side_st)
        elif act == "salaam":  # Ali (front view) sits on the mat and turns his face: first right, then left
            ax, ay = 540, 1650; A.update(la=6, ra=-6, look=0, bob=0)
            r0, r1, l0, l1 = (L["d"] * f for f in L.get("turns", (0.3, 0.5, 0.62, 0.82)))
            sm = lambda u: u * u * (3 - 2 * u)
            if lt < r0: tn = 0
            elif lt < r0 + 0.6: tn = -sm((lt - r0) / 0.6)
            elif lt < l0: tn = -1
            elif lt < l0 + 0.9: tn = -1 + 2 * sm((lt - l0) / 0.9)
            elif lt < l1: tn = 1
            else: tn = 1 - sm(min(1, (lt - l1) / 0.6))
            A["turn"] = tn; A["look"] = 1.6 * tn; A["mouth"] = 0.3 * abs(math.sin(lt * 7)) if (r0 + 0.6 < lt < r1 or l0 + 0.9 < lt < l1) else 0
            cam = (1.18 + 0.06 * min(1, lt / max(1, L["d"])), 540, 1500)
            p = pop(starts[k] + 0.05, tt)
            if p and L.get("label"):
                over += (f'<g transform="translate(540,330) scale({e(p)}) rotate({e(3*math.sin(tt*3))})"><rect x="-300" y="-70" width="600" height="130" rx="65" fill="#ffd23f" stroke="#2b1d14" stroke-width="8"/>'
                         + text(0, 26, L["label"], 74, "#1d2b4a", 800, sw=0) + "</g>")
            for n, (at, side, word) in enumerate(((r0, -1, "DAAYEIN"), (l0, 1, "BAAYEIN"))):
                p = pop(starts[k] + at, tt)
                if p:
                    x = 540 + side * 250; wob = 14 * math.sin(tt * 6)
                    over += (f'<g transform="translate({e(x + side * wob)},{560 + n * 0}) scale({e(p)})"><rect x="-200" y="-60" width="400" height="120" rx="40" fill="#2a9d4b" stroke="#2b1d14" stroke-width="7"/>'
                             + text(-side * 20, 22, word, 58, "#ffffff", 800, sw=0)
                             + f'<path d="M{side*130},-34 L{side*190},0 L{side*130},34 Z" fill="#ffd23f" stroke="#2b1d14" stroke-width="5"/></g>')
                    if (n == 0 and lt < l0) or (n == 1 and lt >= l0):
                        over += card(760, p, "Assalamu alaikum", None, "wa rahmatullah")
        elif act == "waqt":  # outdoor sky for one prayer time; Ali stands and points up at the sun / moon
            ax, ay = 330, 1600
            A.update(sit=0, la=150 + 12 * math.sin(lt * 4), ra=-10, look=0.4, bob=-6 * abs(math.sin(lt * 3)))
            cam = (1.0 + 0.05 * min(1, lt / max(1, L["d"])), 540, 1100)
            p = pop(starts[k] + 0.05, tt)
            if p and L.get("label"):
                over += (f'<g transform="translate(540,330) scale({e(p)}) rotate({e(3*math.sin(tt*3))})"><rect x="-300" y="-70" width="600" height="130" rx="65" fill="#ffd23f" stroke="#2b1d14" stroke-width="8"/>'
                         + text(0, 26, L["label"], 74, "#1d2b4a", 800, sw=0) + "</g>")
            for n, c in enumerate(L.get("cards", [])):
                p = pop(starts[k] + L["d"] * c[0], tt)
                if p: over += card(560 + n * 0, p, c[1], None, c[2] if len(c) > 2 else None)
        elif act == "kalma":  # C007: Ali stands and raises his RIGHT index finger; kalma board (Latin letters), line hl highlighted
            ax, ay = 300, 1640
            up = min(1, lt / 0.6)
            A.update(sit=0, finger=True, ra=-30 - 135 * up + 8 * math.sin(lt * 4), la=10 + 10 * math.sin(lt * 3), look=0.5,
                     bob=-8 * abs(math.sin(lt * 3)))
            if L.get("who") == "ali": A["mouth"] = amp
            else: D["mouth"] = amp; D["la"] = 20 + 14 * math.sin(lt * 3)
            cam = (1.0 + 0.05 * min(1, lt / max(1, L["d"])), 540, 1200)
            if L.get("ref"):
                over += '<rect x="290" y="236" width="500" height="58" rx="29" fill="#2a9d4b" stroke="#2b1d14" stroke-width="5"/>' + text(540, 278, L["ref"], 36, "#ffffff", 800, sw=0)
            p = pop(starts[k] + 0.05, tt)
            if p:
                hl = L.get("hl", 0)
                over += (f'<g transform="translate(540,480) scale({e(p)})"><rect x="-480" y="-160" width="960" height="320" rx="44" fill="#1f7a3e" stroke="#2b1d14" stroke-width="9"/>'
                         f'<rect x="-456" y="-136" width="912" height="272" rx="32" fill="none" stroke="#ffd23f" stroke-width="5" stroke-dasharray="18 10"/>')
                for n, (ln, y) in enumerate((("LA ILAHA ILLALLAH", -30), ("MUHAMMADUR RASOOLULLAH", 82))):
                    on = hl == n + 1; sc = 1 + (0.06 * math.sin(tt * 6) if on else 0)
                    bar = f'<rect x="-440" y="-62" width="880" height="84" rx="42" fill="#ffd23f" opacity="{e(0.28 + 0.12 * math.sin(tt * 6))}"/>' if on else ""
                    over += (f'<g transform="translate(0,{y}) scale({e(sc)})">' + bar + text(0, 0, ln, 64 if n == 0 else 52, "#ffffff" if on or not hl else "#8fc9a2", 800, sw=0) + "</g>")
                over += "</g>"
                for j in range(8):
                    a = j * 0.785 + tt * 1.6; r = 520 + 18 * math.sin(tt * 5 + j)
                    over += f'<text x="{e(540+r*math.cos(a))}" y="{e(480+r*0.36*math.sin(a))}" font-size="50" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans" opacity="{e(0.5+0.5*abs(math.sin(tt*3+j)))}">✦</text>'
            for n, c in enumerate(L.get("cards", [])):
                p = pop(starts[k] + L["d"] * c[0], tt)
                if p: over += card(760 + n * 190, p, c[1], None, c[2] if len(c) > 2 else None)
        elif act == "tap":  # C018: wash basin with a tap between Ali and Dada. mode open (water runs), close (Ali turns it off), mug (fills a small lota, then off)
            mode = L.get("mode", "open"); at = L["d"] * L.get("at", 0.4); bx = L.get("basin_x", 545)
            if mode == "open": flow = 1.0
            elif mode == "close": flow = max(0.0, 1 - max(0.0, lt - at) / 0.45)
            else: flow = 1.0 if lt < at else max(0.0, 1 - (lt - at) / 0.4)
            who = L.get("who", "ali")
            if who == "dada": D["mouth"] = amp; D["la"] = 25 + 18 * math.sin(lt * 4); D["look"] = -0.9; A["look"] = 0.7
            else: A["mouth"] = amp * 0.7; A["look"] = 0.7; D["look"] = -0.8
            if mode == "open":  # Ali chats and swings his arms while the water keeps running
                A["la"] = 12 + 20 * math.sin(lt * 3); A["ra"] = -12 - 20 * math.sin(lt * 3 + 1); A["bob"] = -4 * abs(math.sin(lt * 3))
            elif lt < at + 0.5: A["la"] = 8 + 55 * min(1, lt / max(0.1, at))  # reach to the tap
            else: A["la"] = 10; A["bob"] = -8 * abs(math.sin(lt * 5)); A["mouth"] = max(A.get("mouth", 0), 0.3)
            cam = (1.05, bx - 40, 1350)
            f = (f'<rect x="{bx-26}" y="1420" width="52" height="300" rx="14" fill="#e9eef2" stroke="#2b1d14" stroke-width="6"/>'
                 f'<path d="M{bx-150},1380 Q{bx},1470 {bx+150},1380 Z" fill="#ffffff" stroke="#2b1d14" stroke-width="7"/>'
                 f'<ellipse cx="{bx}" cy="1380" rx="150" ry="30" fill="#dff3fb" stroke="#2b1d14" stroke-width="7"/>'
                 f'<rect x="{bx+60}" y="1180" width="26" height="200" rx="8" fill="#9aa7b2" stroke="#2b1d14" stroke-width="5"/>'
                 f'<path d="M{bx+73},1200 Q{bx+73},1160 {bx+30},1160 L{bx-10},1160 L{bx-10},1196" fill="none" stroke="#2b1d14" stroke-width="30" stroke-linecap="round"/>'
                 f'<path d="M{bx+73},1200 Q{bx+73},1160 {bx+30},1160 L{bx-10},1160 L{bx-10},1196" fill="none" stroke="#b9c4cc" stroke-width="18" stroke-linecap="round"/>')
            ang = -90 * (1 - flow)
            f += (f'<g transform="rotate({e(ang)} {bx+30} 1140)"><rect x="{bx+4}" y="1128" width="52" height="22" rx="10" fill="#e62117" stroke="#2b1d14" stroke-width="4"/></g>'
                  f'<circle cx="{bx+30}" cy="1140" r="12" fill="#e62117" stroke="#2b1d14" stroke-width="4"/>')
            if mode == "mug":  # small lota under the tap fills up
                lvl = min(1.0, lt / max(0.1, at))
                f += (f'<path d="M{bx-48},1290 L{bx+28},1290 L{bx+20},1372 L{bx-40},1372 Z" fill="#c9893a" stroke="#2b1d14" stroke-width="5"/>'
                      f'<rect x="{bx-44}" y="{e(1366-70*lvl)}" width="68" height="{e(70*lvl)}" fill="#7fc8f0" opacity="0.85"/>')
            if flow > 0.02:
                wv = 22 * flow; ybot = 1290 if mode == "mug" else 1372
                f += f'<rect x="{e(bx-10-wv/2)}" y="1200" width="{e(wv)}" height="{ybot-1200}" fill="#7fc8f0" stroke="#4a9ccc" stroke-width="2" opacity="0.9"/>'
                for j in range(5):  # running water dashes
                    yy = 1205 + ((lt * 420 + j * 36) % (ybot - 1210))
                    f += f'<rect x="{e(bx-12)}" y="{e(yy)}" width="4" height="16" fill="#ffffff" opacity="0.8"/>'
                for j in range(4):  # splash drops
                    ph = (lt * 2.2 + j * 0.27) % 1
                    f += f'<circle cx="{e(bx-10+(j-1.5)*45*ph)}" cy="{e(ybot-50*math.sin(ph*math.pi))}" r="7" fill="#7fc8f0" stroke="#2b1d14" stroke-width="2"/>'
                if mode == "open":  # red warning drops count
                    for j in range(3):
                        p = pop(starts[k] + 0.6 + j * 0.6, tt)
                        if p: over += f'<g transform="translate({bx-40+j*110},990) scale({e(p)})">' + text(0, 0, "!", 90, "#e62117", 800, sw=6) + "</g>"
            elif mode in ("close", "mug"):
                p = pop(starts[k] + at + 0.45, tt)
                if p:
                    over += f'<g transform="translate({bx},1000) scale({e(p)})"><circle r="70" fill="#2a9d4b" stroke="#2b1d14" stroke-width="7"/>' + text(0, 30, "✓", 90, "#fff", 800, sw=0) + "</g>"
                    for j in range(6):
                        a = j * 1.05 + tt * 2; r = 150 + 15 * math.sin(tt * 6 + j)
                        over += f'<text x="{e(bx+r*math.cos(a))}" y="{e(1000+r*0.5*math.sin(a))}" font-size="50" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
            if L.get("bubble"):
                p = pop(starts[k] + (at if mode != "open" else 0.3), tt)
                if p:
                    bt = L["bubble"]; fs = 60; bw = max(360, int(len(bt) * fs * 0.62) + 90)
                    over += (f'<g transform="translate({bx},760) scale({e(p)})"><rect x="{-bw/2}" y="-80" width="{bw}" height="150" rx="75" fill="#ffffff" stroke="#2b1d14" stroke-width="8"/>'
                             + text(0, 20, bt, fs, "#1d5fa8", 800, sw=0) + "</g>")
            for n, c in enumerate(L.get("cards", [])):
                p = pop(starts[k] + L["d"] * c[0], tt)
                if p: over += card(430 + n * 150, p, c[1], str(n + 1))
            L["_front"] = f
        elif act in ("ali_angry", "ali_calm"):  # C020: block tower falls, Ali gets angry (red face, steam, shaking) / Ali calms down (deep breaths, eyes closed, smile)
            at = L["d"] * L.get("at", 0.3)
            fall = 0.0 if act == "ali_calm" else min(1, max(0, (lt - at) / 0.7))
            if act == "ali_angry":
                ang = min(1, max(0, (lt - at - 0.2) / 0.8))
                A.update(angry=ang, steam=ang, steam_t=tt, look=0.6 if lt < at else 0.2, la=8 + 30 * ang * abs(math.sin(lt * 9)), ra=-8 - 30 * ang * abs(math.sin(lt * 9 + 1)))
                A["bob"] = 6 * ang * math.sin(lt * 34); D["look"] = -0.9; cam = (1.0 + 0.08 * ang, AX + 80, 1300)
                if ang > 0: A["mouth"] = max(amp * 0.5, 0) if L.get("who") == "ali" else 0
                p = pop(starts[k] + at + 0.5, tt)
                if p and L.get("bubble"):
                    bt = L["bubble"]; fs = 60; bw = max(420, int(len(bt) * fs * 0.62) + 90); bx = min(max(AX + 60, bw / 2 + 20), W - bw / 2 - 20)
                    over += (f'<g transform="translate({e(bx)},700) scale({e(p)}) rotate({e(4*math.sin(tt*20))})"><rect x="{-bw/2}" y="-80" width="{bw}" height="150" rx="75" fill="#ffffff" stroke="#2b1d14" stroke-width="8"/>'
                             + text(0, 20, bt, fs, "#e62117", 800, sw=0) + "</g>")
            else:
                br = (math.sin(lt * 2.4) + 1) / 2  # slow breathing
                ang = max(0, 0.8 * (1 - lt / max(0.1, L["d"] * 0.7)))
                closed = lt < L["d"] * 0.6
                A.update(angry=ang, steam=max(0, ang - 0.4), steam_t=tt, blink=1.0 if closed else A["blink"], look=0, bob=-14 * br,
                         la=8 + 22 * br, ra=-8 - 22 * br, mouth=0 if closed else A.get("mouth", 0))
                D["look"] = -0.9; D["la"] = 18 + 8 * math.sin(lt * 2); cam = (1.07, AX + 60, 1300)
                if closed:
                    over += text(AX + 80, 760, "saans andar..." if br > 0.5 else "...saans bahar", 56, "#ffffff", 800, sw=8)
                p = pop(starts[k] + L["d"] * 0.6, tt)
                if p and L.get("bubble"):
                    bt = L["bubble"]; fs = 60; bw = max(420, int(len(bt) * fs * 0.62) + 90); bx = min(max(AX + 60, bw / 2 + 20), W - bw / 2 - 20)
                    over += (f'<g transform="translate({e(bx)},700) scale({e(p)})"><rect x="{-bw/2}" y="-80" width="{bw}" height="150" rx="75" fill="#ffffff" stroke="#2b1d14" stroke-width="8"/>'
                             + text(0, 20, bt, fs, "#2a9d4b", 800, sw=0) + "</g>")
                    for j in range(6):
                        a = j * 1.05 + tt * 2; r = 330 + 20 * math.sin(tt * 6 + j)
                        over += f'<text x="{e(bx+r*math.cos(a))}" y="{e(700+r*0.45*math.sin(a))}" font-size="50" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
            blocks = ""; cols = ("#e63946", "#f4a261", "#2a9d8f", "#457b9d", "#ffd23f")
            for j, col in enumerate(cols):
                if act == "ali_calm" and L.get("rebuild"):
                    u = min(1, max(0, (lt - L["d"] * (0.62 + 0.07 * j)) / 0.3)); x0, y0, r0 = 470 + j * 34 - 60, 1655, 30 * (j - 2)
                    x, y, r = x0 + (545 - x0) * u, y0 + (1650 - j * 72 - y0) * u, r0 * (1 - u)
                elif act == "ali_calm":
                    x, y, r = 470 + j * 34 - 60, 1655, 30 * (j - 2)
                else:
                    x = 545 + fall * (j - 2) * 55 + fall * 40 * j * 0.2; y = 1650 - j * 72 * (1 - fall) + fall * 5; r = fall * 35 * (j - 2)
                blocks += f'<g transform="translate({e(x)},{e(y)}) rotate({e(r)})"><rect x="-34" y="-68" width="68" height="68" rx="10" fill="{col}" stroke="#2b1d14" stroke-width="5"/><circle cx="0" cy="-34" r="10" fill="#ffffff" opacity="0.6"/></g>'
            L["_front"] = blocks
        elif act in ("smile_pop", "kind_words"):  # C021: Ali smiles at Hamid (big smiley + "+1 NEKI" stars) / kind words fly from Ali to Hamid as hearts
            at = L["d"] * L.get("at", 0.25); on = lt > at
            A["look"] = 0.9; A["mouth"] = amp * 0.6 if on else 0; D["look"] = -0.4; D["mouth"] = 0
            if act == "smile_pop":
                A["ra"] = -150 - 12 * math.sin(lt * 8) if on else -8; A["bob"] = -10 * abs(math.sin(lt * 5)) if on else A["bob"]
                cam = (1.05 + 0.03 * min(1, lt / max(1, L["d"])), 470, 1320)
                p = pop(starts[k] + at, tt)
                if p:
                    sx, sy, rr = AX + 40, 820 + 12 * math.sin(tt * 3), 120
                    rays = "".join(f'<line x1="{e(sx + (rr + 18) * math.cos(a))}" y1="{e(sy + (rr + 18) * math.sin(a))}" x2="{e(sx + (rr + 58) * math.cos(a))}" y2="{e(sy + (rr + 58) * math.sin(a))}" stroke="#ffd23f" stroke-width="12" stroke-linecap="round"/>'
                                   for a in [j * math.pi / 6 + tt * 0.8 for j in range(12)])
                    over += (f'<g transform="translate({e(sx)},{e(sy)}) scale({e(p)}) rotate({e(6 * math.sin(tt * 3))}) translate({e(-sx)},{e(-sy)})">' + rays
                             + f'<circle cx="{e(sx)}" cy="{e(sy)}" r="{rr}" fill="#ffd23f" stroke="{OUT}" stroke-width="8"/>'
                             + f'<ellipse cx="{e(sx - 40)}" cy="{e(sy - 30)}" rx="13" ry="20" fill="{OUT}"/><ellipse cx="{e(sx + 40)}" cy="{e(sy - 30)}" rx="13" ry="20" fill="{OUT}"/>'
                             + f'<path d="M{e(sx - 62)},{e(sy + 18)} Q{e(sx)},{e(sy + 92)} {e(sx + 62)},{e(sy + 18)}" fill="none" stroke="{OUT}" stroke-width="11" stroke-linecap="round"/>'
                             + f'<circle cx="{e(sx - 75)}" cy="{e(sy + 18)}" r="16" fill="#f28c8c" opacity="0.8"/><circle cx="{e(sx + 75)}" cy="{e(sy + 18)}" r="16" fill="#f28c8c" opacity="0.8"/></g>')
                p2 = pop(starts[k] + at + 0.6, tt)
                if p2:
                    over += f'<g transform="translate({e(AX + 300)},{e(700 - 10 * math.sin(tt * 4))}) scale({e(p2)})"><rect x="-150" y="-60" width="300" height="110" rx="55" fill="#2a9d4b" stroke="{OUT}" stroke-width="7"/>' + text(0, 18, L.get("badge", "+1 NEKI"), 54, "#fff", 800, sw=0) + "</g>"
                    for j in range(8):
                        a = j * 0.79 + tt * 2; r = 250 + 20 * math.sin(tt * 6 + j)
                        over += f'<text x="{e(AX + 40 + r * math.cos(a))}" y="{e(820 + r * 0.5 * math.sin(a))}" font-size="48" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
            else:
                A["la"] = 8 + 40 * min(1, lt / max(0.1, at)) + 8 * math.sin(lt * 6) * on; A["bob"] = 4 * abs(math.sin(lt * 3))
                cam = (1.04, 470, 1350)
                words = L.get("words", ["Shukriya!", "MashaAllah!", "Bahut achha!"])
                for j, w_ in enumerate(words):
                    t0 = at + j * (L["d"] - at) / (len(words) + 0.5); u = (lt - t0) / 1.6
                    if 0 < u:
                        u = min(1, u); x = AX + 120 + (GXe - 40 - AX - 120) * u; y = 1150 - 260 * math.sin(u * math.pi) - j * 90 * u
                        fs = 46 + 8 * math.sin(tt * 5 + j); bw = int(len(w_) * fs * 0.6) + 70
                        over += (f'<g transform="translate({e(x)},{e(y)}) scale({e(min(1, u * 3))})"><rect x="{-bw/2}" y="-50" width="{bw}" height="92" rx="46" fill="#fff" stroke="#e63950" stroke-width="6"/>'
                                 + text(0, 14, w_, fs, "#e63950", 800, sw=0) + "</g>")
                        if u >= 1:
                            ph = ((lt - t0 - 1.6) * 0.8) % 1
                            over += f'<text x="{e(GXe + 40 * math.sin(j * 2 + ph * 3))}" y="{e(1180 - ph * 300)}" font-size="{e(50 + 30 * ph)}" opacity="{e(1 - ph)}" text-anchor="middle" fill="#e63950" stroke="#2b1d14" stroke-width="2" font-family="DejaVu Sans">♥</text>'
        elif act == "ali_pillow":  # C023: Ali walks in carrying a soft cushion, puts it behind Dada's back; Dada blesses him, hearts
            t1 = L["d"] * L.get("walk_to", 0.4); t2 = t1 + 0.6
            u = min(1, lt / max(0.1, t1)); ax, ay = -180 + (520 + 180) * u, 1495
            if lt < t1: A.update(sit=0, walk=lt * 9, bob=-abs(math.sin(lt * 9)) * 10, look=0.4, la=-12, ra=12)
            else:
                w_ = min(1, (lt - t1) / 0.6)
                A.update(sit=0, walk=0, look=0.7, la=-12 + 40 * w_, ra=12 - 40 * w_, bob=-8 * abs(math.sin((lt - t2) * 5)) if lt > t2 else 0)
            A["mouth"] = amp * 0.6 if lt > t1 else 0
            v = 0 if lt < t1 else min(1, (lt - t1) / 0.6); v = v * v * (3 - 2 * v)
            x0, y0 = ax, ay + A["bob"] - 330; x1, y1 = DX, 1230
            if v < 1: L["_cush"] = cushion(x0 + (x1 - x0) * v, y0 + (y1 - y0) * v - 240 * math.sin(math.pi * v), 0.5 + 0.65 * v)
            else: L["_cush"] = ""
            D["look"] = -1; D["mouth"] = 0; D["la"] = 12 + 6 * math.sin(lt * 2)
            if lt > t2: D["ra"] = -120 - 10 * math.sin(lt * 6)
            cam = (1.04, 600, 1300)
            p = pop(starts[k] + t1, tt)
            if p and L.get("bubble"): over += say_bubble(ax + 40, 700, L["bubble"], p)
            if lt > t2:
                over += hearts(DX - 80, 1150, lt - t2)
                for j in range(6):
                    a = j * 1.05 + tt * 2; r = 260 + 15 * math.sin(tt * 6 + j)
                    over += f'<text x="{e(DX+r*math.cos(a))}" y="{e(1150+r*0.45*math.sin(a))}" font-size="48" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
        elif act == "little_in":  # C023: little Faizan toddles in from the right hugging his ball; the ball rolls away; he cries
            t1 = L["d"] * 0.35; t2 = L["d"] * L.get("at", 0.55)
            A["mouth"] = 0; A["look"] = 0.9 if lt < t1 + 0.2 or lt > t2 else -0.9; D["mouth"] = 0
            D["look"] = -0.9; cam = (1.04 + 0.04 * min(1, lt / max(1, L["d"])), 560, 1420)
            if lt > t2:
                A["bob"] = -6 * abs(math.sin(lt * 4))
                p = pop(starts[k] + t2, tt)
                if p: over += say_bubble(LX + 25, 860, L.get("bubble", "WAAA!"), p, "#e67e22", 72, 6 * math.sin(tt * 14))
                for j, dx in enumerate((-70, 0, 70)):
                    p2 = pop(starts[k] + t2 + 0.15 * j, tt)
                    if p2 and lt < t2 + 1.6: over += f'<g transform="translate({e(150 + dx)},1500) scale({e(p2)})">' + text(0, 0, "!", 80, "#e62117", 800, sw=6) + "</g>"
        elif act == "little_help":  # C023: Ali runs to the ball, brings it back, gives it to Faizan and pats his head; Faizan laughs; hearts
            d_ = L["d"]; T = [d_ * f for f in L.get("phases", (0.22, 0.3, 0.52, 0.62))]
            A["look"] = 0.6; A["mouth"] = amp * 0.5; D["look"] = -0.9; D["mouth"] = 0; cam = (1.04, 520, 1400)
            if lt < T[0]:
                u = lt / T[0]; ax, ay = AX + (190 - AX) * u, 1495; A.update(sit=0, walk=lt * 10, bob=-abs(math.sin(lt * 10)) * 10, look=-0.9, la=14 * math.sin(lt * 10), ra=-14 * math.sin(lt * 10))
            elif lt < T[1]:
                ax, ay = 190, 1495; A.update(sit=0, la=40, ra=-8, look=-0.5, bob=-14 * math.sin(math.pi * (lt - T[0]) / (T[1] - T[0])))
            elif lt < T[2]:
                u = (lt - T[1]) / (T[2] - T[1]); ax, ay = 190 + (390 - 190) * u, 1495; A.update(sit=0, walk=lt * 10, bob=-abs(math.sin(lt * 10)) * 10, look=0.7, la=40, ra=-14 * math.sin(lt * 10))
            else:
                ax, ay = 390, 1495; pat = lt > T[3]
                A.update(sit=0, look=0.8, ra=-10, la=68 + 6 * math.sin(lt * 9) if pat else 40, bob=-4 * abs(math.sin(lt * 4)) if pat else 0)
            if lt > T[3]:
                over += hearts(LX + 40, 1150, lt - T[3])
                p = pop(starts[k] + T[3] + 0.3, tt)
                if p: over += f'<g transform="translate({e(LX + 35)},{e(930 + 8 * math.sin(tt * 6))}) scale({e(p)}) rotate({e(5 * math.sin(tt * 8))})">' + text(0, 0, L.get("bubble", "HA HA!"), 70, "#2a9d4b", 800, sw=7) + "</g>"
        elif act == "ball_oops":  # C024: Ali bounces his ball, throws it too hard; it knocks Faizan's block tower over; Faizan cries
            tx_ = ep.get("tower", {}).get("x", 520); t0 = L["d"] * L.get("at", 0.45); D["look"] = -0.9; D["mouth"] = 0
            if lt < t0:
                h = abs(math.sin(lt * 4.5)); bx_, by_ = AX + 40, 1650 - 230 * h; fall = 0.0
                A.update(look=0.2, ra=-8 - 35 * (1 - h), la=8 + 35 * (1 - h), bob=-4 * h, mouth=0.3)
                cam = (1.04, 470, 1400)
            else:
                q = (lt - t0) / 0.45
                if q < 1: bx_, by_ = AX + 40 + (tx_ - AX - 40) * q, 1420 + (1520 - 1420) * q - 220 * math.sin(math.pi * q)
                else:
                    r_ = lt - t0 - 0.45; bx_ = tx_ + 900 * r_; by_ = 1690 - 140 * abs(math.sin(r_ * 7)) * max(0, 1 - r_)
                fall = min(1, max(0, (lt - t0 - 0.4) / 0.7))
                A.update(mouth=0.8, look=0.9, ra=-150, la=150, bob=4 * math.sin(lt * 30) * max(0, 1 - (lt - t0) / 0.8))
                cam = (1.04 + 0.04 * min(1, (lt - t0) / 1.5), (AX + LX) / 2, 1420)
                for j, dx in enumerate((-70, 0, 70)):
                    p2 = pop(starts[k] + t0 + 0.45 + 0.12 * j, tt)
                    if p2 and lt < t0 + 2.2: over += f'<g transform="translate({e(tx_ + dx)},{e(1240 - 30 * (j == 1))}) scale({e(p2)})">' + text(0, 0, "!", 90, "#e62117", 800, sw=6) + "</g>"
            L["_tower"] = tower(tx_, fall); L["_ball"] = ball(bx_, by_, lt * 400) if bx_ < 1200 else ""
            c = 1 if lt > t0 + 0.8 else 0
            L["_fz"] = (dict(cry=1, cry_t=tt, blink=1.0, mouth=0.75 + 0.2 * math.sin(lt * 9), bob=3 * math.sin(lt * 30), la=35 + 10 * math.sin(lt * 7), ra=-35 - 10 * math.sin(lt * 7))
                        if c else dict(look=-0.6, la=-30 - 10 * abs(math.sin(lt * 3)), ra=20))
            if c:
                p = pop(starts[k] + t0 + 0.8, tt)
                if p: over += say_bubble(LX + 25, 860, L.get("bubble", "WAAA!"), p, "#e67e22", 72, 6 * math.sin(tt * 14))
        elif act == "ali_sorry":  # C024: Ali gets up, walks to crying Faizan, opens his hands with a sad face and says sorry
            tx_ = ep.get("tower", {}).get("x", 520); t1 = L["d"] * L.get("walk_to", 0.3); sx = L.get("to_x", LX - 190)
            u = min(1, lt / max(0.1, t1)); ax, ay = AX + (sx - AX) * u, 1495; D["look"] = -0.9; D["mouth"] = 0
            if lt < t1: A.update(sit=0, walk=lt * 9, bob=-abs(math.sin(lt * 9)) * 10, look=0.8, la=14 * math.sin(lt * 9), ra=-14 * math.sin(lt * 9), sad=min(1, lt / 0.5), mouth=0)
            else:
                A.update(sit=0, walk=0, look=0.8, la=32 + 5 * math.sin(lt * 3), ra=-32 - 5 * math.sin(lt * 3), sad=1, bob=3 * math.sin(lt * 2), mouth=amp * 0.6)
                ph = ((lt - t1) * 0.9) % 1  # sweat drop
                over += f'<path d="M{e(ax + 120)},{e(ay - 600 + 90 * ph)} q-16,30 0,42 q16,-12 0,-42 z" fill="#7fc8f0" stroke="{OUT}" stroke-width="3" opacity="{e(1 - ph)}"/>'
            p = pop(starts[k] + t1, tt)
            if p: over += say_bubble(ax + 60, 700, L.get("bubble", "MUJHE MAAF KAR DO!"), p, "#1d5fa8")
            cr = max(0.0, 1 - max(0, lt - L["d"] * 0.8) / 0.6)
            L["_fz"] = dict(cry=cr, cry_t=tt, blink=1.0 if cr > 0.5 else blink(0.9), mouth=0.5 * cr + 0.2 * math.sin(lt * 9) * cr, bob=2 * math.sin(lt * 30) * cr,
                            la=30 * cr, ra=-30 * cr, look=-0.9)
            L["_tower"] = tower(tx_, 1.0); cam = (1.05, (sx + LX) / 2, 1400)
        elif act == "little_forgive":  # C024: Faizan wipes his tears, smiles, holds his arms up: forgiven; Ali smiles again; hearts
            tx_ = ep.get("tower", {}).get("x", 520); sx = L.get("to_x", LX - 190); ax, ay = sx, 1495; t1 = L["d"] * L.get("at", 0.4)
            c = max(0.0, 1 - lt / max(0.1, t1)); D["look"] = -0.9; D["mouth"] = 0
            if c > 0: L["_fz"] = dict(cry=c * 0.6, cry_t=tt, blink=1.0, la=-160 + 10 * math.sin(lt * 10), ra=160 - 10 * math.sin(lt * 10), mouth=0, look=-0.8)
            else: L["_fz"] = dict(la=150 + 12 * math.sin(lt * 7), ra=-150 - 12 * math.sin(lt * 7), mouth=0.5 + 0.3 * abs(math.sin(lt * 6)), bob=-12 * abs(math.sin(lt * 5)), look=-0.8)
            A.update(sit=0, look=0.8, sad=c, la=-20, ra=-8 if c > 0 else -140 - 10 * math.sin(lt * 7), bob=0 if c > 0 else -6 * abs(math.sin(lt * 5)), mouth=amp * 0.5)
            if lt > t1:
                p = pop(starts[k] + t1, tt)
                if p: over += say_bubble(LX + 25, 860, L.get("bubble", "THEEK HAI!"), p, "#2a9d4b", 66)
                over += hearts((sx + LX) / 2, 1150, lt - t1)
            L["_tower"] = tower(tx_, 1.0); cam = (1.06, (sx + LX) / 2, 1400)
        elif act == "tower_rebuild":  # C024: Ali and Faizan stack the blocks again one by one; YAY + stars when it stands
            tx_ = ep.get("tower", {}).get("x", 520); sx = L.get("to_x", LX - 190); ax, ay = sx, 1495; d_ = L["d"]; s0, s1 = 0.1, 0.62
            up = [min(1, max(0, (lt - d_ * (s0 + (s1 - s0) * j / 4)) / max(0.2, d_ * 0.1))) for j in range(5)]
            done_t = d_ * (s1 + 0.1) + 0.2; done = lt > done_t; D["look"] = -0.9; D["mouth"] = 0
            if not done:
                A.update(sit=0, look=0.6, la=40 + 30 * abs(math.sin(lt * 5)), ra=-8, bob=-5 * abs(math.sin(lt * 5)), mouth=amp * 0.5)
                L["_fz"] = dict(ra=-40 - 30 * abs(math.sin(lt * 5 + 1)), la=20, mouth=0.4, bob=-6 * abs(math.sin(lt * 5 + 1)), look=-0.8)
            else:
                A.update(sit=0, look=0.6, la=150 + 10 * math.sin(lt * 8), ra=-150 - 10 * math.sin(lt * 8), bob=-10 * abs(math.sin(lt * 6)), mouth=max(amp * 0.5, 0.4))
                L["_fz"] = dict(la=150 + 12 * math.sin(lt * 8 + 1), ra=-150 - 12 * math.sin(lt * 8 + 1), mouth=0.6, bob=-12 * abs(math.sin(lt * 6 + 1)), look=-0.8)
                p = pop(starts[k] + done_t, tt)
                if p: over += say_bubble(tx_ + 40, 860, L.get("bubble", "YAY!"), p, "#2a9d4b", 72, 5 * math.sin(tt * 10))
                for j in range(8):
                    a = j * 0.79 + tt * 2; r = 230 + 20 * math.sin(tt * 6 + j)
                    over += f'<text x="{e(tx_ + r * math.cos(a))}" y="{e(1450 + r * 0.5 * math.sin(a))}" font-size="48" text-anchor="middle" fill="#ffd23f" font-family="DejaVu Sans">✦</text>'
            L["_tower"] = tower(tx_, up=up); cam = (1.05, tx_ + 20, 1420)
        elif act == "dada_cards":
            D["mouth"] = amp; D["la"] = 20 + 14 * math.sin(lt * 3); A["look"] = 0.9; A["bob"] = 6 * abs(math.sin(lt * 2.5))
            cam = (1.0 + 0.04 * min(1, lt / max(1, L["d"])), 540, 1400)
            over += '<rect x="290" y="248" width="500" height="62" rx="31" fill="#2a9d4b" stroke="#2b1d14" stroke-width="5"/>' + text(540, 292, L.get("ref", ep["ref"]), 38, "#ffffff", 800, sw=0)
            for n, c in enumerate(L.get("cards", [])):
                p = pop(starts[k] + L["d"] * c[0], tt)
                if p: over += card(390 + n * 150, p, c[1], str(n + 1))
        talk(A, L.get("who"), "ali", amp, act); talk(D, L.get("who"), "dada", amp, act)
        G = ""
        gi = next((i for i, x in enumerate(lines) if x.get("act") == "guest_in"), None)
        if gi is not None and k >= gi:
            gs = dict(sit=1, blink=blink(0.5), look=-0.7, la=8, ra=-8, bob=1.5 * math.sin(tt * 2.4)); gx, gy = GXe, SEATY
            if k == gi:
                gs["sit"] = 0; gy = GY
                u = min(1, lt / max(0.1, L["d"] * 0.6)); gx = 1260 + (GXe - 1260) * u
                if u < 1: gs.update(walk=lt * 9, bob=-abs(math.sin(lt * 9)) * 10, la=14 * math.sin(lt * 9), ra=-14 * math.sin(lt * 9), look=-0.4)
                else: gs.update(ra=-150 - 12 * math.sin(lt * 8), mouth=amp * 0.3)
            elif act == "guest_serve":
                t1 = L["d"] * L.get("at", 0.35)
                if lt > t1 + 0.7: gs.update(ra=-40, mouth=0.4, bob=-5 * abs(math.sin(lt * 4)))
            elif act == "wave_bye": gs.update(ra=-150 - 14 * math.sin(lt * 7))
            elif act == "share_think": gs.update(look=-0.9, mouth=0, bob=2 * math.sin(lt * 2))
            elif act == "share_give":
                g_last = L.get("gives", [0.3, 0.55])[-1] * L["d"] + 0.8
                if lt > g_last: gs.update(ra=-150 - 12 * math.sin(lt * 7), mouth=0.4, bob=-6 * abs(math.sin(lt * 5)))
            elif act == "share_eat": gs.update(mouth=0.45 * (math.sin(lt * 3.5 + 1) + 1) / 2, bob=-5 * abs(math.sin(lt * 3)))
            elif act == "ali_salaam" and lt > L["d"] * L.get("at", 0.35) + 0.6: gs.update(ra=-130, mouth=0.35)
            elif act == "smile_pop" and lt > L["d"] * L.get("at", 0.25) + 0.5: gs.update(ra=-140 - 10 * math.sin(lt * 7), mouth=0.35, bob=-5 * abs(math.sin(lt * 5)))
            elif act == "kind_words": gs.update(look=-0.9, mouth=0.3 + 0.1 * math.sin(lt * 4), bob=-6 * abs(math.sin(lt * 4)))
            talk(gs, L.get("who"), "guest", amp, act)
            G = hamid(gx, gy, gs)
            L["_guest"] = G
        # C023: cushion behind Dada (after ali_pillow) and little Faizan with his ball (from little_in on); empty for older episodes
        BACK, FZ, BALL, CUSH = "", "", "", ""
        pi_ = next((i for i, x in enumerate(lines) if x.get("act") == "ali_pillow"), None)
        if pi_ is not None and k >= pi_:
            if k > pi_ or not L.get("_cush"): BACK = cushion(DX, 1230, 1.15)
            else: CUSH = L["_cush"]
        fi_ = next((i for i, x in enumerate(lines) if x.get("act") == "little_in"), None)
        if fi_ is None and ep.get("faizan_seated"): fi_ = -1  # C024: Faizan sits there from the first line
        if fi_ is not None and k >= fi_:
            FY = 1560; LXS = LX + 25
            fs_ = dict(sit=1, blink=blink(0.9), look=0.8, la=-20, ra=20, bob=1.5 * math.sin(tt * 2.6 + 1)); fx, fy = LX, SEATY
            chest = lambda x, b: (x, FY - 175 + b * FS)
            if k == fi_:
                t1 = L["d"] * 0.35; t2 = L["d"] * L.get("at", 0.55); fy = FY
                u = min(1, lt / max(0.1, t1)); fx = 1250 + (LXS - 1250) * u; fs_["sit"] = 0
                if u < 1: fs_.update(walk=lt * 11, bob=-abs(math.sin(lt * 11)) * 12, look=-0.5)
                else: fs_.update(look=-0.9, la=10, ra=-10, bob=0)
                if lt > t2: fs_.update(cry=1, cry_t=tt, blink=1.0, mouth=0.75 + 0.2 * math.sin(lt * 9), bob=3 * math.sin(lt * 30), la=35 + 10 * math.sin(lt * 7), ra=-35 - 10 * math.sin(lt * 7))
                rd = lt - t1 - 0.2
                if rd < 0: bx_, by_, br_ = chest(fx, fs_["bob"])[0], chest(fx, fs_["bob"])[1], 0
                elif rd < 0.35:
                    q = rd / 0.35; bx_, by_, br_ = LXS - 40 * q, 1385 + (1650 - 1385) * q * q, -40 * q
                else:
                    q = min(1, (rd - 0.35) / 1.1); q = 1 - (1 - q) ** 2; bx_ = LXS - 40 - (LXS - 40 - 150) * q
                    by_ = 1650 - 40 * abs(math.sin(q * math.pi * 2)) * (1 - q); br_ = -40 - math.degrees((LXS - 40 - bx_) / 42)
                BALL = ball(bx_, by_, br_)
            elif act == "little_help":
                T = [L["d"] * f for f in L.get("phases", (0.22, 0.3, 0.52, 0.62))]; fx, fy = LXS, FY; fs_["sit"] = 0
                if lt < T[3]: fs_.update(cry=1, cry_t=tt, blink=1.0, mouth=0.6 + 0.2 * math.sin(lt * 9), bob=2 * math.sin(lt * 30), la=35, ra=-35, look=-0.9)
                else: fs_.update(mouth=0.5 + 0.3 * abs(math.sin(lt * 6)), bob=-14 * abs(math.sin(lt * 6)), look=-0.6)
                hx, hy = ali_hand(ax, ay, A["bob"], A["la"]); hy -= 34
                if lt < T[0]: bx_, by_ = 150, 1650
                elif lt < T[1]:
                    q = (lt - T[0]) / (T[1] - T[0]); bx_, by_ = 150 + (hx - 150) * q, 1650 + (hy - 1650) * q - 120 * math.sin(math.pi * q)
                elif lt < T[2]: bx_, by_ = hx, hy
                elif lt < T[3]:
                    q = (lt - T[2]) / (T[3] - T[2]); cx_, cy_ = chest(fx, 0); bx_, by_ = hx + (cx_ - hx) * q, hy + (cy_ - hy) * q - 140 * math.sin(math.pi * q)
                else: bx_, by_ = chest(fx, fs_["bob"])
                BALL = ball(bx_, by_, 25 * math.sin(lt * 3))
            elif ep.get("faizan_seated"):  # C024: no ball in his lap; the acts above set his pose
                if act in ("ball_oops", "ali_sorry", "little_forgive", "tower_rebuild"): fs_.update(L.get("_fz", {}))
                elif act == "wave_bye": fs_.update(ra=-150 - 14 * math.sin(lt * 7 + 1), mouth=0.35)
                elif act == "dada_cards": fs_.update(bob=4 * abs(math.sin(lt * 2.5 + 1)))
                elif act == "dada_reply": fs_.update(look=0.8, mouth=0.3, bob=-4 * abs(math.sin(lt * 4)))
            else:
                if act == "wave_bye": fs_.update(ra=-150 - 14 * math.sin(lt * 7 + 1), mouth=0.35)
                elif act == "dada_cards": fs_.update(bob=4 * abs(math.sin(lt * 2.5 + 1)))
                BALL = ball(LX, SEATY - 52 + fs_["bob"] * FS, 0, 36)
            FZ = faizan(fx, fy, fs_)
        TW = ""  # C024: the block tower (standing, knocked over, rebuilt) and Ali's thrown ball
        if ep.get("tower"):
            bi_ = next((i for i, x in enumerate(lines) if x.get("act") == "ball_oops"), None)
            ri_ = next((i for i, x in enumerate(lines) if x.get("act") == "tower_rebuild"), None)
            if act in ("ball_oops", "ali_sorry", "little_forgive", "tower_rebuild"): TW = L.get("_tower", "")
            else: TW = tower(ep["tower"].get("x", 520), 1.0 if (bi_ is not None and k > bi_ and (ri_ is None or k < ri_)) else 0.0)
            if act == "ball_oops": TW += L.get("_ball", "")
        if tt >= starts[-1] + lines[-1]["d"] + 0.3:  # end hold
            A.update(mouth=0); D.update(mouth=0)
        z, cx, cy = cam
        if act == "waqt":
            scene = (f'<g transform="translate({e(cx)},{e(cy)}) scale({e(z)}) translate({e(-cx)},{e(-cy)})">' + sky_scene(L, lt) + ali(ax, ay, A) + "</g>")
        else:
            scene = (f'<g transform="translate({e(cx)},{e(cy)}) scale({e(z)}) translate({e(-cx)},{e(-cy)})">' + bg + dk
                     + (side_scene(L, tt, starts[k]) if act == "namaz" else ali(ax, ay, A) if act == "salaam" else BACK + dada(DX, SEATY, D) + FZ + ali(ax, ay, A)) + fdx + CUSH + BALL + TW
                     + (L.get("_glass", "") if act == "ali_serves" else "")
                     + G + (L.get("_plate", "") if act == "guest_serve" else "")
                     + share_layer(lines, k, lt, tt, starts, AX, GXe)
                     + (L.get("_front", "") if act in ("kitten_in", "ali_bowl", "kitten_drinks", "tidy", "tap", "ali_angry", "ali_calm") else "") + "</g>")
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + scene + over
               + header(ep) + caption(L.get("cap", "")) + "</svg>")
        ff.stdin.write(cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=W, output_height=H))
    ff.stdin.close(); ff.wait()
    # audio: voices + soft music + pops
    music = os.path.join(C.AUTO, "assets", "music", "calm.mp3")
    sfx = os.path.join(C.AUTO, "assets", "sfx")
    chime = os.path.join(sfx, "magical-sparkle-shimmer-chime-bright-gli-c9977a.mp3")
    ins, mix, lab = ["-i", os.path.join(work, "video.mp4"), "-stream_loop", "-1", "-i", music], [], ["[m]"]
    mix.append(f"[1:a]atrim=0:{total},afade=t=in:d=1,afade=t=out:st={total-2}:d=2,volume=0.13[m]")
    k = 2
    for i, L in enumerate(lines):
        ins += ["-i", L["mp3"]]; dl = int(starts[i] * 1000)
        mix.append(f"[{k}:a]adelay={dl}|{dl},volume=1.1[v{i}]"); lab.append(f"[v{i}]"); k += 1
    pops = []
    for i, L in enumerate(lines):
        if L.get("act") == "ali_bismillah": pops.append(starts[i] + L["d"] * 0.38)
        if L.get("act") == "hadith": pops += [starts[i] + L["d"] * a for a in (0.40, 0.62, 0.80)]
        if L.get("act") == "wave_bye": pops.append(starts[i] + L["d"] * 0.45)
        if L.get("act") == "oops": pops.append(starts[i] + L["d"] * L.get("at", 0.35))
        if L.get("act") == "ali_angry": pops.append(starts[i] + L["d"] * L.get("at", 0.3))
        if L.get("act") == "ali_calm" and L.get("bubble"): pops.append(starts[i] + L["d"] * 0.6)
        if L.get("act") in ("ali_salaam", "dada_reply"): pops.append(starts[i] + L["d"] * L.get("at", 0.35))
        if L.get("act") == "ali_serves": pops.append(starts[i] + L["d"] * L.get("walk_to", 0.45))
        if L.get("act") == "kitten_in": pops.append(starts[i] + L["d"] * 0.5)
        if L.get("act") == "ali_pillow": pops += [starts[i] + L["d"] * L.get("walk_to", 0.4), starts[i] + L["d"] * L.get("walk_to", 0.4) + 0.6]
        if L.get("act") == "little_in": pops.append(starts[i] + L["d"] * L.get("at", 0.55))
        if L.get("act") == "little_help": pops += [starts[i] + L["d"] * f for f in L.get("phases", (0.22, 0.3, 0.52, 0.62))[1::2]]
        if L.get("act") == "ball_oops": pops.append(starts[i] + L["d"] * L.get("at", 0.45) + 0.45)
        if L.get("act") == "ali_sorry": pops.append(starts[i] + L["d"] * L.get("walk_to", 0.3))
        if L.get("act") == "little_forgive": pops.append(starts[i] + L["d"] * L.get("at", 0.4))
        if L.get("act") == "tower_rebuild":
            pops += [starts[i] + L["d"] * (0.1 + 0.52 * j / 4) + max(0.2, L["d"] * 0.1) for j in range(5)] + [starts[i] + L["d"] * 0.72 + 0.2]
        if L.get("act") == "guest_in": pops.append(starts[i] + 0.05)
        if L.get("act") == "guest_serve": pops.append(starts[i] + L["d"] * L.get("at", 0.35) + 0.7)
        if L.get("act") == "share_think": pops.append(starts[i] + L["d"] * L.get("at", 0.5))
        if L.get("act") == "share_give": pops += [starts[i] + L["d"] * g + 0.8 for g in L.get("gives", [0.3, 0.55])]
        if L.get("act") == "share_eat": pops += [starts[i] + L["d"] * c[0] for c in L.get("cards", [])]
        if L.get("act") == "tidy":
            m = L.get("mode", "messy")
            if m == "messy": pops += [starts[i] + L["d"] * (0.08 + 0.09 * j) for j in range(5)] + [starts[i] + L["d"] * L.get("at", 0.55)]
            elif m == "clean": pops += [starts[i] + L["d"] * (0.12 + 0.146 * j) + 0.15 for j in range(5)]
            elif L.get("bubble"): pops.append(starts[i] + L["d"] * 0.3)
        if L.get("act") == "ali_bowl": pops.append(starts[i] + L["d"] * L.get("at", 0.4) + 0.6)
        if L.get("act") == "salaam":
            pops += [starts[i] + 0.05] + [starts[i] + L["d"] * f for f in (L.get("turns", (0.3, 0.5, 0.62, 0.82))[0], L.get("turns", (0.3, 0.5, 0.62, 0.82))[2])]
        if L.get("act") in ("namaz", "dada_cards", "waqt", "kalma", "sleepy", "wake_up", "ali_eats"):
            if L.get("label"): pops.append(starts[i] + 0.05)
            pops += [starts[i] + L["d"] * c[0] for c in L.get("cards", [])]
    for j, s in enumerate(pops):
        ins += ["-i", chime]; dl = int(s * 1000)
        mix.append(f"[{k}:a]atrim=0:1.5,adelay={dl}|{dl},volume=0.3[p{j}]"); lab.append(f"[p{j}]"); k += 1
    mix.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(mix), "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(total), "-movflags", "+faststart", out], check=True)
    print("OK", out, round(total, 1))

if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
