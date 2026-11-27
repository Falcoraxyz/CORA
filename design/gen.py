import json, re

# ---------- token dari DESIGN.md §8 (satu-satunya sumber warna) ----------
t = open('../DESIGN.md').read()
tok = {m[0]: (m[1], m[2]) for m in re.findall(r'^\| `(\w+)` \| `(#\w{6})` \| `(#\w{6})` \|', t, re.M)}
assert len(tok) == 14, len(tok)

UI, MONO = "Inter", "DejaVu Sans Mono"
S = [{"command": "variable.createCollection", "params": {"name": "TeamDeck", "modes": ["Dark", "Light"]}}]
for n, (d, l) in tok.items():
    S.append({"command": "variable.create", "params": {"collection": "TeamDeck", "name": n, "type": "color", "values": {"Dark": d, "Light": l}}})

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


def disc(p, x, y, s, fill):
    return node("ellipse", p, x, y, s, s, None, fill=fill)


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
        ring(g, 0, 0, s, col, op=0.35); ring(g, 0, 0, s, col, 2, arc=(-90, 90))
    elif kind == "working":
        ring(g, 0, 0, s, col, op=0.35); ring(g, 0, 0, s, col, 2, arc=(-90, 270))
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
        S.append({"command": "variable.setMode", "params": {"ids": [{"$ref": f}], "collection": "TeamDeck", "mode": "Light"}})
    return f


def chrome(f, active, status_text="2 jalan · 1 limit", bar="Checkpoint terakhir 18:42 · a1b2c3d · belum di-push", bar_state="saved", theme="Dark"):
    box(f, 0, 0, W, 36, "panel", name="Title bar")
    box(f, 0, 35, W, 1, "border")
    box(f, 14, 10, 16, 16, "ring", 4, name="App mark")
    T(f, "T", 14, 10, size=11, fill="background", w=16, align="center", weight="SemiBold")
    T(f, "nama-app · repo", 40, 10, size=13, weight="Medium")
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
        ("tester", "Tester", "idle", "Idle", "Tes dan reproduksi bug", "T-015", "", "tests/login · e72b1c", True, 92),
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
    ban = frame(f, 805, 108, 271, 118, "panel", 8, stroke="success", sw=1, clip=False, name="Banner tersimpan")
    check(ban, 14, 15, "success", 12)
    T(ban, "Tersimpan a1b2c3d", 34, 11, size=13, weight="Medium", fill="success")
    T(ban, "Handoff T-014 siap. Alihkan ke worker lain atau tunggu pemulihan.", 14, 36, size=12, fill="muted", w=245)
    btn(ban, 14, 80, 84, "Alihkan", "primary", 28)
    btn(ban, 106, 80, 74, "Tunggu", "secondary", 28)
    T(ban, "Lihat diff", 192, 87, size=12, fill="ring", weight="Medium")
    for i, (s, c) in enumerate([("rate limit terdeteksi", "limit"), ("commit wip: a1b2c3d", "muted"), ("handoff: T-014.md", "muted")]):
        T(f, s, 806, 244 + i * 18, size=11, fill=c, mono=True)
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
    groups = [("Terhambat", [("limit", "T-014 · API login", "backend · dialihkan, menunggu pilihan")]),
              ("Dikerjakan", [("working", "T-013 · Rencana modul auth", "lead · 12 mnt")]),
              ("Antre", [("idle", "T-015 · Tes login", "tester · menunggu T-014")])]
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
    T(f, "nama-app · 9 tugas · 1 terhambat", 64, 84, size=12, fill="muted")
    for i, (lab, on) in enumerate([("Semua", True), ("backend", False), ("tester", False), ("lead", False)]):
        chip(f, 700 + i * 86, 60, lab, 78, fill="accent" if on else None, tc="foreground" if on else "muted")
    btn(f, W - 140, 56, 108, "+ Tugas", "primary", 30)
    cols = [("Antre", "idle", [("T-016", "Refresh token", "backend", "idle", "wip/backend/T-016"), ("T-017", "Dokumentasi API", "docs", "idle", "")]),
            ("Ditugaskan", "idle", [("T-015", "Tes login", "tester", "idle", "tests/login")]),
            ("Dikerjakan", "working", [("T-013", "Rencana modul auth", "lead", "working", "main")]),
            ("Terhambat", "limit", [("T-014", "API login", "backend", "limit", "wip/backend/T-014")]),
            ("Review", "waiting", [("T-012", "Skema tabel users", "backend", "waiting", "agent/backend/T-012")]),
            ("Selesai", "success", [("T-011", "Setup repo dan worktree", "lead", "idle", ""), ("T-010", "Struktur vault", "lead", "idle", "")])]
    cw, gap = 210, 12
    for i, (cn, cs, cards) in enumerate(cols):
        x = 64 + i * (cw + gap)
        col = frame(f, x, 124, cw, 730, "panel", 10, clip=False, name=f"Kolom/{cn}", stroke="border")
        T(col, cn, 14, 12, size=13, weight="Medium")
        chip(col, cw - 38, 10, str(len(cards)), 26, fill="accent", tc="muted")
        for j, (tid, title, who, st, br) in enumerate(cards):
            c = frame(col, 10, 44 + j * 112, cw - 20, 100, "background", 8, clip=False, name="Task card", stroke="border")
            T(c, tid, 12, 10, size=11, fill="muted", mono=True)
            if cn == "Selesai": check(c, cw - 20 - 24, 11, "success", 11)
            else: SI(c, cw - 20 - 26, 10, st, 12)
            T(c, title, 12, 30, size=13, weight="Medium", w=cw - 44)
            T(c, who, 12, 62, size=11, fill="muted")
            if br: T(c, br, 12, 78, size=10, fill="muted", mono=True, w=cw - 44, op=0.8)
        if cn == "Terhambat":
            T(col, "Dialihkan, menunggu pilihan", 14, 160, size=11, fill="limit", w=cw - 28)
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
    chrome(f, "workspace")
    T(f, "Status agent dan pesan simpan", 64, 52, size=20, weight="SemiBold")
    T(f, "Setiap status punya bentuk, label teks, dan padanan TUI. Warna hanya penguat.", 64, 82, size=12, fill="muted")
    lg = frame(f, 64, 116, 560, 740, "panel", 10, clip=False, stroke="border", name="Legenda status")
    for i, h_ in enumerate([("Status", 16), ("GUI", 190), ("TUI", 400)]): label(lg, h_[0], h_[1], 16)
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
        box(lg, 16, y + 66, 528, 1, "border")
    # pesan simpan
    ms = frame(f, 648, 116, 728, 420, "panel", 10, clip=False, stroke="border", name="Pesan simpan")
    T(ms, "Pesan per keadaan", 16, 14, size=14, weight="Medium")
    msgs = [("limit", "backend kena limit. Menyimpan progres...", None, "muted"),
            ("success", "Tersimpan a1b2c3d. Menulis handoff...", "Lihat diff", "success"),
            ("success", "Handoff T-014 siap.", "Alihkan", "success"),
            ("error", "Progres BELUM tersimpan: git menolak commit.", "Coba lagi", "error"),
            ("waiting", "1 berkas tidak disertakan karena diduga secret.", "Lihat daftar", "waiting"),
            ("waiting", "Commit tersimpan, handoff gagal ditulis.", "Coba lagi", "waiting"),
            ("waiting", "Tersimpan lokal, belum di-push.", "Coba lagi", "waiting")]
    for i, (k, tx, act, c) in enumerate(msgs):
        y = 50 + i * 52
        r = frame(ms, 16, y, 696, 44, "background", 8, clip=False, stroke=c if c in ("error",) else "border")
        if k == "success": check(r, 14, 17, "success", 12)
        elif k == "waiting": warn(r, 13, 15, "waiting", 14)
        elif k == "error": SI(r, 13, 15, "error", 14)
        else: SI(r, 13, 15, "working", 14)
        T(r, tx, 38, 13, size=13)
        if act: btn(r, 592, 8, 92, act, "secondary", 28)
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
    T(f, "Satu warna teks per blok; di terminal asli ikon status berwarna sesuai token. Lebar 100 kolom ke atas.", 64, 70, size=12, fill="muted")
    term = frame(f, 64, 110, 1312, 440, "panel", 10, clip=True, stroke="border", name="Terminal")
    box(term, 0, 0, 1312, 28, "accent")
    T(term, "TeamDeck · nama-app", 14, 6, size=12, fill="muted")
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

S += [{"command": "variable.export", "params": {"format": "css", "path": "tokens.css"}},
      {"command": "variable.export", "params": {"format": "json", "path": "tokens.variables.json"}}]
json.dump(S, open('script.json', 'w'), ensure_ascii=False, indent=1)
print(len(S), "steps")
