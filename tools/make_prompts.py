"""チャッピー(ChatGPT)に キャラの 絵を 頼む 文を 作る → prompts/chara_1.md〜chara_6.md(学年ごと、16体ずつ)"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
K = json.load(open(root / 'data' / 'kanji.json', encoding='utf-8'))
COMMON = """【絵の きまり(毎回 同じ)】
・小学生向けの 漢字アプリの キャラクター。オリジナルの デザインで、ほかの 作品の キャラに 似せないで ください。
・やわらかい 線の、丸っこくて かわいい ゆるキャラ風。カラフルで 明るい 色。全員 同じ タッチで そろえる。
・1体ずつ 全身。正面〜ななめ前 向き。顔は 大きめで、にっこり 元気な 表情。
・背景は まっ白。かげ・地面・まわりの かざりは なし。
・文字(漢字・ひらがな・数字・名前)は 絵の 中に 一切 入れない。
・4×4 の 16マスに 1体ずつ ならべ、キャラどうしが かさならないように 間を あける。マスの 線や 番号は かかない。
・正方形の 画像。"""
(root / 'prompts').mkdir(exist_ok=True)
for g in range(1, 7):
    L = [x for x in K if x['g'] == g]; total = (len(L) + 15) // 16
    out = [f"# カンジタマゴ {g}年生の キャラの 頼み文(チャッピー用)", "",
           f"1まいに 16体ずつ、ぜんぶで {total}まい です。1まいずつ チャッピーに 送って ください。",
           "できた 画像を そのまま 送って もらえれば、1体ずつ 切り分けて アプリに 入れます。", ""]
    for n in range(total):
        part = L[n * 16:(n + 1) * 16]
        rule = COMMON if len(part) == 16 else COMMON.replace('4×4 の 16マスに 1体ずつ ならべ', f'4×4 の マスの 左上から じゅんに {len(part)}体を 1体ずつ ならべ(のこりの マスは まっ白)')
        out += [f"## {g}年 {n + 1}まいめ({part[0]['k']}〜{part[-1]['k']})", "", "```", f"漢字を テーマに した キャラクターを {len(part)}体 かいて ください。", "", rule, "", "【ならべる じゅん】左上から 右へ、1だんめ → 4だんめ"]
        out += [f"{i + 1}. {x['name']}(「{x['k']}」の キャラ):{x['motif'].replace(' ', '')}" for i, x in enumerate(part)]
        out += ["```", ""]
    (root / 'prompts' / f'chara_{g}.md').write_text('\n'.join(out), encoding='utf-8')
    print(g, '年', len(L), '体', total, 'まい')
# ぜんぶを 1つの ファイルに(チャッピーに 添付して「1まいめ」「次」と 言うだけで すすむ)
out = ["この ファイルは、漢字アプリ「カンジタマゴ」の キャラクターの 絵の 注文書です。", "",
       "【すすめかた】",
       "・1回の 返事で 画像を 1まいだけ 作って ください。私が「次」と 言ったら、つぎの 番号の 画像を 作って ください。",
       "・私が「12まいめ」の ように 番号を 言ったら、その 番号の 画像を 作って ください。",
       "・画像と いっしょに、何まいめかを 文章で 書いて ください(絵の 中には 書かない)。",
       "・まず 1まいめから 始めて ください。", "", COMMON,
       "・16体に 足りない ときは、左上から じゅんに ならべ、のこりの マスは まっ白に する。", "",
       "ならべる じゅんは、どの 画像も 左上から 右へ、1だんめ → 4だんめ です。", ""]
no = 0
for g in range(1, 7):
    L = [x for x in K if x['g'] == g]
    for n in range(0, len(L), 16):
        part = L[n:n + 16]; no += 1
        out += [f"■ {no}まいめ({g}年 {part[0]['k']}〜{part[-1]['k']}、{len(part)}体)"]
        out += [f"{i + 1}. {x['name']}(「{x['k']}」の キャラ):{x['motif'].replace(' ', '')}" for i, x in enumerate(part)] + [""]
(root / 'prompts' / 'chara_all.txt').write_text('\n'.join(out), encoding='utf-8')
print('ぜんぶ', no, 'まい')
