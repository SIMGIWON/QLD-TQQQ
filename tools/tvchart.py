"""QQQ 200일 이격도 [By.텐텐] 스타일 차트 렌더러.
입력: data/qqq_hist.json (t,o,h,l,c,ma,w120,w200,stage)  출력: 인자로 받은 PNG 경로
"""
import sys, os, datetime as dt, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as mdates
from matplotlib.patches import Rectangle

import json, types
q = types.SimpleNamespace(**json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'qqq_hist.json'))))

plt.rcParams['font.family'] = ['Noto Sans CJK JP', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
out = sys.argv[1] if len(sys.argv) > 1 else 'qqq_tv.png'
SHOW = int(sys.argv[2]) if len(sys.argv) > 2 else 400

n = len(q.c); s = max(0, n - SHOW)
A = lambda k: np.array(getattr(q, k), float)
t = A('t'); o, h, l, c, ma, w120, w200 = (A(k) for k in ['o', 'h', 'l', 'c', 'ma', 'w120', 'w200'])
st = np.array(q.stage, int)
# 볼린저(20, 2) — 전체 구간으로 계산 후 표시 구간만 사용
bbm = np.array([np.nan if i < 19 else c[i-19:i+1].mean() for i in range(n)])
bbs = np.array([np.nan if i < 19 else c[i-19:i+1].std() for i in range(n)])
bbu, bbl = bbm + 2*bbs, bbm - 2*bbs
dev = c / ma * 100

sl = slice(s, n); N = n - s
x = np.arange(N)
L130, L120, L110, L90 = ma*1.3, ma*1.2, ma*1.1, ma*0.9
TOP, BOT = L130*1.1, L90*0.9
def smooth(a):
    a=a.copy(); idx=[0]+[i for i in range(1,len(a)) if a[i]!=a[i-1]]+[len(a)-1]
    return np.interp(np.arange(len(a)), idx, a[idx])
w120s, w200s = smooth(w120), smooth(w200)


BG = '#0b0d12'
fig = plt.figure(figsize=(16, 9), dpi=120); fig.patch.set_facecolor(BG)
ax = fig.add_axes([0.035, 0.07, 0.70, 0.86]); ax.set_facecolor(BG)
XR = N + int(N*0.40)  # 오른쪽 여백
def F(a, b, col, al): ax.fill_between(x, a[sl], b[sl], color=col, alpha=al, lw=0)
F(L130, TOP, '#ff1744', .16); F(L120, L130, '#ff9100', .16); F(L110, L120, '#2962ff', .18)
F(ma, L110, '#00e676', .14); F(L90, ma, '#ffffff', .10); YB = np.minimum(BOT, np.minimum(w120s, w200s)); F(YB, L90, '#ffeb3b', .16)
for a, col, lw in [(L130, '#ff5252', 1), (L120, '#ff9800', 1), (L110, '#448aff', 1), (L90, '#ffeb3b', 1), (ma, '#ffffff', 2.2)]:
    ax.plot(x, a[sl], color=col, lw=lw)
ax.plot(x, w120s[sl], color='#ffd600', lw=2); ax.plot(x, w200s[sl], color='#ffab00', lw=2)
# 볼린저
ax.fill_between(x, bbm[sl], bbu[sl], color='#ff1744', alpha=.10, lw=0)
ax.fill_between(x, bbl[sl], bbm[sl], color='#2962ff', alpha=.10, lw=0)
ax.plot(x, bbu[sl], color='#e51e4a', lw=.8); ax.plot(x, bbl[sl], color='#1e5ee5', lw=.8); ax.plot(x, bbm[sl], color='#ff9800', lw=.8)
# 캔들
for i in range(N):
    j = s + i; up = c[j] >= o[j]; col = '#26a69a' if up else '#ef5350'
    ax.plot([i, i], [l[j], h[j]], color=col, lw=.7)
    ax.add_patch(Rectangle((i-.32, min(o[j], c[j])), .64, max(abs(c[j]-o[j]), .01), color=col, lw=0))
# 공포매수 마커
for i in range(N):
    k = st[s+i]
    if k:
        lab = ('⚡' if k == 1 else '★') + ' 공포매수(분할)'
        ax.annotate(lab, (i, l[s+i]), xytext=(0, -30), textcoords='offset points', ha='center', va='top', fontsize=10, color='white', weight='bold',
                    bbox=dict(boxstyle='round,pad=0.3', fc='#aa00ff', ec='none'), arrowprops=dict(arrowstyle='-|>', color='#aa00ff', lw=1.2))
# 오른쪽 구간 라벨
e = n - 1
zones = [((L130[e]+TOP[e])/2, '130% 이상 : 초과열구간\n→ 100%매도 (전체 올매도)', '#ff1744', 'white'),
         ((L120[e]+L130[e])/2, '120~130% : 과열구간\n→ 90%이상 매도 (TQQQ 우선)', '#ff9100', 'black'),
         ((L110[e]+L120[e])/2, '110~120% : 평균(상단)\n→ 관망 (매수X)', '#2962ff', 'white'),
         ((ma[e]+L110[e])/2, '100~110% : 평균(하단)\n→ 관망 (매수X)', '#00c853', 'black'),
         ((L90[e]+ma[e])/2, '90~100% : 위기구간\n→ QLD 분할매수 30%', '#ffffff', 'black'),
         ((BOT[e]+L90[e])/2, '90%↓ 이하 : 패닉구간\n→ QLD/TQQQ 분할매수 60%', '#ffeb3b', 'black')]
for y, txt, fc, tc in zones:
    ax.plot([N+int(N*.15), N+int(N*.19)], [y, y], color=fc, ls='--', lw=1)
    ax.text(N+int(N*.19)+1, y, txt, fontsize=8.5, color=tc, va='center', ha='left', bbox=dict(boxstyle='square,pad=0.3', fc=fc, ec='none'))
# 기준선 팻말 + 현재 라벨
for y, txt, fc in [(ma[e], '※ 200일 기준선', '#ffffff'), (w120s[e], '※ 120주선', '#ffd600'), (w200s[e], '※ 200주선', '#ffab00')]:
    ax.text(N+.5, y, txt, fontsize=8.5, color='black', va='bottom' if y >= c[e] else 'top', bbox=dict(boxstyle='square,pad=0.25', fc=fc, ec='none'))
d = dev[e]
zi = 5 if d >= 130 else 4 if d >= 120 else 3 if d >= 110 else 2 if d >= 100 else 1 if d > 90 else 0
zcol = ['#ffeb3b', '#bdbdbd', '#00e676', '#2962ff', '#ff9100', '#ff1744'][zi]
zof = lambda v: 5 if v >= 130 else 4 if v >= 120 else 3 if v >= 110 else 2 if v >= 100 else 1 if v > 90 else 0
days = 0
for v in dev[::-1]:
    if zof(v) == zi: days += 1
    else: break
ax.text(N+.5, c[e], f'이격도 {d:.1f}% ({days}일째)', fontsize=9, color='black', va='top' if ma[e] > c[e] else 'bottom', bbox=dict(boxstyle='square,pad=0.3', fc=zcol, ec='none'))
# 축
lo = np.nanmin(np.r_[YB[sl], l[sl]]) * 0.97; hi = np.nanmax(TOP[sl]) * 1.01
ax.set_ylim(lo, hi); ax.set_xlim(-2, XR)
ax.yaxis.tick_right(); ax.tick_params(colors='#9aa0a6', labelsize=9)
for sp in ax.spines.values(): sp.set_color('#2a2e39')
dates = [dt.datetime.fromtimestamp(v, dt.timezone.utc) for v in t[sl]]
ticks = [i for i in range(1, N) if dates[i].month != dates[i-1].month]
ax.set_xticks(ticks); ax.set_xticklabels([f'{dates[i]:%y.%m}' for i in ticks])
ax.grid(color='#1e222d', lw=.6)
ax.set_title(f'QQQ · 1D   종가 ${c[e]:.2f}  ({(c[e]/c[e-1]-1)*100:+.2f}%)   ·   200일 이격도 {d:.1f}%   ·   {dates[-1]:%Y-%m-%d}',
             loc='left', color='white', fontsize=14, weight='bold')
# 대시보드
px = fig.add_axes([0.765, 0.07, 0.225, 0.86]); px.axis('off'); px.set_xlim(0, 1); px.set_ylim(0, 1)
px.add_patch(Rectangle((0, 0), 1, 1, fc='#131722', ec='#2a2e39'))
px.text(.5, .965, 'QQQ 200일 이격도 대시보드', color='#ffd600', fontsize=13, weight='bold', ha='center')
last = [i for i in range(n) if st[i]]
rows = [('현재가', f'${c[e]:.2f}'), ('200일선', f'${ma[e]:.2f}'), ('120주선', f'${w120[e]:.2f}'), ('200주선', f'${w200[e]:.2f}'),
        ('이격도', f'{d:.1f}%  ({days}일째)'),
        ('최근 공포매수', (f'{dt.datetime.fromtimestamp(t[last[-1]], dt.timezone.utc):%Y-%m-%d} ({st[last[-1]]}단계)' if last else '-'))]
y = .90
for a, b in rows:
    px.text(.05, y, a, color='#9aa0a6', fontsize=11); px.text(.95, y, b, color='white', fontsize=11, ha='right', weight='bold'); y -= .052
y -= .02
px.text(.05, y, '구간 및 전략', color='white', fontsize=11.5, weight='bold'); y -= .05
tbl = [('130%↑', '100% 올매도', '#ff1744', 5), ('120~130%', '90%이상 매도', '#ff9100', 4), ('110~120%', '관망 (매수X)', '#2962ff', 3),
       ('100~110%', '관망 (매수X)', '#00c853', 2), ('90~100%', 'QLD 분할매수 30%', '#bdbdbd', 1), ('90%↓', 'QLD/TQQQ 분할 60%', '#ffeb3b', 0)]
for z, txt, col, idx in tbl:
    on = idx == zi
    if on: px.add_patch(Rectangle((.02, y-.018), .96, .045, fc=col, alpha=.35, ec=col))
    px.add_patch(Rectangle((.05, y-.003), .035, .022, fc=col, ec='none'))
    px.text(.11, y, z, color='white', fontsize=10.5, weight='bold' if on else 'normal')
    px.text(.95, y, txt + ('  ◀ 현재' if on else ''), color='white', fontsize=10, ha='right', weight='bold' if on else 'normal')
    y -= .052
px.text(.05, .05, '마커: ⚡ 1단계(눌림목) / ★ 2·3단계(대폭락·패닉)\n조건: 이격도 100% 미만 + NASDAQ 저점 신호등', color='#787b86', fontsize=8.5, va='bottom')
fig.savefig(out, facecolor=BG)
print(out, f'dev={d:.2f} zone={zi} days={days}')

# ── 텔레그램 캡션 (HTML) → 두 번째 인자 PNG와 같은 이름의 .txt
zn = ['🟡 90%↓ 패닉구간', '⚪ 90~100% 위기구간', '🟢 100~110% 평균(하단)', '🔵 110~120% 평균(상단)', '🟠 120~130% 과열구간', '🔴 130%↑ 초과열구간'][zi]
stg = ['→ QLD/TQQQ 분할매수 60%', '→ QLD 분할매수 30%', '→ 관망 (매수X)', '→ 관망 (매수X)', '→ 90%이상 매도 (TQQQ 우선)', '→ 100% 올매도'][zi]
chg = (c[e]/c[e-1]-1)*100
arrow = '🔴▲' if chg > 0 else '🔵▼' if chg < 0 else '⚪-'
cap = [f"📈 <b>QQQ 200일 이격도</b> ({dates[-1]:%m/%d} 마감)", "",
       f"종가 <b>${c[e]:.2f}</b> ({arrow} {chg:+.2f}%)",
       f"이격도 <b>{d:.1f}%</b> · {zn} ({days}일째)", stg, "",
       f"200일선 ${ma[e]:.2f} ({(c[e]/ma[e]-1)*100:+.1f}%)",
       f"90%선 ${L90[e]:.2f} ({(c[e]/L90[e]-1)*100:+.1f}%)",
       f"120주선 ${w120[e]:.2f} · 200주선 ${w200[e]:.2f}"]
if st[e]:
    cap += ["", f"🔥 <b>오늘 공포매수(분할) 신호 발생! ({st[e]}단계)</b>"]
elif last:
    cap += ["", f"최근 공포매수(분할): {dt.datetime.fromtimestamp(t[last[-1]], dt.timezone.utc):%Y-%m-%d} ({st[last[-1]]}단계)"]
open(os.path.splitext(out)[0] + '.txt', 'w').write("\n".join(cap))
