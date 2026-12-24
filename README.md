# カンジタマゴ

小学1年〜6年の 漢字 1026字を(学年は 上の ボタンで きりかえ)、画面で れんしゅうする アプリ(プリントでは ありません)。

- **みる**:書き順アニメ(1画ずつ も)・音読み・訓読み・ことば(🔊で よみあげ)
- **よみ**:ことばの 中の 漢字の 読みかたを 3つから えらぶ(3問)
- **なぞる**:うすい 字を 指で なぞる。1画ずつ 形・むき・書き順を 見る
- **かく**:□に 入る 漢字を 何も 見ずに 書く。❤️3〜5つ(画数で かわる)。ごうかくすると たまごが かえって キャラが なかまに なる
- **ずかん**:なかまに なった キャラを 見る
- **えらんで テスト**:えらんだ 漢字の かくテストを つづけて
- **きろく**(💾):きろくを ファイル(.txt)に ほぞん・QRコードか コードで ほかの 端末へ うつす・もどす(いまの きろくと あわせる/いれかえる)。サーバーには 送りません
- きろくは その 端末(ブラウザ)に じどうで のこります。ダブルタップ・ピンチで 大きく なりません。

## つくり

- `data/kanji1.txt` … 80字の 読み・ことば・キャラの 名前と もと(`漢字|音|訓|ことば|名前|もと`。ことばは `{漢字|よみ}`)
- `data/src/g2.txt`〜`g6.txt` … 小2〜小6(`漢字 ことば=よみ …;名前;もと`。よみは `build_data.py` が 1字ずつ わりあて、合わないと NG を 出す)
- `data/readings.json` … 音読み・訓読み
- `data/strokes.json` … 書き順の 線([KanjiVG](https://kanjivg.tagaini.net)、© Ulrich Apel、CC BY-SA 3.0)
- `src/app.html` … アプリ本体
- `vendor/qrcode.min.js` … QRコード([qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator)、© Kazuhiko Arase、MIT)
- `node tools/test_kiroku.js` … きろくの ほぞん・ひっこしの たしかめ
- `python3 tools/build_data.py && python3 tools/build.py` → `docs/index.html`(GitHub Pages)
- キャラの 絵:`docs/assets/chara/<漢字の 番号 16進>.png`(例 山 → `5c71.png`)を おくと 仮の 絵の かわりに 出ます
- `python3 tools/make_prompts.py` → `prompts/chara_1.md`〜`chara_6.md`(チャッピーへの 頼み文)
- `python3 tools/cut_chara.py 7 絵.png` … チャッピーの 4×4 の 絵(7まいめ)を 切り分けて `docs/assets/chara/` に 入れる
- `node tools/test.js` … 判定と 画面の たしかめ
- `node tools/test_all.js` … 1026字 ぜんぶの クイズと かくテストの たしかめ
