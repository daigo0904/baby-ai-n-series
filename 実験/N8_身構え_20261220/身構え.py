import sys, json, numpy as np
from multiprocessing import Pool
式々 = ('損', '迷', '跡', '跡意外なし'); 率々 = (.1, .3, .5, .7, .9, 1.0)
def 暮らす(式, 破, 大, k, α, β, g):
    """破: 1=破られた の列、大: その時の大きさ。各回の前の身構え a と、揺れ j を返す"""
    q, m, T, A, J = .5, 0.0, 0.0, [], []
    for y, s in zip(破, 大):
        a = {'損': q * m, '迷': 4 * q * (1 - q) * m}.get(式, T); A.append(a)
        打 = y * s * k * ((1 - q) if 式 == '跡' else 1); j = 打 + g * a; J.append(j)
        if y: m += β * (s * k - m)
        T += β * (j - T); q += α * (y - q)
    return np.array(A), np.array(J)
def one(v):
    種, 式, α, β, g = v; r = np.random.default_rng([種, 1]); k = float(np.exp(r.normal(0, .4))); 出 = dict(種=種, 式=式, α=α, β=β, g=g, k=k); 一 = np.ones(320)
    出['山'] = [float(暮らす(式, np.random.default_rng([種, 2, i]).random(320) < q, 一, k, α, β, g)[0][160:].mean()) for i, q in enumerate(率々)]
    A, J = 暮らす(式, [1] * 3, [1.] * 3, k, α, β, g); 出['積'] = A.tolist(); 出['初揺れ'] = float(J[0])
    破 = np.random.default_rng([種, 3]).random(320) < .5; 出['大きさ'] = [float(暮らす(式, 破, 一 * s, k, α, β, g)[0][160:].mean()) for s in (2, .5)]
    # 様子見：破られた回の大きさの合計を同じにして、100回目あたりの1回だけ大きい
    i = int(np.flatnonzero(破 & (np.arange(320) >= 100))[0]); n = int(破[:160].sum()); 大 = 一 * .5; 大[i] = .5 + .5 * n; 大[160:] = 1
    a, b = 暮らす(式, 破, 大, k, α, β, g)[0], 暮らす(式, 破, 一, k, α, β, g)[0]; 出['一度大'] = [[float(a[i + d]), float(b[i + d])] for d in (1, 5, 20)]
    return 出
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': range(1, 11), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 範 = [(a, b, g) for a in (.1, .2, .4) for b in (.1, .2, .4) for g in (0, .4, .8)]
    with Pool(8) as p: 行 = p.map(one, [(s, 式, *h) for 式 in 式々 for h in 範 for s in S], chunksize=8)
    json.dump(行, open(f'行_{段}.json', 'x'), ensure_ascii=False); print('==', 段, len(行), '行')
    def 判(Q):
        n = .8 * len(Q); 山 = sum(r['山'][2] >= 1.1 * max(r['山'][0], r['山'][4]) for r in Q) >= n; e = 1e-9
        増 = [r['積'][2] - r['積'][0] for r in Q]; 積 = sum(r['積'][0] + e < r['積'][1] and r['積'][1] + e < r['積'][2] for r in Q) >= n and np.corrcoef([r['初揺れ'] for r in Q], 増)[0, 1] > .5
        return 山, bool(積), sum(r['大きさ'][0] >= 1.1 * r['大きさ'][1] for r in Q) >= n
    for 式 in 式々:
        M = {h: 判([r for r in 行 if r['式'] == 式 and (r['α'], r['β'], r['g']) == h]) for h in 範}; 数 = np.sum(list(M.values()), 0); R = [r for r in 行 if r['式'] == 式]
        print(式, '山・積もる・大きさ', 数.tolist(), '/27', ''.join('○' if x >= 14 else '×' for x in 数), '3つ同時', sum(all(m) for m in M.values()), '| 率', dict(zip(率々, np.round(np.mean([r['山'] for r in R], 0), 2).tolist())), '| 3回', np.round(np.mean([r['積'] for r in R], 0), 2).tolist(), '| 一度大 対 中くらい(1・5・20回後)', np.round(np.mean([r['一度大'] for r in R], 0), 2).tolist())
