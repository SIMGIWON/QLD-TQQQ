"""TradingView export 결과(new.json: run_pine_indicator columns 형식 그대로 또는 {t,o,h,l,c,ma,w120,w200,stage})를
data/qqq_hist.json에 병합(같은 t는 덮어쓰기)하고 최근 600봉만 유지한다.
사용: python3 tools/update.py new.json"""
import json, sys, os
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'qqq_hist.json')
H = json.load(open(base)); N = json.load(open(sys.argv[1]))
keys = ['o', 'h', 'l', 'c', 'ma', 'w120', 'w200', 'stage']
if 'values' in N:  # run_pine_indicator 원본 응답
    v = N['values']; P = v['plots']; N = {'t': v['t']}
    for i, k in enumerate(keys): N[k] = P[f'plot_{i}']
rows = {t: [H[k][i] for k in keys] for i, t in enumerate(H['t'])}
for i, t in enumerate(N['t']):
    r = [N[k][i] for k in keys]
    if None in r: continue
    r[-1] = int(r[-1]); rows[t] = r
ts = sorted(rows)[-600:]
out = {'t': ts}
for j, k in enumerate(keys): out[k] = [rows[t][j] for t in ts]
json.dump(out, open(base, 'w'), separators=(',', ':'))
print('bars', len(ts), 'last', ts[-1])
