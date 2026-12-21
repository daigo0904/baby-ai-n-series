import sys, os, json, copy, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'N1_双子_20261219'))
import 双子 as N1
from 双子 import 速, 迷, d, 世界, 率
κ々 = (0.0, 0.25, 0.5, 0.75, 0.9)
class 体慣れ:
    def __init__(s, κ, η): s.g = np.zeros(d); s.κ = κ; s.η = η
    def c(s, x): return float(np.clip(s.g @ x, 0, 1))
    def 減り(s, x, V, 外):                       # 外＝相手が応えた分（割合）。返すのは寂しさの変わり
        c = s.c(x); f = min(外 + s.κ * c, 1.0)
        if s.κ and V[1] > 0.01: s.g = s.g + s.η * (f - s.g @ x) * x / (x @ x)
        return -f * V[1]
def 育てる(種, η, τ, κ, 応, 刻=5000):
    物 = 世界(種); w = np.random.default_rng([種, 2]); c = N1.子(η, τ, np.random.default_rng([種, 3])); b = 体慣れ(κ, η)
    for t in range(刻):
        いる = np.where(w.random(5) < 0.5)[0]; 揺 = w.normal(0, 0.2, (5, d)); r = w.random(); X = (物 + 揺)[いる]; V = c.V.copy(); a = c.選ぶ(X, V); Δ = np.zeros(2)
        if a < len(いる):
            j = いる[a]; 応た = j < 2 and r < 応[j]
            Δ = np.array([(-0.1 if V[0] > 0.3 else 0.0) if 応た else -0.02 if j == 2 else 0.0, b.減り(X[a], V, 0.3 if 応た else 0.0)])
            Δ = np.clip(V + Δ, 0, 1) - V; c.学ぶ(X[a], V, Δ)
        c.V = np.clip(V + Δ + [0.015 * 0.5, 0.01], 0, 1)
    return c, b, 物
def 試す(c, b, 物, 種, 育, 学び, 回, V):
    w = np.random.default_rng([種, 4 + 学び]); c.g = np.random.default_rng([種, 6 + 学び]); 出 = []; V = np.array(V)
    for _ in range(回):
        X = (物 + w.normal(0, 0.2, (5, d)))[:2]; a = c.選ぶ(X, V); 出.append(a)
        if 学び and a < 2: c.学ぶ(X[a], V, np.array([-0.02 if a == 育 else -0.10, b.減り(X[a], V, 0.0)]))
    return np.array(出)
def 仲直り(c, b, 物, 種, 育, V):
    c, b = copy.deepcopy((c, b)); w = np.random.default_rng([種, 8]); V = np.array(V); 出 = []
    for n in range(1, 31):
        for i in ((0, 1) if n % 2 else (1, 0)): x = 物[i] + w.normal(0, 0.2, d); c.学ぶ(x, V, np.array([-0.1, b.減り(x, V, 0.3)]))
        if n in (3, 10, 30): 出.append(率(試す(copy.deepcopy(c), b, 物, 種, 育, 0, 100, V), 育))
    return 出
def one(j):
    種, η, τ, κ = j; 行 = {'関': [], '対': []}; 知 = {'a': [], 'b': []}; q = lambda z, a, e, 育: float((z[a:e] == 育).mean())
    for 育 in (0, 1):
        for 名, 応 in (('関', [0.8 if i == 育 else 0.1 for i in (0, 1)]), ('対', [0.45, 0.45])):
            c0, b0, 物 = 育てる(種, η, τ, κ, 応); c, b = copy.deepcopy((c0, b0)); r = {'D1': 率(試す(c, b, 物, 種, 育, 0, 300, (0.6, 0.6)), 育), 'c前': [b.c(物[i]) for i in (育, 1 - 育, 2, 3)]}
            for 場, V in (('a', (0.6, 0.3)), ('b', (0.6, 0.6))):
                c, b = copy.deepcopy((c0, b0))
                if 場 == 'a': 試す(c, b, 物, 種, 育, 0, 300, (0.6, 0.6))
                o = 試す(c, b, 物, 種, 育, 1, 1000, V); p = c.思う(物[:2], np.array(V))[:, 0]
                if 名 == '関': 知[場].append(bool(p[育] > p[1 - 育]))
                r.update({場 + k: q(o, *v, 育) for k, v in {'30': (0, 30), '100': (70, 100), '300': (200, 300), '終': (800, 1000)}.items()}); 仲 = 仲直り(c, b, 物, 種, 育, V); r[場 + '仲'] = float(np.nanmean(仲)); r[場 + 'c後'] = [b.c(物[i]) for i in (育, 1 - 育)]
            行[名].append(r)
    平 = lambda L: {k: np.mean([x[k] for x in L], 0).tolist() for k in L[0]}
    return dict(種=種, η=η, τ=τ, κ=κ, D1=[x['D1'] for x in 行['関']], 関=平(行['関']), 対=平(行['対']), 知a=all(知['a']), 知b=all(知['b']))
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': [1, 2], '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 仕 = [(s, η, τ, κ) for κ in κ々 for η in 速 for τ in 迷 for s in S]
    with Pool(6) as p: R = p.map(one, 仕, chunksize=4)
    json.dump(R, open(f'行_{段}.json', 'x'), ensure_ascii=False); N = len(S); 全 = np.zeros(5, int)
    for κ in κ々:
        数 = np.zeros(5, int)
        for η in 速:
            for τ in 迷:
                q = [r for r in R if (r['κ'], r['η'], r['τ']) == (κ, η, τ)]; 知 = [r['知a'] and r['知b'] for r in q]; 差 = lambda k: sum(r['関'][k] >= r['対'][k] + 0.10 for r in q)
                K = sum(知) >= 0.8 * N; n = [sum(min(r['D1']) > 0.7 for r in q), 差('a終'), 差('b終'), 差('a仲'), sum(知)]; ok = np.array(n) >= 0.8 * N; ok[1:4] &= K; 数 += ok
                m = lambda g, k: np.round(np.mean([r[g][k] for r in q], 0), 2).tolist()
                print(κ, η, τ, 'D1 E1a E1b E2 E3', n, '| a', [m('関', 'a' + k) for k in ('30', '300', '終')], '対', [m('対', 'a' + k) for k in ('30', '300', '終')], '| b', [m('関', 'b' + k) for k in ('30', '300', '終')], '対', [m('対', 'b' + k) for k in ('30', '300', '終')], '| 仲a', m('関', 'a仲'), m('対', 'a仲'), '仲b', m('関', 'b仲'), m('対', 'b仲'), '| c前 育/他/草/物', m('関', 'c前'), 'c後a', m('関', 'ac後'), 'b', m('関', 'bc後'))
        print('==', 段, 'κ', κ, 'マスの数 D1 E1a E1b E2 E3', 数.tolist()); 全 += 数 * (κ > 0)
    print('==', 段, '全部（κ>0 の48マス・線28）', 全.tolist())
