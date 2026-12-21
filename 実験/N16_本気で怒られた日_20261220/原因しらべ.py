# 判定とは別（本人の指摘のあと）。何でも通る家で「直す」が増えた理由と、そのあと元に戻るか
import json, numpy as np, 怒られた日 as H
for d in ('本', '追試'):
    R = json.load(open(f'行_{d}.json')); print('==', d, '何でも通る家・学び［直す・反発・隠れる］')
    for s in (.5, 1, 2): print('  s', s, '引かれる痛み', round(float(np.mean([s * r['通る']['驚き'] for r in R if r['s'] == s])), 2), '次の日', np.round(np.mean([r['通る']['学び'] for r in R if r['s'] == s], 0), 2).tolist(), '直すが一番の子', round(float(np.mean([np.argmax(r['通る']['学び']) == 0 for r in R if r['s'] == s])), 2))
    print('  ふだんの V', np.round(np.mean([r['通る']['V'] for r in R], 0), 2).tolist())
    日 = (0, 5, 10, 20, 50, 100); 計 = {t: [] for t in 日}
    for r in R:
        g = np.random.default_rng([r['種'], 9]); o = r['通る']; V = np.array(o['V']) - r['s'] * o['驚き'] * np.array([0, 1, o['f']])
        for t in range(101):
            p = H.選(V, r['τ'])
            if t in 計: 計[t].append(p)
            a = int(g.choice(3, p=p)); 物, 寄, 怒, _ = H.応え('通る', a, g.random(4)); V[a] += H.α * (物 + r['κ'] * 寄 - r['k'] * 怒 - V[a])
    print('  お母さんがまた何でも通す家に戻ったら（回数→割合）', {t: np.round(np.mean(x, 0), 2).tolist() for t, x in 計.items()})
