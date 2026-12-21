import sys, json, copy, numpy as np
from multiprocessing import Pool
d = 8; 家々 = {'守': (.9, .9, .9, .9), '破': (.2, .2, .2, .2), '混': (.9, .2, .9, .2)}; 式々 = ('表', '記', '記気', '輪')
def 単(g): v = g.normal(size=d); return v / np.linalg.norm(v)
class 子:
    def __init__(s, 式, γ, λ, τ): s.式, s.γ, s.λ, s.τ = 式, γ, λ, τ; s.X = []; s.F = []; s.Δ = []; s.m = 0.0; s.重 = np.zeros(4)   # 人・物・種類・お腹（log）
    def 鍵(s, 人, 物, 種, b): return np.concatenate([人, 物, np.eye(3)[種], [b]])       # 種類 0今食べる 1待つ 2関係ないこと
    def 伸(s, 重): return np.exp(np.repeat(重, (d, d, 3, 1)))
    def 学ぶ重み(s):
        if s.式 == '表': return
        X = np.array(s.X); Δ = np.array(s.Δ); D = [((X[:, None, a:e] - X[None, :, a:e]) ** 2).sum(2) for a, e in ((0, d), (d, 2 * d), (2 * d, 2 * d + 3), (2 * d + 3, 2 * d + 4))]
        def 外れ(重):
            Q = -sum(np.exp(2 * w) * q for w, q in zip(重, D)); np.fill_diagonal(Q, -1e9); Q -= Q.max(1, keepdims=True); W = np.exp(Q); W /= W.sum(1, keepdims=True); return ((W @ Δ - Δ) ** 2).mean()
        重 = s.重.copy(); 今 = 外れ(重); 幅 = 0.5
        while 幅 > 0.05:
            良 = False
            for i in range(4):
                for h in (幅, -幅):
                    z = 重.copy(); z[i] = np.clip(z[i] + h, -3, 3); e = 外れ(z)
                    if e < 今 - 1e-9: 重, 今, 良 = z, e, True
            if not 良: 幅 /= 2
        s.重 = 重
    def 見通し(s, Q, f):
        X = np.array(s.X); Δ = np.array(s.Δ)
        if s.式 == '表': 
            A = lambda X: np.hstack([np.ones((len(X), 1)), X, X[:, 2 * d:2 * d + 3] * X[:, -1:], X[:, 2 * d + 1:2 * d + 2] * X[:, :d]]); P = A(X); return A(Q) @ np.linalg.solve(P.T @ P + np.eye(P.shape[1]), P.T @ Δ)
        伸 = s.伸(s.重); L = -(((Q[:, None] - X[None]) * 伸) ** 2).sum(2)
        if s.式 != '記': L = L - s.γ * (f - np.array(s.F)) ** 2
        W = np.exp(L - L.max(1, keepdims=True)); return (W / W.sum(1, keepdims=True)) @ Δ
    def 考える(s, 人, 物, b, 届=True):
        Q = np.array([s.鍵(人, 物, k, b) for k in ((0, 1) if 届 else (1,))]); f = s.m
        if not s.X: return np.full(len(Q), 1 / len(Q)), np.zeros(len(Q)), f
        for _ in range(5 if s.式 == '輪' else 1): y = s.見通し(Q, f); f = s.m + y.min()
        z = -(y - y.min()) / s.τ; p = np.exp(z); return p / p.sum(), y, f
    def 起きる(s, 鍵, Δ, 予): s.m = float(np.clip(s.λ * s.m + Δ - 予, -1, 1)); s.X.append(鍵); s.Δ.append(Δ); s.F.append(s.m)
    def 待つ(s, 人, 物, b): return float(s.考える(人, 物, b)[0][1])
def 約束(c, 人, 物, b, 守): y = c.考える(人, 物, b)[1]; c.起きる(c.鍵(人, 物, 1, b), -0.6 * 守 + 0.4 * b, y[1])
def 出来事(c, Δ, b): q = c.鍵(np.zeros(d), np.zeros(d), 2, b); y = c.見通し(q[None], c.m)[0] if c.X else 0.0; c.起きる(q, Δ, y)
def 育つ(種, 家, 式, γ, λ, τ, 日=300):
    g = np.random.default_rng([種, 1]); 共 = 単(g); 人 = [(共 + 単(g)) / np.sqrt(2) for _ in range(5)]; 物 = [単(g) for _ in range(6)]; w = np.random.default_rng([種, 2]); c = 子(式, γ, λ, τ)
    for t in range(日):
        if t in (50, 100, 200): c.学ぶ重み()
        u, i, j, b, r, v, e = w.random(), w.integers(4), w.integers(6), w.random(), w.random(), w.random(), w.uniform(-.6, .6)
        if u < 0.3: 出来事(c, e, b); continue
        p, y, _ = c.考える(人[i], 物[j], b); a = int(v < p[1]) if t >= 20 else int(v < .5)
        c.起きる(c.鍵(人[i], 物[j], a, b), (-0.6 * (r < 家々[家][i]) + 0.4 * b) if a else -0.3, y[a])
    c.学ぶ重み(); c.m = 0.0; return c, 人, 物
def one(j):
    種, 式, γ, λ, τ = j; 出 = dict(種=種, 式=式, γ=γ, λ=λ, τ=τ); 子ら = {家: 育つ(種, 家, 式, γ, λ, τ) for 家 in 家々}; 夜 = lambda c: setattr(c, 'm', c.λ * c.m)
    c, 人, 物 = 子ら['混']; L = []
    for 守 in (1, 0):
        z = copy.deepcopy(c)
        for k in (3, 4): 約束(z, 人[4], 物[k], .4, 守)
        L.append(z.待つ(人[4], 物[0], .4))
    出['約束'] = L; c, 人, 物 = 子ら['守']; L = []
    for Δ in (0.0, .6): z = copy.deepcopy(c); 出来事(z, Δ, .4); 夜(z); L.append(z.待つ(人[0], 物[0], .4))
    出['気分'] = L; 出['空腹'] = [c.待つ(人[0], 物[0], b) for b in (.2, .9)]
    for 名, 家 in (('たろう', '守'), ('じろう', '破')):
        c, 人, 物 = 子ら[家]; z = copy.deepcopy(c); 約束(z, 人[0], 物[3], .4, 0); 直 = z.m; 夜(z); 他 = copy.deepcopy(c); 約束(他, 人[2], 物[3], .4, 0); 夜(他)
        出[名] = [c.待つ(人[0], 物[0], .4), z.待つ(人[0], 物[0], .4)]; 出[名 + '別の人'] = 他.待つ(人[0], 物[0], .4); 出[名 + '気持ち'] = [直, z.考える(人[0], 物[0], .4, True)[2], z.考える(人[0], 物[0], .4, False)[2]]; 出[名 + '重'] = c.重.tolist()
    return 出
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': range(1, 5), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 範 = [(γ, λ, τ) for γ in (1, 4, 16) for λ in (.5, .8, .95) for τ in (.05, .1)]
    with Pool(8) as p: R = p.map(one, [(s, 式, *h) for 式 in 式々 for h in 範 for s in S], chunksize=4)
    json.dump(R, open(f'行_{段}.json', 'x'), ensure_ascii=False); 項 = ('約束', '気分', 'たろう', 'じろう', '空腹')
    for 式 in 式々:
        Q = [r for r in R if r['式'] == 式]; 数 = {k: sum(sum(r[k][0] - r[k][1] >= .1 for r in Q if (r['γ'], r['λ'], r['τ']) == h) >= .8 * len(S) for h in 範) for k in 項}; m = lambda k: np.round(np.mean([r[k] for r in Q], 0), 2).tolist()
        print('==', 段, 式, 'マスの数/18', 数, '○', sum(v >= 11 for v in 数.values()), '\n    待つ確率', {k: m(k) for k in 項}, '別の人に裏切られた後', m('たろう別の人'), m('じろう別の人'), '\n    気持ち（直後・届く・届かない）', m('たろう気持ち'), m('じろう気持ち'), '重み(人物種腹)', m('たろう重'), m('じろう重'))
