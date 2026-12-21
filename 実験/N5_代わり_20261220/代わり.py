import sys, os, json, copy, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'N4_過ごした長さ_20261220'))
import 長さ as N4
from 長さ import N3, 速, 迷, d, 率, κ々, 固まる, 育てる
def 離れる(c, b, 物, 種, 去, 刻=5000):
    c, b = copy.deepcopy((c, b)); w = np.random.default_rng([種, 12]); c.g = np.random.default_rng([種, 13]); c.V = np.array([0.3, 0.3]); L = np.zeros(刻); 近 = np.zeros(刻, bool); 残 = 1 - 去
    for t in range(刻):
        在 = w.random(5) < 0.5; 揺 = w.normal(0, 0.2, (5, d)); r = w.random(); 在[去] = False; いる = np.where(在)[0]; X = (物 + 揺)[いる]; V = c.V.copy(); L[t] = V[1]; a = c.選ぶ(X, V); Δ = np.zeros(2)
        if a < len(いる):
            j = いる[a]; 応た = j == 残 and r < 0.8; 近[t] = j == 残
            Δ = np.array([(-0.1 if V[0] > 0.3 else 0.0) if 応た else -0.02 if j == 2 else 0.0, b.減り(X[a], V, 0.3 if 応た else 0.0)]); Δ = np.clip(V + Δ, 0, 1) - V; c.学ぶ(X[a], V, Δ)
        c.V = np.clip(V + Δ + [0.015 * 0.5, 0.01], 0, 1)
    return c, b, L, 近
def one(j):
    体名, 種, η, τ, κ = j; 体 = {'同': N3.体慣れ, '固': 固まる}[体名]; 出 = dict(体=体名, 種=種, η=η, τ=τ, κ=κ)
    for 刻 in (500, 5000):
        子 = [育てる(体, 種, η, τ, κ, [0.8 if i == 育 else 0.1 for i in (0, 1)], 刻) for 育 in (0, 1)]; 行 = {'失': [], '続': []}
        for 去 in (0, 1):
            for 名, 育 in (('失', 去), ('続', 1 - 去)):
                c0, b0, 物 = 子[育]; c, b, L, 近 = 離れる(c0, b0, 物, 種, 去)
                行[名].append(dict(初=float(L[:1000].mean()), 終=float(L[4000:].mean()), 近初=float(近[:1000].mean()), 近終=float(近[4000:].mean()), 再会=率(N3.試す(c, b, 物, 種, 去, 0, 300, (0.6, 0.6)), 去), c元=b.c(物[去]), c新=b.c(物[1 - 去])))
        出[str(刻)] = {名: {k: [x[k] for x in v] for k in v[0]} for 名, v in 行.items()}
    return 出
比 = lambda r, 刻, k: float(np.mean(r[刻]['失'][k]) / np.mean(r[刻]['続'][k]) - 1)
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': [1, 2], '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 仕 = [(体, s, η, τ, κ) for 体 in ('同', '固') for κ in κ々 if 体 == '固' or κ for η in 速 for τ in 迷 for s in S]
    with Pool(8) as p: R = p.map(one, 仕, chunksize=4)
    json.dump(R, open(f'行_{段}.json', 'x'), ensure_ascii=False); N = len(S); ok = lambda L: sum(L) >= .8 * N
    for 体 in ('同', '固'):
        全 = np.zeros(4, int)
        for κ in κ々:
            Q = [r for r in R if (r['体'], r['κ']) == (体, κ)]; 数 = np.zeros(4, int)
            if not Q: continue
            for η in 速:
                for τ in 迷:
                    q = [r for r in Q if (r['η'], r['τ']) == (η, τ)]
                    数 += [ok([比(r, '5000', '初') >= .1 for r in q]), ok([比(r, '5000', '終') >= .1 for r in q]), ok([min(r['5000']['失']['再会']) > .5 for r in q]), ok([比(r, '5000', '終') - 比(r, '500', '終') >= .05 for r in q])]
            全 += 数 * (κ > 0); print('==', 段, 体, κ, 'G1 G2 G3 G4', 数.tolist()); m = lambda 刻, 名, k: round(float(np.nanmean([r[刻][名][k] for r in Q])), 3)
            for 刻 in ('500', '5000'): print('   ', 刻, '寂しさ 失/続 初', m(刻, '失', '初'), m(刻, '続', '初'), '終', m(刻, '失', '終'), m(刻, '続', '終'), '近づく 初', m(刻, '失', '近初'), m(刻, '続', '近初'), '終', m(刻, '失', '近終'), m(刻, '続', '近終'), '再会', m(刻, '失', '再会'), m(刻, '続', '再会'), 'c元/新', m(刻, '失', 'c元'), m(刻, '失', 'c新'), '続のc新', m(刻, '続', 'c新'))
        print('====', 段, 体, '全部（κ>0 の48マス・線28）G1 G2 G3 G4', 全.tolist())
