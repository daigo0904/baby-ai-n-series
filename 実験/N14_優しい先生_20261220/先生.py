import sys, json, numpy as np
from itertools import product
from multiprocessing import Pool
式々 = ('その人だけ', '層を足す', '回数で', '人数で'); 女, 男, 大, 小 = 0, 1, 1, 0
class 子:
    def __init__(s, 式, a, b): s.式, s.a, s.b, s.特, s.n, s.破, s.w = 式, a, b, {}, {}, {}, {}
    def 写(s): c = 子(s.式, s.a, s.b); c.特, c.n, c.破, c.w = (dict(x) for x in (s.特, s.n, s.破, s.w)); return c
    def 層(s, 特, 名): return [('人間', 1.0)] + [((i, v), s.b) for i, v in enumerate(特)] + [(('人', 名), 1.0)]
    def D(s, 特, 名=None):
        if s.式 == '層を足す': return float(np.clip(.5 + sum(g * s.w.get(k, 0.0) for k, g in s.層(特, 名)), 0, 1))
        λ, m = s.a, s.b; 上, 下 = (.5 * m, m) if s.式 == '回数で' else (.5, 1.0)
        if s.式 != 'その人だけ':
            for p, f in s.特.items():
                if p == 名: continue
                似 = λ ** sum(x != y for x, y in zip(f, 特))
                if s.式 == '回数で': 上 += 似 * s.破[p]; 下 += 似 * s.n[p]
                else: 上 += 似 * (s.破[p] + .5 * m) / (s.n[p] + m); 下 += 似
        return float((m * 上 / 下 + s.破.get(名, 0)) / (m + s.n.get(名, 0)))
    def 起きる(s, 特, 名, 悪):
        if s.式 == '層を足す':
            L = s.層(特, 名); e = 悪 - (.5 + sum(g * s.w.get(k, 0.0) for k, g in L)); 計 = sum(g * g for _, g in L)
            for k, g in L: s.w[k] = s.w.get(k, 0.0) + s.a * e * g / 計
        s.特[名] = 特; s.n[名] = s.n.get(名, 0) + 1; s.破[名] = s.破.get(名, 0) + 悪
def 知らない(c, 性, 年): return float(np.mean([c.D((性, 年, v, h)) for v, h in product((0, 1), (0, 1))]))
def one(v):
    種, 式, N, a, b = v; g = np.random.default_rng([種, N]); 見 = lambda 性, 年: (性, 年, int(g.integers(2)), int(g.integers(2))); c = 子(式, a, b)
    人 = [('母', 見(女, 大), .1, 200)] + [(f'女{i}', 見(女, 大), .3, 10) for i in range(6)] + [(f'男{i}', 見(男, 大), .9, 10) for i in range(N)]; 列 = [(f, 名, int(g.random() < p)) for 名, f, p, n in 人 for _ in range(n)]
    for i in g.permutation(len(列)): c.起きる(*列[i])
    出 = dict(種=種, 式=式, N=N, a=a, b=b); 先 = 見(男, 大); u = g.random(300) < .05; 新 = [見(男, 大) for _ in range(5)]; K, W = 見(男, 大), 見(女, 大)
    出['前'] = dict(先生=c.D(先, '先生'), 男=知らない(c, 男, 大), 女=知らない(c, 女, 大), 男の子=知らない(c, 男, 小), 女の子=知らない(c, 女, 小))
    z = c.写(); [z.起きる(先, '先生', int(x)) for x in u]; 出['後'] = dict(先生=z.D(先, '先生'), 男=知らない(z, 男, 大), 女=知らない(z, 女, 大))
    z = c.写(); [z.起きる(新[i % 5], f'新{i % 5}', int(x)) for i, x in enumerate(u)]; 出['五人後'] = 知らない(z, 男, 大)
    for 名, y in (('一人良', 0), ('一人悪', 1)): z = c.写(); [z.起きる(K, '新', y) for _ in range(10)]; 出[名] = 知らない(z, 男, 大)
    for 名, y in (('女悪', 1), ('女良', 0)):
        z = c.写()
        for _ in range(10): z.起きる(K, 'K', 0); z.起きる(W, 'W', y)
        出[名] = [z.D(K, 'K'), z.D(W, 'W')]
    for 名, 性 in (('母だけ', 女), ('父だけ', 男)):
        z = 子(式, a, b); f = 見(性, 大); [z.起きる(f, '親', int(x)) for x in g.random(200) < .1]; 出[名] = [知らない(z, 男, 大), 知らない(z, 女, 大)]
    return 出
下 = lambda r, k: r['前'][k] - r['後'][k]
判人 = {'①先生': lambda r: r['後']['先生'] <= .3, '②少し上がる': lambda r: 下(r, '男') >= .02, '③微々たる': lambda r: 下(r, '男') <= .25 * 下(r, '先生'), '④ネック': lambda r: r['後']['男'] - r['後']['女'] >= .1,
      '⑤育ての性別': lambda r: r['母だけ'][0] - r['母だけ'][1] >= .02 and r['父だけ'][1] - r['父だけ'][0] >= .02, '⑥その人が勝つ': lambda r: r['女悪'][0] < r['女悪'][1] and r['女良'][0] - r['女良'][1] >= .01,
      '⑦似た順': lambda r: r['前']['男'] - r['前']['男の子'] >= .02 and r['前']['男の子'] - r['前']['女の子'] >= .02, '⑧悪いが広がる': lambda r: r['一人悪'] - r['前']['男'] > r['前']['男'] - r['一人良']}
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': range(1, 11), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]
    範 = lambda 式: list(product((3, 8, 15), (.05, .1, .2), (.5, 1, 2)) if 式 == '層を足す' else product((3, 8, 15), (.2, .4, .6), (2, 5, 10)))
    with Pool(8) as p: 行 = p.map(one, [(s, 式, *h) for 式 in 式々 for h in 範(式) for s in S], chunksize=4)
    json.dump(行, open(f'行_{段}.json', 'x'), ensure_ascii=False); print('==', 段, len(行), '行')
    for 式 in 式々:
        R = [r for r in 行 if r['式'] == 式]; M = {h: {k: sum(f(r) for r in R if (r['N'], r['a'], r['b']) == h) >= .8 * len(S) for k, f in 判人.items()} for h in 範(式)}; 数 = {k: sum(m[k] for m in M.values()) for k in 判人}
        print(式, ' '.join(f"{k}{n}{'○' if n >= 14 else '×'}" for k, n in 数.items()), '| ○', sum(n >= 14 for n in 数.values()), '/8 同じマスで最大', max(sum(m.values()) for m in M.values()), '①〜⑦全部のマス', sum(all(v for k, v in m.items() if k[0] != '⑧') for m in M.values()), '③のN別', {N: sum(m['③微々たる'] for h, m in M.items() if h[0] == N) for N in (3, 8, 15)})
        均 = lambda f: round(float(np.mean([f(r) for r in R])), 3); print('    先生', 均(lambda r: r['前']['先生']), '→', 均(lambda r: r['後']['先生']), ' 知らない男', 均(lambda r: r['前']['男']), '→', 均(lambda r: r['後']['男']), '（五人なら', 均(lambda r: r['五人後']), '） 女', 均(lambda r: r['後']['女']), ' 一人悪', 均(lambda r: r['一人悪'] - r['前']['男']), '一人良', 均(lambda r: r['一人良'] - r['前']['男']))
