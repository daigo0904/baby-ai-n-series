# 判定とは別。本計測の後に見た「なぜ」。式は「人が来た時だけ」、27マス×30人（本と追試）
import json, numpy as np, ひとつ as H
from multiprocessing import Pool
元の一生 = H.一生
def 変(腕):
    def f(*a):
        列 = 元の一生(*a)
        if 腕 == 'ママの言葉なし': return [(場 if 来 else [c for c in 場 if not c.startswith('ママ')], 悪, 来) for 場, 悪, 来 in 列]
        if 腕 == '呼ぶの手がかりなし': return [([c for c in 場 if c != '呼ぶ'], 悪, 来) for 場, 悪, 来 in 列]
        if 腕 == '呼ぶ場面なし': return [x for x in 列 if not x[2]]
        return 列
    return f
def 仕事(v):
    腕, a = v; H.一生 = 変(腕); r = H.one(a); 跡 = {}
    k = r['k']
    for 構う in (True, False):
        c = H.子(a[1], k, *a[2:])
        for 場, 悪, 来 in H.一生(a[0], '本当', 構う): c.起きる(場, 悪, 来=来)
        跡['構う' if 構う else '構わない'] = {x: float(c.T[x]) for x in ('共', 'ママ', '呼ぶ', '友', '友:半分', 'ママ:守る')}
    return 腕, a, r, 跡
if __name__ == '__main__':
    範 = [(κ, β, g) for κ in (.1, .25, .5) for β in (.05, .1, .2) for g in (0, .4, .8)]; 出 = {}
    for 段, S in (('本', range(1000, 1030)), ('追試', range(2000, 2030))):
        for 腕 in ('元', 'ママの言葉なし', '呼ぶの手がかりなし', '呼ぶ場面なし'):
            with Pool(8) as p: R = p.map(仕事, [(腕, (s, '人が来た時だけ', *h)) for h in 範 for s in S], chunksize=4)
            M = [H.判([x[2] for x in R if x[1][2:] == h]) for h in 範]; 数 = {n: sum(m[n] for m in M) for n in M[0]}
            跡 = {w: {c: round(float(np.mean([x[3][w][c] for x in R])), 2) for c in R[0][3][w]} for w in ('構う', '構わない')}
            出[段 + 腕] = dict(数=数, 跡=跡); print(段, 腕, ' '.join(f'{n[0]}{v}' for n, v in 数.items())); print('   構う', 跡['構う'], '\n   構わない', 跡['構わない'])
    json.dump(出, open('行_原因しらべ.json', 'x'), ensure_ascii=False)
