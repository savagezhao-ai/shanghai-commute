#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成简化版通勤评估页：线路/站点下拉 + 总目标时间 + 总步行时间 → 反算地铁时间是否达标。"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
data = open(os.path.join(HERE, 'data2.json'), encoding='utf-8').read()
_waits = json.load(open(os.path.join(HERE, 'wait_by_line.json'), encoding='utf-8'))

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通勤评估 · 地铁站到内环内</title>
<script>try{var _t=localStorage.getItem('cmt-theme');if(_t==='light'||_t==='dark')document.documentElement.setAttribute('data-theme',_t);}catch(e){}</script>
<style>
:root{
  --bg:#f6f7f9; --card:#fff; --line:#e3e6ea; --fg:#1c2024; --sub:#6b7280;
  --accent:#2563eb; --ok:#12805c; --warn:#b45309; --bad:#b42318;
  --s1:#2563eb; --s2:#0f9b8e; --s3:#d97706; --s4:#b42318; --s5:#8b93a1;
  --c1:#12a150; --c2:#f29a0b; --c3:#6d2b1e;
  --water:#cfe1ee; --watertx:#7ea6c4;
}
/* 手动配色：html[data-theme] 优先，未设时跟随系统 */
html[data-theme="dark"]{ --bg:#14171b; --card:#1c2027; --line:#2c333c; --fg:#e8eaed; --sub:#9aa3af;
         --accent:#5b93f0; --ok:#3ecf9a; --warn:#e0a458; --bad:#f26b5e;
         --s1:#5b93f0; --s2:#2fbfa4; --s3:#e0a458; --s4:#f26b5e; --s5:#7c8698;
         --c1:#35c98a; --c2:#ffab24; --c3:#9a4a34;
         --water:#22323e; --watertx:#6f93ad; }
@media (prefers-color-scheme: dark){
  html:not([data-theme="light"]){ --bg:#14171b; --card:#1c2027; --line:#2c333c; --fg:#e8eaed; --sub:#9aa3af;
         --accent:#5b93f0; --ok:#3ecf9a; --warn:#e0a458; --bad:#f26b5e;
         --s1:#5b93f0; --s2:#2fbfa4; --s3:#e0a458; --s4:#f26b5e; --s5:#7c8698;
         --c1:#35c98a; --c2:#ffab24; --c3:#9a4a34;
         --water:#22323e; --watertx:#6f93ad; }
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);
  font:15px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1680px;margin:0 auto;padding:24px 22px 40px}
h1{font-size:22px;margin:0 0 6px;letter-spacing:-.3px}
.sub{color:var(--sub);font-size:13px;margin-bottom:20px}
.hdr{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.hdr h1{margin-right:auto}
.themebar{display:flex;gap:2px;border:1px solid var(--line);border-radius:999px;padding:3px;background:var(--card)}
.themebar button{border:0;background:transparent;color:var(--sub);font:inherit;font-size:12.5px;
  padding:5px 13px;border-radius:999px;cursor:pointer}
.themebar button:hover{color:var(--fg)}
.themebar button.on{background:var(--accent);color:#fff;font-weight:600}
.themebar button.on:hover{color:#fff}
.grid{display:grid;grid-template-columns:290px minmax(0,1fr);gap:18px;align-items:start}
@media(max-width:860px){.grid{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
h2{font-size:13px;font-weight:600;color:var(--sub);letter-spacing:.4px;margin:0 0 10px;text-transform:uppercase}
label{display:block;font-size:12px;color:var(--sub);margin:12px 0 5px}
select,input{width:100%;padding:9px 10px;border:1px solid var(--line);border-radius:8px;
  background:var(--bg);color:var(--fg);font-size:14px;font-family:inherit}
select:focus,input:focus{outline:2px solid var(--accent);outline-offset:-1px;border-color:transparent}
.row{display:flex;gap:10px}.row>*{flex:1;min-width:0}
.budget{margin-top:14px;padding:10px 12px;border-radius:9px;background:color-mix(in srgb,var(--accent) 10%,transparent);
  font-size:13px;line-height:1.5}
.budget b{font-size:17px;color:var(--accent)}
.tip{margin-top:12px;font-size:12px;color:var(--sub);line-height:1.55}
.verdict{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:4px}
.badge{font-size:13px;font-weight:700;letter-spacing:.6px;padding:4px 10px;border-radius:6px;color:#fff}
.badge.pass{background:var(--ok)}.badge.fail{background:var(--bad)}
.big{font-size:30px;font-weight:650;letter-spacing:-.5px}
.big small{font-size:12px;font-weight:400;color:var(--sub);margin-left:6px;letter-spacing:0}
.meta{font-size:13px;color:var(--sub);line-height:1.65}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:6px}
th{font-size:11.5px;font-weight:600;color:var(--sub);text-align:left;padding:7px 8px;
  border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:7px 8px;border-bottom:1px solid var(--line)}
tr:last-child td{border-bottom:0}
.num{text-align:right;font-variant-numeric:tabular-nums}
tr.over td{color:var(--bad);background:color-mix(in srgb,var(--bad) 8%,transparent)}
tr.over td:first-child{box-shadow:inset 3px 0 0 var(--bad)}
tr.near td{color:var(--warn)}
.tag{font-size:11px;padding:1px 6px;border-radius:4px;border:1px solid currentColor}
.sec{margin-top:22px}
.sec .hd{display:flex;align-items:baseline;justify-content:space-between;gap:10px}
.hd h2{margin:0}
.note{font-size:12px;color:var(--sub);line-height:1.6}
.hd .note{font-size:11.5px}
svg{display:block;width:100%;height:auto;margin-top:10px;outline:none}
svg:focus,svg *:focus{outline:none}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:11.5px;color:var(--sub);margin-top:8px}
.legend i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;vertical-align:-1px}
.addbtn{margin-top:8px;width:100%;padding:7px 10px;border-radius:8px;cursor:pointer;font:inherit;
  font-size:12.5px;font-weight:600;color:var(--accent);background:color-mix(in srgb,var(--accent) 10%,transparent);
  border:1px solid color-mix(in srgb,var(--accent) 35%,transparent)}
.addbtn:hover{background:color-mix(in srgb,var(--accent) 18%,transparent)}
.fchips{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px;min-height:0;align-items:center}
.fchip{display:inline-flex;align-items:center;gap:4px;background:var(--accent);color:#fff;
  border-radius:11px;padding:1px 7px;font-size:11.5px;cursor:pointer;user-select:none;line-height:1.7}
.fchip .x{opacity:.65;font-size:12px;line-height:1}
.fchip:hover .x{opacity:1}
.scope{display:inline-block;font-size:11px;padding:1px 7px;border-radius:9px;margin-left:8px;
  background:color-mix(in srgb,var(--accent) 14%,transparent);color:var(--accent);font-weight:600}
.legs{margin-top:4px}
.lg{display:flex;align-items:baseline;gap:10px;padding:7px 0;border-bottom:1px dashed var(--line);font-size:13px}
.lg:last-child{border-bottom:0}
.lg .ln{flex:0 0 62px;font-size:11.5px;font-weight:600;border-radius:5px;text-align:center;
  padding:2px 0;letter-spacing:.3px;background:var(--accent);color:#fff}
.lg.xfer .ln{background:#fff;color:#14181d}
.lg .nm{margin-left:auto;color:var(--sub);font-variant-numeric:tabular-nums;font-size:12.5px}
.lg .route{color:var(--fg)}
tr{cursor:pointer}
tr:hover td{background:color-mix(in srgb,var(--accent) 7%,transparent)}
tr.sel td{background:color-mix(in srgb,var(--accent) 14%,transparent)}
tr.sel td:first-child{box-shadow:inset 3px 0 0 var(--accent)}
.foot{margin-top:26px;font-size:12px;color:var(--sub);line-height:1.75}
.foot b{color:var(--fg);font-weight:600}
</style>
</head>
<body>
<div class="wrap">
  <div class="hdr">
    <h1>通勤评估 · 地铁站到内环内</h1>
    <div class="themebar" role="group" aria-label="页面配色">
      <button type="button" data-th="light">亮色</button><button type="button" data-th="dark">暗色</button>
    </div>
  </div>
  <div class="sub">选起点线路与站点 → 扣掉总步行时间 → 看地铁时间够不够内环内每一站。</div>

  <div class="grid">
    <div>
      <div class="card">
        <h2>起点</h2>
        <div class="row" style="margin-top:2px">
          <div><label style="margin-top:0">线路</label><select id="line"></select></div>
          <div><label style="margin-top:0">站点</label><select id="station"></select></div>
        </div>

        <h2 style="margin-top:18px">参数</h2>
        <div class="row">
          <div><label>总目标时间 min</label><input id="target" value="60" inputmode="numeric"></div>
          <div><label>总步行时间 min</label><input id="walk" value="20" inputmode="numeric"></div>
        </div>
        <div class="budget">地铁时间上限 <b id="budget">40</b> 分<br><span style="color:var(--sub)">= 总目标 − 总步行</span></div>
        <div class="tip">地铁时间 = 候车（按线路 1.75–4.5 分）+ 乘车 + 站内换乘通道与候车；不含进出站与地面步行。</div>

        <h2 style="margin-top:18px">重点站<span style="font-weight:400;color:var(--sub);font-size:12px">（可选）</span></h2>
        <div class="row" style="margin-top:2px">
          <div><label style="margin-top:0">线路</label><select id="fline"></select></div>
          <div><label style="margin-top:0">站点</label><select id="fstation"></select></div>
        </div>
        <button id="fadd" class="addbtn">＋ 加入重点站</button>
        <div class="fchips" id="fchips"></div>
        <div class="tip" style="margin-top:2px">不选 → 按内环内<b>全部</b>站判定；选了 → <b>只按这几个站</b>判定。</div>
      </div>
    </div>

    <div>
      <div class="card" style="margin-bottom:16px">
        <div class="verdict" id="verdict"></div>
        <div id="worst"></div>
      </div>
      <div class="card">
        <div class="sec" style="margin-top:0">
          <div class="hd"><h2>基准站点</h2><span class="note">固定 9 站，不参与达标判定</span></div>
          <div id="base"></div>
        </div>
      </div>
      <div class="card" style="margin-top:16px">
        <div class="hd"><h2>换乘路径</h2><span class="note">点表格任一行，或直接点地图上的站点</span></div>
        <div id="pathbox"></div>
      </div>
      <div class="card" style="margin-top:16px">
        <div class="hd"><h2>耗时分布</h2><span class="note">按「合计时间」着色，内环内站点为实心</span></div>
        <svg id="map" viewBox="0 0 760 400" preserveAspectRatio="xMidYMid meet"></svg>
        <div class="legend" id="legend"></div>
      </div>
    </div>
  </div>

  <div class="foot" id="foot"></div>
</div>

<script>
const DATA = __DATA__;
const ST = DATA.stations, EDGES = DATA.edges, RINGS = DATA.rings, RIVER = DATA.river || [];
const WAIT = 2.5;      // 起点候车默认值，由 14 条高德 OD 反解（等效 2.36 分）
const WAIT_XFER = 2.5; // 每次换乘后重新候车，反解 2.25 分
const WAIT_OF = __WAITS__;   // 按线路候车：发车间隔/2 + 0.5（见 fit_wait.py 与 wait_by_line.json）
const waitOf = l => (WAIT_OF[l] != null ? WAIT_OF[l] : WAIT);
const SIDX = new Map(ST.map((s, i) => [s.n, i]));
const XFER = new Map(Object.entries(DATA.xfer || {}));
const BASELINE = ['人民广场','陆家嘴','蓝村路','五角场','徐家汇','静安寺','南京东路','上海火车站','龙阳路'];
// 上海地铁官方线路色（Logo/线网图口径）
const LC = {'1':'#E4002B','2':'#97D700','3':'#FFD100','4':'#5F259F','5':'#A05EB5','6':'#D9027D',
  '7':'#FF6900','8':'#0090D8','9':'#71C5E8','10':'#C1A7DC','11':'#76232F','12':'#007B5F',
  '13':'#F5A4C8','14':'#827A04','15':'#B5A36A','16':'#98D5C6','17':'#BC8D6A','18':'#D6A461','浦江线':'#A8A8A8'};
const lineColor = l => LC[l] || 'var(--s5)';

const ADJ = new Map(), STLINES = new Map(), BYLINE = new Map();
EDGES.forEach(e => {
  const t = (e.t != null) ? e.t : e.m / 36 / 1000 * 60;
  [[e.a, e.b], [e.b, e.a]].forEach(([x, y]) => {
    const k = x + '#' + e.l;
    if (!ADJ.has(k)) ADJ.set(k, []);
    ADJ.get(k).push([y + '#' + e.l, t]);
  });
  [e.a, e.b].forEach(s => {
    if (!STLINES.has(s)) STLINES.set(s, []);
    if (!STLINES.get(s).includes(e.l)) STLINES.get(s).push(e.l);
    if (!BYLINE.has(e.l)) BYLINE.set(e.l, new Set());
    BYLINE.get(e.l).add(s);
  });
});

// ---------- 下拉菜单 ----------
const lineSel = document.getElementById('line');
const stSel = document.getElementById('station');
const lines = [...BYLINE.keys()].sort((a, b) => (parseInt(a) || 99) - (parseInt(b) || 99) || a.localeCompare(b));
lines.forEach(l => {
  const o = document.createElement('option');
  o.value = l; o.textContent = l + ' 号线'; lineSel.appendChild(o);
});
function stationsOf(line) {
  const members = BYLINE.get(line) || new Set();
  const seq = (DATA.lineseq && DATA.lineseq[line]) ? DATA.lineseq[line] : [];
  const ordered = seq.filter(n => members.has(n));
  members.forEach(n => { if (!ordered.includes(n)) ordered.push(n); });   // 兜底：顺序表漏掉的站补末尾
  return ordered;
}
function fillStations(line, keep) {
  stSel.innerHTML = '';
  stationsOf(line).forEach(s => {
    const o = document.createElement('option');
    o.value = s; o.textContent = s; stSel.appendChild(o);
  });
  if (keep && stationsOf(line).includes(keep)) stSel.value = keep;
}
lineSel.value = '1';
fillStations('1', '上海马戏城');
if (stSel.value !== '上海马戏城') stSel.value = stSel.options[0].value;

// ---------- 重点站（可选）：线路 → 站点，两列下拉 ----------
const FOCUS = [];
const fChips = document.getElementById('fchips');
const fLineSel = document.getElementById('fline');
const fStSel = document.getElementById('fstation');

lines.forEach(l => {
  const o = document.createElement('option');
  o.value = l; o.textContent = l + ' 号线'; fLineSel.appendChild(o);
});
fLineSel.value = '1';

function fillFocusStations(line, keep) {
  fStSel.innerHTML = '';
  stationsOf(line).forEach(n => {
    const o = document.createElement('option');
    o.value = n; o.textContent = n; fStSel.appendChild(o);
  });
  if (keep && stationsOf(line).includes(keep)) fStSel.value = keep;
}
fillFocusStations('1', '人民广场');

function renderChips() {
  if (!FOCUS.length) {
    fChips.innerHTML = '<span class="note">未选择 · 全量判定</span>';
    return;
  }
  fChips.innerHTML = FOCUS.map(n =>
    `<span class="fchip" data-rm="${n}" title="点击移除">${n}<span class="x">×</span></span>`).join('');
}

function addFocus(n) {
  if (!n) return;
  if (FOCUS.includes(n)) { renderChips(); return; }
  FOCUS.push(n);
  renderChips(); run();
}
function removeFocus(n) {
  const i = FOCUS.indexOf(n);
  if (i < 0) return;
  FOCUS.splice(i, 1);
  renderChips(); run();
}

// ---------- 寻路 ----------
function solve(start, limitMin) {
  const dist = new Map(), xf = new Map(), prev = new Map(), pq = [];
  const push = (k, d, x, from, kind, cost, walk, wait) => {
    if (dist.has(k) && dist.get(k) <= d) return;
    dist.set(k, d); xf.set(k, x); pq.push([d, k]);
    prev.set(k, from ? { from, kind, cost, walk, wait } : null);
  };
  (STLINES.get(start) || []).forEach(l => push(start + '#' + l, waitOf(l), 0, null, 'start', 0));
  while (pq.length) {
    pq.sort((a, b) => a[0] - b[0]);
    const [d, k] = pq.shift();
    if (d > (dist.get(k) ?? 1e9)) continue;
    if (d > limitMin + 40) continue;          // 剪枝：远超阈值的不必展开
    const st = k.slice(0, k.lastIndexOf('#')), ln = k.slice(k.lastIndexOf('#') + 1);
    (ADJ.get(k) || []).forEach(([nk, c]) => push(nk, d + c, xf.get(k), k, 'ride', c));
    (STLINES.get(st) || []).forEach(l2 => {
      if (l2 === ln) return;
      const tt = XFER.get(st + '|' + ln + '|' + l2);
      const walk = (tt != null ? tt : 3.5);        // 通道时间（回归式 68.3s + 0.811×米）
      const xw = waitOf(l2);                      // 按换入线路算候车（4 号线 3.5）
      const cost = walk + xw;                     // 换乘 = 走通道 + 重新等车
      push(st + '#' + l2, d + cost, xf.get(k) + 1, k, 'xfer', cost, walk, xw);
    });
  }
  const best = new Map();
  ST.forEach(s => {
    let t = Infinity, tr = 0, via = '', key = '';
    (STLINES.get(s.n) || []).forEach(l => {
      const k = s.n + '#' + l;
      if (!dist.has(k)) return;
      const v = dist.get(k);
      if (v < t) { t = v; tr = xf.get(k); via = l; key = k; }
    });
    if (t < Infinity) best.set(s.n, { t, tr, via, key });
  });
  return { best, prev };
}

// 从 best 的节点回溯出一条换乘路径
function pathOf(name) {
  const r = CUR && CUR.best.get(name);
  if (!r) return null;
  const nodes = [];
  let k = r.key;
  while (k) {
    nodes.push(k);
    const p = CUR.prev.get(k);
    k = p ? p.from : null;
    if (nodes.length > 80) break;
  }
  nodes.reverse();
  const stOf = key => key.slice(0, key.lastIndexOf('#'));
  const lnOf = key => key.slice(key.lastIndexOf('#') + 1);
  const legs = [];
  let cur = null;
  for (let i = 1; i < nodes.length; i++) {
    const info = CUR.prev.get(nodes[i]);
    if (!info) continue;
    if (info.kind === 'ride') {
      if (!cur) cur = { type: 'ride', line: lnOf(nodes[i]), from: stOf(nodes[i - 1]), to: stOf(nodes[i]), min: 0, stops: 0 };
      cur.min += info.cost; cur.stops += 1; cur.to = stOf(nodes[i]);
    } else {
      if (cur) { legs.push(cur); cur = null; }
      legs.push({ type: 'xfer', at: stOf(nodes[i]), from: lnOf(nodes[i - 1]), to: lnOf(nodes[i]),
                  walk: info.walk != null ? info.walk : info.cost - WAIT_XFER, wait: info.wait != null ? info.wait : WAIT_XFER });
    }
  }
  if (cur) legs.push(cur);
  return { legs, stations: nodes.map(stOf),
           route: nodes.map(k => ({ line: lnOf(k), name: stOf(k) })),
           total: r.t, tr: r.tr };
}

function fmt(t) {
  if (!isFinite(t)) return '—';
  const m = Math.floor(t), s = Math.round((t - m) * 60);
  return s ? `${m}:${String(s).padStart(2, '0')}` : `${m}:00`;
}

// ---------- 渲染 ----------
let CUR = null;

function run() {
  const start = stSel.value;
  const T = Math.max(1, +document.getElementById('target').value || 60);
  const W = Math.max(0, +document.getElementById('walk').value || 0);
  const M = T - W;
  document.getElementById('budget').textContent = M.toFixed(0);

  const { best, prev } = solve(start, M);
  const rows = ST.map(s => {
    const r = best.get(s.n);
    return r ? { n: s.n, t: r.t, tr: r.tr, via: r.via, ring: s.nh, total: r.t + W, la: s.la, lo: s.lo } : null;
  }).filter(Boolean);
  CUR = { rows, best, prev, T, W, M, start, sel: null, byName: new Map(rows.map(r => [r.n, r])) };

  // 判定集合：选了重点站就只看重点站，否则看内环内全部
  const byNameAll = new Map(rows.map(r => [r.n, r]));
  const focusRows = FOCUS.map(n => byNameAll.get(n)).filter(Boolean).sort((a, b) => b.total - a.total);
  const isFocus = FOCUS.length > 0;
  const lost = FOCUS.filter(n => !byNameAll.has(n));          // 选了但路网里取不到
  const inRing = isFocus ? focusRows : rows.filter(r => r.ring).sort((a, b) => b.total - a.total);
  const over = inRing.filter(r => r.total > T + 1e-9);
  const worst = inRing[0];
  const ok = over.length === 0 && (!isFocus || lost.length === 0);

  // 结论
  const v = document.getElementById('verdict');
  if (!worst) {
    v.innerHTML = `<span class="badge fail">无法评估</span><span class="meta">起点站不在路网里</span>`;
  } else {
    const margin = T - worst.total;
    const scopeTxt = isFocus
      ? `重点 ${inRing.length} 站中 ${inRing.length - over.length} 站达标`
      : `内环内 ${inRing.length} 站中 ${inRing.length - over.length} 站达标`;
    v.innerHTML = `<span class="badge ${ok ? 'pass' : 'fail'}">${ok ? 'PASS' : 'FAIL'}</span>
      <span class="big">${fmt(worst.total)}<small>${isFocus ? '最差' : '最差'}</small></span>
      <span class="meta">${worst.n}（${worst.via} 号线，换乘 ${worst.tr} 次）· 地铁 ${fmt(worst.t)} + 步行 ${W} 分 = ${fmt(worst.total)}<br>
      总目标 ${T} 分 · ${ok ? '余量 ' + margin.toFixed(0) + ' 分' : '超出 ' + Math.abs(margin).toFixed(0) + ' 分'} ·
      ${scopeTxt}${lost.length ? ' · ' + lost.join('、') + ' 取不到' : ''}</span>`;
  }

  // 最差 5 站
  const shown = isFocus ? inRing : inRing.slice(0, 5);
  let html = `<div class="sec"><div class="hd"><h2>${isFocus ? '重点站' : '最差 5 站'}</h2>
    <span class="note">${isFocus ? '已选 ' + FOCUS.length + ' 站，按合计时间从高到低' : '内环内，按合计时间从高到低'}</span></div>
    <table><thead><tr><th>#</th><th>站点</th><th>线路</th><th class="num">换乘</th><th class="num">地铁</th><th class="num">合计</th><th>判定</th></tr></thead><tbody>`;
  shown.forEach((r, i) => {
    const cls = r.total > T + 1e-9 ? 'over' : (r.total > T - 2 ? 'near' : '');
    html += `<tr class="${cls}" data-n="${r.n}"><td class="num">${i + 1}</td><td>${r.n}</td><td>${r.via}</td>
      <td class="num">${r.tr}</td><td class="num">${fmt(r.t)}</td><td class="num"><b>${fmt(r.total)}</b></td>
      <td><span class="tag">${r.total > T + 1e-9 ? '超出' : '达标'}</span></td></tr>`;
  });
  html += `</tbody></table></div>`;
  document.getElementById('worst').innerHTML = html;

  // 基准站点
  const map = new Map(rows.map(r => [r.n, r]));
  let bh = `<table><thead><tr><th>站点</th><th>线路</th><th class="num">换乘</th><th class="num">地铁</th><th class="num">合计</th><th>判定</th></tr></thead><tbody>`;
  BASELINE.forEach(n => {
    const r = map.get(n);
    if (!r) { bh += `<tr><td>${n}</td><td colspan="5" style="color:var(--sub)">路网里没有这一站</td></tr>`; return; }
    const cls = r.total > T + 1e-9 ? 'over' : '';
    bh += `<tr class="${cls}" data-n="${r.n}"><td>${r.n}${r.ring ? '' : ' <span style="color:var(--sub);font-size:11px">环外</span>'}</td>
      <td>${r.via}</td><td class="num">${r.tr}</td><td class="num">${fmt(r.t)}</td>
      <td class="num"><b>${fmt(r.total)}</b></td>
      <td><span class="tag">${r.total > T + 1e-9 ? '超出' : '达标'}</span></td></tr>`;
  });
  bh += `</tbody></table>`;
  document.getElementById('base').innerHTML = bh;

  selectTarget(worst ? worst.n : (rows[0] && rows[0].n));
}

function lineLabel(l) { return /^\d+$/.test(l) ? l + ' 号线' : l; }
// 官方线色有浅有深，按亮度挑黑/白字，保证对比度
function lineInk(l) {
  const c = lineColor(l);
  if (!c || c[0] !== '#') return '#fff';
  const n = parseInt(c.slice(1), 16);
  const r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
  return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 > 0.6 ? '#14181d' : '#fff';
}

function selectTarget(name) {
  if (!name || !CUR) return;
  CUR.sel = name;
  renderPath(name);
  drawMap(CUR.rows, CUR.T, CUR.start);
  const list = document.querySelectorAll ? document.querySelectorAll('tr[data-n]') : [];
  list.forEach ? list.forEach(tr => tr.classList.toggle('sel', tr.getAttribute('data-n') === name)) : null;
}

function renderPath(name) {
  const box = document.getElementById('pathbox');
  const p = pathOf(name);
  if (!p) { box.innerHTML = '<div class="tip">这一站没有可达路径</div>'; return; }
  const total = p.total + CUR.W;
  let h = `<div class="meta" style="margin:2px 0 8px">到 <b>${name}</b> · 地铁 ${fmt(p.total)} + 步行 ${CUR.W} 分 = 合计 <b>${fmt(total)}</b> · 换乘 ${p.tr} 次</div><div class="legs">`;
  const sw = waitOf((p.route && p.route[0]) ? p.route[0].line : '');
  h += `<div class="lg"><span class="ln">候车</span><span class="route">${CUR.start}</span><span class="nm">${sw.toFixed(1)} 分</span></div>`;
  p.legs.forEach(g => {
    if (g.type === 'ride') {
      h += `<div class="lg"><span class="ln" style="background:${lineColor(g.line)};color:${lineInk(g.line)}">${lineLabel(g.line)}</span><span class="route">${g.from} → ${g.to}</span><span class="nm">${g.stops} 站 · ${g.min.toFixed(1)} 分</span></div>`;
    } else {
      h += `<div class="lg xfer"><span class="ln">换乘</span><span class="route">${g.at}　${lineLabel(g.from)} → ${lineLabel(g.to)}</span>` +
           `<span class="nm">通道 ${g.walk.toFixed(1)} + 候车 ${g.wait.toFixed(1)} = ${(g.walk + g.wait).toFixed(1)} 分</span></div>`;
    }
  });
  h += `</div>`;
  box.innerHTML = h;
}

// ---------- 地图 ----------
const STARS = [
  ['人民广场', 8, 16, 'start', ''], ['陆家嘴', 8, -11, 'start', ''], ['蓝村路', 8, 16, 'start', ''],
  ['五角场', 9, -11, 'start', ''], ['徐家汇', -8, 16, 'end', ''],
  ['静安寺', -8, -10, 'end', ''], ['上海火车站', -9, -11, 'end', '新客站'],
  ['广兰路', -8, -12, 'end', ''], ['中山公园', 8, -10, 'start', ''],
  ['张江高科', 8, -10, 'start', ''], ['四平路', 9, 14, 'start', ''],
  ['中科路', 8, 16, 'start', ''], ['李子园', 8, -10, 'start', ''],
  ['漕河泾开发区', 8, 16, 'start', '漕河泾'], ['浦东足球场', 8, -10, 'start', ''],
  ['虹口足球场', 9, -11, 'start', ''],
  ['上海马戏城', -8, -12, 'end', '马戏城'], ['大场镇', 8, 16, 'start', '']];
const STAR_AT = new Set(STARS.map(r => r[0]));

function drawMap(rows, T, start) {
  const svg = document.getElementById('map');
  const pad = 16;
  // 用容器实际像素宽绘制，viewBox 与显示尺寸 1:1，不留白
  const W = Math.round(svg.clientWidth || svg.parentElement.clientWidth || 760);
  const sc = Math.max(1, Math.pow(W / 760, 0.62));              // 线宽/点径随画布放大
  const FS = Math.max(9, Math.min(12, W / 115));                 // 标注字号
  // 视野：中环（含内环）包络，四边留白
  const zb = (RINGS.zh || []).reduce((a, seg) => a.concat(seg), []);
  const box = zb.length ? zb
    : (RINGS.nh_poly && RINGS.nh_poly.length) ? RINGS.nh_poly : ST.map(s => [s.la, s.lo]);
  const lats = box.map(p => p[0]), lons = box.map(p => p[1]);
  const la0 = Math.min(...lats) - 0.010, la1 = Math.max(...lats) + 0.010;
  const lo0 = Math.min(...lons) - 0.012, lo1 = Math.max(...lons) + 0.012;
  const kx = (W - pad * 2) / (lo1 - lo0);
  const ky = kx * 0.855;
  const H = Math.round((la1 - la0) * ky + pad * 2);
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const X = lo => pad + (lo - lo0) * kx, Y = la => H - pad - (la - la0) * ky;

  const timeMap = new Map(rows.map(r => [r.n, r]));
  let s = '';
  // ---- 黄浦江（最底层的水体）----
  RIVER.forEach(seg => {
    s += `<polyline fill="none" stroke="var(--water)" stroke-width="${6.5 * sc}" stroke-opacity=".9"
      stroke-linecap="round" stroke-linejoin="round"
      points="${seg.map(p => X(p[1]).toFixed(1) + ',' + Y(p[0]).toFixed(1)).join(' ')}"/>`;
  });
  // 内环：只用闭合多边形（fill + stroke 一体），避免双向车道画成双线重影
  if (RINGS.nh_poly) {
    s += `<polygon fill="var(--s3)" fill-opacity="0.06" stroke="var(--s3)" stroke-opacity=".78"
      stroke-width="${(1.6 * sc).toFixed(1)}" stroke-linejoin="round"
      points="${RINGS.nh_poly.map(p => X(p[1]).toFixed(1) + ',' + Y(p[0]).toFixed(1)).join(' ')}"/>`;
  }
  ;(RINGS.zh || []).forEach(seg => {
    s += `<polyline fill="none" stroke="var(--sub)" stroke-opacity=".72" stroke-width="${(1.45 * sc).toFixed(1)}"
      stroke-dasharray="${(5 * sc).toFixed(0)} ${(4 * sc).toFixed(0)}"
      stroke-linecap="round" points="${seg.map(p => X(p[1]).toFixed(1) + ',' + Y(p[0]).toFixed(1)).join(' ')}"/>`;
  });
  // ---- 全路网底图：官方线色，细线 ----
  EDGES.forEach(e => {
    const A = ST[SIDX.get(e.a)], B = ST[SIDX.get(e.b)];
    if (!A || !B) return;
    if ((A.la < la0 && B.la < la0) || (A.la > la1 && B.la > la1) ||
        (A.lo < lo0 && B.lo < lo0) || (A.lo > lo1 && B.lo > lo1)) return;
    s += `<line x1="${X(A.lo).toFixed(1)}" y1="${Y(A.la).toFixed(1)}" x2="${X(B.lo).toFixed(1)}" y2="${Y(B.la).toFixed(1)}"
      stroke="${lineColor(e.l)}" stroke-width="${(1.7 * sc).toFixed(1)}" stroke-opacity=".5" stroke-linecap="round"/>`;
  });

  // ---- 选定走法：按线路分段，粗线 + 背景色描边 ----
  const pth = (CUR && CUR.sel) ? pathOf(CUR.sel) : null;
  if (pth && pth.route.length > 1) {
    const segs = [];
    let cur = null, lastL = null;
    pth.route.forEach(nd => {
      if (nd.line !== lastL) { cur = { line: nd.line, pts: [nd.name] }; segs.push(cur); lastL = nd.line; }
      else cur.pts.push(nd.name);
    });
    const dOf = g => g.pts.map(n => {
      const st = ST[SIDX.get(n)];
      return st ? X(st.lo).toFixed(1) + ',' + Y(st.la).toFixed(1) : null;
    }).filter(Boolean);
    segs.forEach(g => {
      if (g.pts.length < 2) return;
      s += `<polyline points="${dOf(g).join(' ')}" fill="none" stroke="var(--card)" stroke-width="${(7.5 * sc).toFixed(1)}"
        stroke-linejoin="round" stroke-linecap="round"/>`;
    });
    segs.forEach(g => {
      if (g.pts.length < 2) return;
      s += `<polyline points="${dOf(g).join(' ')}" fill="none" stroke="${lineColor(g.line)}" stroke-width="${(4.4 * sc).toFixed(1)}"
        stroke-linejoin="round" stroke-linecap="round"/>`;
    });
  }

  ST.forEach(st => {
    if (st.la < la0 || st.la > la1 || st.lo < lo0 || st.lo > lo1) return;
    const r = timeMap.get(st.n);
    let col = 'var(--s5)', rad = 2, op = .35;
    if (r) {
      const t = r.total;
      col = t < 60 ? 'var(--c1)' : t <= 75 ? 'var(--c2)' : 'var(--c3)';
      op = st.nh ? .95 : .45;
      rad = (st.nh ? 3.4 : 2.3) * sc;
    }
    s += `<circle cx="${X(st.lo).toFixed(1)}" cy="${Y(st.la).toFixed(1)}" r="${Math.max(rad + 2, 6 * sc)}" fill="transparent" data-n="${st.n}" style="cursor:pointer"></circle>
      <circle cx="${X(st.lo).toFixed(1)}" cy="${Y(st.la).toFixed(1)}" r="${rad}" fill="${col}" fill-opacity="${op}"
        stroke="var(--bg)" stroke-width="0.9" stroke-opacity=".75" pointer-events="none"><title>${st.n}${r ? ' · 地铁 ' + fmt(r.t) + ' + 步行 = ' + fmt(r.total) + '（' + r.via + '）' : ''}</title></circle>`;
  });
  if (SIDX.has(start)) {
    const st = ST[SIDX.get(start)];
    s += `<circle cx="${X(st.lo).toFixed(1)}" cy="${Y(st.la).toFixed(1)}" r="${(6.5 * sc).toFixed(1)}" fill="none" stroke="var(--fg)" stroke-width="${(1.4 * sc).toFixed(1)}"/>`;
    s += `<circle cx="${X(st.lo).toFixed(1)}" cy="${Y(st.la).toFixed(1)}" r="${(2.2 * sc).toFixed(1)}" fill="var(--fg)"/>`;
  }
  if (pth) {
    pth.legs.filter(g => g.type === 'xfer').forEach(g => {
      const st = ST[SIDX.get(g.at)];
      if (!st) return;
      if (STAR_AT.has(g.at)) return;   // 星标站已用五角星标注，不再叠方块
      const x = X(st.lo), y = Y(st.la);
      s += `<rect x="${(x - 3.5 * sc).toFixed(1)}" y="${(y - 3.5 * sc).toFixed(1)}" width="${(7 * sc).toFixed(1)}" height="${(7 * sc).toFixed(1)}"
        fill="var(--card)" stroke="var(--accent)" stroke-width="${(1.6 * sc).toFixed(1)}"
        data-n="${g.at}" style="cursor:pointer"><title>换乘：${g.from} 号线 ↔ ${g.to} 号线（${g.at}）</title></rect>`;
    });
  }
  // ---- 关键站点标注：小字 + 背景描边，避免压在线上 ----
  STARS.forEach(([n, dx, dy, anc, lb]) => {
    const st = ST[SIDX.get(n)];
    if (!st || st.la < la0 || st.la > la1 || st.lo < lo0 || st.lo > lo1) return;
    const cx = X(st.lo), cy = Y(st.la);
    const K = 0.85, R = 4.2 * sc, rr = R * 0.44, FS2 = Math.max(8, FS - 1), sp = [];
    for (let i = 0; i < 10; i++) {
      const a = -Math.PI / 2 + i * Math.PI / 5, rad = (i % 2) ? rr : R;
      sp.push((cx + Math.cos(a) * rad).toFixed(1) + ',' + (cy + Math.sin(a) * rad).toFixed(1));
    }
    s += `<polygon points="${sp.join(' ')}" fill="none" stroke="var(--card)" pointer-events="none"
      stroke-width="${(2.6 * sc).toFixed(1)}" stroke-linejoin="round" stroke-linecap="round" stroke-opacity=".95"/>`;
    s += `<polygon points="${sp.join(' ')}" fill="none" stroke="var(--accent)" pointer-events="none"
      stroke-width="${(1.25 * sc).toFixed(1)}" stroke-linejoin="round" stroke-linecap="round"/>`;
    s += `<text x="${(cx + dx * sc * K).toFixed(1)}" y="${(cy + dy * sc * K).toFixed(1)}" text-anchor="${anc}"
      font-size="${FS2.toFixed(1)}" font-weight="600" fill="var(--fg)" fill-opacity=".85"
      stroke="var(--card)" stroke-width="${(2.8 * sc).toFixed(1)}" stroke-opacity="1" paint-order="stroke"
      stroke-linejoin="round" style="pointer-events:none">${lb || n}</text>`;
  });

  // ---- 环线 / 黄浦江 注记（取各环最北点上方，避开密集区）----
  const markTop = (segs, txt, col) => {
    let best = null;
    (segs || []).forEach(seg => seg.forEach(p => { if (!best || p[0] > best[0]) best = p; }));
    if (!best) return '';
    return `<text x="${X(best[1]).toFixed(1)}" y="${(Y(best[0]) - 7 * sc).toFixed(1)}" text-anchor="middle"
      font-size="${(FS - 0.5).toFixed(1)}" font-weight="600" fill="${col}" fill-opacity=".9"
      stroke="var(--card)" stroke-width="${(3 * sc).toFixed(1)}" stroke-opacity=".95" paint-order="stroke"
      stroke-linejoin="round" style="pointer-events:none">${txt}</text>`;
  };
  s += markTop(RINGS.nh_poly ? [RINGS.nh_poly] : [], '内环', 'var(--s3)');
  s += markTop(RINGS.zh, '中环', 'var(--sub)');
  if (RIVER.length) {
    const seg = RIVER[0];
    const mid = seg[Math.floor(seg.length * 0.42)] || null;   // 市区江段
    if (mid) {
      s += `<text x="${(X(mid[1]) + 4 * sc).toFixed(1)}" y="${(Y(mid[0]) + 3 * sc).toFixed(1)}"
        font-size="${(FS - 0.5).toFixed(1)}" font-weight="600" fill="var(--watertx)" fill-opacity=".95"
        stroke="var(--card)" stroke-width="${(3 * sc).toFixed(1)}" stroke-opacity=".9" paint-order="stroke"
        stroke-linejoin="round" style="pointer-events:none">黄浦江</text>`;
    }
  }

  // ---- 右上角：当前查看的终点站 ----
  if (CUR && CUR.sel) {
    const rr = CUR.byName ? CUR.byName.get(CUR.sel) : null;
    const tx = W - pad - 8, ty = pad + 12;
    const halo = `stroke="var(--card)" stroke-width="${(3.2 * sc).toFixed(1)}" stroke-opacity=".95" paint-order="stroke" stroke-linejoin="round"`;
    s += `<text x="${tx}" y="${ty}" text-anchor="end" font-size="${(FS - 2).toFixed(1)}" font-weight="600"
      fill="var(--sub)" ${halo}>终点站</text>
      <text x="${tx}" y="${(ty + FS + 5).toFixed(1)}" text-anchor="end" font-size="${(FS + 4).toFixed(1)}"
      font-weight="700" fill="var(--fg)" ${halo}>${CUR.sel}</text>`;
    if (rr) s += `<text x="${tx}" y="${(ty + FS * 2 + 8).toFixed(1)}" text-anchor="end" font-size="${(FS - 1).toFixed(1)}"
      fill="var(--sub)" ${halo}>${rr.via} 号线 · 换乘 ${rr.tr} 次 · ${fmt(rr.total)}</text>`;
  }

  if (CUR) CUR.proj = { X, Y, sc };
  svg.innerHTML = s;
  if (svg.addEventListener && !svg.__bound) {
    svg.__bound = true;
    svg.addEventListener('click', ev => {
      const c = ev.target.closest ? ev.target.closest('[data-n]') : null;
      if (c) { selectTarget(c.getAttribute('data-n')); return; }
      // 兜底：点在换乘方块/星/文字等非站点元素上时，按最近的站点命中（半径 11px）
      if (!CUR || !CUR.proj) return;
      const m = svg.getScreenCTM && svg.getScreenCTM();
      if (!m) return;
      const pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY;
      const loc = pt.matrixTransform(m.inverse());
      let hit = null, bd = 1e9;
      ST.forEach(st => {
        const d = Math.hypot(CUR.proj.X(st.lo) - loc.x, CUR.proj.Y(st.la) - loc.y);
        if (d < bd) { bd = d; hit = st.n; }
      });
      if (hit && bd <= 11 * CUR.proj.sc) selectTarget(hit);
    });
  }
  document.getElementById('legend').innerHTML =
    `<span><i style="background:var(--c1)"></i>&lt; 60 分</span>
     <span><i style="background:var(--c2)"></i>60–75 分</span>
     <span><i style="background:var(--c3)"></i>&gt; 75 分</span>
     <span><i style="background:transparent;border:1.4px solid var(--fg)"></i>起点</span>
     <span><i style="background:var(--water)"></i>黄浦江</span>
     <span><b style="color:var(--accent);font-size:12.5px;line-height:1">★</b> 标注站</span>
     <span><i style="background:var(--card);border:1.6px solid var(--accent)"></i>换乘点</span>
     <span><i style="background:transparent;border:1.6px solid var(--s3)"></i>内环</span>
     <span><i style="background:transparent;border:1.2px dashed var(--sub)"></i>中环</span>
     <span><i style="background:linear-gradient(90deg,#E4002B 0 33%,#0090D8 33% 66%,#FF6900 66%)"></i>线色 = 官方线路色，粗线 = 选定走法</span>`;
}

// ---------- 事件 ----------
lineSel.onchange = () => { fillStations(lineSel.value); run(); };
fLineSel.onchange = () => fillFocusStations(fLineSel.value);
document.getElementById('fadd').onclick = () => addFocus(fStSel.value);
stSel.onchange = run;
document.getElementById('target').oninput = run;
if (document.addEventListener) {
  document.addEventListener('click', ev => {
    const t = ev.target;
    const add = t.closest ? t.closest('[data-add]') : null;
    if (add) { addFocus(add.getAttribute('data-add')); return; }
    const rm = t.closest ? t.closest('[data-rm]') : null;
    if (rm) { removeFocus(rm.getAttribute('data-rm')); return; }
    const tr = t.closest ? t.closest('tr[data-n]') : null;
    if (tr) selectTarget(tr.getAttribute('data-n'));
  });
}
document.getElementById('walk').oninput = run;
let rzT = null;
if (window.addEventListener) window.addEventListener('resize', () => {
  clearTimeout(rzT);
  rzT = setTimeout(() => { if (CUR) drawMap(CUR.rows, CUR.T, CUR.start); }, 160);
});

document.getElementById('foot').innerHTML = `
  <b>口径</b>：地铁时间 = 起点候车 + 乘车 + 每次换乘（通道 + 按换入线路候车），候车按线路取（1/2 号线 1.75、3/4 号线 3.0、16/17 号线 4.5、浦江线 3.5，其余 2.5–3.25）；总步行时间是你自己给的固定预算（家到站 + 出站到目的地），直接从总目标里扣掉，所以判定等价于「地铁时间 ≤ 总目标 − 总步行」。<br>
  <b>判定</b>：不选重点站时，内环内 ${ST.filter(s => s.nh).length} 个站全都要「合计 ≤ 总目标」才 PASS；选了重点站后，判定范围收窄为所选的那几站（不再看环内环外），全部达标才 PASS。基准 9 站只作横向参考，不参与判定。<br>
  <b>数据</b>：区间运行时间由上海地铁官方首末班时刻逐站做差反推（覆盖 ${EDGES.length} 个区间中的官方 ${EDGES.filter(e => e.k === 'official').length} 个，其余回退模型）；换乘通道时间由高德公交换乘接口标定 123 个线路对 + 人工核查 11 个；站点坐标与环线来自 OpenStreetMap。<br>
  <b>拟合校验</b>：与高德同一批 16 条 OD（覆盖 0/1/2 次换乘）对比，平均绝对误差 1.4 分、P90 2.1 分、系统偏差 +0.5 分；换乘 0 次档 1.0 分、1 次档 1.7 分。<br>
  <b>误差</b>：区间按末班车时段推算，未区分高峰降速与大站车；换乘覆盖 134 对线路对（高德实测 123 对 + 人工 11 对），人工值可能偏 1–2 分；不含限流、故障、首末班车限制。
`;

renderChips();
run();

// ---------- 亮色 / 暗色切换 ----------
(function () {
  const TB = Array.prototype.slice.call(document.querySelectorAll('.themebar button'));
  const sysDark = () => !!(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
  const cur = () => document.documentElement.getAttribute('data-theme') || (sysDark() ? 'dark' : 'light');
  const sync = () => TB.forEach(b => b.classList.toggle('on', b.getAttribute('data-th') === cur()));
  TB.forEach(b => b.addEventListener('click', () => {
    const t = b.getAttribute('data-th');
    document.documentElement.setAttribute('data-theme', t);
    try { localStorage.setItem('cmt-theme', t); } catch (e) {}
    sync();
  }));
  if (window.matchMedia) {
    const mq = window.matchMedia('(prefers-color-scheme: dark)');
    if (mq.addEventListener) mq.addEventListener('change', () => { if (!document.documentElement.getAttribute('data-theme')) sync(); });
  }
  sync();
})();
</script>
</body>
</html>
'''

out = os.path.abspath(os.path.join(HERE, '..', 'index.html'))
html = HTML.replace('__DATA__', data).replace('__WAITS__', json.dumps(_waits, ensure_ascii=False))
open(out, 'w', encoding='utf-8').write(html)
print(out, round(os.path.getsize(out) / 1024), 'KB')
