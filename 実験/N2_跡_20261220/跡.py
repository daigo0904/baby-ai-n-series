import sys, os, json, copy, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'N1_双子_20261219'))
import 双子 as N1
from 双子 import 速, 迷, d, 体目, 世界, 育てる, 試す
K = 24; 腕々 = ('線', '固', '動10', '動30', '動100')
class 層子(N1.子):
    動く = False; c = 1.0
    def __init__(s, η, τ, g, 種=0):
        super().__init__(η, τ, g); s.U = np.random.default_rng([種, 9]).normal(size=(K, d)) / np.sqrt(d); s.W = np.zeros((2, K, 3))
    def 見え(s, X): return np.tanh(X @ s.U.T)
    def 思う(s, X, V): return np.einsum('kij,ni,j->nk', s.W, s.見え(X), 体目(V))
    def 学ぶ(s, x, V, Δ):
        b = 体目(V); h = np.tanh(s.U @ x); M = s.W @ b; e = Δ - M @ h; f = np.outer(h, b); 量 = (f ** 2).sum(); dU = 0
        if s.動く:
            J = s.c * M * (1 - h ** 2); 量 += (J ** 2).sum() * (x ** 2).sum() / 2; dU = np.outer(s.c * e @ J, x)   # 出口2つの平均
        s.W += s.η * e[:, None, None] * f[None] / 量; s.U = s.U + s.η * dU / 量
def 作る(腕, 種, η, τ, 応):
    元 = N1.子
    if 腕 != '線':
        def 工(η, τ, g): c = 層子(η, τ, g, 種); c.動く = 腕 != '固'; c.c = float(腕[1:] or 1); c.U0 = c.U.copy(); return c
        N1.子 = 工
    try: return 育てる(種, η, τ, 応)
    finally: N1.子 = 元
def 仲直り(c, 物, 種, 育, V):
    c = copy.deepcopy(c); w = np.random.default_rng([種, 8]); V = np.array(V); Δ = np.array([-0.1, -0.3 * V[1]]); 出 = []
    for n in range(1, 31):
        for i in ((0, 1) if n % 2 else (1, 0)): c.学ぶ(物[i] + w.normal(0, 0.2, d), V, Δ)
        if n in (3, 10, 30): 出.append(N1.率(試す(copy.deepcopy(c), 物, 種, 育, 0, 100, V), 育))
    return 出
def one(j):
    腕, 種, η, τ = j; 行 = {'関': [], '対': []}; 知 = []
    for 育 in (0, 1):
        for 名, 応 in (('関', [0.8 if i == 育 else 0.1 for i in (0, 1)]), ('対', [0.45, 0.45])):
            c, 物, _ = 作る(腕, 種, η, τ, 応); D1 = N1.率(試す(c, 物, 種, 育, 0, 300, (0.6, 0.6)), 育); o = 試す(c, 物, 種, 育, 1, 1000, (0.6, 0.3)); p = c.思う(物[:2], np.array([0.6, 0.3]))[:, 0]
            if 名 == '関': 知.append(bool(p[育] > p[1 - 育]))
            q = lambda z, a, b: float((z[a:b] == 育).mean()); 仲 = 仲直り(c, 物, 種, 育, (0.6, 0.3)); 寂 = 仲直り(c, 物, 種, 育, (0.6, 0.6)); 動 = float(np.linalg.norm(c.U - c.U0) / np.linalg.norm(c.U0)) if hasattr(c, 'U0') else 0.0
            行[名].append({'D1': D1, '30': q(o, 0, 30), '100': q(o, 70, 100), '300': q(o, 200, 300), '終': q(o, 800, 1000), '仲': float(np.nanmean(仲)), '仲3': 仲[0], '仲10': 仲[1], '仲30': 仲[2], '寂': float(np.nanmean(寂)), '変': 動})
    平 = lambda L: {k: float(np.mean([x[k] for x in L])) for k in L[0]}
    return dict(腕=腕, 種=種, η=η, τ=τ, D1=[x['D1'] for x in 行['関']], 関=平(行['関']), 対=平(行['対']), 知=all(知))
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': [1, 2], '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 仕 = [(u, s, η, τ) for u in 腕々 for η in 速 for τ in 迷 for s in S]
    with Pool(6) as p: R = p.map(one, 仕, chunksize=4)
    json.dump(R, open(f'行_{段}.json', 'x'), ensure_ascii=False); N = len(S)
    for u in 腕々:
        数 = np.zeros(4, int)
        for η in 速:
            for τ in 迷:
                q = [r for r in R if (r['腕'], r['η'], r['τ']) == (u, η, τ)]; 差 = lambda k: sum(r['関'][k] >= r['対'][k] + 0.10 for r in q)
                n = [sum(min(r['D1']) > 0.7 for r in q), 差('終'), 差('仲'), sum(r['知'] for r in q)]; 数 += np.array(n) >= 0.8 * N; m = lambda g, k: round(float(np.mean([r[g][k] for r in q])), 2)
                print(u, η, τ, 'D1 E1 E2 E3', n, '| 30/100/300/終', [m('関', k) for k in ('30', '100', '300', '終')], '対', [m('対', k) for k in ('30', '100', '300', '終')], '| 仲直り', [m('関', k) for k in ('仲3', '仲10', '仲30')], '対', [m('対', k) for k in ('仲3', '仲10', '仲30')], '| 寂', m('関', '寂'), '対', m('対', '寂'), f'(+0.10 {差("寂")}) 変わり', m('関', '変'))
        print('==', 段, u, 'マスの数 D1 E1 E2 E3', 数.tolist())
