import sys, os, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'N9_うわさ_20261220'))
from うわさ import 子, 一生
行動 = ('食べる', '聞く', '黙って待つ', '目をそらす')
家々 = {'大事': (.8, .9, .3, .3), '叱る': (.8, .1, .05, .05), '来ない': (.1, .1, .05, .05)}
def 柔(v): v = np.asarray(v) - np.max(v); p = np.exp(v); return p / p.sum()
def 育つ(種, 家, u, τ, β, a, 刻=1000):
    """家で、どの行動をするとつらさが何割減るか ρ を覚える。L＝寂しさ"""
    g = np.random.default_rng([種, 7]); ρ = np.full(4, .3); L, 跡 = 1.0, []; 数 = np.zeros(4)
    for t in range(刻):
        L = min(2.0, L + .1); n = L + (a if g.random() < .3 else 0); i = int(min(3, np.searchsorted(np.cumsum(柔(u * n * ρ / τ)), g.random()))); 来 = g.random() < 家々[家][i]
        後 = L * (.2 if 来 else 1) * (.8 if i == 3 else 1); ρ[i] += β * ((L - 後) / n - ρ[i]); L = 後; 数[i] += 1; 跡.append(L)
    return ρ, float(np.mean(跡[刻 // 2:])), 数 / 刻
def 選ぶ(式, ρ, L, a, q, u, τ, h=40):
    待 = np.exp(-15 / h) * (2 - q); 値 = np.array([1, 待 - .05, 待, 待]); return 柔((値 + u * (L + a if 式 == '出口' else 1) * ρ) / τ)
def one(v):
    種, u, τ, β = v; k = float(np.exp(np.random.default_rng([種, 1]).normal(0, .4))); c = 子('跡言', k, .1, .1, .4)
    for e in 一生(種, '本当', (.8, .1, .1)): c.会う(*e)
    a0, a1 = c.身構え('新'), c.身構え('新', '半分'); q0, q1 = c.見込('新', None), c.見込('新', '半分'); 出 = dict(種=種, u=u, τ=τ, β=β, a=[a0, a1], q=[q0, q1], 家={})
    for 家 in 家々:
        ρ, L, 数 = 育つ(種, 家, u, τ, β, a0); 出['家'][家] = dict(ρ=ρ.tolist(), L=L, 家での割合=数.tolist(), **{式: dict(聞かない=選ぶ(式, ρ, L, a0, q0, u, τ).tolist(), うわさ=選ぶ(式, ρ, L, a1, q1, u, τ).tolist(), 放置後=選ぶ(式, ρ, 1.5 * L, a1, q1, u, τ).tolist(), 構われ後=選ぶ(式, ρ, .5 * L, a1, q1, u, τ).tolist(), 近い=選ぶ(式, ρ, L, a1, q1, u, τ, 20).tolist(), 遠い=選ぶ(式, ρ, L, a1, q1, u, τ, 80).tolist()) for 式 in ('出口', 'くせ')})
    return 出
判人 = {'1大事な子は聞く': lambda r, s: int(np.argmax(r['大事'][s]['うわさ'])) == 1 and r['大事'][s]['うわさ'][1] - r['叱る'][s]['うわさ'][1] >= .3,
      '2構われない子は食べる': lambda r, s: r['叱る'][s]['うわさ'][0] - r['大事'][s]['うわさ'][0] >= .3, '3気を引きたいから': lambda r, s: r['叱る'][s]['うわさ'][0] - r['来ない'][s]['うわさ'][0] >= .3,
      '4不安が押す': lambda r, s: r['大事'][s]['うわさ'][1] - r['大事'][s]['聞かない'][1] >= .05, '5無視のあと': lambda r, s: r['叱る'][s]['放置後'][0] - r['叱る'][s]['構われ後'][0] >= .05}
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': range(1, 11), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 範 = [(u, τ, β) for u in (.5, 1, 2) for τ in (.1, .2, .4) for β in (.05, .1, .2)]
    with Pool(8) as p: 行 = p.map(one, [(s, *h) for h in 範 for s in S], chunksize=2)
    json.dump(行, open(f'行_{段}.json', 'x'), ensure_ascii=False); print('==', 段, len(行), '行'); 均 = lambda f: np.round(np.mean([f(r) for r in 行], 0), 2).tolist()
    for 式 in ('出口', 'くせ'):
        数 = {n: sum(sum(f(r['家'], 式) for r in 行 if (r['u'], r['τ'], r['β']) == h) >= .8 * len(S) for h in 範) for n, f in 判人.items()}; print(式, 数, '○', sum(v >= 14 for v in 数.values()))
        for 家 in 家々: print('   ', 家, dict(zip(行動, zip(均(lambda r: r['家'][家][式]['聞かない']), 均(lambda r: r['家'][家][式]['うわさ'])))), '(聞かない, うわさ) 近い/遠い子の食べる', 均(lambda r: [r['家'][家][式]['近い'][0], r['家'][家][式]['遠い'][0]]), '放置後/構われ後の食べる', 均(lambda r: [r['家'][家][式]['放置後'][0], r['家'][家][式]['構われ後'][0]]))
    for 家 in 家々: print(家, 'ρ', dict(zip(行動, 均(lambda r: r['家'][家]['ρ']))), '寂しさ', 均(lambda r: r['家'][家]['L']), '家での割合', 均(lambda r: r['家'][家]['家での割合']))
