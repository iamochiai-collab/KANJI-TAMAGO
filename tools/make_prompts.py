"""チャッピー(ChatGPT)に キャラの 絵を 頼む 文を 作る → chara_prompts.md
16体ずつ(4×4)で 5まい。"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
K = json.load(open(root / 'data' / 'kanji1.json', encoding='utf-8'))
COMMON = """【絵の きまり(毎回 同じ)】
・小学1年生向けの 漢字アプリの キャラクター。オリジナルの デザインで、ほかの 作品の キャラに 似せないで ください。
・やわらかい 線の、丸っこくて かわいい ゆるキャラ風。カラフルで 明るい 色。全員 同じ タッチで そろえる。
・1体ずつ 全身。正面〜ななめ前 向き。顔は 大きめで、にっこり 元気な 表情。
・背景は まっ白。かげ・地面・まわりの かざりは なし。
・文字(漢字・ひらがな・数字・名前)は 絵の 中に 一切 入れない。
・4×4 の 16マスに 1体ずつ ならべ、キャラどうしが かさならないように 間を あける。マスの 線や 番号は かかない。
・正方形の 画像。"""
out = ["# カンジタマゴ キャラの 頼み文(チャッピー用)", "",
       "1まいに 16体ずつ、ぜんぶで 5まい です。1まいずつ チャッピーに 送って ください。",
       "できた 画像は そのまま こちらに 送って もらえれば、1体ずつ 切り分けて アプリに 入れます。", ""]
for n in range(5):
    part = K[n * 16:(n + 1) * 16]
    out.append(f"## {n + 1}まいめ({part[0]['k']}〜{part[-1]['k']})")
    out.append("")
    out.append("```")
    out.append("漢字を テーマに した キャラクターを 16体 かいて ください。")
    out.append("")
    out.append(COMMON)
    out.append("")
    out.append("【ならべる じゅん】左上から 右へ、1だんめ → 4だんめ")
    for i, x in enumerate(part):
        out.append(f"{i + 1}. {x['name']}(「{x['k']}」の キャラ):{x['motif'].replace(' ', '')}")
    out.append("```")
    out.append("")
(root / 'chara_prompts.md').write_text('\n'.join(out), encoding='utf-8')
print('chara_prompts.md')
