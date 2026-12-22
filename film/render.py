import sys, subprocess, math
import numpy as np, cv2, cairocffi as cairo
from notes import NOTES, SIGN, NAME, LINES
W, H, FPS, T = 1080, 1350, 30, 32.0
NF = int(T * FPS)
CY = (0.35, 0.85, 1.0); WHITE = (1, 1, 1); DIM = (0.6, 0.66, 0.74); GRN = (0.35, 1.0, 0.55)
MONO, SANS = 'DejaVu Sans Mono', 'Inter'
EIGHTH = 0.38; S0 = 8.2; TPS = 192 / EIGHTH; SEND = S0 + 9216 / TPS
TEX = np.load('tex3.npy'); TEX = np.clip((TEX - 0.5) * 1.25 + 0.6, 0, 1.3).astype(np.float32)
TEX = cv2.GaussianBlur(TEX, (0, 0), 0.6)
TEXH = cv2.resize(TEX, (TEX.shape[1] // 2, TEX.shape[0] // 2), interpolation=cv2.INTER_AREA)
TOP = np.load('top3.npy'); TH, TW = TEX.shape
BG = np.load('bg.npy')
# soft contact shadow on the pedestal
yy0, xx0 = np.mgrid[0:BG.shape[0], 0:BG.shape[1]].astype(np.float32)
BG = BG * (1 - 0.45 * np.exp(-(((xx0 - 720) / 360) ** 6 + ((yy0 - 2385) / 28) ** 2))).astype(np.float32)
CXP, RP = 720.0, 315.0
PG = cv2.cvtColor(cv2.imread('inputs/Seikilos_epitaph_04.jpg'), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
ECY, EA, EB, ROT0, TSGN = 262.0, 336.0, 84.0, 7.0, -1.0
def ss(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)
rng = np.random.default_rng(7)
GRAIN = [(rng.standard_normal((H // 2, W // 2)) * 0.022).astype(np.float32) for _ in range(8)]
WIDE = (0.53, 720.0, 1275.0, 540.0, 735.0)
CLOSE = (0.80, 720.0, 1700.0, 540.0, 640.0)
def cam(t):
    k = ss(5.0, 6.8, t) * (1 - ss(26.6, 28.6, t))
    return tuple(a + (b - a) * k for a, b in zip(WIDE, CLOSE))
def rot_at(t):
    r = 7 + 353 * ss(0.8, 5.0, t)
    r += 5 * math.sin(2 * math.pi * (t - 6.0) / 10) * ss(6.0, 7.5, t) * (1 - ss(26.2, 26.8, t))
    if t > 26.6: r += 22 * (t - 26.6) ** 1.4
    return r
def shake(t): return (1.4 * math.sin(t * 2.1) + 0.8 * math.sin(t * 5.3 + 1), 1.1 * math.sin(t * 1.7 + 2) + 0.6 * math.sin(t * 4.1))
def to_screen(px, py, c, dx, dy):
    s, Fx, Fy, Ax, Ay = c; return Ax + s * (px - Fx) + dx, Ay + s * (py - Fy) + dy
import json
_AL = json.load(open('align.json')); _F = np.array(_AL['fwd'])
def note_tex(p):
    bx = 989.5 + (p[0] - 205) * 2.99 if False else (1979 / 2 + (p[0] - 205) * 2.99)
    by = 700 + (p[1] - 20) * 2.99
    tx = _F[0, 0] * bx + _F[0, 1] * by + _F[0, 2]; ty = _F[1, 0] * bx + _F[1, 1] * by + _F[1, 2]
    return (tx / 1979 * 360 - 180), ty
def note_xy(p, rot, c, dx, dy):
    u, py = note_tex(p); ts = u - rot
    ts = (ts + 180) % 360 - 180
    if abs(ts) > 80: return None
    x, y = to_screen(CXP + RP * math.sin(math.radians(ts)), py, c, dx, dy)
    return x, y, math.cos(math.radians(ts)), c[0]
def stone(t):
    rot = rot_at(t); dx, dy = shake(t); c = cam(t); s, Fx, Fy, Ax, Ay = c
    px = Fx + (xs - Ax - dx) / s; py = Fy + (ys - Ay - dy) / s
    M = np.float32([[s, 0, Ax + dx - s * Fx], [0, s, Ay + dy - s * Fy]])
    bg = cv2.warpAffine(BG, M, (W, H), flags=cv2.INTER_AREA if s < 0.7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    rel = (px - CXP) / RP
    th = np.degrees(np.arcsin(np.clip(rel, -1, 1)))
    tcol = ((th + rot + 180) % 360) / 360 * TW
    tex, f = (TEXH, 0.5) if s < 0.66 else (TEX, 1.0)
    mapx = np.broadcast_to((tcol * f)[None, :], (H, W)).astype(np.float32)
    mapy = np.broadcast_to((py * f)[:, None], (H, W)).astype(np.float32)
    st = cv2.remap(tex, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    diff = np.maximum(0, np.cos(np.radians(th + 12)))
    shx = (0.18 + 0.9 * diff ** 0.9 + 0.05 * np.maximum(0, rel) ** 8).astype(np.float32)
    shy = (0.80 + 0.22 * np.exp(-((py - 1300) / 1100) ** 2)).astype(np.float32)
    st = st * shy[:, None] * shx[None, :]
    ax = np.clip((1 - np.abs(rel)) * RP * s / 1.4, 0, 1).astype(np.float32)
    topc = np.interp(px, [380, 405, 450, 500, 600, 700, 800, 900, 960, 1000, 1035, 1060], [330, 240, 207, 196, 186, 181, 185, 194, 205, 226, 275, 330]).astype(np.float32)
    bot = 2300 + 70 * np.cos(np.radians(th))
    a = ax[None, :] * np.clip((py[:, None] - topc[None, :]) * s / 1.4, 0, 1) * np.clip((bot[None, :] - py[:, None]) * s / 1.4, 0, 1)
    # broken top edge gets a slightly brighter rim
    img = bg * (1 - a) + st * a
    img = np.clip(img + cv2.resize(GRAIN[int(t * FPS) % 8], (W, H)), 0, 1)
    return (img * 255).astype(np.uint8), rot, c, dx, dy

def compose(i):
    t = i / FPS
    g, rot, cm, dx, dy = stone(t)
    if t > 26.8: g = (g * (1 - 0.7 * ss(26.8, 27.8, t))).astype(np.uint8)
    frame = np.ascontiguousarray(cv2.cvtColor(g, cv2.COLOR_GRAY2BGRA))
    surf = cairo.ImageSurface.create_for_data(memoryview(frame.reshape(-1)), cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    def T_(s, x, y, size, col=WHITE, a=1, font=MONO, bold=False, anchor='l'):
        c.select_font_face(font, 0, 1 if bold else 0); c.set_font_size(size); e = c.text_extents(s)
        xo = {'l': 0, 'c': -e[4] / 2, 'r': -e[4]}[anchor]
        c.set_source_rgba(*col, a); c.move_to(x + xo, y); c.show_text(s); return e[4]
    def bracket(x, y, w, h, col, a, L=10, lw=2.2):
        c.set_source_rgba(*col, a); c.set_line_width(lw)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            px, py = x + sx * w / 2, y + sy * h / 2
            c.move_to(px, py - sy * L); c.line_to(px, py); c.line_to(px - sx * L, py); c.stroke()
    c.set_source_rgba(0, 0, 0, 0.55); c.rectangle(0, 0, W, 78); c.fill()
    c.set_source_rgba(*CY, 0.35); c.set_line_width(1); c.move_to(0, 78); c.line_to(W, 78); c.stroke()
    T_('ASTRA 6.3', 34, 50, 30, CY, bold=True)
    T_('STONE SCAN · MARBLE COLUMN', 236, 48, 17, DIM)
    status = 'ROTATING' if t < 5.0 else 'LOCKING ON' if t < 6.4 else 'READING' if t < S0 else 'PLAYING' if t < SEND else 'DONE'
    scol = (1, 0.8, 0.3) if status in ('ROTATING', 'LOCKING ON', 'READING') else GRN
    if int(t * 2.5) % 2 == 0 or status == 'DONE':
        c.set_source_rgba(*scol, 1); c.arc(W - 34 - c.text_extents(status)[4] - 30 if False else W - 190, 43, 6, 0, 6.3); c.fill()
    T_(status, W - 34, 49, 17, scol, bold=True, anchor='r')
    # lock-on frame around the inscription
    la = ss(5.0, 5.4, t) * (1 - ss(6.5, 6.9, t))
    if la > 0:
        x0, y0 = to_screen(CXP - 300, 1300, cm, dx, dy); x1, y1 = to_screen(CXP + 300, 2150, cm, dx, dy)
        bracket((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, CY, la, L=34, lw=3)
        T_('INSCRIPTION · 12 LINES', x0, y0 - 14, 18, CY, la, bold=True)
    # scan
    if 6.4 <= t < S0 + 0.3:
        k = ss(6.5, 7.7, t); syo = 225 + 270 * k
        p = to_screen(CXP, 700 + (syo - 20) * 2.99, cam(t), dx, dy)
        if t < 7.8:
            y = p[1]; xl, _ = to_screen(CXP - 300, 0, cm, dx, dy); xr, _ = to_screen(CXP + 300, 0, cm, dx, dy)
            c.set_source_rgba(*CY, 0.85); c.set_line_width(2); c.move_to(xl, y); c.line_to(xr, y); c.stroke()
            lg = cairo.LinearGradient(0, y - 60, 0, y); lg.add_color_stop_rgba(0, *CY, 0); lg.add_color_stop_rgba(1, *CY, 0.16)
            c.set_source(lg); c.rectangle(xl, y - 60, xr - xl, 60); c.fill()
        found = 0
        for n, s, d, pos in NOTES:
            if pos[1] < syo + 6:
                found += 1; q = note_xy(pos, rot, cm, dx, dy)
                if q: bracket(q[0], q[1], 46 * q[2] * q[3] / 0.8, 46 * q[3] / 0.8, CY, 0.95 * (1 - ss(S0, S0 + 0.3, t)), L=9, lw=2)
        T_(f'MARKS FOUND  {found:2d}', 34, 116, 20, CY, bold=True)
    tick = (t - S0) * TPS
    if S0 <= t < SEND + 0.4:
        cur = None
        for j, (n, s, d, pos) in enumerate(NOTES):
            q = note_xy(pos, rot, cm, dx, dy)
            if not q: continue
            if s <= tick < s + d: cur = (j, n, q)
            elif tick >= s + d: c.set_source_rgba(*CY, 0.6); c.arc(q[0], q[1], 3.4, 0, 6.3); c.fill()
        if cur:
            j, n, q = cur; s = NOTES[j][1]; pop = 1 + 0.25 * (1 - ss(0, 60, tick - s))
            c.set_source_rgba(*CY, 0.18); c.arc(q[0], q[1], 30 * pop, 0, 6.3); c.fill()
            bracket(q[0], q[1], 54 * pop * q[2], 54 * pop, CY, 1, L=12, lw=2.6)
            lab = (SIGN[n] + ' → ' if SIGN[n] else '') + NAME[n]
            c.select_font_face(MONO, 0, 1); c.set_font_size(20); w = c.text_extents(lab)[4]
            lx = q[0] + 36 if q[0] < 740 else q[0] - 36 - w - 16
            c.set_source_rgba(0, 0, 0, 0.7); c.rectangle(lx, q[1] - 16, w + 16, 30); c.fill()
            T_(lab, lx + 8, q[1] + 7, 20, CY, bold=True)
        T_(f'NOTE {min(37, sum(1 for x in NOTES if x[1] <= tick)):2d} / 37', 34, 116, 20, CY, bold=True)
    pa = ss(S0 - 0.4, S0, t) * (1 - ss(SEND + 0.2, SEND + 0.8, t))
    if pa > 0:
        lg = cairo.LinearGradient(0, 1050, 0, H)
        lg.add_color_stop_rgba(0, 0, 0, 0, 0); lg.add_color_stop_rgba(0.35, 0, 0, 0, 0.78 * pa); lg.add_color_stop_rgba(1, 0, 0, 0, 0.9 * pa)
        c.set_source(lg); c.rectangle(0, 1050, W, H - 1050); c.fill()
        line = next((L for L in LINES if L[0] <= max(0, tick) < L[1]), LINES[-1])
        T_(line[2], W / 2, 1168, 22, DIM, pa, font=SANS, anchor='c')
        T_(line[3], W / 2, 1214, 38, WHITE, pa, font=SANS, bold=True, anchor='c')
        y0, y1, x0, x1 = 1240, 1326, 40, W - 40
        c.set_source_rgba(1, 1, 1, 0.06 * pa); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.fill()
        win = 4.0; ph = x0 + (x1 - x0) * 0.35; pitches = [64, 66, 67, 69, 71, 73, 74, 76]
        for n, s, d, pos in NOTES:
            ts = S0 + s / TPS; te = S0 + (s + d) / TPS
            xa = ph + (ts - t) / win * (x1 - x0); xb = ph + (te - t) / win * (x1 - x0) - 3
            if xb < x0 or xa > x1: continue
            yv = y1 - 10 - pitches.index(n) * (y1 - y0 - 20) / 7
            on = ts <= t < te; played = te <= t
            c.set_source_rgba(*(CY if (on or played) else DIM), pa * (1 if on else 0.55 if played else 0.3))
            c.rectangle(max(x0, xa), yv - 5, min(x1, xb) - max(x0, xa), 10); c.fill()
        c.set_source_rgba(*CY, pa); c.set_line_width(2); c.move_to(ph, y0 - 4); c.line_to(ph, y1 + 4); c.stroke()
    def cap(s, a, y=1290, size=40):
        if a <= 0: return
        c.select_font_face(SANS, 0, 1); c.set_font_size(size); e = c.text_extents(s)
        c.set_source_rgba(0, 0, 0, 0.6 * a); c.rectangle(W / 2 - e[4] / 2 - 22, y - size - 10, e[4] + 44, size + 30); c.fill()
        T_(s, W / 2, y, size, WHITE, a, font=SANS, bold=True, anchor='c')
    cap('This marble is 2,000 years old.', ss(0.4, 0.9, t) * (1 - ss(4.6, 5.0, t)))
    cap('Astra found 37 marks above the words.', ss(6.5, 6.8, t) * (1 - ss(7.3, 7.6, t)), y=1225)
    cap('They’re notes.', ss(7.5, 7.65, t) * (1 - ss(8.1, 8.3, t)), y=1225, size=52)
    va = ss(27.2, 28.0, t)
    if va > 0:
        c.set_source_rgba(0, 0, 0, 0.3 * va); c.rectangle(0, 0, W, H); c.fill()
        T_('THE OLDEST COMPLETE SONG', W / 2, 520, 54, WHITE, va, font=SANS, bold=True, anchor='c')
        T_('EVER FOUND.', W / 2, 590, 54, WHITE, va, font=SANS, bold=True, anchor='c')
        T_('Seikilos epitaph · 1st century AD', W / 2, 660, 26, CY, ss(27.8, 28.4, t), font=SANS, anchor='c')
        T_('37 notes  ·  4 lines  ·  carved in stone', W / 2, 712, 24, DIM, ss(28.1, 28.7, t), anchor='c')
        T_('“While you live, shine.”', W / 2, 820, 40, WHITE, ss(28.6, 29.3, t), font=SANS, anchor='c')
        T_('National Museum of Denmark, inv. 14897 · Photos: Artem.G CC BY-SA 4.0, Nationalmuseet CC BY-SA 3.0', W / 2, 1310, 13, DIM, ss(28.8, 29.4, t), anchor='c')
    surf.flush()
    return frame[:, :, :3].copy()

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for v in sys.argv[2:]: cv2.imwrite(f'st_{v}.jpg', compose(int(float(v) * FPS)))
    else:
        a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, NF)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(compose(i).tobytes())
        p.stdin.close(); p.wait()
