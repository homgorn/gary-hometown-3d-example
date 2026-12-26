"""影子边界两侧的明暗和颜色差（贴着边取样，材质差互相抵掉）。
 v(图, x0,y0,x1,y1, 方向, 间隙, 厚度)：逐列/逐行找最陡的一处明暗跳变，取边两侧各一条，回中位数。坐标按图的宽 1920 算。"""
import sys, cv2, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
W = np.array([.2126, .7152, .0722])
def lin(p):
    if p.endswith('.exr'): import exr; return exr.read(p).astype('f4')
    x = cv2.imread(p)[..., ::-1].astype('f4') / 255; return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def lab(rgb): v = np.clip(rgb, 0, 1); s = np.where(v <= .0031308, 12.92 * v, 1.055 * v ** (1 / 2.4) - .055).astype('f4'); return cv2.cvtColor(s[None, None], cv2.COLOR_RGB2LAB)[0, 0]
def v(p, box, axis='y', gap=10, th=14, minr=1.25):
    I = lin(p); k = I.shape[1] / 1920; x0, y0, x1, y1 = [int(q * k) for q in box]; R = I[y0:y1, x0:x1]; gap, th = max(2, int(gap * k)), max(3, int(th * k))
    if axis == 'x': R = R.transpose(1, 0, 2)
    Y = cv2.GaussianBlur((R @ W).astype('f4'), (0, 0), 1.5); L = np.log2(Y + 1e-5); H = R.shape[0]; q = []; S = []; D = []
    for c in range(0, R.shape[1], 2):
        d = np.abs(L[4:, c] - L[:-4, c]); d[:gap + th] = 0; d[H - 4 - gap - th:] = 0
        if d.max() < np.log2(minr): continue
        e = int(d.argmax()) + 2; a, b = R[e - gap - th:e - gap, c].mean(0), R[e + gap:e + gap + th, c].mean(0); s, l = (a, b) if a @ W < b @ W else (b, a); q.append(s / l); S.append(s); D.append(l)
    if len(q) < 8: return None
    q, S, D = np.median(q, 0), np.median(S, 0), np.median(D, 0); return dict(n=len(S), ev=float(np.log2(q @ W)), br=float(q[2] / q[0]), lit=D, sh=S)
def show(name, r, disp=True):
    if r is None: print(f'{name:26s} 没找到足够的影子边'); return
    t = f"{name:26s} 影比晒 {r['ev']:+.2f} 档  影子的蓝/红相对晒处 {r['br']:.2f}  (n={r['n']})"
    if disp: a, b = lab(r['lit']), lab(r['sh']); t += f"  晒 L*{a[0]:.0f} b*{a[2]:+.1f} → 影 L*{b[0]:.0f} a*{b[1]:+.1f} b*{b[2]:+.1f}"
    print(t)
