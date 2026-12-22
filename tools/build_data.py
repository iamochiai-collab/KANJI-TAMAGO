"""data/kanji1.txt と 書き順(KanjiVG) から data/kanji1.json を 作る。
kanji1.txt: 漢字|音読み|訓読み|ことば|名前|キャラの もと (｛｝の 中の | は 区切りに しない)"""
import json, re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
def split(line):
    out, cur, depth = [], '', 0
    for ch in line:
        if ch == '{': depth += 1
        elif ch == '}': depth -= 1
        if ch == '|' and depth == 0: out.append(cur); cur = ''
        else: cur += ch
    out.append(cur); return out
strokes = json.load(open(root / 'data' / 'strokes.json'))
rows = []
for l in open(root / 'data' / 'kanji1.txt', encoding='utf-8'):
    l = l.rstrip('\n')
    if not l or l.startswith('#'): continue
    k, on, kun, words, name, motif = split(l)
    ws = []
    for w in words.split('/'):
        segs = re.findall(r'\{([^|}]+)\|([^}]+)\}|([^{}]+)', w)
        ws.append([[a, b] if a else [c, ''] for a, b, c in segs])
        assert any(s[0] == k for s in ws[-1]), (k, w)
    rows.append({'k': k, 'on': [x for x in on.split('・') if x], 'kun': [x for x in kun.split('・') if x], 'w': ws, 'name': name, 'motif': motif, 's': strokes[k]})
json.dump(rows, open(root / 'data' / 'kanji1.json', 'w'), ensure_ascii=False)
print(len(rows), 'kanji')
