import sys, json, numpy as np
from itertools import product
from multiprocessing import Pool
式々 = ('場面なし', '最近ほど重い', '似た場面'); 世界 = ('あとで裏切る', 'ばらばら', 'あとで優しい', 'くじ引き'); m, h = 5, .2; 男, 女 = 1, 0
def 場面(Y):
    Y = np.asarray(Y, float); n = len(Y); 直 = np.full(n + 1, -1.0); 率 = np.full(n + 1, .5)
    if n: 直[1:] = Y
    if n > 1: 率[2:] = np.cumsum(Y)[:-1] / np.arange(1, n)
    return 直, 率  # 位置 t ＝ t 回のできごとの後の場面
class 子:
    def __init__(s, 式, a): s.式, s.a, s.人 = 式, a, {}
    def 足す(s, 名, 特, Y):
        Y = np.asarray(Y, float); 直, 率 = 場面(Y); s.人[名] = (特, Y, 直, 率)
    def k(s, 名, 直今, 率今):
        _, Y, 直, 率 = s.人[名]; n = len(Y)
        if s.式 == '場面なし': return np.ones(n)
        if s.式 == '最近ほど重い': return s.a ** np.arange(n - 1, -1, -1)
        return np.where(直[:n] == 直今, 1.0, s.a) * np.exp(-np.abs(率[:n] - 率今) / h)
    def D(s, 名, λ):
        特, Y, 直, 率 = s.人[名]; 直今, 率今 = 直[-1], 率[-1]; 上, 下 = .5, 1.0
        for p, (f, Yp, _, _) in s.人.items():
            if p == 名: continue
            k = s.k(p, 直今, 率今); K = k.sum(); w = λ ** sum(x != y for x, y in zip(f, 特)) * K / (K + 1); 上 += w * (k @ Yp) / K if K > 0 else 0; 下 += w
        k = s.k(名, 直今, 率今); return float((m * 上 / 下 + k @ Y) / (m + k.sum()))
    def 男全体(s, λ):
        d = {p: s.D(p, λ) for p in s.人}; 出 = []
        for v, 髪 in product((0, 1), (0, 1)):
            w = {p: λ ** sum(x != y for x, y in zip(s.人[p][0], (男, 1, v, 髪))) for p in d}; 出.append((.5 + sum(w[p] * d[p] for p in d)) / (1 + sum(w.values())))
        return float(np.mean(出))
def one(v):
    種, 式, N, λ, a = v; 出 = dict(種=種, 式=式, N=N, λ=λ, a=a)
    for 世 in 世界:
        g = np.random.default_rng([種, N]); 見 = lambda 性: (性, 1, int(g.integers(2)), int(g.integers(2))); c = 子(式, a)
        c.足す('母', 見(女), g.random(200) < .1); [c.足す(f'女{i}', 見(女), g.random(20) < .3) for i in range(6)]
        for i in range(N):
            f = 見(男); 混 = g.permutation([0] * 10 + [1] * 10); 型 = int(g.integers(3)); 型 = {'あとで裏切る': 0, 'ばらばら': 1, 'あとで優しい': 2}.get(世, 型); c.足す(f'男{i}', f, ([0] * 10 + [1] * 10, 混, [1] * 10 + [0] * 10)[型])
        先 = 見(男); o = {}
        for 名, 破 in (('前', 0), ('1回', 1), ('5回', 5)): c.足す('先生', 先, [0] * 300 + [1] * 破); o[名] = [c.D('先生', λ), c.男全体(λ)]
        出[世] = o
    return 出
先, 全 = lambda r, 世, 時: r[世][時][0], lambda r, 世: r[世]['1回'][1] - r[世]['前'][1]
判人 = {'①分かれる': lambda r: 先(r, 'あとで裏切る', '1回') >= .5 and 先(r, 'あとで優しい', '1回') <= .3, '②崩れる子は全体も': lambda r: 全(r, 'あとで裏切る') >= .02, '③許す子は動かない': lambda r: 全(r, 'あとで優しい') < .02,
      '④2はない': lambda r: not any(先(r, w, '1回') - 先(r, w, '前') >= .2 and 全(r, w) < .02 for w in 世界[:3]), '⑥続けば崩れる': lambda r: 先(r, 'あとで優しい', '5回') >= .5}
def 判(Q):
    d = {k: sum(map(f, Q)) >= .8 * len(Q) for k, f in 判人.items()}; x = [先(r, 'くじ引き', '1回') for r in Q]; d['⑤どっちも'] = sum(y <= .3 for y in x) >= .2 * len(Q) and sum(y >= .5 for y in x) >= .2 * len(Q); return {k: d[k] for k in sorted(d)}
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': range(1, 11), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 範 = lambda 式: list(product((3, 8, 15), (.2, .4, .6), (.5, .7, .9) if 式 == '最近ほど重い' else (.05, .2, .5)))
    with Pool(8) as p: 行 = p.map(one, [(s, 式, *x) for 式 in 式々 for x in 範(式) for s in S], chunksize=4)
    json.dump(行, open(f'行_{段}.json', 'x'), ensure_ascii=False); print('==', 段, len(行), '行')
    for 式 in 式々:
        R = [r for r in 行 if r['式'] == 式]; M = {x: 判([r for r in R if (r['N'], r['λ'], r['a']) == x]) for x in 範(式)}; 数 = {k: sum(d[k] for d in M.values()) for k in next(iter(M.values()))}
        print(式, ' '.join(f"{k}{n}{'○' if n >= 14 else '×'}" for k, n in 数.items()), '| 同じマスで最大', max(sum(d.values()) for d in M.values()), '全部', sum(all(d.values()) for d in M.values()))
        for i, 軸 in enumerate(('N', 'λ', 'a')): print('    ', 軸, {x: {k[0]: sum(d[k] for y, d in M.items() if y[i] == x) for k in 数} for x in sorted({y[i] for y in M})})
        for w in 世界: print('    ', w, {t: np.round(np.mean([r[w][t] for r in R], 0), 3).tolist() for t in ('前', '1回', '5回')}, '崩れた子の割合', round(float(np.mean([先(r, w, '1回') >= .5 for r in R])), 2), '許した子', round(float(np.mean([先(r, w, '1回') <= .3 for r in R])), 2))
