import cv2, numpy as np, json
R = 315.0; CXP = 720.0; TW = int(round(2 * np.pi * R)); TH = 2450; ROT0 = 7.0
col_of = lambda u: (u + 180) / 360 * TW
# --- A: the real museum photo, unprojected onto the cylinder
G = cv2.cvtColor(cv2.imread('inputs/Seikilos_epitaph_04.jpg'), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
u = np.arange(TW) / TW * 360 - 180
urel = u - ROT0
okA = np.abs(urel) < 74
mx = np.tile(np.where(okA, CXP + R * np.sin(np.radians(urel)), 0).astype(np.float32), (TH, 1))
my = np.tile(np.arange(TH, dtype=np.float32)[:, None], (1, TW))
A = cv2.remap(G, mx, my, cv2.INTER_LINEAR)
prof = A[700:2250].mean(0); prof = cv2.GaussianBlur(prof[None, :], (0, 0), 40)[0]
A = A / (prof[None, :] + 1e-3) * prof[okA].mean()
# also flatten slow vertical / blotchy light, keep detail
LA = cv2.GaussianBlur(A, (0, 0), 90); A = A / (LA + 1e-3) * 0.62 * 0.7 + A * 0.3
# --- B: rollout from the Nationalmuseet photo (EDSR 4x)
up = cv2.imread('up.png', 0).astype(np.float32)[24:2240, 24:1500] / 255
L = cv2.GaussianBlur(up, (0, 0), 70)
det = np.clip(up / (L + 0.03) * 0.55 * 0.85 + up * 0.25, 0, 1.4)
F = 2.99 / 4
d = cv2.resize(det, None, fx=F, fy=F, interpolation=cv2.INTER_AREA)
B = np.zeros((TH, TW), np.float32); MB = np.zeros((TH, TW), np.float32)
c0 = int(round(col_of(0) + (6 - 205) * 2.99 / R * 180 / np.pi * TW / 360)); r0 = int(round(700 + (6 - 20) * 2.99))
# note: 1 small px -> 2.99 photo px of arc; arc px == texture px since TW = 2*pi*R
c0 = int(round(TW / 2 + (6 - 205) * 2.99)); 
B[r0:r0 + d.shape[0], c0:c0 + d.shape[1]] = d; MB[r0:r0 + d.shape[0], c0:c0 + d.shape[1]] = 1
# --- align B to A on the overlap with ECC (affine), using edge maps
def prep(x, sc, bl):
    y = cv2.resize(x, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    y = y - cv2.GaussianBlur(y, (0, 0), 20 * sc)        # local contrast: carved letters
    return cv2.GaussianBlur(y, (0, 0), bl)
ov = (okA[None, :] & (MB > 0) & (np.arange(TH)[:, None] > 720) & (np.arange(TH)[:, None] < 2300)).astype(np.uint8)
ov &= (np.abs(urel)[None, :] < 55).astype(np.uint8)
def lc(x): return cv2.GaussianBlur(x - cv2.GaussianBlur(x, (0, 0), 12), (0, 0), 1.5)
LA_, LB_ = lc(A), lc(B)
src, dst = [], []
for yv in range(760, 2260, 60):
    for xv in range(int(col_of(-50 + ROT0)), int(col_of(50 + ROT0)), 50):
        if not (ov[yv, xv] and MB[yv - 40:yv + 40, xv - 40:xv + 40].min() > 0): continue
        tpl = LB_[yv - 32:yv + 32, xv - 32:xv + 32]
        if tpl.std() < 0.02: continue
        win = LA_[yv - 32 - 90:yv + 32 + 90, xv - 32 - 110:xv + 32 + 110]
        r = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > 0.45: src.append((xv, yv)); dst.append((xv - 110 + ml[0], yv - 90 + ml[1]))
src, dst = np.float32(src), np.float32(dst)
Mf, inl = cv2.estimateAffine2D(src, dst, ransacReprojThreshold=6)
print('matches', len(src), 'inliers', int(inl.sum()))
warp = cv2.invertAffineTransform(Mf).astype(np.float32)   # maps A coords -> B coords (for WARP_INVERSE_MAP)
cc = 0
print('ecc', cc, warp)
Bw = cv2.warpAffine(B, warp, (TW, TH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
MBw = cv2.warpAffine(MB, warp, (TW, TH), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
# level-match B to A
m = (ov > 0)
Bw = (Bw - Bw[m].mean()) / (Bw[m].std() + 1e-6) * A[m].std() + A[m].mean()
# --- marble for the rest (periodic in u)
rng = np.random.default_rng(3)
def fbm(h, w, octs):
    out = np.zeros((h, w), np.float32)
    for s, a in octs:
        n = rng.standard_normal((max(2, h // s), max(2, w // s))).astype(np.float32)
        out += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * a
    return out
mar = fbm(TH, TW + 400, [(300, 1.0), (90, 0.8), (25, 0.6), (6, 0.5), (2, 0.4)])
k = np.linspace(0, 1, 400)[None, :]
mar[:, :400] = mar[:, :400] * k + mar[:, TW:] * (1 - k); mar = mar[:, :TW]
blank = A[450:680][:, okA]
marble = A[800:2200][:, np.abs(urel) < 40].mean() + mar * 0.03
# --- combine: A on the photo arc, B where A is missing, marble elsewhere
wA = np.clip((74 - np.abs(urel)) / 12, 0, 1)[None, :] * np.ones((TH, 1), np.float32)
rr = np.arange(TH)[:, None]; wA *= np.clip((rr - 165) / 8, 0, 1) * np.clip((2290 - rr) / 40, 0, 1)
wB = np.clip(cv2.GaussianBlur(cv2.erode(MBw, np.ones((141, 141), np.uint8)), (0, 0), 60) * 1.25, 0, 1)
Bd = Bw - cv2.GaussianBlur(Bw, (0, 0), 25) + cv2.GaussianBlur(marble, (0, 0), 25)
T = marble * (1 - wB) + Bd * wB
T = T * (1 - wA) + A * wA
T = T + 0.6 * (T - cv2.GaussianBlur(T, (0, 0), 6))
top = 240 + 45 * fbm(1, TW + 400, [(260, 1.0), (60, 0.5), (12, 0.25)])[0][:TW]
top = np.where(okA, np.minimum(top, 300), top)
np.save('tex3.npy', np.clip(T, 0, 1.3).astype(np.float32)); np.save('top3.npy', top.astype(np.float32))
json.dump({'fwd': Mf.tolist(), 'warp': warp.tolist(), 'c0': c0, 'r0': r0}, open('align.json', 'w'))
cv2.imwrite('tex3_prev.jpg', cv2.resize(np.clip(T * 230, 0, 255).astype(np.uint8), (990, 1225)))
a8=np.clip(A*255,0,255).astype(np.uint8); b8=np.clip(Bw*255,0,255).astype(np.uint8)
x0,x1=int(col_of(-80)),int(col_of(85))
cv2.imwrite('ovl.jpg',cv2.resize(np.dstack([b8,a8,a8])[650:2350,x0:x1],None,fx=0.5,fy=0.5))
