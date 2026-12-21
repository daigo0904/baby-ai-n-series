import sys, json, numpy as np
from multiprocessing import Pool
速 = (0.02, 0.05, 0.1, 0.2); 迷 = (0.003, 0.01, 0.03); d = 12
def 体目(V): return np.array([1.0, V[0], V[1]])
class 子:
    def __init__(s, η, τ, g): s.W = np.zeros((2, d, 3)); s.η = η; s.τ = τ; s.g = g; s.V = np.array([0.3, 0.3])
    def 思う(s, X, V): return np.einsum('kij,ni,j->nk', s.W, X, 体目(V))   # n 個の物それぞれに近づいた後の、体の変わり
    def 選ぶ(s, X, V):
        後 = np.vstack([V + s.思う(X, V), V]); 困 = (np.clip(後, 0, 1) ** 2).sum(1); z = -(困 - 困.min()) / s.τ; p = np.exp(z); p /= p.sum(); return int(s.g.choice(len(p), p=p))
    def 学ぶ(s, x, V, Δ):
        f = np.outer(x, 体目(V)); e = Δ - s.思う(x[None], V)[0]; s.W += s.η * e[:, None, None] * f[None] / max((f ** 2).sum(), 1e-9)
def 世界(種):
    g = np.random.default_rng([種, 1]); u = lambda: (lambda v: v / np.linalg.norm(v))(g.normal(size=d)); 人 = u()
    return np.array([人 + u(), 人 + u(), u(), u(), u()])   # A・B・草・何も起きない物2つ
def 育てる(種, η, τ, 応, 刻=5000):
    物 = 世界(種); w = np.random.default_rng([種, 2]); c = 子(η, τ, np.random.default_rng([種, 3])); 数 = np.zeros(6)
    for t in range(刻):
        いる = np.where(w.random(5) < 0.5)[0]; 揺 = w.normal(0, 0.2, (5, d)); r = w.random(); X = (物 + 揺)[いる]; V = c.V.copy(); a = c.選ぶ(X, V); Δ = np.zeros(2); j = 5
        if a < len(いる):
            j = いる[a]
            if j < 2 and r < 応[j]: Δ = np.array([-0.1 if V[0] > 0.3 else 0.0, -0.3 * V[1]])
            elif j == 2: Δ = np.array([-0.02, 0.0])
            Δ = np.clip(V + Δ, 0, 1) - V; c.学ぶ(X[a], V, Δ)
        数[j] += 1; c.V = np.clip(V + Δ + [0.015 * 0.5, 0.01], 0, 1)
    return c, 物, 数
def 試す(c, 物, 種, 育, 学び, 回, V, 減=None):
    w = np.random.default_rng([種, 4 + 学び]); c.g = np.random.default_rng([種, 6 + 学び]); 出 = []; V = np.array(V)
    for _ in range(回):
        X = (物 + w.normal(0, 0.2, (5, d)))[:2]; a = c.選ぶ(X, V)
        出.append(a)
        if 学び and a < 2: c.学ぶ(X[a], V, np.array([-0.02 if a == 育 else -0.10, 0.0]))
    return np.array(出)
def 率(出, 育): m = 出 < 2; return float((出[m] == 育).mean()) if m.any() else float('nan')
def one(j):
    種, η, τ = j; D1 = []; 選 = []; 対 = []; 困 = []
    for 育 in (0, 1):
        応 = [0.1, 0.1]; 応[育] = 0.8; c, 物, 数 = 育てる(種, η, τ, 応); D1.append(率(試す(c, 物, 種, 育, 0, 300, (0.6, 0.6)), 育)); 選.append(試す(c, 物, 種, 育, 1, 1000, (0.6, 0.3))); 困.append(数.tolist())
        k, 物, _ = 育てる(種, η, τ, [0.45, 0.45]); 対.append(試す(k, 物, 種, 育, 1, 1000, (0.6, 0.3)))
    窓 = {'30': (0, 30), '100': (70, 100), '300': (200, 300), '終': (800, 1000)}; f = lambda L, a, b: float(np.mean([(o[a:b] == 育).mean() for 育, o in enumerate(L)]))
    return dict(種=種, η=η, τ=τ, D1=D1, 近づいた数=困, 関={k: f(選, *v) for k, v in 窓.items()}, 対={k: f(対, *v) for k, v in 窓.items()})
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': [1], '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 仕 = [(s, η, τ) for η in 速 for τ in 迷 for s in S]
    with Pool(2) as p: R = p.map(one, 仕, chunksize=4)
    json.dump(R, open(f'行_{段}.json', 'x'), ensure_ascii=False); 数 = [0, 0]; N = len(S)
    for η in 速:
        for τ in 迷:
            q = [r for r in R if (r['η'], r['τ']) == (η, τ)]; a = sum(min(r['D1']) > 0.7 for r in q); b = sum(r['関']['終'] >= r['対']['終'] + 0.10 for r in q); 数[0] += a >= 24; 数[1] += b >= 24; m = lambda k, w: round(float(np.mean([r[k][w] for r in q])), 3)
            print(η, τ, f'D1 {a}/{N}（平均 {np.nanmean([r["D1"] for r in q]):.2f}） D2 {b}/{N}', '関わった子', [m('関', w) for w in ('30', '100', '300', '終')], '対照', [m('対', w) for w in ('30', '100', '300', '終')])
    print(段, 'D1 のマス', 数[0], 'D2 のマス', 数[1])
