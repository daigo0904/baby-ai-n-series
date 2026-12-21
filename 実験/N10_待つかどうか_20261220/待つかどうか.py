import sys, os, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'N9_うわさ_20261220'))
from うわさ import 子, 一生
式々 = ('頭', '頭体', '疑', '疑体'); 先 = (5, 10, 20, 40, 80, 160); 戻 = 15; 回 = 40
def 待つ(式, q, a, h, g, w, n):
    """食べた刻（0＝すぐ、15＝最後まで待てた）と、待つ間のつらさの平均"""
    z, L = 0.0, []
    for t in range(戻):
        z = g * z + a; L.append(z); 疑 = 式[0] == '疑'; 残 = (30 - t) / 2 if 疑 else 15.0; p = q / (q + (1 - q) * (1 - t / 30)) if 疑 else q
        値 = np.exp(-残 / h) * (2 - p) - (w * z * h * (1 - np.exp(-残 / h)) if 式[-1] == '体' else 0)
        if 値 + n < 1: return t, float(np.mean(L))
    return 戻, float(np.mean(L))
def one(v):
    種, g, w, τ = v; k = float(np.exp(np.random.default_rng([種, 1]).normal(0, .4))); c = 子('跡言', k, .1, .1, g)
    for e in 一生(種, '本当', (.8, .1, .1)): c.会う(*e)
    N = np.random.default_rng([種, 6]).normal(0, τ, 回); 出 = dict(種=種, g=g, w=w, τ=τ, q=[c.見込('新', x) for x in (None, '半分')], a=[c.身構え('新', x) for x in (None, '半分')], 式={})
    for 式 in 式々:
        出['式'][式] = []
        for h in 先:
            行 = []
            for q, a in zip(出['q'], 出['a']):
                R = [待つ(式, q, a, h, g, w, n) for n in N]; T = np.array([r[0] for r in R]); 未 = T[T < 戻]; 行.append([float((T == 戻).mean()), float(T.mean()), float(np.mean([r[1] for r in R])), float((未 >= 1).mean()) if len(未) else None])
            出['式'][式].append(行)   # [h][聞かない/聞いた][待てた, 刻, つらさ, 途中でやめた割合]
    return 出
def 判(Q, 式):
    n = .8 * len(Q); A = [r['式'][式] for r in Q]; H = range(len(先)); 差 = [np.mean([x[h][0][0] - x[h][1][0] for x in A]) for h in H]; 山 = int(np.argmax(差))
    つ = [h for h in H if sum(x[h][1][0] >= .75 and x[h][0][0] - x[h][1][0] <= .1 + 1e-9 and x[h][1][2] >= 1.1 * x[h][0][2] for x in A) >= n]
    食 = max(sum(x[h][0][0] - x[h][1][0] >= .3 - 1e-9 for x in A) for h in H) >= n
    return [sum(x[0][1][0] <= .25 and x[-1][1][0] >= .75 for x in A) >= n, bool(つ), 食, 差[山] > 0 and sum((x[山][1][3] or 0) >= .5 for x in A) >= n, bool(つ) and 差[山] > 0 and 先[つ[0]] > 先[山]]
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': range(1, 11), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 範 = [(g, w, τ) for g in (0, .4, .8) for w in (.01, .03, .1) for τ in (.05, .15, .3)]
    with Pool(8) as p: 行 = p.map(one, [(s, *h) for h in 範 for s in S], chunksize=2)
    json.dump(行, open(f'行_{段}.json', 'x'), ensure_ascii=False); m = lambda i, f: round(float(np.mean([f(r)[i] for r in 行])), 2); print('==', 段, len(行), '行', '見込み q 聞かない/聞いた', m(0, lambda r: r['q']), m(1, lambda r: r['q']), '身構え', m(0, lambda r: r['a']), m(1, lambda r: r['a']))
    for 式 in 式々:
        M = {h: 判([r for r in 行 if (r['g'], r['w'], r['τ']) == h], 式) for h in 範}; 数 = np.sum(list(M.values()), 0).astype(int).tolist(); print(式, '先が見えるほど・待つけどつらい・うわさで食べる・途中でやめる・順番', 数, '/27', ''.join('○' if x >= 14 else '×' for x in 数), '全部', sum(all(x) for x in M.values()))
        for i, 名 in enumerate(('待てた割合', '刻', 'つらさ')): print('   ', 名, {h: [round(float(np.mean([r['式'][式][j][k][i] for r in 行])), 2) for k in (0, 1)] for j, h in enumerate(先)})
