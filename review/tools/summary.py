"""52 张尺子照片全量一遍：review/photo_stats.csv，并按类打印区间"""
import sys, os, csv, glob, cv2, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from stats import load, st
B = Path(__file__).resolve().parents[2]; D = B / 'ref' / 'photos'; O = B / 'review' / 'photo_stats.csv'; rows = []
def clut(im):
    g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1.); e = cv2.Canny(g, 25, 70) > 0; b = 48; h, w = e.shape; t = np.array([e[y:y + b, x:x + b].mean() for y in range(0, h - b + 1, b) for x in range(0, w - b + 1, b)]); return e.mean() * 100, (t < .01).mean() * 100
K = ['over', 'd20', 'd40', 'p5', 'p50', 'p95', 'S50', 'S90', 'C', 'a', 'b', 'hf50', 'edge', 'empty']
for d in sorted(os.listdir(D)):
    if not os.path.isdir(f'{D}/{d}'): continue
    R = []
    for f in sorted(glob.glob(f'{D}/{d}/*.jpg')):
        im = load(f); s = st(im); s['edge'], s['empty'] = clut(im); rows.append([d, os.path.basename(f)] + [round(float(s[k]), 1) for k in K]); R.append([s[k] for k in K])
    R = np.array(R); print(d, len(R)); print('   ' + '  '.join(f'{k} {R[:, i].min():.0f}~{np.median(R[:, i]):.0f}~{R[:, i].max():.0f}' for i, k in enumerate(K)), flush=True)
with open(O, 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(['类', '文件', '死白%(≥250)', '亮度<20%', '亮度<40%', 'p5', '中位亮度', 'p95', '饱和中位%', '饱和90分位%', 'Lab彩度均值', 'a*', 'b*', '清晰度hf50', '边缘%', '空块%']); w.writerows(rows)
print('写好', O, len(rows))
