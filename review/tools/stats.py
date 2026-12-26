"""量一张图：stats.py a.jpg b.exr ...   先缩到长边 960 再量，图和真照片同一把尺。
 over  亮度≥250 的占比（死白）   hi 235–250     dark <20 / <40 占比    p5/p50/p95 亮度分位
 S     HSV 饱和度中位 / 90 分位   Ch Lab 彩度均值 / 95 分位   ab 平均色偏（a*红绿 b*黄蓝）
 hf    亮度高频能量（拉普拉斯标准差，按 64 块取中位 / 90 分位）    ent 局部梯度方向熵"""
import sys, os, numpy as np, cv2
from pathlib import Path
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
def load(p, L=960):
    if str(p).endswith('.exr'):
        import exr, tonemap; im = (tonemap.tm(exr.read(p))[..., ::-1] * 255 + .5).astype('u1')
    else:
        im = np.asarray(ImageOps.exif_transpose(Image.open(p)).convert('RGB'))[..., ::-1].copy()
    h, w = im.shape[:2]; s = L / max(h, w); return cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA) if s < 1 else im
def st(im):
    Y = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype('f4'); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); lab = cv2.cvtColor(im.astype('f4') / 255, cv2.COLOR_BGR2LAB); C = np.hypot(lab[..., 1], lab[..., 2])
    lp = cv2.Laplacian(Y, cv2.CV_32F); b = 48; h, w = Y.shape; T = [lp[y:y + b, x:x + b].std() for y in range(0, h - b + 1, b) for x in range(0, w - b + 1, b)]
    m = (Y > 25) & (Y < 245); mx = im.max(2)
    return dict(over=(mx >= 250).mean() * 100, hi=(Y >= 235).mean() * 100, d20=(Y < 20).mean() * 100, d40=(Y < 40).mean() * 100, p5=np.percentile(Y, 5), p50=np.median(Y), p95=np.percentile(Y, 95), S50=np.median(hsv[..., 1][m]) / 2.55 if m.any() else 0, S90=np.percentile(hsv[..., 1][m], 90) / 2.55 if m.any() else 0, C=C.mean(), C95=np.percentile(C, 95), a=lab[..., 1][m].mean() if m.any() else 0, b=lab[..., 2][m].mean() if m.any() else 0, hf50=np.median(T), hf90=np.percentile(T, 90), flat=(np.array(T) < 3).mean() * 100)
if __name__ == '__main__':
    print(f"{'file':34s} over  Y>235  Y<20  Y<40 | p5  p50  p95 | S50 S90 | C̄   C95  a*    b*  | hf50 hf90 平块%")
    for p in sys.argv[1:]:
        s = st(load(p)); print(f"{os.path.basename(p)[:34]:34s} {s['over']:4.1f}  {s['hi']:4.1f}  {s['d20']:4.1f}  {s['d40']:4.1f} | {s['p5']:3.0f} {s['p50']:4.0f} {s['p95']:4.0f} | {s['S50']:3.0f} {s['S90']:3.0f} | {s['C']:4.1f} {s['C95']:4.1f} {s['a']:5.1f} {s['b']:5.1f} | {s['hf50']:4.1f} {s['hf90']:4.1f} {s['flat']:4.0f}")
