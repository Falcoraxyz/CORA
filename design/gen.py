import json, re

# ---------- token dari DESIGN.md §8 (satu-satunya sumber warna) ----------
t = open('../DESIGN.md').read()
tok = {m[0]: (m[1], m[2]) for m in re.findall(r'^\| `(\w+)` \| `(#\w{6})` \| `(#\w{6})` \|', t, re.M)}
use = {m[0]: m[1].strip() for m in re.findall(r'^\| `(\w+)` \| `#\w{6}` \| `#\w{6}` \| ([^|]+)\|', t, re.M)}
assert len(tok) == 14, len(tok)

UI, MONO = "Inter", "DejaVu Sans Mono"
S = [{"command": "variable.createCollection", "params": {"name": "CORA", "modes": ["Dark", "Light"]}}]
for n, (d, l) in tok.items():
    S.append({"command": "variable.create", "params": {"collection": "CORA", "name": n, "type": "color", "values": {"Dark": d, "Light": l}}})

_k = [0]


def _conv(props):
    out = {}
    for k, v in props.items():
        if k in ("fill", "stroke"):
            if v is None:
                out[k] = None
            elif isinstance(v, str) and not v.startswith('#'):
                out[k] = {"$var": v}
            else:
                out[k] = v
        else:
            out[k] = v
    return out


def node(typ, parent, x, y, w=None, h=None, name=None, **props):
    _k[0] += 1
    ref = f"n{_k[0]}"
    p = {"type": typ, "x": x, "y": y}
    if w is not None: p["width"] = w
    if h is not None: p["height"] = h
    if parent: p["parent"] = {"$ref": parent}
    if name: p["name"] = name
    p["props"] = _conv(props)
    S.append({"command": "node.create", "as": ref, "params": p})
    return ref


def box(p, x, y, w, h, fill, r=0, name=None, stroke=None, sw=1, op=None, clip=False):
    pr = dict(fill=fill)
    if r: pr["cornerRadius"] = r
    if stroke: pr.update(stroke=stroke, strokeWeight=sw, strokeAlign="inside")
    if op is not None: pr["opacity"] = op
    if clip: pr["clip"] = True
    return node("rectangle", p, x, y, w, h, name, **pr)


def frame(p, x, y, w, h, fill=None, r=0, name=None, stroke=None, sw=1, clip=True):
    pr = dict(fill=fill, clip=clip)
    if r: pr["cornerRadius"] = r
    if stroke: pr.update(stroke=stroke, strokeWeight=sw, strokeAlign="inside")
    return node("frame", p, x, y, w, h, name, **pr)


def T(p, s, x, y, size=13, fill="foreground", w=None, align=None, weight=None, mono=False, lh=None, name=None, ls=None, op=None, caps=False):
    pr = dict(fill=fill, fontSize=size, fontFamily=MONO if mono else UI)
    if weight: pr["fontStyle"] = weight
    if w is not None:
        pr["textAutoResize"] = "height"
        pr["textAlign"] = align or "left"
    if lh: pr["lineHeight"] = lh
    if ls: pr["letterSpacing"] = ls
    if op is not None: pr["opacity"] = op
    if caps: pr["textCase"] = "upper"
    return _text(p, s, x, y, w, name, pr)


def _text(p, s, x, y, w, name, pr):
    _k[0] += 1
    ref = f"n{_k[0]}"
    d = {"type": "text", "x": x, "y": y, "text": s, "props": _conv(pr)}
    if w is not None: d["width"] = w
    if p: d["parent"] = {"$ref": p}
    if name: d["name"] = name
    S.append({"command": "node.create", "as": ref, "params": d})
    return ref


def line(p, x, y, path, w, h, stroke="muted", sw=1.5, dashes=None, name=None):
    pr = dict(fill=None, stroke=stroke, strokeWeight=sw, strokeCap="round", strokeJoin="round")
    if dashes: pr["dashes"] = dashes
    _k[0] += 1
    ref = f"n{_k[0]}"
    d = {"type": "vector", "x": x, "y": y, "path": path, "props": _conv(pr)}
    if w > 0.05: d["width"] = w
    if h > 0.05: d["height"] = h
    if p: d["parent"] = {"$ref": p}
    if name: d["name"] = name
    S.append({"command": "node.create", "as": ref, "params": d})
    return ref


def ring(p, x, y, s, stroke, sw=1.5, op=None, dashes=None, arc=None):
    pr = dict(fill=None, stroke=stroke, strokeWeight=sw)
    if op is not None: pr["opacity"] = op
    if dashes: pr["dashes"] = dashes
    if arc: pr["arcStart"], pr["arcSweep"] = arc
    return node("ellipse", p, x, y, s, s, None, **pr)


def arc(g, cx, cy, r, a0, sweep, col, sw, n=28):
    pts = [(cx + r * math.cos(math.radians(a0 + sweep * i / n)), cy + r * math.sin(math.radians(a0 + sweep * i / n))) for i in range(n + 1)]
    return pl(g, pts, 1, col, sw)


def disc(p, x, y, s, fill):
    return node("ellipse", p, x, y, s, s, None, fill=fill)



import math
K3 = 0.8660254


def poly(p, pts, fill=None, stroke=None, sw=1.5, op=None, name=None):
    xs = [a for a, b in pts]; ys = [b for a, b in pts]
    x0, y0 = min(xs), min(ys)
    w, h = max(xs) - x0, max(ys) - y0
    path = "M" + "L".join(f"{round(a - x0, 2)} {round(b - y0, 2)}" for a, b in pts) + "Z"
    pr = dict(fill=fill, stroke=stroke, strokeWeight=sw, strokeJoin="round")
    if op is not None: pr["opacity"] = op
    _k[0] += 1
    ref = f"n{_k[0]}"
    d = {"type": "vector", "x": round(x0, 2), "y": round(y0, 2), "path": path, "props": _conv(pr)}
    if w > 0.05: d["width"] = round(w, 2)
    if h > 0.05: d["height"] = round(h, 2)
    if p: d["parent"] = {"$ref": p}
    if name: d["name"] = name
    S.append({"command": "node.create", "as": ref, "params": d})
    return ref


def seg(p, a, b, stroke="muted", sw=1.5, op=None):
    x0, y0 = min(a[0], b[0]), min(a[1], b[1])
    w, h = abs(a[0] - b[0]), abs(a[1] - b[1])
    path = f"M{round(a[0]-x0,2)} {round(a[1]-y0,2)}L{round(b[0]-x0,2)} {round(b[1]-y0,2)}"
    pr = dict(fill=None, stroke=stroke, strokeWeight=sw, strokeCap="round")
    if op is not None: pr["opacity"] = op
    _k[0] += 1
    ref = f"n{_k[0]}"
    d = {"type": "vector", "x": round(x0, 2), "y": round(y0, 2), "path": path, "props": _conv(pr)}
    if w > 0.05: d["width"] = round(w, 2)
    if h > 0.05: d["height"] = round(h, 2)
    if p: d["parent"] = {"$ref": p}
    S.append({"command": "node.create", "as": ref, "params": d})
    return ref


def mark_shapes(R, fg="foreground", core="ring", under="background", dx=0.12, dy=-0.10, rin=0.44, cx=None, cy=None):
    """Logo A: kubus isometrik, inti bergeser sedikit ke kanan atas."""
    cx = R if cx is None else cx
    cy = R if cy is None else cy
    c = K3 * R
    T_, UR, LR, B, LL, UL, C = (cx, cy - R), (cx + c, cy - R / 2), (cx + c, cy + R / 2), (cx, cy + R), (cx - c, cy + R / 2), (cx - c, cy - R / 2), (cx, cy)
    sw = max(1.2, R * 0.075)
    sh = [dict(k="poly", pts=[T_, UR, C, UL], fill=fg, op=0.10),
          dict(k="poly", pts=[UL, C, B, LL], fill=fg, op=0.05),
          dict(k="poly", pts=[UR, LR, B, C], fill=fg, op=0.16),
          dict(k="poly", pts=[T_, UR, LR, B, LL, UL], stroke=fg, sw=sw),
          dict(k="seg", a=C, b=UL, stroke=fg, sw=sw * 0.75, op=0.6),
          dict(k="seg", a=C, b=UR, stroke=fg, sw=sw * 0.75, op=0.6),
          dict(k="seg", a=C, b=B, stroke=fg, sw=sw * 0.75, op=0.6)]
    ccx, ccy, r = cx + dx * R, cy + dy * R, rin * R
    q = K3 * r
    t, ur, lr, b, ll, ul, cc = (ccx, ccy - r), (ccx + q, ccy - r / 2), (ccx + q, ccy + r / 2), (ccx, ccy + r), (ccx - q, ccy + r / 2), (ccx - q, ccy - r / 2), (ccx, ccy)
    sh += [dict(k="poly", pts=[t, ur, lr, b, ll, ul], fill=under),
           dict(k="poly", pts=[t, ur, cc, ul], fill=core),
           dict(k="poly", pts=[ul, cc, b, ll], fill=core, op=0.55),
           dict(k="poly", pts=[ur, lr, b, cc], fill=core, op=0.8)]
    return sh


def slice_shapes(a, core="ring", dx=0.14, cx=None, cy=None, under="background"):
    """Alternatif B: lapisan tengah kubus bergeser."""
    cx = a if cx is None else cx
    cy = a if cy is None else cy
    w, t, h = K3 * a, a * 0.5, a / 3
    sh = []
    for j in range(3):
        cyj = cy - a * 0.5 + (2 - j) * h
        ox = dx * a if j == 1 else 0
        x = cx + ox
        faces = [([(x - w, cyj), (x, cyj + t), (x, cyj + t + h), (x - w, cyj + h)], 0.55),
                 ([(x + w, cyj), (x, cyj + t), (x, cyj + t + h), (x + w, cyj + h)], 0.8),
                 ([(x, cyj - t), (x + w, cyj), (x, cyj + t), (x - w, cyj)], 1.0)]
        for pts_, op_ in faces:
            sh.append(dict(k="poly", pts=pts_, fill=under))
            sh.append(dict(k="poly", pts=pts_, fill=core, op=op_, stroke=under, sw=1.2))
    return sh


def emit(p, shapes, name):
    xs = [pt[0] for s_ in shapes for pt in (s_.get("pts") or [s_["a"], s_["b"]])]
    ys = [pt[1] for s_ in shapes for pt in (s_.get("pts") or [s_["a"], s_["b"]])]
    g = frame(p, 0, 0, 1, 1, None, name=name, clip=False)
    for s_ in shapes:
        if s_["k"] == "poly": poly(g, s_["pts"], s_.get("fill"), s_.get("stroke"), s_.get("sw", 1.5), s_.get("op"))
        else: seg(g, s_["a"], s_["b"], s_["stroke"], s_["sw"], s_.get("op"))
    return g


def mark(p, x, y, R, name="logo/mark", **kw):
    g = frame(p, x, y, 2 * R, 2 * R, None, name=name, clip=False)
    for s_ in mark_shapes(R, **kw):
        if s_["k"] == "poly": poly(g, s_["pts"], s_.get("fill"), s_.get("stroke"), s_.get("sw", 1.5), s_.get("op"))
        else: seg(g, s_["a"], s_["b"], s_["stroke"], s_["sw"], s_.get("op"))
    return g


def mark_slice(p, x, y, a, name="logo/mark-b", **kw):
    g = frame(p, x, y, 2 * a, 2 * a, None, name=name, clip=False)
    for s_ in slice_shapes(a, **kw):
        poly(g, s_["pts"], s_.get("fill"), s_.get("stroke"), s_.get("sw", 1), s_.get("op"))
    return g


def wordmark(p, x, y, size, fill="foreground"):
    return T(p, "CORA", x, y, size=size, fill=fill, weight="SemiBold", ls="14%", name="logo/wordmark")


def lockup(p, x, y, R, fg="foreground", core="ring", under="background"):
    mark(p, x, y, R, fg=fg, core=core, under=under)
    wordmark(p, x + 2 * R + R * 0.45, y + R - R * 0.62, int(R * 1.05), fg)


def appicon(p, x, y, size, fill="panel", stroke="border"):
    g = frame(p, x, y, size, size, fill, r=max(3, int(size * 0.22)), stroke=stroke, name=f"app-icon/{size}", clip=False)
    R = size * 0.34
    mark(g, size / 2 - R, size / 2 - R, R, under=fill)
    return g


def sub(p, x, y, w, h, fill="background", light=False, r=12, stroke="border", name=None):
    g = frame(p, x, y, w, h, fill, r, name=name, stroke=stroke, clip=False)
    if light:
        S.append({"command": "variable.setMode", "params": {"ids": [{"$ref": g}], "collection": "CORA", "mode": "Light"}})
    return g


def sheet(name, gx, gy, h, title, subtitle):
    f = node("frame", None, gx, gy, W, h, name, fill="background", clip=True)
    mark(f, 64, 40, 14, under="background")
    T(f, title, 104, 40, size=20, weight="SemiBold")
    T(f, subtitle, 104, 68, size=12, fill="muted")
    return f

# ---------- ikon ----------
STATUS = {"starting": "idle", "idle": "idle", "working": "working", "waiting": "waiting",
          "limit": "limit", "error": "error", "unverified": "muted", "stopped": "muted"}


def SI(p, x, y, kind, s=14):
    """Ikon status §6: bentuk berbeda per status, tidak hanya warna."""
    col = STATUS[kind]
    g = frame(p, x, y, s, s, None, name=f"status/{kind}", clip=False)
    d = s - 6
    if kind == "idle":
        ring(g, 0, 0, s, col)
    elif kind == "starting":
        ring(g, 0, 0, s, col, op=0.35); arc(g, s / 2, s / 2, s / 2 - 1, -90, 90, col, 2)
    elif kind == "working":
        ring(g, 0, 0, s, col, op=0.35); arc(g, s / 2, s / 2, s / 2 - 1, -90, 270, col, 2)
    elif kind == "waiting":
        ring(g, 0, 0, s, col)
        T(g, "?", 0, max(0, s / 2 - 7), size=max(9, int(s * 0.7)), fill=col, w=s, align="center", weight="SemiBold")
    elif kind == "limit":
        ring(g, 0, 0, s, col)
        line(g, 3, 3, f"M0 {d}L{d} 0", d, d, col, 1.5)
    elif kind == "error":
        line(g, 2, 2, f"M0 0L{s-4} {s-4}M{s-4} 0L0 {s-4}", s - 4, s - 4, col, 1.8)
    elif kind == "unverified":
        ring(g, 0, 0, s, col, dashes=[2, 2])
    elif kind == "stopped":
        line(g, 2, s / 2, f"M0 0L{s-4} 0", s - 4, 0.01, col, 1.8)
    return g


def check(p, x, y, col="success", s=11):
    return line(p, x, y, f"M0 {s*0.5}L{s*0.36} {s*0.86}L{s} 0", s, s * 0.86, col, 1.6)


def warn(p, x, y, col="waiting", s=13):
    g = frame(p, x, y, s, s, None, clip=False)
    line(g, 0, 1, f"M{s/2} 0L{s} {s-2}L0 {s-2}Z", s, s - 2, col, 1.4)
    box(g, s / 2 - 0.7, 4, 1.4, 4, col)
    return g


def lock(p, x, y, col="muted"):
    g = frame(p, x, y, 11, 12, None, clip=False)
    box(g, 0, 5, 11, 7, None, 2, stroke=col, sw=1.4)
    line(g, 2, 0, "M0 5V3A3.5 3.5 0 0 1 7 3V5", 7, 5, col, 1.4)
    return g


def rail_icon(p, kind, cx, cy, col):
    g = frame(p, cx - 8, cy - 8, 16, 16, None, clip=False, name=f"icon/{kind}")
    if kind == "workspace":
        for i in range(4):
            box(g, (i % 2) * 9, (i // 2) * 9, 7, 7, None, 1.5, stroke=col, sw=1.4)
    elif kind == "tugas":
        for i in range(3):
            disc(g, 0, 1 + i * 6, 2.5, col)
            box(g, 5, 1.8 + i * 6, 11, 1.4, col, 0.7)
    elif kind == "aktivitas":
        for i, hh in enumerate([6, 10, 14]):
            box(g, i * 6, 15 - hh, 3.5, hh, col, 1)
    elif kind == "review":
        ring(g, 0, 0, 4.5, col, 1.4); ring(g, 0, 11.5, 4.5, col, 1.4); ring(g, 11.5, 2, 4.5, col, 1.4)
        line(g, 2.2, 4.5, "M0 0V7", 0.01, 7, col, 1.4)
        line(g, 4.5, 8.5, "M9 -3C9 3 3 2 0 3", 9, 6, col, 1.4)
    elif kind == "pengaturan":
        ring(g, 1, 1, 14, col, 1.4); ring(g, 5, 5, 6, col, 1.4)
    return g


def btn(p, x, y, w, label, kind="primary", h=28, name=None):
    fills = {"primary": ("foreground", "background"), "secondary": ("accent", "foreground"),
             "ghost": (None, "foreground"), "danger": ("error", "background")}
    f, tc = fills[kind]
    g = frame(p, x, y, w, h, f, 6, name=name or f"btn/{label}", stroke="border" if kind == "ghost" else None)
    T(g, label, 0, (h - 16) / 2, size=13, fill=tc, w=w, align="center", weight="Medium")
    return g


def chip(p, x, y, label, w=None, mono=False, fill="accent", tc="foreground"):
    w = w or int(len(label) * (7.2 if mono else 6.6) + 16)
    g = frame(p, x, y, w, 22, fill, 11, clip=False, stroke=None if fill else "border")
    T(g, label, 0, 4, size=11, fill=tc, w=w, align="center", mono=mono)
    return g


def label(p, s, x, y, w=None):
    return T(p, s, x, y, size=11, fill="muted", w=w, weight="Medium", ls="8%", caps=True)


# ---------- kerangka umum ----------
W, H = 1440, 900
RAIL = ["workspace", "tugas", "aktivitas", "review", "pengaturan"]
LABEL = {"workspace": "Workspace", "tugas": "Tugas", "aktivitas": "Aktivitas", "review": "Review", "pengaturan": "Pengaturan"}


def window(name, gx, gy, light=False):
    f = node("frame", None, gx, gy, W, H, name, fill="background", clip=True)
    if light:
        S.append({"command": "variable.setMode", "params": {"ids": [{"$ref": f}], "collection": "CORA", "mode": "Light"}})
    return f


def chrome(f, active, status_text="2 jalan · 1 limit", bar="Checkpoint terakhir 18:42 · a1b2c3d · belum di-push", bar_state="saved", theme="Dark", ver="GUI · Versi Full"):
    box(f, 0, 0, W, 36, "panel", name="Title bar")
    box(f, 0, 35, W, 1, "border")
    mark(f, 12, 10, 8, name="App mark", under="panel")
    T(f, "nama-app · repo", 40, 10, size=13, weight="Medium")
    chip(f, 156, 7, ver, int(len(ver) * 6.2 + 18), fill="accent", tc="muted")
    # ringkasan jalan/limit
    pill = frame(f, W - 330, 7, 150, 22, "accent", 11, clip=False, name="Ringkasan")
    SI(pill, 9, 4, "working", 14)
    T(pill, status_text, 28, 4, size=11, fill="muted")
    # tombol jendela
    line(f, W - 118, 17, "M0 0H10", 10, 0.01, "muted", 1.2)
    box(f, W - 78, 12, 10, 10, None, 1, stroke="muted", sw=1.2)
    line(f, W - 34, 12, "M0 0L10 10M10 0L0 10", 10, 10, "muted", 1.2)
    # rail
    box(f, 0, 36, 40, 840, "panel", name="App rail")
    box(f, 39, 36, 1, 840, "border")
    for i, k in enumerate(RAIL):
        cy = 64 + i * 40
        if k == active:
            box(f, 6, cy - 14, 28, 28, "accent", 6, name="Rail active")
            box(f, 0, cy - 8, 2, 16, "ring", 1)
        rail_icon(f, k, 20, cy, "foreground" if k == active else "muted")
    # status bar
    box(f, 0, 876, W, 24, "panel", name="Status bar")
    box(f, 0, 876, W, 1, "border")
    if bar_state == "saved":
        check(f, 12, 884, "success", 9)
        T(f, bar, 28, 881, size=11, fill="muted")
    else:
        T(f, bar, 12, 881, size=11, fill="muted")
    T(f, f"{theme} · Windows 11", W - 160, 881, size=11, fill="muted", w=148, align="right")


# ---------- 01/02 Workspace ----------
def workspace(name, gx, gy, light):
    f = window(name, gx, gy, light)
    chrome(f, "workspace", theme="Light" if light else "Dark")
    # sidebar kiri: roster
    box(f, 40, 36, 280, 840, "panel", name="Left sidebar")
    box(f, 319, 36, 1, 840, "border")
    label(f, "Roster", 56, 52)
    agents = [
        ("lead", "Lead", "working", "Bekerja", "Koordinasi · planning", "T-013", "12 mnt", "main · 9f0e21", False, 92),
        ("backend", "Coder", "limit", "Limit", "API dan database", "T-014", "", "wip/backend/T-014 · a1b2c3d", True, 114),
        ("tester", "Tester", "idle", "Idle", "Tes dan reproduksi bug", "T-015", "", "agent/tester/T-015 · e72b1c", True, 92),
    ]
    y = 78
    for i, (n, role, s, lab, focus, task, dur, br, ck, hgt) in enumerate(agents):
        card = frame(f, 48, y, 264, hgt, "accent" if i == 0 else None, 10, clip=False, name=f"Agent/{n}",
                     stroke="ring" if i == 0 else None, sw=1)
        SI(card, 12, 13, s, 14)
        T(card, n, 34, 10, size=14, weight="Medium")
        T(card, role, 184, 11, size=12, fill="muted", w=68, align="right")
        T(card, focus, 34, 32, size=12, fill="muted")
        T(card, f"{task} · {lab}" + (f" · {dur}" if dur else ""), 34, 52, size=12, fill=STATUS[s] if s != "idle" else "idle")
        T(card, br, 34, 72, size=11, fill="muted", mono=True)
        if ck: check(card, 238, 74, "success", 9)
        if n == "backend":
            warn(card, 12, 94, "waiting", 12)
            T(card, "Di luar owns: web/app.css", 30, 93, size=11, fill="waiting")
        y += hgt + 8
    btn(f, 48, y + 6, 264, "+ Agent", "ghost", 30)
    # area tengah: tab row
    box(f, 320, 36, 770, 32, "panel", name="Tab row")
    box(f, 320, 67, 770, 1, "border")
    tabs = [("lead", "working"), ("backend", "limit"), ("tester", "idle")]
    for i, (n, s) in enumerate(tabs):
        x = 332 + i * 120
        if i == 0: box(f, x - 8, 36, 116, 32, "background", name="Tab active")
        SI(f, x, 45, s, 14)
        T(f, n, x + 20, 44, size=13, weight="Medium" if i == 0 else None, fill="foreground" if i == 0 else "muted")
    T(f, "+", 696, 43, size=16, fill="muted")
    box(f, 320, 67, 470, 2, "ring", name="Focus ring")
    # panel Lead
    T(f, "lead", 336, 80, size=13, weight="Medium")
    T(f, "· T-013 Rencana modul auth", 372, 80, size=12, fill="muted")
    btn(f, 606, 76, 70, "Perbesar", "ghost", 24)
    btn(f, 684, 76, 98, "Checkpoint", "ghost", 24)
    term = [
        ("> lanjutkan project nama-app", "foreground"),
        ("membaca vault: overview, decisions, handoffs", "muted"),
        ("git: main 9f0e21 · 3 branch agent", "muted"),
        ("", "muted"),
        ("rencana", "foreground"),
        ("  T-013 Rencana modul auth       lead", "muted"),
        ("  T-014 API login                backend", "muted"),
        ("  T-015 Tes login                tester", "muted"),
        ("", "muted"),
        ("menugaskan T-014 ke backend...", "working"),
    ]
    for i, (s, c) in enumerate(term):
        if s: T(f, s, 336, 112 + i * 19, size=11, fill=c, mono=True)
    T(f, "Contoh isi terminal opencode", 336, 790, size=10, fill="muted", op=0.7)
    cmd = frame(f, 334, 812, 442, 36, "accent", 6, clip=False, name="Command box")
    T(cmd, "Perintah ke Lead...", 14, 10, size=13, fill="muted")
    btn(cmd, 366, 6, 66, "Kirim ↵", "primary", 24)
    # pembagi
    box(f, 790, 68, 1, 784, "divider", name="Split vertical")
    # panel backend
    box(f, 791, 68, 299, 392, None)
    SI(f, 806, 80, "limit", 14)
    T(f, "backend", 826, 79, size=13, weight="Medium")
    T(f, "· Limit · T-014", 886, 80, size=12, fill="limit")
    ban = frame(f, 805, 108, 271, 150, "panel", 8, stroke="success", sw=1, clip=False, name="Banner tersimpan")
    check(ban, 14, 15, "success", 12)
    T(ban, "Tersimpan a1b2c3d", 34, 11, size=13, weight="Medium", fill="success")
    T(ban, "Handoff T-014 siap. Saran Lead: alihkan ke tester, yang tidak punya tugas aktif.", 14, 36, size=12, fill="muted", w=245)
    btn(ban, 14, 84, 130, "Alihkan ke tester", "primary", 28)
    btn(ban, 152, 84, 105, "Pilih sendiri", "secondary", 28)
    T(ban, "Tunggu pemulihan", 14, 124, size=12, fill="ring", weight="Medium")
    T(ban, "Lihat diff", 170, 124, size=12, fill="ring", weight="Medium")
    for i, (s_, c) in enumerate([("rate limit terdeteksi", "limit"), ("snapshot wip: a1b2c3d", "muted"), ("handoff: T-014.md", "muted")]):
        T(f, s_, 806, 276 + i * 18, size=11, fill=c, mono=True)
    box(f, 791, 460, 299, 1, "divider", name="Split horizontal")
    # panel tester
    SI(f, 806, 474, "idle", 14)
    T(f, "tester", 826, 473, size=13, weight="Medium")
    T(f, "· Idle · T-015", 876, 474, size=12, fill="muted")
    lk = frame(f, 986, 470, 90, 22, "accent", 11, clip=False)
    lock(lk, 10, 5); T(lk, "Pantau", 26, 4, size=11, fill="muted")
    T(f, "(menunggu tugas)", 806, 506, size=11, fill="muted", mono=True)
    btn(f, 805, 808, 120, "Ambil alih", "secondary", 28)
    T(f, "Input terkunci", 935, 815, size=11, fill="muted")
    # sidebar kanan
    box(f, 1090, 36, 350, 840, "panel", name="Right sidebar")
    box(f, 1090, 36, 1, 840, "border")
    for i, (n, x) in enumerate([("Tugas", 1106), ("Checkpoint", 1160), ("Git", 1254), ("Vault", 1300), ("Pesan", 1356)]):
        T(f, n, x, 46, size=12, fill="foreground" if i == 0 else "muted", weight="Medium" if i == 0 else None)
    box(f, 1106, 68, 36, 2, "ring")
    box(f, 1090, 71, 350, 1, "border")
    groups = [("Terhambat", [("limit", "T-014 · API login", "backend · limit, menunggu pilihan")]),
              ("Dikerjakan", [("working", "T-013 · Rencana modul auth", "lead · 12 mnt")]),
              ("Ditugaskan", [("idle", "T-015 · Tes login", "tester · menunggu T-014")])]
    y = 86
    for gname, items in groups:
        label(f, gname, 1106, y); y += 20
        for s, a, b in items:
            c = frame(f, 1102, y, 326, 62, "background", 10, clip=False, name="Task card", stroke="border")
            SI(c, 14, 14, s, 14)
            T(c, a, 36, 11, size=13, weight="Medium")
            T(c, b, 36, 35, size=12, fill="muted")
            y += 70
        y += 8
    return f


# ---------- 03 Tugas ----------
def tugas(gx, gy):
    f = window("03-tugas-dark", gx, gy)
    chrome(f, "tugas")
    T(f, "Tugas", 64, 56, size=20, weight="SemiBold")
    T(f, "nama-app · 8 tugas · 1 terhambat", 64, 84, size=12, fill="muted")
    T(f, "MVP memakai empat status: Antre, Dikerjakan, Terhambat, Selesai. Ditugaskan dan Review hanya di versi Full.", 64, 100, size=11, fill="muted")
    for i, (lab, on) in enumerate([("Semua", True), ("backend", False), ("tester", False), ("lead", False)]):
        chip(f, 700 + i * 86, 60, lab, 78, fill="accent" if on else None, tc="foreground" if on else "muted")
    btn(f, W - 140, 56, 108, "+ Tugas", "primary", 30)
    cols = [("Antre", "idle", [("T-016", "Refresh token", "backend", "idle", ""), ("T-017", "Dokumentasi API", "docs", "idle", "")]),
            ("Ditugaskan", "idle", [("T-015", "Tes login", "tester", "idle", "")]),
            ("Dikerjakan", "working", [("T-013", "Rencana modul auth", "lead", "working", "")]),
            ("Terhambat", "limit", [("T-014", "API login", "backend", "limit", "wip/backend/T-014")]),
            ("Review", "waiting", [("T-012", "Skema tabel users", "backend", "waiting", "agent/backend/T-012")]),
            ("Selesai", "success", [("T-011", "Setup repo dan worktree", "lead", "idle", ""), ("T-010", "Struktur vault", "lead", "idle", "")])]
    cw, gap = 210, 12
    for i, (cn, cs, cards) in enumerate(cols):
        x = 64 + i * (cw + gap)
        col = frame(f, x, 124, cw, 730, "panel", 10, clip=False, name=f"Kolom/{cn}", stroke="border")
        T(col, cn, 14, 12, size=13, weight="Medium")
        chip(col, cw - 38, 10, str(len(cards)), 26, fill="accent", tc="muted")
        if cn in ("Ditugaskan", "Review"): chip(col, 14 + len(cn) * 8 + 8, 10, "Full", 40, fill="accent", tc="muted")
        for j, (tid, title, who, st, br) in enumerate(cards):
            c = frame(col, 10, 44 + j * 112, cw - 20, 100, "background", 8, clip=False, name="Task card", stroke="border")
            T(c, tid, 12, 10, size=11, fill="muted", mono=True)
            if cn == "Selesai": check(c, cw - 20 - 24, 11, "success", 11)
            else: SI(c, cw - 20 - 26, 10, st, 12)
            T(c, title, 12, 30, size=13, weight="Medium", w=cw - 44)
            T(c, who, 12, 62, size=11, fill="muted")
            if br: T(c, br, 12, 78, size=10, fill="muted", mono=True, w=cw - 44, op=0.8)
        if cn == "Terhambat":
            T(col, "Limit. Menunggu pilihan penerima.", 14, 160, size=11, fill="limit", w=cw - 28)
    return f


# ---------- 04 Aktivitas ----------
def aktivitas(gx, gy):
    f = window("04-aktivitas-dark", gx, gy)
    chrome(f, "aktivitas")
    T(f, "Aktivitas", 64, 56, size=20, weight="SemiBold")
    T(f, "Hari ini · 26 November 2026", 64, 84, size=12, fill="muted")
    kp = [("Agent aktif", "2 / 3", "working"), ("Limit hari ini", "1", "limit"), ("Checkpoint", "7", "idle"), ("Belum di-push", "2 commit", "waiting")]
    for i, (a, b, s) in enumerate(kp):
        c = frame(f, 64 + i * 332, 120, 316, 92, "panel", 10, clip=False, stroke="border", name="KPI")
        label(c, a, 16, 14); SI(c, 316 - 30, 14, s, 14)
        T(c, b, 16, 38, size=28, weight="SemiBold")
    # waktu kerja
    p1 = frame(f, 64, 232, 640, 330, "panel", 10, clip=False, stroke="border", name="Waktu kerja")
    T(p1, "Waktu kerja per agent", 16, 14, size=14, weight="Medium")
    T(p1, "jam, hari ini", 16, 36, size=12, fill="muted")
    data = [("lead", 4.5, "working"), ("backend", 3.0, "limit"), ("tester", 1.5, "idle")]
    for i, (n, v, s) in enumerate(data):
        y = 84 + i * 72
        SI(p1, 16, y + 6, s, 14)
        T(p1, n, 40, y + 5, size=13)
        box(p1, 120, y, 440, 28, "accent", 6)
        box(p1, 120, y, int(440 * v / 6), 28, STATUS[s] if s != "idle" else "idle", 6)
        T(p1, f"{v:.1f} j", 570, y + 6, size=13, weight="Medium", w=56, align="right")
    for i in range(7):
        box(p1, 120 + int(440 * i / 6), 300, 1, 6, "divider")
    T(p1, "0", 116, 306, size=10, fill="muted"); T(p1, "6", 556, 306, size=10, fill="muted")
    # catatan sumber data
    note = frame(f, 64, 582, 640, 62, "background", 8, clip=False, stroke="border")
    line(note, 14, 18, "M0 0L8 0", 8, 0.01, "muted", 1.4)
    T(note, "Angka penggunaan token tampil hanya bila sumbernya tersedia. Waktu kerja dihitung dari status agent.", 32, 12, size=12, fill="muted", w=590)
    # riwayat limit
    p2 = frame(f, 724, 232, 652, 412, "panel", 10, clip=False, stroke="border", name="Riwayat limit")
    T(p2, "Riwayat limit", 16, 14, size=14, weight="Medium")
    heads = [("Waktu", 16), ("Agent", 90), ("Tugas", 190), ("Checkpoint", 280), ("Pulih", 410)]
    for h_, x in heads: label(p2, h_, x, 52)
    box(p2, 16, 74, 620, 1, "border")
    rows = [("18:40", "backend", "limit", "T-014", "a1b2c3d", "tunggu"), ("26/11 09:12", "tester", "limit", "T-009", "5d11a90", "21:00"), ("25/11 16:05", "backend", "limit", "T-007", "c0ffee1", "pulih")]
    for i, (w_, a, s, tk, ck, rec) in enumerate(rows):
        y = 88 + i * 52
        T(p2, w_, 16, y + 6, size=12, fill="muted")
        SI(p2, 90, y + 6, s, 14); T(p2, a, 110, y + 6, size=13)
        T(p2, tk, 190, y + 6, size=12, mono=True)
        check(p2, 280, y + 8, "success", 10); T(p2, ck, 296, y + 6, size=12, mono=True)
        T(p2, rec, 410, y + 6, size=12, fill="success" if rec == "pulih" else "limit")
        box(p2, 16, y + 38, 620, 1, "border")
    T(p2, "Pulih: coba lagi hanya bila waktu reset diketahui.", 16, 372, size=11, fill="muted")
    # status agent
    p3 = frame(f, 64, 664, 1312, 190, "panel", 10, clip=False, stroke="border", name="Status agent")
    T(p3, "Status agent saat ini", 16, 14, size=14, weight="Medium")
    for i, (n, s, lab, d) in enumerate([("lead", "working", "Bekerja", "T-013 · 12 mnt"), ("backend", "limit", "Limit", "T-014 · tersimpan a1b2c3d"), ("tester", "idle", "Idle", "T-015 · menunggu")]):
        x = 16 + i * 432
        c = frame(p3, x, 52, 416, 112, "background", 8, clip=False, stroke="border")
        SI(c, 16, 16, s, 18); T(c, n, 44, 15, size=15, weight="Medium")
        T(c, lab, 44, 40, size=13, fill=STATUS[s] if s != "idle" else "idle", weight="Medium")
        T(c, d, 16, 72, size=12, fill="muted")
    return f


# ---------- 05 Review ----------
def review(gx, gy):
    f = window("05-review-dark", gx, gy)
    chrome(f, "review")
    box(f, 40, 36, 300, 840, "panel", name="Branch list")
    box(f, 339, 36, 1, 840, "border")
    label(f, "Branch agent", 56, 52)
    br = [("backend", "agent/backend/T-012", "+86 −14", "waiting"), ("backend", "wip/backend/T-014", "+212 −9", "limit"), ("tester", "agent/tester/T-015", "+48 −0", "idle")]
    for i, (a, b, d, s) in enumerate(br):
        c = frame(f, 48, 76 + i * 92, 284, 82, "accent" if i == 0 else None, 10, clip=False, stroke="ring" if i == 0 else None)
        SI(c, 12, 13, s, 14); T(c, a, 34, 10, size=14, weight="Medium")
        T(c, b, 34, 34, size=11, mono=True, fill="muted"); T(c, d, 34, 56, size=12, fill="muted")
    # diff
    T(f, "agent/backend/T-012", 364, 52, size=16, weight="SemiBold", mono=False)
    T(f, "Skema tabel users · 3 berkas · +86 −14", 364, 80, size=12, fill="muted")
    files = [("src/db/schema.rs", "+54 −6"), ("src/db/migrations/0002_users.sql", "+28 −0"), ("src/api/users.rs", "+4 −8")]
    cx = 364
    for i, (n, d) in enumerate(files):
        wch = int(len(n) * 7.4 + 20)
        chip(f, cx, 112, n, wch, mono=True, fill="accent" if i == 0 else None, tc="foreground" if i == 0 else "muted")
        cx += wch + 8
    d = frame(f, 364, 150, 710, 560, "panel", 10, clip=True, stroke="border", name="Diff")
    lines = [(" ", "pub struct User {", None), (" ", "    pub id: Uuid,", None), ("−", "    pub email: String,", "error"), ("+", "    pub email: Email,", "success"),
             ("+", "    pub password_hash: String,", "success"), ("+", "    pub created_at: DateTime<Utc>,", "success"), (" ", "}", None), (" ", "", None),
             ("+", "impl User {", "success"), ("+", "    pub fn verify(&self, pw: &str) -> bool {", "success"), ("+", "        argon2::verify(&self.password_hash, pw)", "success"),
             ("+", "    }", "success"), ("+", "}", "success")]
    for i, (sg, tx, c) in enumerate(lines):
        y = 12 + i * 24
        if c: box(d, 0, y - 2, 710, 24, c, 0, op=0.14)
        T(d, str(i + 12), 12, y + 2, size=11, fill="muted", mono=True, w=24, align="right")
        T(d, sg, 46, y + 1, size=13, fill=c or "muted", mono=True, weight="SemiBold")
        T(d, tx, 70, y + 2, size=12, mono=True)
    # panel kanan: hasil reviewer
    box(f, 1090, 36, 350, 840, "panel", name="Right sidebar")
    box(f, 1090, 36, 1, 840, "border")
    label(f, "Hasil reviewer", 1106, 52)
    rv = frame(f, 1102, 76, 326, 220, "background", 10, clip=False, stroke="border")
    items = [("success", "Konsisten dengan keputusan di vault"), ("success", "Tes migrasi lulus"), ("waiting", "email diubah ke tipe Email: cek pemakai lama"), ("success", "Tidak ada secret terdeteksi")]
    for i, (s, tx) in enumerate(items):
        y = 16 + i * 46
        if s == "success": check(rv, 14, y + 3, "success", 11)
        else: warn(rv, 13, y + 1, "waiting", 13)
        T(rv, tx, 36, y, size=12, w=270, fill="foreground")
    label(f, "Persetujuan", 1106, 316)
    btn(f, 1102, 340, 326, "Setujui merge ke main", "primary", 36)
    btn(f, 1102, 384, 326, "Minta perubahan", "secondary", 36)
    T(f, "Merge ke main selalu meminta persetujuan Anda dan tidak bisa dilakukan otomatis.", 1102, 432, size=11, fill="muted", w=326)
    return f


# ---------- 06 Wizard agent ----------
def wizard(gx, gy):
    f = window("06-wizard-agent-dark", gx, gy)
    chrome(f, "workspace")
    box(f, 40, 36, W - 40, 840, "background")
    veil = box(f, 0, 36, W, 840, "background", op=0.72, name="Overlay")
    m = frame(f, 340, 90, 760, 720, "panel", 12, clip=False, stroke="border", name="Dialog wizard")
    T(m, "Tambah agent", 32, 26, size=18, weight="SemiBold")
    T(m, "Langkah 3 dari 7", 32, 54, size=12, fill="muted")
    steps = ["Nama", "Role", "Fokus", "Model", "Skills", "Login", "Ringkasan"]
    for i, s in enumerate(steps):
        x = 32 + i * 100
        st = "idle" if i > 2 else None
        if i < 2:
            disc(m, x, 92, 18, "success"); check(m, x + 4, 97, "background", 10)
        elif i == 2:
            disc(m, x, 92, 18, "ring"); T(m, "3", x, 94, size=11, fill="background", w=18, align="center", weight="SemiBold")
        else:
            ring(m, x, 92, 18, "muted", 1.2); T(m, str(i + 1), x, 94, size=11, fill="muted", w=18, align="center")
        T(m, s, x + 24, 94, size=12, fill="foreground" if i == 2 else "muted", weight="Medium" if i == 2 else None)
    box(m, 32, 128, 696, 1, "border")
    T(m, "Fokus dan area kepemilikan", 32, 152, size=15, weight="Medium")
    T(m, "Fokus dibaca Lead saat membagi tugas. Area owns dipakai untuk mendeteksi perubahan di luar tanggung jawab agent.", 32, 176, size=12, fill="muted", w=640)
    # field fokus
    T(m, "Fokus", 32, 226, size=12, weight="Medium")
    fx = frame(m, 32, 248, 696, 40, "background", 6, clip=False, stroke="border")
    T(fx, "API dan database", 14, 11, size=13)
    T(m, "Satu kalimat singkat. Tampil di kartu agent.", 32, 294, size=11, fill="muted")
    # field owns
    T(m, "Area owns (pola path)", 32, 330, size=12, weight="Medium")
    ox = frame(m, 32, 352, 696, 92, "background", 6, clip=False, stroke="ring", sw=2)
    chip(ox, 12, 12, "src/api/**", mono=True); chip(ox, 118, 12, "src/db/**", mono=True); chip(ox, 214, 12, "migrations/**", mono=True)
    T(ox, "Tambah pola, tekan Enter", 12, 58, size=12, fill="muted")
    T(m, "Pelanggaran owns hanya dideteksi dan ditandai, tidak dicegah.", 32, 450, size=11, fill="muted")
    # contoh pratinjau kartu
    label(m, "Pratinjau kartu agent", 32, 492)
    pc = frame(m, 32, 514, 300, 92, "accent", 10, clip=False, stroke="border")
    SI(pc, 12, 13, "idle", 14); T(pc, "backend", 34, 10, size=14, weight="Medium"); T(pc, "Coder", 220, 11, size=12, fill="muted", w=68, align="right")
    T(pc, "API dan database", 34, 32, size=12, fill="muted"); T(pc, "Belum ada tugas · Idle", 34, 52, size=12, fill="idle")
    # tombol
    box(m, 32, 640, 696, 1, "border")
    btn(m, 32, 662, 90, "Batal", "ghost", 36)
    btn(m, 540, 662, 90, "Kembali", "secondary", 36)
    btn(m, 638, 662, 90, "Lanjut", "primary", 36)
    return f


# ---------- 07 Pengaturan ----------
def pengaturan(gx, gy):
    f = window("07-pengaturan-dark", gx, gy)
    chrome(f, "pengaturan")
    box(f, 40, 36, 260, 840, "panel", name="Left sidebar")
    box(f, 299, 36, 1, 840, "border")
    label(f, "Pengaturan", 56, 52)
    for i, g in enumerate(["Workspace", "Agent", "Git", "Vault", "Tampilan", "Keamanan"]):
        on = g == "Tampilan"
        if on: box(f, 48, 76 + i * 38, 244, 32, "accent", 8)
        T(f, g, 64, 84 + i * 38, size=13, fill="foreground" if on else "muted", weight="Medium" if on else None)
    T(f, "Tampilan", 340, 56, size=20, weight="SemiBold")
    T(f, "Tema, ukuran, dan gerak. Berlaku untuk semua workspace.", 340, 86, size=12, fill="muted")
    label(f, "Tema", 340, 132)
    for i, (n, on) in enumerate([("Dark", True), ("Light", False), ("Ikuti sistem", False)]):
        c = frame(f, 340 + i * 220, 156, 204, 120, "panel", 10, clip=False, stroke="ring" if on else "border", sw=2 if on else 1)
        pv = frame(c, 12, 12, 180, 64, "background" if i != 1 else "foreground", 6, stroke="border")
        box(pv, 0, 0, 40, 64, "panel" if i != 1 else "accent")
        box(pv, 52, 12, 100, 6, "muted", 3, op=0.6); box(pv, 52, 26, 70, 6, "muted", 3, op=0.4)
        T(c, n, 14, 90, size=13, weight="Medium")
        if on: check(c, 204 - 28, 94, "ring", 12)
    label(f, "Teks", 340, 312)
    T(f, "Ukuran font terminal", 340, 340, size=13)
    for i, v in enumerate(["12", "13", "14", "16"]):
        chip(f, 700 + i * 56, 336, v, 48, fill="accent" if v == "13" else None, tc="foreground" if v == "13" else "muted")
    label(f, "Gerak", 340, 396)
    for i, (n, d, on) in enumerate([("Hemat gerak", "Ikon status berhenti berputar, bentuknya tetap berbeda.", True), ("Animasi panel", "Transisi 150 ms saat pindah fokus.", False)]):
        y = 424 + i * 72
        T(f, n, 340, y, size=13, weight="Medium"); T(f, d, 340, y + 22, size=12, fill="muted")
        tg = frame(f, 1000, y + 2, 40, 22, "ring" if on else "accent", 11, clip=False)
        disc(tg, 20 if on else 2, 2, 18, "background" if on else "muted")
        T(f, "Aktif" if on else "Mati", 1052, y + 4, size=12, fill="muted")
    label(f, "Pintasan", 340, 584)
    T(f, "Tombol awalan TUI", 340, 612, size=13)
    for i, k in enumerate(["Ctrl", "G"]):
        c = frame(f, 700 + i * 58, 606, 50, 30, "accent", 6, stroke="border", clip=False)
        T(c, k, 0, 6, size=13, w=50, align="center", mono=True)
    T(f, "Uji bentrok dengan opencode dan Windows Terminal sebelum dikunci (M1).", 340, 646, size=11, fill="muted")
    btn(f, 340, 790, 120, "Simpan", "primary", 32)
    btn(f, 472, 790, 90, "Batal", "ghost", 32)
    return f


# ---------- 08 Status dan dialog ----------
def status(gx, gy):
    f = window("08-status-dan-dialog-dark", gx, gy)
    chrome(f, "workspace", ver="MVP dan Full")
    T(f, "Status agent dan pesan simpan", 64, 52, size=20, weight="SemiBold")
    T(f, "Setiap status punya bentuk, label teks, dan padanan TUI. Warna hanya penguat.", 64, 82, size=12, fill="muted")
    lg = frame(f, 64, 116, 560, 740, "panel", 10, clip=False, stroke="border", name="Legenda status")
    for i, h_ in enumerate([("Status", 16), ("GUI", 190), ("TUI", 400), ("Versi", 480)]): label(lg, h_[0], h_[1], 16)
    box(lg, 16, 40, 528, 1, "border")
    rows = [("starting", "Memulai", "cincin berputar abu", "…"), ("idle", "Idle", "titik kosong", "○"), ("working", "Bekerja", "cincin berputar", "◐"),
            ("waiting", "Menunggu Anda", "tanda tanya", "?"), ("limit", "Limit", "lingkaran tercoret", "⊘"), ("error", "Error", "silang", "✕"),
            ("unverified", "Tak terverifikasi", "cincin putus-putus", "◌"), ("stopped", "Berhenti", "garis", "–")]
    for i, (k, n, d, g) in enumerate(rows):
        y = 56 + i * 84
        SI(lg, 16, y + 12, k, 24)
        T(lg, n, 52, y + 8, size=14, weight="Medium")
        T(lg, STATUS[k], 52, y + 30, size=11, fill="muted", mono=True)
        T(lg, d, 190, y + 14, size=12, fill="muted")
        T(lg, g, 400, y + 10, size=18, mono=True, fill=STATUS[k])
        T(lg, "Full" if k == "waiting" else "MVP", 480, y + 14, size=12, fill="muted")
        box(lg, 16, y + 66, 528, 1, "border")
    # pesan simpan
    ms = frame(f, 648, 116, 728, 420, "panel", 10, clip=False, stroke="border", name="Pesan simpan")
    T(ms, "Pesan per keadaan", 16, 14, size=14, weight="Medium")
    msgs = [("limit", "backend kena limit. Menyimpan progres...", None, "muted"),
            ("success", "Tersimpan a1b2c3d. Menulis handoff...", "Lihat diff", "success"),
            ("success", "Handoff T-014 siap. Saran Lead: tester.", "Pilih penerima", "success"),
            ("error", "Progres BELUM tersimpan: git menolak commit.", "Coba lagi", "error"),
            ("waiting", "1 berkas tidak disertakan karena diduga secret.", "Lihat daftar", "waiting"),
            ("waiting", "Commit a1b2c3d tersimpan, handoff gagal ditulis.", "Coba lagi", "waiting"),
            ("waiting", "Tersimpan lokal a1b2c3d, belum di-push.", "Coba lagi", "waiting")]
    for i, (k, tx, act, c) in enumerate(msgs):
        y = 50 + i * 52
        r = frame(ms, 16, y, 696, 44, "background", 8, clip=False, stroke=c if c in ("error",) else "border")
        if k == "success": check(r, 14, 17, "success", 12)
        elif k == "waiting": warn(r, 13, 15, "waiting", 14)
        elif k == "error": SI(r, 13, 15, "error", 14)
        else: SI(r, 13, 15, "working", 14)
        T(r, tx, 38, 13, size=13)
        if act: btn(r, 572, 8, 112, act, "secondary", 28)
    # dialog persetujuan
    dg = frame(f, 648, 556, 728, 300, "panel", 12, clip=False, stroke="border", name="Dialog persetujuan")
    T(dg, "Setujui merge ke main?", 24, 20, size=16, weight="SemiBold")
    rows2 = [("Aksi", "Merge agent/backend/T-012 ke main"), ("Peminta", "lead, atas perintah Anda"), ("Akibat", "main maju 3 commit. Dapat dibatalkan dengan revert.")]
    for i, (a, b) in enumerate(rows2):
        y = 62 + i * 34
        label(dg, a, 24, y + 2); T(dg, b, 120, y, size=13)
    box(dg, 24, 176, 680, 1, "border")
    btn(dg, 24, 198, 130, "Tolak", "secondary", 40)
    box(dg, 22, 196, 134, 44, None, 8, stroke="ring", sw=2, name="Fokus awal pada Tolak")
    btn(dg, 174, 198, 130, "Setujui merge", "primary", 40)
    T(dg, "Fokus awal pada Tolak agar Enter tidak menyetujui tanpa sengaja.", 24, 256, size=11, fill="muted")
    return f


# ---------- 09 TUI MVP ----------
def tui(gx, gy):
    f = window("09-tui-mvp-dark", gx, gy)
    T(f, "TUI MVP (ratatui)", 64, 40, size=20, weight="SemiBold")
    chip(f, 260, 43, "Versi MVP", 72, fill="accent", tc="muted")
    T(f, "Satu warna teks per blok; di terminal asli ikon status berwarna sesuai token. Lebar 100 kolom ke atas.", 64, 70, size=12, fill="muted")
    term = frame(f, 64, 110, 1312, 440, "panel", 10, clip=True, stroke="border", name="Terminal")
    box(term, 0, 0, 1312, 28, "accent")
    T(term, "CORA · nama-app", 14, 6, size=12, fill="muted")
    def hd(t, w): 
        t = f"─ {t} "
        return t + "─" * (w - len(t))
    def pad(t, w): return (t + " " * w)[:w]
    LW, MW, RW = 21, 40, 34
    left = ["▶ ◐ lead", "  ⊘ backend", "  ○ tester"]
    mid = ["", " (terminal opencode)"]
    right_top = ["rate limit terdeteksi", "tersimpan a1b2c3d"]
    right_bot = ["", " (terminal opencode)"]
    rows = ["┌" + hd("AGENT", LW) + "┬" + hd("lead ◐ Bekerja", MW) + "┬" + hd("backend ⊘ Limit", RW) + "┐"]
    for r in range(11):
        l = pad(" " + left[r] if r < len(left) else "", LW)
        m = pad(" " + mid[r] if r < len(mid) and mid[r] else "", MW)
        if r == 5:
            rows.append("│" + l + "│" + m + "├" + hd("tester ○ Idle", RW) + "┤")
            continue
        if r < 5: rt = right_top[r] if r < len(right_top) else ""
        else: rt = right_bot[r - 6] if 0 <= r - 6 < len(right_bot) else ""
        rows.append("│" + l + "│" + m + "│" + pad(" " + rt if rt else "", RW) + "│")
    rows.append("└" + "─" * LW + "┴" + "─" * MW + "┴" + "─" * RW + "┘")
    rows.append(" ✓ backend tersimpan a1b2c3d · handoff T-014 ditulis")
    rows.append(" Ctrl+G lalu: 1-5 fokus  z perbesar  t tugas  c ckpt  q keluar")
    art = "\n".join(rows)
    T(term, art, 28, 48, size=15, mono=True, lh=24)
    T(f, "Fokus 1–5 · panah pindah · z perbesar · t tugas · c checkpoint · n notifikasi · q keluar dengan konfirmasi", 64, 570, size=12, fill="muted")
    T(f, "Tanpa truecolor: 16 warna terminal. Ikon dan label tetap membedakan status.", 64, 594, size=12, fill="muted")
    return f




# ---------- pustaka ikon umum (kisi 24, garis 1.5) ----------
def pl(g, pts, k, col, sw, closed=False):
    pts = [(a * k, b * k) for a, b in pts]
    if closed: return poly(g, pts, None, col, sw)
    xs = [a for a, b in pts]; ys = [b for a, b in pts]
    x0, y0 = min(xs), min(ys)
    path = "M" + "L".join(f"{round(a-x0,2)} {round(b-y0,2)}" for a, b in pts)
    pr = dict(fill=None, stroke=col, strokeWeight=sw, strokeCap="round", strokeJoin="round")
    _k[0] += 1
    ref = f"n{_k[0]}"
    d = {"type": "vector", "x": round(x0, 2), "y": round(y0, 2), "path": path, "props": _conv(pr)}
    if max(xs) - x0 > 0.05: d["width"] = round(max(xs) - x0, 2)
    if max(ys) - y0 > 0.05: d["height"] = round(max(ys) - y0, 2)
    if g: d["parent"] = {"$ref": g}
    S.append({"command": "node.create", "as": ref, "params": d})
    return ref


def icon(p, kind, x, y, s=24, col="foreground"):
    k = s / 24
    sw = 1.5 if s <= 24 else 1.5 * k
    g = frame(p, x, y, s, s, None, name=f"icon/{kind}", clip=False)
    L = lambda pts, closed=False: pl(g, pts, k, col, sw, closed)
    if kind == "plus": L([(12, 5), (12, 19)]); L([(5, 12), (19, 12)])
    elif kind == "close": L([(6, 6), (18, 18)]); L([(18, 6), (6, 18)])
    elif kind == "check": L([(5, 12.5), (10, 17.5), (19, 7)])
    elif kind == "warning":
        L([(12, 3.5), (21, 19.5), (3, 19.5)], True); L([(12, 10), (12, 14)]); L([(12, 16.6), (12, 16.8)])
    elif kind == "lock":
        box(g, 5 * k, 11 * k, 14 * k, 10 * k, None, 2 * k, stroke=col, sw=sw); L([(8, 11), (8, 8), (10, 5.5), (14, 5.5), (16, 8), (16, 11)])
    elif kind == "search": ring(g, 4 * k, 4 * k, 12 * k, col, sw); L([(14, 14), (20, 20)])
    elif kind == "send": L([(21, 3), (3, 11), (10.5, 13.5), (13, 21)], True); L([(10.5, 13.5), (21, 3)])
    elif kind == "expand": L([(14, 4), (20, 4), (20, 10)]); L([(10, 20), (4, 20), (4, 14)]); L([(20, 4), (14, 10)]); L([(4, 20), (10, 14)])
    elif kind == "terminal":
        box(g, 3 * k, 5 * k, 18 * k, 14 * k, None, 2 * k, stroke=col, sw=sw); L([(7, 10), (10, 12.5), (7, 15)]); L([(12, 15.5), (16.5, 15.5)])
    elif kind == "commit": ring(g, 8 * k, 8 * k, 8 * k, col, sw); L([(2, 12), (8, 12)]); L([(16, 12), (22, 12)])
    elif kind == "branch":
        ring(g, 5 * k, 3 * k, 5 * k, col, sw); ring(g, 5 * k, 16 * k, 5 * k, col, sw); ring(g, 15 * k, 6 * k, 5 * k, col, sw)
        L([(7.5, 8), (7.5, 16)]); L([(17.5, 11), (17.5, 12.5), (7.5, 14)])
    elif kind == "vault":
        box(g, 5 * k, 4 * k, 14 * k, 16 * k, None, 2 * k, stroke=col, sw=sw); L([(9, 4), (9, 20)]); L([(12, 8.5), (16, 8.5)])
    elif kind == "agent":
        ring(g, 8.5 * k, 4 * k, 7 * k, col, sw); L([(4.5, 20), (5.5, 16), (9, 14), (15, 14), (18.5, 16), (19.5, 20)])
    elif kind == "bell":
        L([(6, 17), (6, 11), (8, 6.5), (12, 5), (16, 6.5), (18, 11), (18, 17)]); L([(4.5, 17), (19.5, 17)]); L([(10, 20), (14, 20)])
    elif kind == "copy":
        box(g, 8 * k, 8 * k, 12 * k, 12 * k, None, 2 * k, stroke=col, sw=sw); L([(16, 8), (16, 5.5), (5.5, 5.5), (5.5, 16), (8, 16)])
    elif kind == "more":
        for cx_ in (5, 12, 19): disc(g, (cx_ - 1.6) * k, 10.4 * k, 3.2 * k, col)
    elif kind == "chevron": L([(6, 9.5), (12, 15.5), (18, 9.5)])
    elif kind == "retry": arc(g, 12 * k, 12 * k, 8 * k, -50, 290, col, sw); L([(17.5, 3.5), (19.5, 7.5), (15, 8.5)])
    elif kind == "skills": L([(12, 3), (14, 10), (21, 12), (14, 14), (12, 21), (10, 14), (3, 12), (10, 10)], True)
    elif kind == "clock": ring(g, 3 * k, 3 * k, 18 * k, col, sw); L([(12, 7), (12, 12), (16, 14)])
    return g


# ---------- 10 Brand ----------
def brand(gx, gy):
    f = sheet("10-brand-cora", gx, gy, 900, "CORA · Brand", "Logo, penggunaan, dan area aman")
    a = sub(f, 64, 112, 520, 560, "panel", name="Logo utama")
    mark(a, 110, 100, 150, under="panel")
    T(a, "Logo utama", 24, 440, size=15, weight="Medium")
    T(a, "Kubus isometrik dengan inti yang bergeser sedikit ke kanan atas. Kerangka luar melambangkan tim agent, inti melambangkan Lead. Pergeseran membuatnya terbaca sebagai gerak, bukan simbol diam.", 24, 466, size=12, fill="muted", w=470)
    d = sub(f, 608, 112, 376, 230, "panel", name="Lockup Dark")
    lockup(d, 40, 70, 44, under="panel"); T(d, "Lockup horizontal · Dark", 20, 190, size=11, fill="muted")
    l = sub(f, 1000, 112, 376, 230, "background", light=True, name="Lockup Light")
    lockup(l, 40, 70, 44, under="background"); T(l, "Lockup horizontal · Light", 20, 190, size=11, fill="muted")
    c = sub(f, 608, 362, 480, 160, "panel", name="Ikon aplikasi Dark")
    x = 24
    for sz in (96, 64, 48, 32, 16):
        appicon(c, x, 24 + (96 - sz) // 2, sz, fill="background"); T(c, str(sz), x, 130, size=11, fill="muted", w=sz, align="center"); x += sz + 28
    c2 = sub(f, 1100, 362, 276, 160, "panel", light=True, name="Ikon aplikasi Light")
    appicon(c2, 24, 24, 96, fill="background"); appicon(c2, 148, 48, 48, fill="background")
    T(c2, "96", 24, 130, size=11, fill="muted", w=96, align="center"); T(c2, "48", 148, 130, size=11, fill="muted", w=48, align="center")
    e = sub(f, 608, 542, 372, 130, "panel", name="Area aman")
    R = 34
    box(e, 28, 22, 2 * R + 2 * R, 2 * R + R, None, 0, stroke="muted", sw=1)
    mark(e, 28 + R, 22 + R / 2, R, under="panel")
    T(e, "Area aman", 200, 26, size=13, weight="Medium"); T(e, "Beri ruang kosong sebesar satu jari-jari kubus di semua sisi. Jangan letakkan teks atau garis di dalamnya.", 200, 50, size=11, fill="muted", w=160)
    u = sub(f, 996, 542, 380, 130, "panel", name="Penggunaan")
    mark(u, 20, 24, 28, fg="foreground", core="foreground", under="panel", name="logo/mark-mono")
    T(u, "Mono", 20, 90, size=11, fill="muted")
    T(u, "Ukuran minimum", 100, 20, size=13, weight="Medium")
    T(u, "Mark 16 px, lockup 96 px lebar. Jangan memutar kubus, memindah posisi inti, atau menambah bayangan.", 100, 44, size=11, fill="muted", w=262)
    b = sub(f, 64, 692, 640, 160, "panel", name="Alternatif B")
    mark_slice(b, 24, 26, 56, core="ring", under="panel")
    T(b, "Alternatif B · lapisan tengah bergeser", 150, 26, size=13, weight="Medium")
    T(b, "Cara membaca lain dari 'tengah bergeser': kubus tiga lapis, lapisan tengah digeser ke kanan. Lebih tegas sebagai gerak, tetapi di bawah 24 px detailnya cepat hilang. Belum dipilih.", 150, 52, size=11, fill="muted", w=470)
    v = sub(f, 720, 692, 656, 160, "panel", name="Variasi warna")
    for i, (lab, kw) in enumerate([("Penuh", dict(fg="foreground", core="ring")), ("Satu warna aksen", dict(fg="ring", core="ring")), ("Mono", dict(fg="foreground", core="foreground"))]):
        mark(v, 36 + i * 210, 24, 44, under="panel", **kw); T(v, lab, 36 + i * 210 - 20, 124, size=11, fill="muted", w=128, align="center")
    return f


# ---------- 11 Token ----------
def tokens_sheet(gx, gy):
    f = sheet("11-token-cora", gx, gy, 1510, "CORA · Token dan dasar visual", "Sumber nilai: variabel koleksi CORA (Dark dan Light). Semua layar memakai variabel ini.")
    p = sub(f, 64, 112, 720, 640, "panel", name="Warna")
    T(p, "Warna", 16, 14, size=14, weight="Medium")
    for lab, x in (("Token", 16), ("Dark", 200), ("Light", 340), ("Pakai", 480)): label(p, lab, x, 48)
    box(p, 16, 70, 688, 1, "border")
    for i, (n, (dk, lt)) in enumerate(tok.items()):
        y = 82 + i * 38
        T(p, n, 16, y + 7, size=12, mono=True)
        box(p, 200, y, 28, 28, dk, 6, stroke="border"); T(p, dk, 236, y + 7, size=11, mono=True, fill="muted")
        box(p, 340, y, 28, 28, lt, 6, stroke="border"); T(p, lt, 376, y + 7, size=11, mono=True, fill="muted")
        T(p, use.get(n, ""), 480, y + 7, size=12, fill="muted", w=210)
    q = sub(f, 808, 112, 568, 440, "panel", name="Tipografi")
    T(q, "Tipografi", 16, 14, size=14, weight="Medium")
    T(q, "Inter di mockup. Produksi: Geist, cadangan Segoe UI. Mono: Cascadia Code, cadangan Consolas.", 16, 36, size=11, fill="muted", w=530)
    rows = [("Aa 28", 28, "SemiBold", "28/34 · Angka KPI"), ("Judul layar", 20, "SemiBold", "20/26 · Judul layar"), ("Judul kartu", 16, "SemiBold", "16/22 · Dialog, panel"),
            ("Isi dan nama agent", 14, "Medium", "14/20 · Isi utama"), ("Baris padat dan tombol", 13, None, "13/18 · Daftar, tombol"), ("Path dan keterangan", 12, None, "12/16 · Keterangan"),
            ("LABEL KATEGORI", 11, "Medium", "11/14 · Kapital, +8%")]
    y = 72
    for sample, sz, wt, spec in rows:
        T(q, sample, 16, y, size=sz, weight=wt, fill="foreground")
        T(q, spec, 330, y + max(0, (sz - 12) // 2), size=11, fill="muted", w=222, align="right")
        y += sz + 22
    T(q, "git commit -m \"feat: checkpoint\"", 16, y + 4, size=13, mono=True); T(q, "13/20 · Terminal dan hash", 330, y + 6, size=11, fill="muted", w=222, align="right")
    r = sub(f, 808, 572, 568, 180, "panel", name="Jarak")
    T(r, "Jarak", 16, 14, size=14, weight="Medium"); T(r, "Kelipatan 4 px. Celah standar antar kartu 8, padding panel 16.", 16, 36, size=11, fill="muted")
    x = 16
    for v in (4, 8, 12, 16, 24, 32, 48):
        box(r, x, 74, v, v, "ring", 2, op=0.85); T(r, str(v), x, 74 + 52 + 8, size=11, fill="muted", w=max(v, 24), align="center"); x += max(v, 24) + 20
    t = sub(f, 64, 772, 720, 220, "panel", name="Radius")
    T(t, "Radius", 16, 14, size=14, weight="Medium")
    x = 16
    for rr, lab, use_ in ((4, "4", "Key cap"), (6, "6", "Tombol, input"), (8, "8", "Banner, kartu kecil"), (10, "10", "Kartu"), (12, "12", "Dialog"), (999, "Penuh", "Chip, badge")):
        box(t, x, 56, 84, 64, "accent", min(rr, 32), stroke="border"); T(t, lab, x, 130, size=12, weight="Medium", w=84, align="center"); T(t, use_, x, 150, size=11, fill="muted", w=84, align="center"); x += 112
    u = sub(f, 808, 772, 568, 220, "panel", name="Elevasi")
    T(u, "Elevasi", 16, 14, size=14, weight="Medium")
    for i, (lab, d_) in enumerate((("0 · Garis", "Kartu, panel"), ("1 · Halus", "Menu, tooltip"), ("2 · Melayang", "Dialog"))):
        bx = frame(u, 24 + i * 180, 60, 150, 80, "panel" if i == 0 else "accent", 10, clip=False, stroke="border")
        if i == 1: S[-1]["params"]["props"]["effects"] = [{"type": "dropShadow", "offset": [0, 2], "radius": 6, "color": "#00000040"}]
        if i == 2: S[-1]["params"]["props"]["effects"] = [{"type": "dropShadow", "offset": [0, 12], "radius": 28, "color": "#00000099"}]
        T(u, lab, 24 + i * 180, 156, size=12, weight="Medium"); T(u, d_, 24 + i * 180, 176, size=11, fill="muted")
    v = sub(f, 64, 1012, 720, 300, "panel", name="Garis dan fokus")
    T(v, "Garis dan fokus", 16, 14, size=14, weight="Medium")
    for i, (lab, tk, wd, d_) in enumerate((("border", "border", 1, "Garis tipis dekoratif: kartu, input"), ("divider", "divider", 1, "Pembagi panel, harus terlihat"), ("ring", "ring", 2, "Fokus keyboard, kolom aktif"))):
        y = 52 + i * 38
        box(v, 16, y + 8, 120, wd, tk); T(v, lab, 156, y, size=12, mono=True); T(v, d_, 260, y, size=12, fill="muted")
    T(v, "Cincin fokus 2 px, kontras ≥ 3:1 terhadap latar, tidak boleh dihilangkan.", 16, 160, size=11, fill="muted")
    w_ = sub(f, 808, 1012, 568, 300, "panel", name="Tata letak jendela")
    T(w_, "Tata letak jendela", 16, 14, size=14, weight="Medium"); T(w_, "Skala 0,25 dari 1440 × 900", 16, 36, size=11, fill="muted")
    ox, oy = 16, 64
    box(w_, ox, oy, 360, 9, "accent", 0, stroke="border")
    box(w_, ox, oy + 9, 10, 210, "accent", 0, stroke="border")
    box(w_, ox + 10, oy + 9, 70, 210, "panel", 0, stroke="border"); T(w_, "Kiri 280", ox + 16, oy + 18, size=10, fill="muted")
    box(w_, ox + 80, oy + 9, 192.5, 210, "background", 0, stroke="border"); T(w_, "Tengah (panel terminal)", ox + 90, oy + 18, size=10, fill="muted")
    box(w_, ox + 272.5, oy + 9, 87.5, 210, "panel", 0, stroke="border"); T(w_, "Kanan 350", ox + 280, oy + 18, size=10, fill="muted")
    box(w_, ox, oy + 219, 360, 6, "accent", 0, stroke="border")
    T(w_, "Title bar 36, rail 40, status bar 24 px.", 392, 70, size=11, fill="muted", w=160)
    T(w_, "Minimum jendela 1024 × 640. Sidebar kanan menutup otomatis di bawah 1310 px.", 392, 112, size=11, fill="muted", w=160)
    m = sub(f, 64, 1332, 1312, 150, "panel", name="Umpan balik dan gerak")
    T(m, "Umpan balik dan gerak", 16, 14, size=14, weight="Medium")
    items = [("< 100 ms", "Tanpa indikator"), ("Sampai 1 s", "Tombol nonaktif"), ("1–3 s", "Spinner"), ("> 3 s", "Sebut tahapnya"), ("150 ms", "Transisi panel"), ("Hemat gerak", "Tanpa animasi, bentuk ikon tetap")]
    for i, (a_, b_) in enumerate(items):
        T(m, a_, 16 + i * 214, 60, size=16, weight="SemiBold"); T(m, b_, 16 + i * 214, 88, size=12, fill="muted", w=190)
    return f


# ---------- 12 Komponen ----------
def agent_card(p, x, y, n, role, st, focus, task, br, selected=False, warn_=None, w=252, h=110):
    c = frame(p, x, y, w, h, "accent" if selected else "background", 10, clip=False, stroke="ring" if selected else "border", name=f"component/agent-card/{n}")
    SI(c, 12, 13, st, 14)
    T(c, n, 34, 10, size=14, weight="Medium"); T(c, role, w - 80, 11, size=12, fill="muted", w=68, align="right")
    T(c, focus, 34, 32, size=12, fill="muted"); T(c, task, 34, 52, size=12, fill=STATUS[st] if st != "idle" else "idle")
    T(c, br, 34, 72, size=11, fill="muted", mono=True)
    if warn_: warn(c, 12, 92, "waiting", 12); T(c, warn_, 30, 91, size=11, fill="waiting")
    return c


def components(gx, gy):
    f = sheet("12-komponen-cora", gx, gy, 1130, "CORA · Komponen", "Keadaan: default, hover, fokus, nonaktif. Satu tombol utama per alur; Batal tidak berwarna.")
    P = sub(f, 64, 112, 640, 270, "panel", name="Tombol")
    T(P, "Tombol", 16, 14, size=14, weight="Medium")
    for j, h_ in enumerate(("Default", "Hover", "Fokus", "Nonaktif")): label(P, h_, 120 + j * 128, 48)
    for i, (kd, lab) in enumerate((("primary", "Utama"), ("secondary", "Sekunder"), ("ghost", "Ghost"), ("danger", "Hapus"))):
        y = 76 + i * 46
        T(P, kd, 16, y + 7, size=12, mono=True, fill="muted")
        for j in range(4):
            x = 120 + j * 128
            b = btn(P, x, y, 112, lab, kd, 30)
            if j == 1: box(P, x, y, 112, 30, "foreground", 6, op=0.12)
            if j == 2: box(P, x - 3, y - 3, 118, 36, None, 8, stroke="ring", sw=2)
            if j == 3: box(P, x, y, 112, 30, "panel", 6, op=0.6)
    I = sub(f, 728, 112, 648, 270, "panel", name="Input")
    T(I, "Input", 16, 14, size=14, weight="Medium")
    for i, (lab, val, mode) in enumerate((("Nama agent", "backend", "default"), ("Fokus", "API dan database", "fokus"), ("Pola owns", "src/api/**", "error"), ("Model", "Tidak tersedia", "off"))):
        x, y = 16 + (i % 2) * 316, 48 + (i // 2) * 112
        T(I, lab, x, y, size=12, weight="Medium")
        fx = frame(I, x, y + 22, 296, 38, "background", 6, clip=False, stroke={"default": "border", "fokus": "ring", "error": "error", "off": "border"}[mode], sw=2 if mode in ("fokus", "error") else 1)
        T(fx, val, 12, 10, size=13, fill="muted" if mode == "off" else "foreground")
        if mode == "off": box(fx, 0, 0, 296, 38, "panel", 6, op=0.5)
        hint = {"default": "Huruf kecil, tanpa spasi.", "fokus": "Tampil di kartu agent.", "error": "Pola tidak valid: ** harus di akhir.", "off": "Login belum selesai."}[mode]
        if mode == "error": SI(I, x, y + 68, "error", 12); T(I, hint, x + 18, y + 67, size=11, fill="error")
        else: T(I, hint, x, y + 67, size=11, fill="muted")
    C = sub(f, 64, 402, 640, 200, "panel", name="Chip, toggle, key")
    T(C, "Chip, toggle, key", 16, 14, size=14, weight="Medium")
    chip(C, 16, 52, "Semua", 62, fill="accent"); chip(C, 86, 52, "backend", 70, fill=None, tc="muted"); chip(C, 164, 52, "src/api/**", mono=True)
    for i, k_ in enumerate(("Ctrl", "G")):
        kc = frame(C, 300 + i * 52, 48, 44, 28, "accent", 4, stroke="border", clip=False); T(kc, k_, 0, 6, size=12, mono=True, w=44, align="center")
    for i, on in enumerate((True, False)):
        tg = frame(C, 16 + i * 120, 110, 40, 22, "ring" if on else "accent", 11, clip=False); disc(tg, 20 if on else 2, 2, 18, "background" if on else "muted")
        T(C, "Aktif" if on else "Mati", 64 + i * 120, 113, size=12, fill="muted")
    seg_ = frame(C, 16, 150, 300, 32, "background", 8, clip=False, stroke="border")
    for i, (lab, on) in enumerate((("Dark", True), ("Light", False), ("Sistem", False))):
        if on: box(seg_, 3, 3, 96, 26, "accent", 6)
        T(seg_, lab, 3 + i * 98, 8, size=12, w=96, align="center", fill="foreground" if on else "muted", weight="Medium" if on else None)
    N = sub(f, 728, 402, 648, 200, "panel", name="Tab dan rail")
    T(N, "Tab dan rail", 16, 14, size=14, weight="Medium")
    for i, (n_, s_) in enumerate((("lead", "working"), ("backend", "limit"), ("tester", "idle"))):
        x = 16 + i * 120
        if i == 0: box(N, x - 8, 48, 112, 32, "background")
        SI(N, x, 57, s_, 14); T(N, n_, x + 20, 56, size=13, weight="Medium" if i == 0 else None, fill="foreground" if i == 0 else "muted")
    box(N, 8, 80, 112, 2, "ring")
    for i, st_ in enumerate(("Default", "Hover", "Aktif")):
        x = 16 + i * 100
        box(N, x, 110, 28, 28, "accent" if st_ != "Default" else None, 6)
        if st_ == "Aktif": box(N, x - 6, 116, 2, 16, "ring", 1)
        rail_icon(N, "workspace", x + 14, 124, "foreground" if st_ == "Aktif" else "muted"); T(N, st_, x - 12, 146, size=11, fill="muted", w=52, align="center")
    T(N, "Tooltip rail muncul setelah 400 ms.", 330, 120, size=11, fill="muted")
    K = sub(f, 64, 622, 1312, 160, "panel", name="Kartu agent")
    T(K, "Kartu agent", 16, 14, size=14, weight="Medium")
    cards = [("lead", "Lead", "working", "Koordinasi", "T-013 · Bekerja · 12 mnt", "main · 9f0e21", True, None),
             ("backend", "Coder", "limit", "API dan database", "T-014 · Limit", "wip/backend/T-014", False, None),
             ("tester", "Tester", "idle", "Tes dan bug", "T-015 · Idle", "agent/tester/T-015 · e72b1c", False, None),
             ("docs", "Docs", "unverified", "Dokumentasi", "Belum diverifikasi", "agent/docs/T-017 · —", False, None),
             ("web", "Coder", "error", "UI", "T-018 · Error", "agent/web/T-018", False, None)]
    for i, c_ in enumerate(cards):
        agent_card(K, 16 + i * 252, 44, *c_[:7], warn_=c_[7], w=240, h=100)
    B = sub(f, 64, 802, 640, 300, "panel", name="Banner")
    T(B, "Banner", 16, 14, size=14, weight="Medium")
    bs = [("success", "Tersimpan a1b2c3d. Handoff T-014 siap.", "Alihkan", "success"), ("waiting", "Tersimpan lokal a1b2c3d, belum di-push.", "Coba lagi", "waiting"),
          ("error", "Progres BELUM tersimpan: git menolak commit.", "Coba lagi", "error"), ("idle", "Checkpoint terakhir 18:42 · a1b2c3d.", "Lihat", "border")]
    for i, (k_, tx, ac, col) in enumerate(bs):
        r_ = frame(B, 16, 48 + i * 60, 608, 48, "background", 8, clip=False, stroke=col)
        if k_ == "success": check(r_, 14, 18, "success", 12)
        elif k_ == "waiting": warn(r_, 13, 17, "waiting", 14)
        elif k_ == "error": SI(r_, 13, 17, "error", 14)
        else: SI(r_, 13, 17, "idle", 14)
        T(r_, tx, 38, 15, size=13); btn(r_, 500, 10, 92, ac, "secondary", 28)
    D = sub(f, 728, 802, 648, 300, "panel", name="Dialog dan lain-lain")
    T(D, "Dialog, tooltip, progres", 16, 14, size=14, weight="Medium")
    dg = frame(D, 16, 48, 330, 200, "background", 12, clip=False, stroke="border")
    S[-1]["params"]["props"]["effects"] = [{"type": "dropShadow", "offset": [0, 12], "radius": 28, "color": "#00000099"}]
    T(dg, "Hapus agent?", 20, 18, size=16, weight="SemiBold"); T(dg, "Worktree dan profil login agent ini ikut dihapus. Tindakan ini tidak bisa dibatalkan.", 20, 48, size=12, fill="muted", w=290)
    btn(dg, 20, 150, 90, "Batal", "secondary", 34); btn(dg, 118, 150, 110, "Hapus", "danger", 34)
    box(dg, 18, 148, 94, 38, None, 8, stroke="ring", sw=2)
    tp = frame(D, 372, 52, 250, 36, "accent", 6, clip=False, stroke="border"); T(tp, "Ctrl+G, lalu z: perbesar panel", 12, 9, size=12)
    S[-1]["params"]["props"]["effects"] = [{"type": "dropShadow", "offset": [0, 2], "radius": 6, "color": "#00000040"}]
    T(D, "Progres checkpoint", 372, 112, size=12, weight="Medium"); box(D, 372, 136, 250, 6, "accent", 3); box(D, 372, 136, 160, 6, "working", 3); T(D, "64% · menulis handoff", 372, 150, size=11, fill="muted")
    T(D, "Keadaan kosong", 372, 188, size=12, weight="Medium"); T(D, "Belum ada agent di workspace ini.", 372, 208, size=12, fill="muted"); btn(D, 372, 232, 110, "+ Agent", "primary", 30)
    return f


# ---------- 13 Ikon ----------
def icons_sheet(gx, gy):
    f = sheet("13-ikon-cora", gx, gy, 900, "CORA · Ikon", "Kisi 24, garis 1,5, ujung bulat. Ukuran pakai 16 px; 24 px untuk legenda. Warna mengikuti teks. Implementasi memakai Lucide bila ada padanannya.")
    s_ = sub(f, 64, 112, 1312, 220, "panel", name="Status")
    T(s_, "Status agent (bentuk berbeda, bukan hanya warna)", 16, 14, size=14, weight="Medium")
    names = [("starting", "Memulai"), ("idle", "Idle"), ("working", "Bekerja"), ("waiting", "Menunggu · Full"), ("limit", "Limit"), ("error", "Error"), ("unverified", "Tak terverifikasi"), ("stopped", "Berhenti")]
    for i, (k_, lab) in enumerate(names):
        x = 24 + i * 160
        SI(s_, x + 6, 56, k_, 32); SI(s_, x + 6, 112, k_, 16); SI(s_, x + 40, 112, k_, 24)
        T(s_, lab, x, 160, size=12, weight="Medium"); T(s_, STATUS[k_], x, 180, size=11, mono=True, fill="muted")
    r_ = sub(f, 64, 352, 1312, 150, "panel", name="Navigasi")
    T(r_, "Rail navigasi (16 px)", 16, 14, size=14, weight="Medium")
    for i, k_ in enumerate(RAIL):
        x = 40 + i * 180
        rail_icon(r_, k_, x + 8, 66, "foreground"); T(r_, LABEL[k_], x - 52, 92, size=12, w=120, align="center")
        T(r_, k_, x - 52, 112, size=11, mono=True, fill="muted", w=120, align="center")
    g_ = sub(f, 64, 522, 1312, 300, "panel", name="Ikon umum")
    T(g_, "Ikon umum", 16, 14, size=14, weight="Medium")
    ks = ["plus", "close", "check", "warning", "lock", "search", "send", "expand", "terminal", "commit", "branch", "vault", "agent", "bell", "copy", "more", "chevron", "retry", "skills", "clock"]
    for i, k_ in enumerate(ks):
        x, y = 40 + (i % 10) * 128, 56 + (i // 10) * 116
        box(g_, x - 12, y - 8, 72, 76, "background", 8, stroke="border")
        icon(g_, k_, x + 0, y + 4, 24, "foreground"); icon(g_, k_, x + 34, y + 10, 16, "muted")
        T(g_, k_, x - 12, y + 46, size=11, mono=True, fill="muted", w=72, align="center")
    return f


# ---------- susun halaman ----------
GX, GY = 1520, 1000
workspace("01-workspace-dark", 0, 0, False)
workspace("02-workspace-light", GX, 0, True)
tugas(GX * 2, 0)
aktivitas(0, GY)
review(GX, GY)
wizard(GX * 2, GY)
pengaturan(0, GY * 2)
status(GX, GY * 2)
tui(GX * 2, GY * 2)
brand(0, GY * 3)
tokens_sheet(GX, GY * 3)
components(GX * 2, GY * 3)
icons_sheet(0, GY * 3 + 1000)

S += [{"command": "variable.export", "params": {"format": "css", "path": "tokens.css"}},
      {"command": "variable.export", "params": {"format": "json", "path": "tokens.variables.json"}}]
json.dump(S, open('script.json', 'w'), ensure_ascii=False, indent=1)
print(len(S), "steps")


# ---------- aset brand: SVG, PNG, ICO (nilai hex dari token) ----------
import os
from PIL import Image, ImageDraw

os.makedirs("brand", exist_ok=True)


def hexof(name, mode):
    return tok[name][0 if mode == "Dark" else 1] if name in tok else name


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def svg_body(shapes, mode):
    out = []
    for s_ in shapes:
        if s_["k"] == "poly":
            pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in s_["pts"])
            a = f'fill="{hexof(s_["fill"], mode)}"' if s_.get("fill") else 'fill="none"'
            if s_.get("fill") and s_.get("op") is not None: a += f' fill-opacity="{s_["op"]}"'
            if s_.get("stroke"): a += f' stroke="{hexof(s_["stroke"], mode)}" stroke-width="{s_["sw"]:.2f}" stroke-linejoin="round"'
            out.append(f'  <polygon points="{pts}" {a}/>')
        else:
            a = f'stroke="{hexof(s_["stroke"], mode)}" stroke-width="{s_["sw"]:.2f}" stroke-linecap="round"'
            if s_.get("op") is not None: a += f' stroke-opacity="{s_["op"]}"'
            out.append(f'  <line x1="{s_["a"][0]:.2f}" y1="{s_["a"][1]:.2f}" x2="{s_["b"][0]:.2f}" y2="{s_["b"][1]:.2f}" {a}/>')
    return "\n".join(out)


def write_svg(path, w, h, body, bg=None, mode="Dark", radius=0):
    r = f'  <rect width="{w}" height="{h}" rx="{radius}" fill="{bg}"/>\n' if bg else ""
    open(path, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n{r}{body}\n</svg>\n')


for mode in ("Dark", "Light"):
    bgname = hexof("background", mode)
    sh = mark_shapes(116, fg=hexof("foreground", mode), core=hexof("ring", mode), under=bgname, cx=128, cy=128)
    sh = [dict(s_, **({"fill": s_["fill"]} if s_.get("fill") else {})) for s_ in sh]
    write_svg(f"brand/cora-mark-{mode.lower()}.svg", 256, 256, svg_body(sh, mode), bg=bgname if False else None)
    # lockup
    R = 40
    sh2 = mark_shapes(R, fg=hexof("foreground", mode), core=hexof("ring", mode), under=bgname, cx=R + 8, cy=R + 8)
    txt = f'  <text x="{2*R+8+R*0.45+8:.1f}" y="{R+8+R*0.38:.1f}" font-family="Inter, Segoe UI, sans-serif" font-weight="600" font-size="{R*1.05:.1f}" letter-spacing="{R*1.05*0.14:.1f}" fill="{hexof("foreground", mode)}">CORA</text>'
    write_svg(f"brand/cora-lockup-{mode.lower()}.svg", 300, 2 * R + 16, svg_body(sh2, mode) + "\n" + txt)

# ikon aplikasi (Dark): kotak bulat panel + border
ICON_BG = hexof("panel", "Dark")
shi = mark_shapes(0.34 * 256, fg=hexof("foreground", "Dark"), core=hexof("ring", "Dark"), under=ICON_BG, cx=128, cy=128)
write_svg("brand/cora-icon.svg", 256, 256, svg_body(shi, "Dark"), bg=ICON_BG, radius=56)


def render_icon(size, mode="Dark"):
    N = size * 4
    canvas = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    bg = rgb(hexof("panel", mode))
    ImageDraw.Draw(canvas).rounded_rectangle([0, 0, N - 1, N - 1], radius=int(N * 0.22), fill=bg + (255,), outline=rgb(hexof("border", mode)) + (255,), width=max(1, N // 128))
    for s_ in mark_shapes(0.34 * N, fg=hexof("foreground", mode), core=hexof("ring", mode), under=hexof("panel", mode), cx=N / 2, cy=N / 2):
        layer = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        if s_["k"] == "poly":
            if s_.get("fill"):
                a = int(255 * (s_["op"] if s_.get("op") is not None else 1))
                d.polygon(s_["pts"], fill=rgb(hexof(s_["fill"], mode)) + (a,))
            if s_.get("stroke"):
                pts = list(s_["pts"]) + [s_["pts"][0], s_["pts"][1]]
                d.line(pts, fill=rgb(hexof(s_["stroke"], mode)) + (255,), width=max(1, int(s_["sw"])), joint="curve")
        else:
            a = int(255 * (s_.get("op") or 1))
            d.line([s_["a"], s_["b"]], fill=rgb(hexof(s_["stroke"], mode)) + (a,), width=max(1, int(s_["sw"])))
        canvas = Image.alpha_composite(canvas, layer)
    return canvas.resize((size, size), Image.LANCZOS)


render_icon(512).save("brand/cora-icon-512.png")
render_icon(256).save("brand/cora.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("brand assets ok")
