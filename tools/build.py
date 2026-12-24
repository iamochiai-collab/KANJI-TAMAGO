"""src/app.html に データを 入れて docs/index.html を 作る。
python3 tools/build_data.py && python3 tools/build.py"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
data = json.load(open(root / 'data' / 'kanji.json', encoding='utf-8'))
for x in data: x.pop('motif', None)      # 絵の もとは 頼み文だけで 使う
pics = {}
cdir = root / 'docs' / 'assets' / 'chara'
if cdir.exists():
    for x in data:
        for ext in ('webp', 'png', 'jpg'):
            f = cdir / f"{ord(x['k']):x}.{ext}"
            if f.exists(): pics[x['k']] = f"assets/chara/{f.name}"; break
blk = 'const KANJI = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\nconst CHARA_PICS = ' + json.dumps(pics, ensure_ascii=False) + ';'
html = (root / 'src' / 'app.html').read_text(encoding='utf-8').replace('/*QR*/', (root / 'vendor' / 'qrcode.min.js').read_text(encoding='utf-8')).replace('/*DATA*/', blk)
(root / 'docs').mkdir(exist_ok=True)
(root / 'docs' / 'index.html').write_text(html, encoding='utf-8')
print('docs/index.html', len(html) // 1024, 'KB  絵', len(pics))
