"""チャッピーの 4×4 の 絵を 1体ずつ 切り分けて docs/assets/chara/<16進>.webp に する。
python3 tools/cut_chara.py 番号 絵.png [番号 絵.png …]   番号は prompts/chara_all.txt の「○まいめ」"""
import json, sys, pathlib
import cv2, numpy as np
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
K = json.load(open(root / 'data' / 'kanji.json', encoding='utf-8'))
SHEETS = [L[n:n + 16] for g in range(1, 7) for L in [[x for x in K if x['g'] == g]] for n in range(0, len(L), 16)]
OUT = root / 'docs' / 'assets' / 'chara'; OUT.mkdir(parents=True, exist_ok=True)
SIZE = 320
def cut(no, f):
    part = SHEETS[no - 1]
    im = np.array(Image.open(f).convert('RGB')); H, W = im.shape[:2]
    white = (im.min(axis=2) >= 236).astype(np.uint8)            # 白い 地
    n, lab = cv2.connectedComponents(white, connectivity=4)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); edge = edge[edge > 0]
    t = np.zeros(n, bool); t[edge] = True; bg = t[lab]
    fg = (~bg).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(fg, connectivity=8)
    ids = [i for i in range(1, n) if st[i, 4] >= 25]
    if len(ids) > 2000: ids = [i for i in ids if st[i, 4] >= 60]
    cell = lambda i: (min(3, int(cen[i][1] * 4 / H)), min(3, int(cen[i][0] * 4 / W)))
    main = {}
    for i in sorted(ids, key=lambda i: -st[i, 4]):
        if st[i, 4] > 5000: main.setdefault(cell(i), i)
    own = {c: [m] for c, m in main.items()}
    gap = lambda a, b: max(0, st[a, 0] - st[b, 0] - st[b, 2], st[b, 0] - st[a, 0] - st[a, 2]) + max(0, st[a, 1] - st[b, 1] - st[b, 3], st[b, 1] - st[a, 1] - st[a, 3])
    for i in ids:                                              # 小さい かざりは いちばん 近い キャラに
        if i in main.values(): continue
        c = min(main, key=lambda c: (gap(i, main[c]) + (0 if c == cell(i) else 60), np.hypot(*(cen[i] - cen[main[c]])))); own[c].append(i)
    want = [(k // 4, k % 4) for k in range(len(part))]
    assert sorted(main) == want, (no, f, sorted(set(want) ^ set(main)))
    soft = cv2.GaussianBlur(fg * 255, (3, 3), 0)
    for x, c in zip(part, want):
        t = np.zeros(n, bool); t[own[c]] = True; m = t[lab]; ys, xs = np.where(m)
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        a = np.where(cv2.dilate(m.astype(np.uint8), np.ones((3, 3))) > 0, np.minimum(soft, fg * 255), 0).astype(np.uint8)
        r = np.dstack([im, a])[y0:y1, x0:x1]
        s = max(r.shape[:2]) + 8; sq = np.zeros((s, s, 4), np.uint8); sq[..., :3] = 255
        oy, ox = s - 4 - r.shape[0], (s - r.shape[1]) // 2; sq[oy:oy + r.shape[0], ox:ox + r.shape[1]] = r
        Image.fromarray(sq).resize((SIZE, SIZE), Image.LANCZOS).save(OUT / f"{ord(x['k']):x}.webp", quality=84, method=6)
    print(no, 'まいめ', part[0]['k'], '〜', part[-1]['k'], len(part))
if __name__ == '__main__':
    a = sys.argv[1:]
    for n, f in zip(a[::2], a[1::2]): cut(int(n), f)
