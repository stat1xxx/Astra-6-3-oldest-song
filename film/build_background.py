import cv2, numpy as np
im = cv2.imread('inputs/Seikilos_epitaph_04.jpg')
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
H, W = g.shape
m = np.zeros((H, W), np.uint8)
pts = np.array([[345, 150], [1080, 150], [1095, 2300], [1060, 2370], [720, 2405], [380, 2370], [355, 2300]], np.int32)
cv2.fillPoly(m, [pts], 255)
q = 4
gs = cv2.resize((g * 255).astype(np.uint8), (W // q, H // q), interpolation=cv2.INTER_AREA)
ms = cv2.resize(m, (W // q, H // q), interpolation=cv2.INTER_NEAREST)
inp = cv2.inpaint(gs, ms, 12, cv2.INPAINT_TELEA)
inp = cv2.GaussianBlur(inp, (0, 0), 3)
inpU = cv2.resize(inp, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
mf = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 6)
bg = g * (1 - mf) + inpU * mf
bg = np.clip((bg - 0.5) * 1.1 + 0.42, 0, 1)                    # B&W, slightly darker museum look
np.save('bg.npy', bg.astype(np.float32))
cv2.imwrite('bg_s.jpg', cv2.resize((bg * 255).astype(np.uint8), (358, 644)))
