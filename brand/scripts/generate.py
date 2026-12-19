"""Generates the T3 Cloud logo (Nimbus Refined) as pure-path SVGs: no fonts,
no strokes, no gradients.

Run:  python3 brand/scripts/generate.py && brand/scripts/export.sh
"""
import math
import os
import re

OUT = os.path.join(os.path.dirname(__file__), "..", "logo")

INK, PAPER = "#0A0A0A", "#FFFFFF"

# ---------------------------------------------------------------- glyphs ----
# T3 letterforms rebuilt from the original T3 mark (512 grid, cap 145 -> 363).
GLYPH_T = "M72 145H262V186H192V363H142V186H72Z"
GLYPH_3 = ("M277 145H430V177.5L382.5 233.8C414 238 440 262 440 296.4"
           "C440 337 405 367 350 367C321 367 288 357 266.3 343.5L285.8 305.4"
           "C303 316 324 325 346 325C372 325 388.9 314 388.9 296.6"
           "C388.9 279 375 269.8 345 269.8H325.3V236L369 186H277Z")
GLYPH_BOX = (72, 145, 440, 367)

# Cloud: small left puff, big crown, medium right; flat base. (cx, cy, r)
CLOUD = [(132, 304, 88), (214, 220, 74), (322, 196, 110), (402, 308, 84)]
BASE = 392


def f(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def transform(d, s, tx, ty):
    """Scale + translate an absolute path that uses only M/L/H/V/C/Z."""
    out, cmd, nums = [], None, []

    def flush():
        if cmd is None:
            return
        if cmd == "H":
            out.append("H" + " ".join(f(n * s + tx) for n in nums))
        elif cmd == "V":
            out.append("V" + " ".join(f(n * s + ty) for n in nums))
        elif cmd == "Z":
            out.append("Z")
        else:
            out.append(cmd + " ".join(f(n * s + (tx if i % 2 == 0 else ty)) for i, n in enumerate(nums)))

    for t in re.findall(r"[MLHVCZ]|-?\d*\.?\d+", d):
        if t in "MLHVCZ":
            flush()
            cmd, nums = t, []
        else:
            nums.append(float(t))
    flush()
    return "".join(out)


def glyphs(cx, cy, scale):
    """T3 paths centred on (cx, cy); ignores the 3's round overshoot."""
    x0, y0, x1, _ = GLYPH_BOX
    gcx, gcy = (x0 + x1) / 2, (y0 + 363) / 2
    tx, ty = cx - gcx * scale, cy - gcy * scale
    return transform(GLYPH_T, scale, tx, ty) + transform(GLYPH_3, scale, tx, ty)


# --------------------------------------------------------------- geometry ---
def circle_isect(c1, c2):
    """Upper intersection point of two circles."""
    (x1, y1, r1), (x2, y2, r2) = c1, c2
    d = math.hypot(x2 - x1, y2 - y1)
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(r1 * r1 - a * a)
    mx, my = x1 + a * (x2 - x1) / d, y1 + a * (y2 - y1) / d
    p = (mx + h * (y2 - y1) / d, my - h * (x2 - x1) / d)
    q = (mx - h * (y2 - y1) / d, my + h * (x2 - x1) / d)
    return min(p, q, key=lambda t: t[1])


def arc_to(c, p_from, p_to, sweep=1):
    x, y, r = c
    a0 = math.atan2(p_from[1] - y, p_from[0] - x)
    a1 = math.atan2(p_to[1] - y, p_to[0] - x)
    da = (a1 - a0) % (2 * math.pi) if sweep else (a0 - a1) % (2 * math.pi)
    return f"A{f(r)} {f(r)} 0 {1 if da > math.pi else 0} {sweep} {f(p_to[0])} {f(p_to[1])}"


def cloud_path(circles, base):
    """Flat-based cloud outline; first and last puffs sit on the base."""
    start = (circles[0][0], base)
    d, cur = f"M{f(start[0])} {f(start[1])}", start
    for a, b in zip(circles, circles[1:]):
        p = circle_isect(a, b)
        d += arc_to(a, cur, p)
        cur = p
    d += arc_to(circles[-1], cur, (circles[-1][0], base))
    return d + f"H{f(start[0])}Z"


def fit(k=1.0, cx=256, cy=256):
    """Cloud circles scaled by k and centred on (cx, cy)."""
    x0 = min(x - r for x, y, r in CLOUD)
    x1 = max(x + r for x, y, r in CLOUD)
    y0 = min(y - r for x, y, r in CLOUD)
    mx, my = (x0 + x1) / 2, (y0 + BASE) / 2
    cs = [((x - mx) * k + cx, (y - my) * k + cy, r * k) for x, y, r in CLOUD]
    return cs, (BASE - my) * k + cy


def body_glyphs(cs, base, k, scale=0.6):
    """T3 centred in the cloud's lower body."""
    x0 = min(x - r for x, y, r in cs)
    x1 = max(x + r for x, y, r in cs)
    y0 = min(y - r for x, y, r in cs)
    return glyphs((x0 + x1) / 2 + 4 * k, y0 + (base - y0) * 0.645, scale * k)


# ------------------------------------------------------------- wordmark -----
def lower_cloud(x, base, X, A, s):
    """Geometric lowercase 'cloud'. Returns (paths, end_x)."""
    R, r = X / 2, X / 2 - s
    cy, gap = base - R, X * 0.17
    paths = []
    # c
    a, cx = math.radians(42), x + R
    po = (cx + R * math.cos(-a), cy + R * math.sin(-a))
    qo = (cx + R * math.cos(a), cy + R * math.sin(a))
    pi_ = (cx + r * math.cos(a), cy + r * math.sin(a))
    qi = (cx + r * math.cos(-a), cy + r * math.sin(-a))
    paths.append(f"M{f(po[0])} {f(po[1])}A{f(R)} {f(R)} 0 1 0 {f(qo[0])} {f(qo[1])}"
                 f"L{f(pi_[0])} {f(pi_[1])}A{f(r)} {f(r)} 0 1 1 {f(qi[0])} {f(qi[1])}Z")
    x = x + R + R * math.cos(a) + gap
    # l
    paths.append(f"M{f(x)} {f(base - A)}H{f(x + s)}V{f(base)}H{f(x)}Z")
    x += s + gap
    # o
    cx = x + R
    paths.append(f"M{f(cx)} {f(cy - R)}A{f(R)} {f(R)} 0 1 1 {f(cx)} {f(cy + R)}A{f(R)} {f(R)} 0 1 1 {f(cx)} {f(cy - R)}Z"
                 f"M{f(cx)} {f(cy - r)}A{f(r)} {f(r)} 0 1 0 {f(cx)} {f(cy + r)}A{f(r)} {f(r)} 0 1 0 {f(cx)} {f(cy - r)}Z")
    x += X + gap
    # u
    yj = cy + math.sqrt(R * R - r * r)  # outer bowl meets the stem's inner edge
    paths.append(f"M{f(x)} {f(base - X)}H{f(x + s)}V{f(cy)}A{f(r)} {f(r)} 0 0 0 {f(x + X - s)} {f(cy)}"
                 f"V{f(base - X)}H{f(x + X)}V{f(base)}H{f(x + X - s)}V{f(yj)}"
                 f"A{f(R)} {f(R)} 0 0 1 {f(x)} {f(cy)}Z")
    x += X + gap
    # d
    cx = x + R
    yt = cy - math.sqrt(R * R - r * r)
    paths.append(f"M{f(x + X)} {f(base - A)}V{f(base)}H{f(x + X - s)}V{f(yj)}"
                 f"A{f(R)} {f(R)} 0 1 1 {f(x + X - s)} {f(yt)}V{f(base - A)}Z"
                 f"M{f(cx)} {f(cy - r)}A{f(r)} {f(r)} 0 1 0 {f(cx)} {f(cy + r)}A{f(r)} {f(r)} 0 1 0 {f(cx)} {f(cy - r)}Z")
    return paths, x + X


def wordmark(x, fill):
    """'cloud' set beside the symbol (which already carries T3).
    Ascender height matches the T3 cap height: 145..363."""
    paths, end = lower_cloud(x, 363, X=150, A=218, s=30)
    return "".join(f'<path fill="{fill}" fill-rule="evenodd" d="{p}"/>' for p in paths), end


# ------------------------------------------------------------------ build ---
def cloud(fill, k=1.0):
    """Solid cloud with T3 knocked out (one even-odd path)."""
    cs, b = fit(k)
    return f'<path fill="{fill}" fill-rule="evenodd" d="{cloud_path(cs, b)}{body_glyphs(cs, b, k)}"/>'


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}" width="{f(w)}" '
            f'height="{f(h)}" role="img" aria-label="T3 Cloud"><title>T3 Cloud</title>{body}</svg>\n')


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(content)


def main():
    write("symbol.svg", svg(512, 512, cloud(INK)))
    write("symbol-white.svg", svg(512, 512, cloud(PAPER)))
    write("app-icon.svg", svg(512, 512, f'<rect width="512" height="512" fill="{INK}"/>' + cloud(PAPER, 0.84)))
    for name, fill in [("lockup.svg", INK), ("lockup-white.svg", PAPER)]:
        wm, end = wordmark(512 + 72, fill)
        write(name, svg(end + 24, 512, cloud(fill) + wm))


if __name__ == "__main__":
    main()
