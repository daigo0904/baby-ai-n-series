import sys, os, json, copy, numpy as np
from multiprocessing import Pool
for p in ('N1_双子_20261219', 'N3_落ち着く体_20261220'): sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', p))
import 双子 as N1, 体慣れ as N3
from 双子 import 速, 迷, d, 世界, 率
κ々 = (0.0, 0.25, 0.5, 0.75, 0.9); 条 = {'500': (500, 1.0), '2000': (2000, 1.0), '5000': (5000, 1.0), '薄長': (8000, 0.25)}
class 固まる(N3.体慣れ):
    def __init__(s, κ, η): super().__init__(κ, η); s.P = np.eye(d)
    def 減り(s, x, V, 外):
        f = min(外 + s.κ * s.c(x), 1.0)
        if s.κ and V[1] > 0.01: k = s.P @ x / (1 + x @ s.P @ x); s.g = s.g + k * (f - s.g @ x); s.P = s.P - np.outer(k, x @ s.P)
        return -f * V[1]
数え = {'応': 0}
def 育てる(体, 種, η, τ, κ, 応, 刻):
    元 = N3.体慣れ; N3.体慣れ = 体
    try: return N3.育てる(種, η, τ, κ, 応, 刻)
    finally: N3.体慣れ = 元
def 教える(c, b, 物, 種, 育, V, 回=100):
    w = np.random.default_rng([種, 11]); V = np.array(V)
    for n in range(回):
        for i in ((0, 1) if n % 2 else (1, 0)): x = 物[i] + w.normal(0, 0.2, d); c.学ぶ(x, V, np.array([-0.02 if i == 育 else -0.10, b.減り(x, V, 0.0)]))
def one(j):
    体名, 種, η, τ, κ = j; 体 = {'同': N3.体慣れ, '固': 固まる}[体名]; 出 = dict(体=体名, 種=種, η=η, τ=τ, κ=κ)
    for 条名, (刻, 倍) in 条.items():
        行 = {'関': [], '対': []}; 知 = {'a': [], 'b': []}
        for 育 in (0, 1):
            for 名, 応 in (('関', [0.8 if i == 育 else 0.1 for i in (0, 1)]), ('対', [0.45, 0.45])):
                c0, b0, 物 = 育てる(体, 種, η, τ, κ, [o * 倍 for o in 応], 刻); r = {'c前': [b0.c(物[i]) for i in (育, 1 - 育)]}
                for 場, V in (('a', (0.6, 0.3)), ('b', (0.6, 0.6))):
                    c, b = copy.deepcopy((c0, b0)); 教える(c, b, 物, 種, 育, V); o = N3.試す(c, b, 物, 種, 育, 1, 1000, V); p = c.思う(物[:2], np.array(V))[:, 0]
                    if 名 == '関': 知[場].append(bool(p[育] > p[1 - 育]))
                    r[場 + '始'] = float((o[:100] == 育).mean()); r[場 + '終'] = float((o[800:] == 育).mean()); r[場 + 'c後'] = [b.c(物[i]) for i in (育, 1 - 育)]; r[場 + '仲'] = float(np.nanmean(N3.仲直り(c, b, 物, 種, 育, V)))
                行[名].append(r)
        平 = lambda L: {k: np.mean([x[k] for x in L], 0).tolist() for k in L[0]}; 出[条名] = dict(関=平(行['関']), 対=平(行['対']), 知a=all(知['a']), 知b=all(知['b']))
    return 出
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': [1, 2], '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 仕 = [(体, s, η, τ, κ) for 体 in ('同', '固') for κ in κ々 if 体 == '固' or κ for η in 速 for τ in 迷 for s in S]
    with Pool(8) as p: R = p.map(one, 仕, chunksize=4)
    json.dump(R, open(f'行_{段}.json', 'x'), ensure_ascii=False); N = len(S); 差 = lambda r, 条, k: r[条]['関'][k] - r[条]['対'][k]
    for 体 in ('同', '固'):
        全 = np.zeros(6, int)
        for κ in κ々:
            数 = np.zeros(6, int); Q = [r for r in R if (r['体'], r['κ']) == (体, κ)]
            if not Q: continue
            for η in 速:
                for τ in 迷:
                    q = [r for r in Q if (r['η'], r['τ']) == (η, τ)]; ka = sum(r['5000']['知a'] for r in q) >= .8 * N; kb = sum(r['5000']['知b'] for r in q) >= .8 * N
                    ok = lambda L: sum(L) >= .8 * N
                    数 += [ok([差(r, '5000', 'b終') >= .1 for r in q]) and kb, ok([差(r, '5000', 'a終') >= .1 for r in q]) and ka, ok([差(r, '5000', 'b終') - 差(r, '500', 'b終') >= .1 for r in q]), ok([差(r, '5000', 'b仲') >= .1 for r in q]), ka, kb]
            m = lambda 条, g, k: np.round(np.mean([r[条][g][k] for r in Q], 0), 2).tolist()
            print('==', 段, 体, κ, 'F1 F2 F3 F4 知a 知b', 数.tolist()); 全 += 数 * (κ > 0)
            for 条名 in 条: print('   ', 条名, 'b終', m(条名, '関', 'b終'), m(条名, '対', 'b終'), 'b始', m(条名, '関', 'b始'), m(条名, '対', 'b始'), 'a終', m(条名, '関', 'a終'), m(条名, '対', 'a終'), 'b仲', m(条名, '関', 'b仲'), m(条名, '対', 'b仲'), 'c前', m(条名, '関', 'c前'), '後b', m(条名, '関', 'bc後'))
        print('====', 段, 体, '全部（κ>0 の48マス・線28）F1 F2 F3 F4 知a 知b', 全.tolist())
