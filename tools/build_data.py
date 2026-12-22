"""data/kanji1.txt(小1) と data/src/g2〜g6.txt(小2〜小6)、data/strokes.json(KanjiVG) から data/kanji.json を 作る。
kanji1.txt: 漢字|音読み|訓読み|ことば({字|よみ})|名前|キャラの もと
gN.txt:     漢字 ことば=よみ ことば=よみ …;名前;キャラの もと  (音訓は data/readings.json。よみは 1字ずつ 自動で わりあてる)"""
import json, re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
D = root / 'data'
strokes = json.load(open(D / 'strokes.json', encoding='utf-8'))
READ = json.load(open(D / 'readings.json', encoding='utf-8'))     # {字: [音[], 訓[]]} 訓は「ひ-く」
isk = lambda c: '\u4e00' <= c <= '\u9fff' or c == '々'
hira = lambda s: ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s)
# 表に ない 読み(ことばの 中だけの 読み)
EXTRA = {}
for t in '何:なん 日:び,にち,じつ,か,に 一:いっ,いち 上:うわ 金:かな 雨:あま,さめ 声:こわ 白:しら 船:ふな 手:て 目:め 木:こ,ぼく,もく 人:にん,じん,り,と 三:さん 十:じっ,じゅう 八:はっ 百:ひゃっ 今:こん 春:しゅん 四:し 婚:こん 供:ども 天:てん 王:のう,におう 皇:のう 反:たん 応:のう 合:がっ,わい 引:び 言:こと 葉:ば 酒:さか 風:かざ 川:かわ 児:ご 納:なっ 布:とん 臣:じん 城:き 重:え 読:とう,どく 街:がい 崎:さき,ざき 分:ぶ,ぶん,ふん,ぷん 夏:げ,なつ 殿:でん 緒:しょ 太:た,たい 達:だち 旅:たび 主:ぬし,しゅ 師:し 留:る,りゅう 仁:に 兄:きょう 弟:だい,で 語:がたり 切:きっ 付:つけ 守:す 豆:ず 媛:ひめ 滋:し 賀:が 鹿:か 沖:おき 合:あい,がっ 神:か,じん 奈:な 良:ら 夫:ふう 工:く,こう 支:し 度:たく 団:とん 綿:めん 財:さい 石:しゃく,せき 織:おり 置:おき 建:たて 包:つつみ 井:じょう 伝:つだ 馬:ま 群:ぐん 阪:さか 大:おお,だい 割:わり 婦:ふ 岐:ぎ 試:し 愛:え 県:けん 川:がわ,かわ 番:ばん 受:うけ 物:もの 木:も,こ,ぼく,もく 絹:きぬ 布:ふ'.split():
    k, v = t.split(':'); EXTRA.setdefault(k, []).extend(v.split(','))
DAK = dict(zip('かきくけこさしすせそたちつてとはひふへほ', 'がぎぐげござじずぜぞだぢづでどばびぶべぼ')); HAN = dict(zip('はひふへほ', 'ぱぴぷぺぽ'))
def cands(c):
    base = set(EXTRA.get(c, []))
    if c in READ:
        for o in READ[c][0]: base.add(hira(o))
        for k in READ[c][1]: base.add(k.split('-')[0]); base.add(k.replace('-', ''))
    out = {}
    for b in base:
        out[b] = 0
    for b in list(base):
        vs = {b}
        if len(b) > 1 and b[-1] in 'くちつきう': vs.add(b[:-1] + 'っ')
        for v in vs:
            for m in (DAK, HAN):
                if v[0] in m: out.setdefault(m[v[0]] + v[1:], 2)
            out.setdefault(v, 1)
    return out
def align(word, yomi):
    best = [None, 1e9]
    def rec(i, j, cost, acc):
        if cost >= best[1]: return
        if i == len(word):
            if j == len(yomi): best[0], best[1] = acc, cost
            return
        c = word[i]
        if not isk(c):
            if j < len(yomi) and hira(c) == yomi[j]: rec(i + 1, j + 1, cost, acc + [(c, '')])
            return
        cs = cands(word[i - 1] if c == '々' else c)
        for y, p in cs.items():
            if yomi.startswith(y, j): rec(i + 1, j + len(y), cost + p, acc + [(c, y)])
        if c not in READ:                       # 小学校で 習わない 字
            for n in range(1, 5):
                if j + n <= len(yomi): rec(i + 1, j + n, cost + 20, acc + [(c, yomi[j:j + n])])
    rec(0, 0, 0, [])
    if not best[0]: return None
    out = []
    for c, y in best[0]:
        if not y and out and not out[-1][1]: out[-1][0] += c
        else: out.append([c, y])
    return out
def split(line):
    out, cur, depth = [], '', 0
    for ch in line:
        if ch == '{': depth += 1
        elif ch == '}': depth -= 1
        if ch == '|' and depth == 0: out.append(cur); cur = ''
        else: cur += ch
    out.append(cur); return out
rows, bad = [], []
for l in open(D / 'kanji1.txt', encoding='utf-8'):
    l = l.rstrip('\n')
    if not l or l.startswith('#'): continue
    k, on, kun, words, name, motif = split(l)
    ws = []
    for w in words.split('/'):
        segs = re.findall(r'\{([^|}]+)\|([^}]+)\}|([^{}]+)', w)
        ws.append([[a, b] if a else [c, ''] for a, b, c in segs])
        assert any(s[0] == k for s in ws[-1]), (k, w)
    rows.append({'k': k, 'g': 1, 'on': [x for x in on.split('・') if x], 'kun': [x for x in kun.split('・') if x], 'w': ws, 'name': name, 'motif': motif, 's': strokes[k]})
for g in range(2, 7):
    for l in open(D / 'src' / f'g{g}.txt', encoding='utf-8'):
        l = l.strip()
        if not l: continue
        head, name, motif = l.split(';')
        k, *words = head.split()
        ws = []
        for w in words:
            a, y = w.split('='); s = align(a, y)
            if a.count(k) < 1 or not s: bad.append((g, k, w)); continue
            ws.append(s)
        on, kun = READ[k]
        fk = [re.sub(r'^(.*?)-(.*)$', r'\1(\2)', x) for x in kun]
        rows.append({'k': k, 'g': g, 'on': on, 'kun': fk, 'w': ws, 'name': name, 'motif': motif, 's': strokes[k]})
names = {}
for r in rows:
    if r['name'] in names: bad.append(('同じ名前', names[r['name']], r['k'], r['name']))
    names[r['name']] = r['k']
for b in bad: print('NG', *b)
json.dump(rows, open(D / 'kanji.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(rows), 'kanji', {g: sum(r['g'] == g for r in rows) for g in range(1, 7)})
sys.exit(1 if bad else 0)
