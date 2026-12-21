# 判定とは別。先生と過ごした回数を変える。似た場面の式、N=8、λ=.4、μ3通り×30人
import numpy as np, 裏切り as H
for 段, S in (('本', range(1000, 1030)), ('追試', range(2000, 2030))):
    for μ in (.05, .2, .5):
        for n in (10, 30, 100, 300):
            出 = {}
            for 世 in ('あとで裏切る', 'あとで優しい'):
                X = []
                for 種 in S:
                    g = np.random.default_rng([種, 8]); 見 = lambda 性: (性, 1, int(g.integers(2)), int(g.integers(2))); c = H.子('似た場面', μ)
                    c.足す('母', 見(0), g.random(200) < .1); [c.足す(f'女{i}', 見(0), g.random(20) < .3) for i in range(6)]
                    for i in range(8): c.足す(f'男{i}', 見(1), [0] * 10 + [1] * 10 if 世 == 'あとで裏切る' else [1] * 10 + [0] * 10)
                    f = 見(1); c.足す('先生', f, [0] * n); 前 = c.D('先生', .4); c.足す('先生', f, [0] * n + [1]); X.append((前, c.D('先生', .4)))
                出[世] = np.round(np.mean(X, 0), 2).tolist()
            print(段, 'μ', μ, '先生と', n, '回：前→1回後', 出)
