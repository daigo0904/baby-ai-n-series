import sys, json, numpy as np
from multiprocessing import Pool
式々 = ('正確', '優しさ', 'ひとつ', '学ぶ'); 重 = 10
比 = lambda p: np.log(p / (1 - p))
def 信頼(式, 来, 来n, 当, 当n, b):
    if 式 == '正確': T = (当 + 重 * .5) / (当n + 重)
    elif 式 == '優しさ': T = (来 + 重 * .5) / (来n + 重)
    elif 式 == 'ひとつ': T = (来 + 当 + 重 * .5) / (来n + 当n + 重)
    else: T = (当 + 重 * np.clip(.5 + b * ((来 + 1) / (来n + 2) - .5), .02, .98)) / (当n + 重)
    return float(np.clip(T, .02, .98))
def 傾き(種, 速, 混):
    g = np.random.default_rng([種, 2]); x = g.uniform(.1, .9, 30); 当率 = .5 + .45 * (x - .1) / .8
    if 混: 当率 = np.random.default_rng([種, 3]).permutation(当率)
    b = 0.0
    for c, p in zip(x, 当率):
        C = (g.binomial(10, c) + 1) / 12
        for h in g.random(10) < p: b += 速 * (h - (.5 + b * (C - .5))) * (C - .5)
    return float(b)
def one(v):
    種, n, τ, 速 = v; g = np.random.default_rng([種, 1]); u来, u当 = g.random(100), g.random(80); f来, f当 = int((g.random(20) < .5).sum()), int((g.random(20) < .75).sum()); s来, s当 = g.random((2, 5)), g.random((2, 5))
    出 = dict(種=種, n=n, τ=τ, 速=速, b=[傾き(種, 速, m) for m in (False, True)], 式={})
    率 = lambda A, B: float(1 / (1 + np.exp(-(比(A) - 比(B)) / τ)))
    for 式 in 式々:
        o = {}
        for 世, b in zip(('関係あり', '関係なし'), 出['b']):
            F = 信頼(式, f来, 20, f当, 20, b)
            for 名, c, p in (('構う当たる', .9, .9), ('構わない当たる', .1, .9), ('構うでたらめ', .9, .5), ('構わないでたらめ', .1, .5)): o[世 + 名] = 率(信頼(式, int((u来 < c).sum()), 100, int((u当[:n] < p).sum()), n, b), F)
            o[世 + '優しい人'] = 率(信頼(式, int((s来[0] < .9).sum()), 5, int((s当[0] < .5).sum()), 5, b), 信頼(式, int((s来[1] < .1).sum()), 5, int((s当[1] < .9).sum()), 5, b))
        出['式'][式] = o
    return 出
判人 = {'1ふつうはママ': lambda o, w='関係あり': o[w + '構う当たる'] >= .7, '2構われないと下がる': lambda o, w='関係あり': o[w + '構う当たる'] - o[w + '構わない当たる'] >= .2,
      '3入れ替わる': lambda o, w='関係あり': o[w + '構わない当たる'] < .5, '4優しさが勝つ': lambda o, w='関係あり': o[w + '優しい人'] > .5}
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': range(1, 11), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 範 = [(n, τ, v) for n in (5, 20, 80) for τ in (.5, 1, 2) for v in (.05, .1, .2)]
    with Pool(8) as p: 行 = p.map(one, [(s, *h) for h in 範 for s in S], chunksize=8)
    json.dump(行, open(f'行_{段}.json', 'x'), ensure_ascii=False); print('==', 段, len(行), '行', '学んだ傾き b 関係あり/なし', np.round(np.mean([r['b'] for r in 行], 0), 2).tolist(), '(正しい値 0.56/0)')
    for 式 in 式々:
        for 世 in ('関係あり', '関係なし'):
            数 = {k: {n: sum(sum(f(r['式'][式], 世) for r in 行 if (r['n'], r['τ'], r['速']) == (n, τ, v)) >= .8 * len(S) for τ in (.5, 1, 2) for v in (.05, .1, .2)) for n in (5, 20, 80)} for k, f in 判人.items()}
            print(式, 世, {k: f"{sum(d.values())}{'○' if sum(d.values()) >= 14 else '×'} n別{list(d.values())}" for k, d in 数.items()})
            print('     ママ（優しい人）を信じる割合', {k[4:]: {n: round(float(np.mean([r['式'][式][k] for r in 行 if r['n'] == n])), 2) for n in (5, 20, 80)} for k in 行[0]['式'][式] if k.startswith(世)})
