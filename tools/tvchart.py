"""QQQ 200일 이격도 분할매수 지표 [By.텐텐] 스타일 차트 렌더러.
입력: data/qqq_hist.json (t,o,h,l,c,ma,w120,w200,stage)
사용: python3 tools/tvchart.py qqq/qqq_YYYYMMDD.png [표시봉수=320]
출력: PNG + 같은 이름의 .txt (텔레그램 HTML 캡션)
"""
import sys, os, json, types, datetime as dt, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

q = types.SimpleNamespace(**json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'qqq_hist.json'))))
plt.rcParams['font.family'] = ['Noto Sans CJK JP', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
out = sys.argv[1] if len(sys.argv) > 1 else 'qqq_tv.png'
SHOW = int(sys.argv[2]) if len(sys.argv) > 2 else 320

# ── 색상 (지표와 동일)
RED, ORG, BLU, GRN, WHT, YEL = '#ff1744', '#ff9800', '#2962ff', '#00c853', '#ffffff', '#ffeb3b'
UPC, DNC = '#ff4d4d', '#4d8dff'          # 한국식: 상승 빨강 / 하락 파랑
BG, PANEL, GRID, MUTED = '#0b0d12', '#131722', '#2a2e39', '#9aa0a6'

n = len(q.c); s = max(0, n - SHOW)
A = lambda k: np.array(getattr(q, k), float)
t = A('t'); o, h, l, c, ma, w120, w200 = (A(k) for k in ['o', 'h', 'l', 'c', 'ma', 'w120', 'w200'])
st = np.array(q.stage, int)
bbm = np.array([np.nan if i < 19 else c[i-19:i+1].mean() for i in range(n)])
bbs = np.array([np.nan if i < 19 else c[i-19:i+1].std() for i in range(n)])
bbu, bbl = bbm + 2*bbs, bbm - 2*bbs
dev = c / ma * 100
L130, L120, L110, L90 = ma*1.3, ma*1.2, ma*1.1, ma*0.9
TOP, BOT = L130*1.1, L90*0.9
def smooth(a):  # 주봉선 계단 → 부드러운 선
    idx = [0] + [i for i in range(1, len(a)) if a[i] != a[i-1]] + [len(a)-1]
    return np.interp(np.arange(len(a)), idx, a[idx])
w120s, w200s = smooth(w120), smooth(w200)
YB = np.minimum(BOT, np.minimum(w120s, w200s))

# ── 120%/130% Sell 말풍선 (지표와 동일: 180봉 쿨타임, 130% 첫 진입은 즉시)
sell = {}; lastB = None; lastZ = None
for i in range(n):
    z = 5 if dev[i] >= 130 else 4 if dev[i] >= 120 else 0
    if z and (lastB is None or i - lastB >= 180 or (z == 5 and (lastZ is None or lastZ < 5))):
        sell[i] = z; lastB = i; lastZ = z

sl = slice(s, n); N = n - s; x = np.arange(N); e = n - 1
fig = plt.figure(figsize=(16, 9.6), dpi=120); fig.patch.set_facecolor(BG)
ax = fig.add_axes([0.03, 0.06, 0.685, 0.80]); ax.set_facecolor(BG)
XR = N + int(N*0.42)

def F(a, b, col, al): ax.fill_between(x, a[sl], b[sl], color=col, alpha=al, lw=0)
F(L130, TOP, RED, .16); F(L120, L130, ORG, .16); F(L110, L120, BLU, .18)
F(ma, L110, GRN, .14); F(L90, ma, WHT, .10); F(YB, L90, YEL, .16)
for a, col, lw in [(L130, '#ff5252', 1), (L120, ORG, 1), (L110, '#448aff', 1), (L90, YEL, 1), (ma, WHT, 2.2)]:
    ax.plot(x, a[sl], color=col, lw=lw)
ax.plot(x, w120s[sl], color='#ffd600', lw=2); ax.plot(x, w200s[sl], color='#ffab00', lw=2)
ax.fill_between(x, bbm[sl], bbu[sl], color=RED, alpha=.10, lw=0)
ax.fill_between(x, bbl[sl], bbm[sl], color=BLU, alpha=.10, lw=0)
ax.plot(x, bbu[sl], color='#e51e4a', lw=.8); ax.plot(x, bbl[sl], color='#1e5ee5', lw=.8); ax.plot(x, bbm[sl], color=ORG, lw=.8)
for i in range(N):  # 캔들
    j = s + i; col = '#26a69a' if c[j] >= o[j] else '#ef5350'
    ax.plot([i, i], [l[j], h[j]], color=col, lw=.7)
    ax.add_patch(Rectangle((i-.32, min(o[j], c[j])), .64, max(abs(c[j]-o[j]), .01), color=col, lw=0))
for i in range(N):  # 공포매수 마커
    k = st[s+i]
    if k:
        near = any(st[s+i+m] for m in range(1, 6) if s+i+m < n)
        ax.annotate(('⚡' if k == 1 else '★' if k == 2 else '★★') + ' 공포매수(분할)', (i, l[s+i]), xytext=(-55 if near else 0, -30), textcoords='offset points', ha='center', va='top',
                    fontsize=10, color='white', weight='bold', bbox=dict(boxstyle='round,pad=0.3', fc='#aa00ff', ec='none'),
                    arrowprops=dict(arrowstyle='-|>', color='#aa00ff', lw=1.2))
for j, z in sell.items():  # Sell 말풍선
    if j >= s:
        ax.annotate(f'Sell ({130 if z == 5 else 120}%)', (j-s, h[j]*1.005), xytext=(0, 26), textcoords='offset points', ha='center', va='bottom',
                    fontsize=10, color='white', weight='bold', bbox=dict(boxstyle='round,pad=0.3', fc=RED if z == 5 else ORG, ec='none'),
                    arrowprops=dict(arrowstyle='-|>', color=RED if z == 5 else ORG, lw=1.2))

# ── 우측 구간 세로 막대 + 점선 + 전략 라벨
vx = N + int(N*.16); lx = N + int(N*.21)
zones = [(L130[e], TOP[e], RED, '130% 이상 : 초과열구간\n→ 100%매도 (전체 올매도)', 'white'),
         (L120[e], L130[e], ORG, '120~130% : 과열구간\n→ 90%이상 매도 (TQQQ 우선)', 'black'),
         (L110[e], L120[e], BLU, '110~120% : 평균(상단)\n→ 관망 (매수X)', 'white'),
         (ma[e], L110[e], GRN, '100~110% : 평균(하단)\n→ 관망 (매수X)', 'black'),
         (L90[e], ma[e], WHT, '90~100% : 위기구간\n→ QLD 비중 30%까지 분할매수', 'black'),
         (YB[e], L90[e], YEL, '90%↓ 이하 : 패닉구간\n→ QLD/TQQQ 비중 70%까지 분할매수', 'black')]
for lo_, hi_, col, txt, tc in zones:
    ax.plot([vx, vx], [lo_, hi_], color=col, lw=7, solid_capstyle='butt')
    ym = (lo_ + hi_) / 2
    ax.plot([vx, lx], [ym, ym], color=col, ls='--', lw=1)
    ax.text(lx + 1, ym, txt, fontsize=8.5, color=tc, va='center', ha='left', bbox=dict(boxstyle='square,pad=0.3', fc=col, ec='none'))
for y, txt, fc in [(ma[e], '※ 200일 기준선', WHT), (w120s[e], '※ 120주선', '#ffd600'), (w200s[e], '※ 200주선', '#ffab00')]:
    ax.text(N+.5, y, txt, fontsize=8.5, color='black', va='bottom' if y >= c[e] else 'top', bbox=dict(boxstyle='square,pad=0.25', fc=fc, ec='none'))
d = dev[e]
zof = lambda v: 5 if v >= 130 else 4 if v >= 120 else 3 if v >= 110 else 2 if v >= 100 else 1 if v > 90 else 0
zi = zof(d); days = 0
for v in dev[::-1]:
    if zof(v) == zi: days += 1
    else: break
zcol = [YEL, '#bdbdbd', GRN, BLU, ORG, RED][zi]
ax.text(N+.5, c[e], f'이격도 {d:.1f}% ({days}일째)', fontsize=9, color='black', va='top' if ma[e] > c[e] else 'bottom', bbox=dict(boxstyle='square,pad=0.3', fc=zcol, ec='none'))

lo = np.nanmin(np.r_[YB[sl], l[sl]]) * 0.97; hi = np.nanmax(TOP[sl]) * 1.01
ax.set_ylim(lo, hi); ax.set_xlim(-2, XR)
ax.yaxis.tick_right(); ax.tick_params(colors=MUTED, labelsize=9)
for sp in ax.spines.values(): sp.set_color(GRID)
dates = [dt.datetime.fromtimestamp(v, dt.timezone.utc) for v in t[sl]]
ticks = [i for i in range(1, N) if dates[i].month != dates[i-1].month]
ax.set_xticks(ticks); ax.set_xticklabels([f'{dates[i]:%y.%m}' for i in ticks]); ax.grid(color='#1e222d', lw=.6)

# ── 제목 (2줄)
chg = (c[e]/c[e-1]-1)*100
cc = UPC if chg > 0 else DNC if chg < 0 else MUTED
arw = '▲' if chg > 0 else '▼' if chg < 0 else '-'
fig.text(0.03, 0.945, '■ QQQ 200일 이격도 분할매수 지표', color='white', fontsize=17, weight='bold')
t2 = [(f'* {dates[-1]:%Y-%m-%d}   |   QQQ 종가 ${c[e]:.2f} ', 'white'), (f'({arw} {chg:+.2f}%)', cc), (f'   |   200일 이격도 : {d:.1f}%', 'white')]
xx = 0.03
for txt, col in t2:
    tt = fig.text(xx, 0.900, txt, color=col, fontsize=13, weight='bold')
    fig.canvas.draw(); bb = tt.get_window_extent(); xx += bb.width / fig.bbox.width

# ── 우측 패널
px = fig.add_axes([0.745, 0.06, 0.245, 0.885]); px.axis('off'); px.set_xlim(0, 1); px.set_ylim(0, 1)
px.add_patch(Rectangle((0, 0), 1, 1, fc=PANEL, ec=GRID))
y = .965; LH = .036
def head(txt):
    global y
    px.text(.5, y, txt, color='#ffd600', fontsize=12.5, weight='bold', ha='center', va='center'); y -= LH * 1.15
head('[구간 및 전략]')
tbl = [('130%↑', '100% 올매도', RED, 5), ('120~130%', '90%이상 매도 (TQQQ 우선)', ORG, 4), ('110~120%', '관망 (매수X)', BLU, 3),
       ('100~110%', '관망 (매수X)', GRN, 2), ('90~100%', 'QLD 비중 30%까지 분할매수', '#bdbdbd', 1), ('90%↓', 'QLD/TQQQ 비중 70%까지 분할매수', YEL, 0)]
for z, txt, col, idx in tbl:
    on = idx == zi
    if on: px.add_patch(Rectangle((.02, y-.017), .96, .034, fc=col, alpha=.35, ec=col))
    px.add_patch(Rectangle((.10, y-.009), .03, .018, fc=col, ec='none'))
    if on: px.text(.06, y, '✔', color='#00e676', fontsize=12, weight='bold', va='center', ha='center')
    px.text(.155, y, z, color='white', fontsize=10, weight='bold' if on else 'normal', va='center')
    px.text(.96, y, txt, color='white', fontsize=9.5, ha='right', va='center', weight='bold' if on else 'normal')
    y -= LH
y -= LH * .35
px.plot([.04, .96], [y + LH*.5, y + LH*.5], color=GRID, lw=1)
px.text(.05, y, '※ 공포매수(분할) : 200일 이격도 100% 이하에서만 발동', color='#e1bee7', fontsize=10.5, weight='bold', va='center'); y -= LH * .9
px.text(.05, y, 'NASDAQ100 저점 신호등 · 10봉 중복방지 (상위 단계 격상 시 즉시)', color=MUTED, fontsize=8.5, va='center'); y -= LH
cond = [('⚡ 1단계 눌림목', '아래 조건 5개 중 4개↑ 경우 발동', 'RSI≤35 · 200일선 하회 종목 55%↑ · VIX 평균×1.2↑\n하락 거래량×1.3↑ · 볼밴 하단 터치'),
        ('★ 2단계 폭락', '위기점수 4점↑ (최대 7점)', 'RSI≤30 (1) · 200일선 하회 70%↑ (1) / 80%↑ (2)\nVIX 평균×1.3↑ (1) / VIX 40↑ (2) · 하락 거래량×1.5↑ (1)\n볼밴 하단 터치 (1)'),
        ('★★ 3단계 패닉셀', '2단계 + 극단 패닉 동반', '나스닥100 종목 중 200일선 하회 80%↑ or VIX 40↑')]
for name, sub, det in cond:
    px.text(.05, y, name, color='white', fontsize=10, weight='bold', va='center')
    px.text(.38, y, sub, color='white', fontsize=8.8, va='center'); y -= LH * .78
    nl = det.count('\n') + 1
    px.text(.07, y + LH*.3, det, color=MUTED, fontsize=8, va='top', linespacing=1.45); y -= LH * (.62 * nl + .45)
y -= LH * .2
px.plot([.04, .96], [y + LH*.5, y + LH*.5], color=GRID, lw=1)
head('[QQQ 200일 이격도 대시보드]')
last = [i for i in range(n) if st[i]]
rows = [('현재가', [(f'${c[e]:.2f} ', 'white'), (f'({arw} {chg:+.2f}%)', cc)]),
        ('200일선(기준선)', [(f'${ma[e]:.2f}', 'white')]),
        ('현재 200일 이격도', [(f'{d:.1f}% ({days}일째)', zcol if zi != 1 else 'white')]),
        ('120주선', [(f'${w120[e]:.2f}', 'white')]),
        ('200주선', [(f'${w200[e]:.2f}', 'white')]),
        ('최근 공포매수', [((f'{dt.datetime.fromtimestamp(t[last[-1]], dt.timezone.utc):%Y-%m-%d}' if last else '-'), 'white')])]
fig.canvas.draw()
for a, parts in rows:
    px.text(.05, y, a, color=MUTED, fontsize=10.5, va='center')
    xr = .96
    for txt, col in reversed(parts):
        tt = px.text(xr, y, txt, color=col, fontsize=10.5, ha='right', va='center', weight='bold')
        bb = tt.get_window_extent(renderer=fig.canvas.get_renderer()).transformed(px.transData.inverted())
        xr = bb.x0
    y -= LH
fig.savefig(out, facecolor=BG)
print(out, f'dev={d:.2f} zone={zi} days={days}')

# ── 텔레그램 캡션 (HTML)
zn = ['🟡 90%↓ 패닉구간', '⚪ 90~100% 위기구간', '🟢 100~110% 평균(하단)', '🔵 110~120% 평균(상단)', '🟠 120~130% 과열구간', '🔴 130%↑ 초과열구간'][zi]
stg = ['→ QLD/TQQQ 비중 70%까지 분할매수', '→ QLD 비중 30%까지 분할매수', '→ 관망 (매수X)', '→ 관망 (매수X)', '→ 90%이상 매도 (TQQQ 우선)', '→ 100% 올매도'][zi]
arrow = '🔴▲' if chg > 0 else '🔵▼' if chg < 0 else '⚪-'
cap = [f"📈 <b>QQQ 200일 이격도 분할매수 지표</b> ({dates[-1]:%m/%d} 마감)", "",
       f"종가 <b>${c[e]:.2f}</b> ({arrow} {chg:+.2f}%)",
       f"이격도 <b>{d:.1f}%</b> · {zn} ({days}일째)", stg, "",
       f"200일선 ${ma[e]:.2f} ({(c[e]/ma[e]-1)*100:+.1f}%)",
       f"90%선 ${L90[e]:.2f} ({(c[e]/L90[e]-1)*100:+.1f}%)",
       f"120주선 ${w120[e]:.2f} · 200주선 ${w200[e]:.2f}"]
if e in sell:
    cap += ["", f"🚨 <b>오늘 Sell ({130 if sell[e] == 5 else 120}%) 신호 발생!</b>"]
if st[e]:
    cap += ["", f"🔥 <b>오늘 공포매수(분할) 신호 발생! ({st[e]}단계)</b>"]
elif last:
    cap += ["", f"최근 공포매수(분할): {dt.datetime.fromtimestamp(t[last[-1]], dt.timezone.utc):%Y-%m-%d} ({st[last[-1]]}단계)"]
open(os.path.splitext(out)[0] + '.txt', 'w').write("\n".join(cap))
