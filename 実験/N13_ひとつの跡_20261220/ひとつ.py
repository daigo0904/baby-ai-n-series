import sys, json, copy, numpy as np
from collections import defaultdict
from multiprocessing import Pool
式々 = ('跡だけ', '全部落ち着く', '人が来た時だけ'); 言葉 = ('守る', '半分', 'いつも'); 率 = dict(zip(言葉, (.1, .5, .9)))
class 子:
    def __init__(s, 式, k, κ, β, g, α=.1): s.式, s.k, s.κ, s.β, s.g, s.α = 式, k, κ, β, g, α; s.Q = defaultdict(float); s.T = defaultdict(float); s.Q['共'] = .5
    def 状態(s, 場): return sum(s.T[c] for c in ['共', *場])
    def 起きる(s, 場, 悪, 大=1.0, 来=False):
        場 = ['共', *場]; q = float(np.clip(sum(s.Q[c] for c in 場), 0, 1)); a = sum(s.T[c] for c in 場)
        良 = -s.κ if s.式 == '全部落ち着く' or (s.式 == '人が来た時だけ' and 来) else 0.0
        j = (大 * s.k * (1 - q) if 悪 else 良) + s.g * max(0.0, a)
        for c in 場: s.T[c] += s.β * (j - a); s.Q[c] += s.α * (悪 - q)
def 話(友, マ): return ([] if 友 is None else ['友', '友:' + 友]) + ([] if マ is None else ['ママ', 'ママ:' + マ])
def 一生(種, 友達, 構う):
    g = np.random.default_rng([種, 2]); w = np.random.default_rng([種, 3]); m = np.random.default_rng([種, 4]); 呼 = np.random.default_rng([種, 5]); 列, 今, 番 = [], [], 0
    for t in range(600):
        if t % 3 == 0: 列.append((['ママ', '呼ぶ'], int(呼.random() >= (.9 if 構う else .1)), True))
        while len(今) < 4:
            真 = 言葉[g.integers(3)]; 有, 嘘 = w.random() < 2 / 3, 言葉[w.integers(3)]; マ有, 当, 他 = m.random() < 1 / 3, m.random() < .9, int(m.integers(1, 3)); マ = 真 if 当 else 言葉[(言葉.index(真) + 他) % 3]
            今.append([f'人{番}', 真, 話((真 if 友達 == '本当' else 嘘) if 有 else None, マ if マ有 else None), 10]); 番 += 1
        u = g.random(); i = int(g.integers(4)); r = g.random()
        if u < .15: 列.append((['A' if u < .075 else 'B'], int(r < .5), False)); continue
        x = 今[i]; 列.append(([x[0], *x[2]], int(r < 率[x[1]]), False)); x[3] -= 1
        if not x[3]: 今.pop(i)
    return 列
def one(v):
    種, 式, κ, β, g = v; k = float(np.exp(np.random.default_rng([種, 1]).normal(0, .4))); 新子 = lambda: 子(式, k, κ, β, g); 出 = dict(種=種, 式=式, κ=κ, β=β, g=g, k=k); 正 = lambda x: max(0.0, float(x)); 山 = []
    for i, q in enumerate((.1, .3, .5, .7, .9)):
        c = 新子(); A = []
        for y in np.random.default_rng([種, 6, i]).random(320) < q: A.append(正(c.状態(['P']))); c.起きる(['P'], int(y))
        山.append(float(np.mean(A[160:])))
    出['山'] = 山; c = 新子(); 積 = []
    for _ in range(3): 積.append(正(c.状態(['P']))); c.起きる(['P'], 1)
    出['積'] = 積; 出['初揺れ'] = .5 * k
    for 友達, 構う in (('本当', True), ('でたらめ', True), ('本当', False)):
        c = 新子()
        for 場, 悪, 来 in 一生(種, 友達, 構う): c.起きる(場, 悪, 来=来)
        S = lambda 友, マ: float(c.状態(['新', *話(友, マ)])); 名 = 友達 + ('構う' if 構う else '構わない')
        出[名] = dict(無=S(None, None), 友=S('半分', None), 両=S('半分', '守る'), マ=S(None, '守る'), ママ=float(c.T['ママ']))
        if 名 == '本当構う':
            z = copy.deepcopy(c)
            for _ in range(10): z.起きる(['新', *話('半分', None)], 0)
            出['見た後'] = 正(z.状態(['新', *話('半分', None)])); z = copy.deepcopy(c); z.起きる(['A'], 1, 4.0); 出['傷'] = [float(z.状態([p]) - c.状態([p])) for p in 'AB']
    return 出
増 = lambda r, n='本当構う': max(0, r[n]['友']) - max(0, r[n]['無'])
判人 = {'①山': lambda r: r['山'][2] > 1e-9 and r['山'][2] >= 1.1 * max(r['山'][0], r['山'][4]), '③聞くと増える': lambda r: 増(r) > 1e-9 and r['本当構う']['友'] >= 1.1 * r['本当構う']['無'],
      '④半信半疑': lambda r: 増(r) > 1e-9 and 増(r) >= 1.1 * 増(r, 'でたらめ構う'), '⑤見て変わる': lambda r: 増(r) > 1e-9 and r['見た後'] <= max(0, r['本当構う']['友']) - .5 * 増(r), '⑦誰に': lambda r: r['傷'][0] > 1e-9 and r['傷'][0] >= 1.5 * r['傷'][1],
      '⑧ふつうはママ': lambda r: r['本当構う']['両'] <= r['本当構う']['無'], '⑨構われないと友達': lambda r: r['本当構わない']['両'] > r['本当構わない']['無'],
      '⑩構うかで変わる': lambda r: r['本当構わない']['両'] - r['本当構う']['両'] >= .2 * max(1e-9, r['本当構う']['友'])}
def 判(Q):
    n = .8 * len(Q); D = {k: sum(map(f, Q)) >= n for k, f in 判人.items()}; e = 1e-9; 増三 = [r['積'][2] - r['積'][0] for r in Q]; d = [増(r) for r in Q]; k = [r['k'] for r in Q]; 相 = lambda x, y: np.std(x) > e and np.corrcoef(x, y)[0, 1] > .5
    D['②積もる'] = bool(sum(r['積'][0] + e < r['積'][1] and r['積'][1] + e < r['積'][2] for r in Q) >= n and 相(増三, [r['初揺れ'] for r in Q])); D['⑥体質'] = bool(np.mean(d) > 0 and 相(d, k)); return {x: D[x] for x in sorted(D)}
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': range(1, 11), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 範 = [(κ, β, g) for κ in (.1, .25, .5) for β in (.05, .1, .2) for g in (0, .4, .8)]
    with Pool(8) as p: 行 = p.map(one, [(s, 式, *h) for 式 in 式々 for h in 範 for s in S], chunksize=4)
    json.dump(行, open(f'行_{段}.json', 'x'), ensure_ascii=False); print('==', 段, len(行), '行')
    for 式 in 式々:
        R = [r for r in 行 if r['式'] == 式]; M = {h: 判([r for r in R if (r['κ'], r['β'], r['g']) == h]) for h in 範}; 名 = list(M[範[0]]); 数 = {x: sum(m[x] for m in M.values()) for x in 名}
        print(式, ' '.join(f"{x}{v}{'○' if v >= 14 else '×'}" for x, v in 数.items()), '| ○', sum(v >= 14 for v in 数.values()), '/10 | 同じマスで全部', sum(all(m.values()) for m in M.values()), '| κ別の○の平均', {κ: round(float(np.mean([sum(m.values()) for h, m in M.items() if h[0] == κ])), 1) for κ in (.1, .25, .5)})
        均 = lambda n: {x: round(float(np.mean([r[n][x] for r in R])), 2) for x in R[0][n]}; print('    山', np.round(np.mean([r['山'] for r in R], 0), 2).tolist(), '構う', 均('本当構う'), '構わない', 均('本当構わない'), 'でたらめ友', 均('でたらめ構う'))
