import sys, json, numpy as np
from itertools import product
from multiprocessing import Pool
式々 = ('驚きなし', '学び', '勢い', '両方'); 家々 = ('聞く', '通る', '怒る'); 行 = ('直す', '反発', '隠れる'); α = .1
def 応え(家, a, u):  # 物, 寄る, 怒られる, 見つかった
    見 = u[0] < .3
    if 家 == '聞く': 物, 寄, 怒 = [(u[1] < .5, u[2] < .9, 0), (u[1] < .5, u[2] < .5, 0), (not 見, 見 and u[2] < .5, 0)][a]
    elif 家 == '通る': 物, 寄, 怒 = [(0, u[2] < .5, 0), (u[1] < .9, u[2] < .5, 0), (u[1] < .9, 0, 0)][a]
    else: 物, 寄, 怒 = [(0, u[2] < .1, 0), (u[1] < .1, u[2] < .1, u[3] < .9), (not 見, 0, 見 and u[3] < .9)][a]
    return float(物), float(寄), float(怒), float(見)
def 選(V, 温): x = np.asarray(V) / 温; x = np.exp(x - x.max()); return x / x.sum()
def one(v):
    種, κ, τ, s = v; k = float(np.exp(np.random.default_rng([種, 1]).normal(0, .4))); 出 = dict(種=種, κ=κ, τ=τ, s=s, k=k)
    for i, 家 in enumerate(家々):
        g = np.random.default_rng([種, 2, i]); V = np.zeros(3); e, f = 0.0, .5
        for _ in range(200):
            e += α * (float(家 == '怒る' and g.random() < .8) - e); a = int(g.choice(3, p=選(V, τ))); 物, 寄, 怒, 見 = 応え(家, a, g.random(4))
            V[a] += α * (物 + κ * 寄 - k * 怒 - V[a])
            if a == 2: f += α * (見 - f)
        δ = k * (1 - e); o = dict(V=V.tolist(), e=e, f=f, 驚き=δ, ふだん=選(V, τ).tolist())
        for 式 in 式々: 痛 = s * δ if 式 in ('学び', '両方') else α * k; o[式] = 選(V - 痛 * np.array([0, 1, f]), τ / (1 + s * δ) if 式 in ('勢い', '両方') else τ).tolist()
        出[家] = o
    return 出
ず = lambda r, 家, 式: .5 * float(np.abs(np.subtract(r[家][式], r[家]['ふだん'])).sum())
判人 = {'①聞く→直す': lambda r, 式: np.argmax(r['聞く'][式]) == 0, '②通る→反発': lambda r, 式: np.argmax(r['通る'][式]) == 1, '③怒る→隠れる': lambda r, 式: np.argmax(r['怒る'][式]) == 2,
      '④変わる': lambda r, 式: min(ず(r, '聞く', 式), ず(r, '通る', 式)) >= .1, '⑤怒る家は変わらない': lambda r, 式: ず(r, '怒る', 式) < .5 * min(ず(r, '聞く', 式), ず(r, '通る', 式))}
def 判(Q, 式):
    d = {n: bool(sum(bool(f(r, 式)) for r in Q) >= .8 * len(Q)) for n, f in 判人.items()}; 中 = np.median([r['k'] for r in Q]); 差 = lambda R: np.mean([r['聞く'][式][0] - r['怒る'][式][0] for r in R])
    d['⑥体質'] = bool(差([r for r in Q if r['k'] <= 中]) - 差([r for r in Q if r['k'] > 中]) >= .02); return d
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': range(1, 11), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 範 = list(product((.5, 1, 2), (.1, .2, .4), (.5, 1, 2)))
    with Pool(8) as p: 全 = p.map(one, [(s, *x) for x in 範 for s in S], chunksize=4)
    json.dump(全, open(f'行_{段}.json', 'x'), ensure_ascii=False); print('==', 段, len(全), '行', '驚き', {w: round(float(np.mean([r[w]['驚き'] for r in 全])), 2) for w in 家々}); 均 = lambda w, n: np.round(np.mean([r[w][n] for r in 全], 0), 2).tolist()
    print('ふだん［直す・反発・隠れる］', {w: 均(w, 'ふだん') for w in 家々}, 'V', {w: 均(w, 'V') for w in 家々})
    for 式 in 式々:
        M = {x: 判([r for r in 全 if (r['κ'], r['τ'], r['s']) == x], 式) for x in 範}; 数 = {n: sum(d[n] for d in M.values()) for n in M[範[0]]}
        print(式, ' '.join(f"{n}{c}{'○' if c >= 14 else '×'}" for n, c in 数.items()), '| 同じマスで最大', max(sum(d.values()) for d in M.values()), '全部', sum(all(d.values()) for d in M.values()))
        print('    次の日', {w: 均(w, 式) for w in 家々}, 'ずれ', {w: round(float(np.mean([ず(r, w, 式) for r in 全])), 2) for w in 家々})
        for i, 軸 in enumerate('κτs'): print('     ', 軸, {x: ' '.join(n[0] + str(sum(d[n] for y, d in M.items() if y[i] == x)) for n in 数) for x in sorted({y[i] for y in M})})
