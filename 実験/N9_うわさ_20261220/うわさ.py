import sys, json, copy, numpy as np
from collections import defaultdict
from multiprocessing import Pool
式々 = ('迷', '跡人', '跡言'); 言葉 = ('守る', '半分', 'いつも'); 率 = dict(zip(言葉, (.1, .5, .9)))
class 子:
    def __init__(s, 式, k, α, β, g): s.式, s.k, s.α, s.β, s.g = 式, k, α, β, g; s.Q = defaultdict(float); s.T = defaultdict(float); s.Q['共'] = .5; s.m = 0.0
    def 手(s, 人, 言): return ['共', 人] + ([言] if 言 else [])
    def 体手(s, 人, 言): return s.手(人, 言 if s.式 == '跡言' else None)
    def 見込(s, 人, 言): return float(np.clip(sum(s.Q[c] for c in s.手(人, 言)), 0, 1))
    def 身構え(s, 人, 言=None):
        q = s.見込(人, 言); return 4 * q * (1 - q) * s.m if s.式 == '迷' else max(0.0, sum(s.T[c] for c in s.体手(人, 言)))
    def 会う(s, 人, 言, 破, 大=1.0):
        q, a = s.見込(人, 言), s.身構え(人, 言); j = 破 * 大 * s.k * (1 - q) + s.g * a
        if 破: s.m += s.β * (大 * s.k - s.m)
        for c in s.体手(人, 言): s.T[c] += s.β * (j - a)
        for c in s.手(人, 言): s.Q[c] += s.α * (破 - q)
def 一生(種, 友, 割=(1/3, 1/3, 1/3)):
    """出来事の列。人と結果は 友 によらず同じで、うわさの中身だけ違う"""
    g = np.random.default_rng([種, 2]); w = np.random.default_rng([種, 3]); 列, 今, 番 = [], [], 0
    for t in range(600):
        while len(今) < 4:
            真 = 言葉[int(np.searchsorted(np.cumsum(割)[:2], g.random(), side='right'))]; 話 = w.random() < 2 / 3; 嘘 = 言葉[w.integers(3)]; 今.append([f'人{番}', 真, (真 if 友 == '本当' else 嘘) if 話 else None, 10]); 番 += 1
        u = g.random(); i = int(g.integers(4)); r = g.random()
        if u < .15: 列.append(('A' if u < .075 else 'B', None, int(r < .5))); continue
        x = 今[i]; 列.append((x[0], x[2], int(r < 率[x[1]]))); x[3] -= 1
        if not x[3]: 今.pop(i)
    return 列
def one(v):
    種, 式, α, β, g, 割 = v; k = float(np.exp(np.random.default_rng([種, 1]).normal(0, .4))); 出 = dict(種=種, 式=式, α=α, β=β, g=g, k=k)
    for 友 in ('本当', 'でたらめ'):
        c = 子(式, k, α, β, g)
        for e in 一生(種, 友, 割): c.会う(*e)
        出[友] = {str(x): c.身構え('新', x) for x in (None, *言葉)}
        if 友 == '本当':
            z = copy.deepcopy(c)
            for _ in range(10): z.会う('新', '半分', 0)
            出['見た後'] = z.身構え('新', '半分'); z = copy.deepcopy(c); z.会う('A', None, 1, 4.0); 出['傷'] = [z.身構え(p) - c.身構え(p) for p in 'AB']; 出['傷前'] = [c.身構え(p) for p in 'AB']
    return 出
増 = lambda r, 友='本当': r[友]['半分'] - r[友]['None']
判人 = {'1聞くと増える': lambda r: r['本当']['半分'] >= 1.1 * r['本当']['None'] and 増(r) > 1e-9, '2半信半疑': lambda r: 増(r) > 1e-9 and 増(r) >= 1.1 * 増(r, 'でたらめ'),
      '3見て変わる': lambda r: 増(r) > 1e-9 and r['見た後'] <= r['本当']['半分'] - .5 * 増(r), '5誰に': lambda r: r['傷'][0] > 1e-9 and r['傷'][0] >= 1.5 * r['傷'][1]}
if __name__ == '__main__':
    段 = sys.argv[1]; 世 = sys.argv[2] if len(sys.argv) > 2 else '均等'; 割 = {'均等': (1/3, 1/3, 1/3), '守る人が多い': (.8, .1, .1)}[世]; S = {'試し': range(1, 11), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 範 = [(a, b, g) for a in (.05, .1, .2) for b in (.05, .1, .2) for g in (0, .4, .8)]
    with Pool(8) as p: 行 = p.map(one, [(s, 式, *h, 割) for 式 in 式々 for h in 範 for s in S], chunksize=4)
    json.dump(行, open(f'行_{段}_{世}.json', 'x'), ensure_ascii=False); print('==', 段, 世, len(行), '行')
    for 式 in 式々:
        R = [r for r in 行 if r['式'] == 式]; 組 = [[r for r in R if (r['α'], r['β'], r['g']) == h] for h in 範]; 数 = {n: sum(sum(map(f, Q)) >= .8 * len(S) for Q in 組) for n, f in 判人.items()}
        def 体質(Q): d = [増(r) for r in Q]; return np.std(d) > 1e-9 and np.mean(d) > 0 and np.corrcoef([r['k'] for r in Q], d)[0, 1] > .5
        数['4体質'] = sum(map(体質, 組)); 数 = {n: int(数[n]) for n in sorted(数)}; m = lambda f: round(float(np.mean([f(r) for r in R])), 3)
        print(式, 数, '○', sum(v >= 14 for v in 数.values()), '\n   身構え 本当', {x: m(lambda r: r['本当'][x]) for x in R[0]['本当']}, 'でたらめ', {x: m(lambda r: r['でたらめ'][x]) for x in R[0]['本当']}, '見た後', m(lambda r: r['見た後']), 'Aに傷 A/B の増え', m(lambda r: r['傷'][0]), m(lambda r: r['傷'][1]))
