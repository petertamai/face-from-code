"""Draw a face (any photo) with flat-colour triangles and save it as one SVG text file.
No image generator, no AI model: edges -> points -> Delaunay triangles -> one average colour each.

    python face_triangles.py face.jpg            # face in the middle of the photo
    python face_triangles.py face.jpg --top      # face in the top half
Needs: pip install opencv-python scipy numpy
"""
import cv2, numpy as np, time, os, sys
from scipy.spatial import Delaunay
if len(sys.argv) < 2: sys.exit(__doc__)
SRC = os.path.abspath(sys.argv[1]); D = os.path.dirname(SRC)
img = cv2.imread(SRC)
if img is None: sys.exit('cannot read ' + SRC)
if img.shape[1] > 1080: img = cv2.resize(img, (1080, round(img.shape[0] * 1080 / img.shape[1])), interpolation=cv2.INTER_AREA)  # keeps the SVG sizes sane
H, W = img.shape[:2]
grey = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (5, 5), 0)
edge = np.hypot(cv2.Sobel(grey, cv2.CV_32F, 1, 0), cv2.Sobel(grey, cv2.CV_32F, 0, 1)); edge /= edge.max()
# "middle of the photo" = central rectangle: middle 50% of width and of height
y0, y1 = (H//10, 6*H//10) if '--top' in sys.argv else (H//4, 3*H//4)
mid = np.zeros((H, W), bool); mid[y0:y1, W//4:3*W//4] = True
wgt = (0.05 + edge) * np.where(mid, 5.0, 1.0)   # 0.05 = a few points everywhere
cdf = np.cumsum(wgt.ravel()); cdf /= cdf[-1]

def run(tag, tris):
    t0 = time.time(); N = tris // 2
    rng = np.random.default_rng(1)
    idx = np.searchsorted(cdf, rng.random(N))
    pts = np.c_[idx % W + rng.random(N) - .5, idx // W + rng.random(N) - .5]
    pts = np.clip(pts, 0, [W - 1, H - 1])
    corners = np.array([[0, 0], [W-1, 0], [0, H-1], [W-1, H-1]], float)
    pts = np.unique(np.round(np.vstack([pts, corners]), 2), axis=0)
    tri = Delaunay(pts).simplices
    P = pts[tri]; T = len(tri)
    Pi = np.round(P).astype(np.int32)
    lab = np.full((H, W), -1, np.int32)
    for i in range(T): cv2.fillConvexPoly(lab, Pi[i], int(i))
    m = lab >= 0; l = lab[m]
    cnt = np.bincount(l, minlength=T)
    col = np.stack([np.bincount(l, img[..., c][m], minlength=T) for c in range(3)], 1)
    cen = np.clip(np.round(P.mean(1)).astype(int), 0, [W-1, H-1])
    col = np.where(cnt[:, None] > 0, col / np.maximum(cnt, 1)[:, None], img[cen[:, 1], cen[:, 0]]).round().astype(np.uint8)
    prev = np.zeros_like(img)
    for i in range(T):
        c = tuple(int(v) for v in col[i]); cv2.fillConvexPoly(prev, Pi[i], c); cv2.polylines(prev, [Pi[i]], True, c, 1)
    cv2.imwrite(os.path.join(D, f'face_{tag}.png'), prev)
    with open(os.path.join(D, f'face_{tag}.svg'), 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n')
        for p, c in zip(P, col):
            h = '#%02x%02x%02x' % (c[2], c[1], c[0])
            f.write('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s" stroke="%s" stroke-width="1"/>\n' % (*p.ravel(), h, h))
        f.write('</svg>\n')
    dt = time.time() - t0
    mb = os.path.getsize(os.path.join(D, f'face_{tag}.svg')) / 1e6
    print(f'{tag}: points={len(pts)} triangles={T} svg_MB={mb:.2f} seconds={dt:.1f}', flush=True)
    return prev

ims = [run(t, n) for t, n in [('0800', 800), ('6000', 6000), ('30000', 30000), ('120000', 120000)]]
s = 960 / H
cv2.imwrite(os.path.join(D, 'side_by_side.png'), np.hstack([cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) for i in ims]))
