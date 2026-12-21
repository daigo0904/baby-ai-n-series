import sys, json, numpy as np
from multiprocessing import Pool
R格 = np.exp(np.linspace(np.log(.02), np.log(3), 16)); C格 = np.exp(np.linspace(np.log(.1), np.log(30), 10))
RR, CC = [a.ravel() for a in np.meshgrid(R格, C格, indexing='ij')]; 衰 = np.exp(-RR)
def 世界(種, 経, 混, M):
    g = np.random.default_rng([種, 1]); n = 経 // 8; 列 = []
    for k in range(1, 9):
        良 = g.random() < .5; y = []
        for _ in range(n):
            if g.random() < .05: 良 = not 良
            y.append(int(g.random() < (.9 if 良 else .1)))
        if 混: y = np.random.default_rng([種, 2, k]).permutation(y).tolist()
        列.append([(k, v) for v in y])
    列.append([(0, int(v < .95)) for v in np.random.default_rng([種, 3]).random(M)])
    # 並べ方：だれの番かだけを混ぜ、同じ人の中の順番は守る
    順 = np.random.default_rng([種, 4]).permutation(np.repeat(np.arange(9), [len(x) for x in 列])); it = [iter(x) for x in 列]
    return [next(it[i]) for i in 順]
def 読む(記, σ, r0, 誰=0):
    """覚えている出来事を順に当てて r・c を決め、誰 の次の見込みを返す"""
    S = np.zeros((9, len(RR))); W = np.zeros((9, len(RR))); 和 = np.zeros(9); 数 = np.zeros(9); 外 = ((np.log(RR) - np.log(r0)) ** 2 + np.log(CC) ** 2) / (2 * σ * σ)
    def 見(k): n = 数.sum() - 数[k]; m = (和.sum() - 和[k] + .5) / (n + 1); return (S[k] + CC * m) / (W[k] + CC)
    for k, y in 記:
        p = np.clip(見(k), .01, .99); 外 = 外 - (np.log(p) if y else np.log(1 - p)); S[k] = S[k] * 衰 + y; W[k] = W[k] * 衰 + 1; 和[k] += y; 数[k] += 1
    b = int(外.argmin()); return float(見(誰)[b]), float(RR[b]), float(CC[b])
def 一人(種, 経, 混, 頭, r0, σ, M):
    g = np.random.default_rng([種, 5]); 記 = []
    def 入れる(e):
        if 頭 and len(記) >= 頭: 記.pop(int(g.integers(len(記))))
        記.append(e)
    for e in 世界(種, 経, 混, M): 入れる(e)
    p, r, c = 読む(記, σ, r0); 線 = [p]; rs = [r]
    for _ in range(10): 入れる((0, 0)); p, r, c = 読む(記, σ, r0); 線.append(p); rs.append(r)
    return dict(回=next((i for i in range(1, 11) if 線[i] < .5), 11), 線=線, r=rs, c=c, 母=sum(k == 0 for k, _ in 記))
def one(j):
    種, r0, σ, M = j
    return dict(種=種, r0=r0, σ=σ, M=M, **{f'{w}{h}{e}': 一人(種, 400 if e == '多' else 40, w == '混', 30 if h == '小' else 0, r0, σ, M) for w in '続混' for h in '大小' for e in '少多'})
判 = {'A経験': lambda q: q['続大少']['回'] - q['続大多']['回'] >= 2,
     'B続くと知った': lambda q: (q['続大少']['回'] - q['続大多']['回']) - (q['混大少']['回'] - q['混大多']['回']) >= 2,
     'C頭': lambda q: q['続小多']['回'] - q['続大多']['回'] >= 2,
     'D人の子の形': lambda q: q['続小少']['回'] > 4 and q['続大多']['回'] <= 4}
if __name__ == '__main__':
    段 = sys.argv[1]; S = {'試し': range(1, 5), '本': range(1000, 1030), '追試': range(2000, 2030)}[段]; 範 = [(r, s, M) for r in (.05, .3, 1) for s in (.5, 1, 2) for M in (30, 60, 120)]
    with Pool(8) as p: 行 = p.map(one, [(s, *h) for h in 範 for s in S], chunksize=2)
    json.dump(行, open(f'行_{段}.json', 'x'), ensure_ascii=False); print('==', 段, len(行), '行')
    for k, f in 判.items():
        勝 = {h: sum(f(q) for q in 行 if (q['r0'], q['σ'], q['M']) == h) >= .8 * len(S) for h in 範}; n = sum(勝.values()); print(k, f'{n}/27', '○' if n >= 14 else '×', 'r0別', {r: sum(v for h, v in 勝.items() if h[0] == r) for r in (.05, .3, 1)})
    for k in [a + b + c for a in '続混' for b in '大小' for c in '少多']:
        print(k, '崩れた回の平均', {r: round(float(np.mean([q[k]['回'] for q in 行 if q['r0'] == r])), 1) for r in (.05, .3, 1)}, '裏切り前の r 中央', {r: round(float(np.median([q[k]['r'][0] for q in 行 if q['r0'] == r])), 2) for r in (.05, .3, 1)}, '覚えている母', round(float(np.mean([q[k]['母'] for q in 行])), 1))
