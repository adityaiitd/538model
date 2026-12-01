'use strict';
const D = JSON.parse(document.getElementById('twin-data').textContent);
const META = D.meta, LIM = D.limits;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const isNum = v => typeof v === 'number' && isFinite(v);

/* ---------- data access ---------- */
function rowAt(c, i) { const o = {}; for (const k in c) o[k] = c[k][i]; return o; }
function rowInterp(c, key, x) {
  const xs = c[key], n = xs.length;
  if (x <= xs[0]) return rowAt(c, 0);
  if (x >= xs[n - 1]) return rowAt(c, n - 1);
  let i = 0; while (i < n - 2 && xs[i + 1] < x) i++;
  const t = (x - xs[i]) / ((xs[i + 1] - xs[i]) || 1), o = {};
  for (const k in c) {
    const a = c[k][i], b = c[k][i + 1];
    if (isNum(a) && isNum(b)) o[k] = lerp(a, b, t);
    else if (Array.isArray(a) && Array.isArray(b) && a.length === b.length) o[k] = a.map((v, j) => lerp(v, b[j], t));
    else o[k] = t < 0.5 ? a : b;
  }
  return o;
}

/* ---------- formatting ---------- */
const nf = d => new Intl.NumberFormat('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
const fx = (v, d = 0) => isNum(v) ? nf(d).format(v) : 'n/a';
const fC = k => isNum(k) ? fx(Math.round((k - 273.15) / 5) * 5) + '\u00a0°C' : 'n/a';
const fK = k => isNum(k) ? fx(k) + '\u00a0K' : 'n/a';
const fkN = n => isNum(n) ? fx(n / 1000, Math.abs(n) < 9950 ? 1 : 0) + '\u00a0kN' : 'n/a';
const fkPa = p => isNum(p) ? fx(p / 1000, p < 9950 ? 1 : 0) + '\u00a0kPa' : 'n/a';
const fPct = (v, d = 0) => isNum(v) ? fx(100 * v, d) + '%' : 'n/a';
const fX = (v, d = 1) => isNum(v) ? '×' + fx(v, d) : 'n/a';
const MODE = { 'turbojet': 'Turbojet', 'afterburning turbojet': 'Turbojet + afterburner', 'transition': 'Transition', 'ramjet': 'Ramjet' };
function setv(key, text) { $$('[data-v="' + key + '"]').forEach(e => { e.textContent = text; }); }
function table(id, rows) {
  const t = $('table[data-table="' + id + '"]'); if (!t) return;
  t.innerHTML = '<tbody>' + rows.map(r => '<tr><td>' + r[0] + '</td><td class="n">' + r[1] + '</td></tr>').join('') + '</tbody>';
}

/* ---------- glossary ---------- */
const GLOSS = {
  mach: ['Mach number', 'Speed compared with the speed of sound. Mach 1 is the speed of sound; Mach 4 is four times as fast.'],
  turbojet: ['Turbojet', 'A jet engine with spinning blades: a compressor squeezes the air, fuel is burned in it, and a turbine driven by the hot gas turns the compressor.'],
  ramjet: ['Ramjet', 'A jet engine with no spinning parts. The aircraft\'s own speed squeezes the air. It only works when already flying fast.'],
  core: ['Core', 'The turbojet in the middle of the engine: compressor, burner and turbine.'],
  pressure: ['Pressure', 'How hard a gas pushes on whatever surrounds it.'],
  density: ['Density', 'How much air is packed into each cubic metre.'],
  throat: ['Throat', 'The narrowest point of a nozzle or inlet.'],
  face: ['Engine face', 'The front of the compressor, where the inlet ends.'],
  twin: ['Digital twin', 'A computer model kept in step with one particular real machine by its sensor readings, so it can report that machine\'s condition.'],
  thrust: ['Thrust', 'The forward push an engine gives.'],
  boom: ['Sonic boom', 'The thump heard on the ground when the shock waves from an aircraft flying faster than sound pass over.'],
  decibel: ['Decibel (dB)', 'A unit of loudness. Ten more decibels sounds about twice as loud.'],
  breakeven: ['Break-even', 'The price at which income just covers cost.'],
  bypass: ['Bypass engine', 'An engine that pushes extra air around its core, so its exhaust is slower and quieter.'],
  kn: ['Kilonewton (kN)', 'A unit of force. One kilonewton is roughly the weight of 100 kilograms.'],
  isp: ['Specific impulse', 'A measure of fuel efficiency: how many seconds one kilogram of fuel can hold up one kilogram of weight. Higher is better.'],
  drag: ['Drag', 'The force of the air resisting the aircraft\'s motion.'],
  shock: ['Shock wave', 'A very thin sheet in fast-moving air across which speed drops and pressure and temperature jump.'],
  recovery: ['Pressure recovery', 'The share of the pressure a perfect inlet would deliver that a real inlet actually delivers.'],
  shaft: ['Shaft', 'The rod down the middle of the turbojet that joins the turbine to the compressor.'],
  pr: ['Pressure ratio', 'Pressure coming out of a part divided by pressure going in.'],
  surge: ['Surge', 'A breakdown of the flow in a compressor that is asked for too much pressure for the air it has. The flow reverses violently.'],
  efficiency: ['Efficiency', 'How close a part comes to doing its job without waste. 100% would be perfect.'],
  enthalpy: ['Enthalpy', 'The heat energy held by each kilogram of gas.'],
  afterburner: ['Afterburner', 'A second burner behind the turbine that burns leftover oxygen for extra thrust.'],
  throttle: ['Throttle', 'The engine\'s power setting, from 0% (idle) to 100% (full power).'],
  heatsink: ['Heat sink', 'Somewhere to put unwanted heat.'],
  sensor: ['Sensor', 'An instrument that measures one thing on the engine, such as a pressure or a temperature.'],
  noise: ['Noise', 'The small random jitter in any sensor reading.'],
  health: ['Health parameter', 'One number per part saying how far it has changed from new. For example, compressor efficiency −3%.'],
  kalman: ['Kalman filter', 'A method that repeatedly corrects a guess using measurements, trusting precise measurements more.'],
  margin: ['Margin', 'The gap between where a part is running and the most it can take.'],
  ld: ['Lift-to-drag ratio', 'How many kilograms of aircraft each kilogram of drag can carry. Higher means a more slippery aircraft.'],
  kelvin: ['Kelvin (K)', 'The temperature scale used in the tables. Kelvin is degrees Celsius plus 273.'],
  kpa: ['Kilopascal (kPa)', 'A unit of pressure. Air pressure at sea level is about 101 kPa.'],
};
(function glossary() {
  const tip = $('#tip'); let open = null;
  function show(el) {
    const g = GLOSS[el.dataset.term]; if (!g) return;
    tip.innerHTML = '<b>' + g[0] + '</b>' + g[1]; tip.hidden = false;
    const r = el.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
    let x = r.left + window.scrollX + r.width / 2 - w / 2;
    x = clamp(x, window.scrollX + 12, window.scrollX + document.documentElement.clientWidth - w - 12);
    let y = r.top + window.scrollY - h - 8; if (r.top - h - 8 < 60) y = r.bottom + window.scrollY + 8;
    tip.style.left = x + 'px'; tip.style.top = y + 'px'; open = el;
  }
  function hide() { tip.hidden = true; open = null; }
  $$('.term').forEach(el => {
    el.tabIndex = 0; el.setAttribute('role', 'button');
    el.setAttribute('aria-label', el.textContent + ': ' + (GLOSS[el.dataset.term] || ['', ''])[1]);
    el.addEventListener('mouseenter', () => show(el)); el.addEventListener('mouseleave', hide);
    el.addEventListener('focus', () => show(el)); el.addEventListener('blur', hide);
    el.addEventListener('click', e => { e.stopPropagation(); open === el ? hide() : show(el); });
  });
  document.addEventListener('click', hide); window.addEventListener('scroll', hide, { passive: true });
  $('#gloss').innerHTML = Object.keys(GLOSS).sort((a, b) => GLOSS[a][0].localeCompare(GLOSS[b][0]))
    .map(k => '<div><dt>' + GLOSS[k][0] + '</dt><dd>' + GLOSS[k][1] + '</dd></div>').join('');
})();

/* ---------- temperature colour ---------- */
const STOPS = [[200, [61, 123, 255]], [500, [46, 196, 241]], [850, [246, 220, 107]], [1250, [255, 159, 67]], [1700, [255, 90, 54]], [2200, [255, 42, 109]]];
function tcol(T, a) {
  T = clamp(T || 200, STOPS[0][0], STOPS[STOPS.length - 1][0]);
  let i = 0; while (i < STOPS.length - 2 && STOPS[i + 1][0] < T) i++;
  const t = (T - STOPS[i][0]) / (STOPS[i + 1][0] - STOPS[i][0]), c0 = STOPS[i][1], c1 = STOPS[i + 1][1];
  const c = [0, 1, 2].map(j => Math.round(lerp(c0[j], c1[j], t)));
  return a === undefined ? 'rgb(' + c + ')' : 'rgba(' + c + ',' + a + ')';
}
(function legend() {
  $('#grad').style.background = 'linear-gradient(90deg,' + STOPS.map(s => tcol(s[0]) + ' ' + (100 * (s[0] - 200) / 2000).toFixed(1) + '%').join(',') + ')';
  $('#grad-ticks').innerHTML = [200, 700, 1200, 1700, 2200].map(k => '<span>' + fx(Math.round((k - 273) / 50) * 50) + ' °C</span>').join('');
})();

/* ---------- the cutaway ---------- */
const PARTS = {
  air: [0.0, 0.10, 'OUTSIDE AIR'], inlet: [0.085, 0.40, 'INLET'], compressor: [0.405, 0.53, 'COMPRESSOR'],
  burner: [0.53, 0.59, 'BURNER'], turbine: [0.59, 0.665, 'TURBINE'], ram: META.use_bypass ? [0.385, 0.85, 'RAM DUCT + RAM BURNER'] : [0.665, 0.85, 'AFTERBURNER'],
  nozzle: [0.84, 1.0, 'NOZZLE'],
};
const HEALTH_PART = { comp_eff: 'compressor', comp_flow: 'compressor', turb_eff: 'turbine', turb_flow: 'turbine', inlet_recovery: 'inlet', ram_eff: 'ram' };
const Stage = (() => {
  const cv = $('#cut'), ctx = cv.getContext('2d');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let W = 0, H = 0, R = 0, cy = 0, padL = 0, padR = 0, S = null, part = null, fault = null, prof = null, last = 0, phase = 0;
  let col = {};
  const P = [];
  const X = x => padL + x * (W - padL - padR), Y = (r, s) => cy - s * r * R;
  const poly = (pts, x) => { if (x <= pts[0][0]) return pts[0][1]; for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) { const a = pts[i - 1], b = pts[i]; return lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0])); } return pts[pts.length - 1][1]; };
  let xTip = 0.1, rT = 0.6, rE = 0.9, G = {};
  const BY = !!META.use_bypass, RW = BY ? 0.88 : 0.66;
  function geometry() {
    const m = S.mach || 0;
    xTip = 0.085 + 0.03 * (m / 4);
    rT = clamp(RW * Math.sqrt((S.a8 || 0.5) / META.duct_area), 0.3, RW - 0.02);
    rE = clamp(RW * 0.8 * Math.sqrt((S.a9 || 0.6) / META.duct_area), rT, BY ? 1.08 : 0.95);
    G.spike = [[xTip, 0], [0.27, 0.46], [0.33, 0.42], [0.40, 0.20], [0.64, 0.20], [0.70, 0]];
    G.wall = BY ? [[0.235, 0.80], [0.30, 0.84], [0.40, 0.88], [0.84, 0.88], [0.905, rT], [1.0, rE]]
      : [[0.235, 0.80], [0.30, 0.80], [0.40, 0.56], [0.70, 0.56], [0.74, 0.66], [0.84, 0.66], [0.905, rT], [1.0, rE]];
    G.skin = BY ? [[0.235, 0.80], [0.34, 1.0], [0.86, 1.0], [1.0, Math.max(rE + 0.05, 0.9)]]
      : [[0.235, 0.80], [0.32, 0.90], [0.42, 0.70], [0.70, 0.70], [0.75, 0.80], [0.86, 0.80], [1.0, Math.max(rE + 0.05, 0.72)]];
    const r0 = 0.80 * Math.sqrt(S.capture_ratio == null ? 1.0 : clamp(S.capture_ratio, 0.4, 1));
    G.capture = [[0, r0], [0.235, 0.80]];
  }
  const spikeR = x => (x < xTip || x > 0.70) ? 0 : poly(G.spike, x);
  const wallR = x => x < 0.235 ? poly(G.capture, x) : x > 1 ? rE * (1 + 0.5 * (x - 1)) : poly(G.wall, x);
  function profiles() {
    const s = S, T2 = s.Tt2, P2 = s.Pt2, core = s.m_core > 0.01 && isNum(s.Tt4);
    const T7 = s.Tt7, P7 = s.Pt7;
    prof = {
      pre: [[0, s.T0, s.P0], [xTip, s.T0, s.P0], [0.29, s.T0 + 0.75 * (T2 - s.T0), s.P0 + 0.6 * (P2 - s.P0)], [0.40, T2, P2]],
      core: core ? [[0.40, T2, P2], [0.41, T2, P2], [0.525, s.Tt3, s.Pt3], [0.54, s.Tt3, s.Pt3], [0.585, s.Tt4, s.Pt4], [0.64, s.Tt5, s.Pt5], [0.70, s.Tt6, s.Pt6]] : [[0.40, T2, P2], [0.70, s.Tt6, s.Pt6]],
      byp: [[0.40, T2, P2], [0.66, T2, P2], [0.70, s.Tt6, s.Pt6]],
      post: [[0.70, s.Tt6, s.Pt6], [0.72, s.Tt6, s.Pt6], [0.80, T7, P7], [0.84, T7, P7], [0.905, 0.88 * T7, 0.55 * P7], [1.0, s.T9, s.P9], [1.3, s.T9, s.P0]],
    };
    const tot = (s.m_core || 0) + (s.m_bypass || 0) + (s.m_dump || 0) || 1;
    prof.c = (s.m_core || 0) / tot; prof.b = (s.m_bypass || 0) / tot;
    prof.cs = (s.m_core || 0) / (((s.m_core || 0) + (s.m_bypass || 0)) || 1);
  }
  function sample(arr, x) {
    if (x <= arr[0][0]) return arr[0];
    for (let i = 1; i < arr.length; i++) if (x <= arr[i][0]) { const a = arr[i - 1], b = arr[i], t = (x - a[0]) / (b[0] - a[0]); return [x, lerp(a[1], b[1], t), lerp(a[2], b[2], t)]; }
    return arr[arr.length - 1];
  }
  function spawn(p, x) { p.x = x; p.route = 0; p.u = Math.random(); p.s = Math.random() < 0.5 ? 1 : -1; }
  function state(p) {   /* returns [y-radius, T, P] for a particle */
    const x = p.x, u = p.u;
    const pre = spikeR(Math.min(x, 0.399)) + u * (wallR(Math.min(x, 0.399)) - spikeR(Math.min(x, 0.399)));
    if (x < 0.385) { const q = sample(prof.pre, x); return [pre, q[1], q[2]]; }
    if (!p.route) p.route = u < prof.c ? 1 : (u < prof.c + prof.b ? 2 : 3);
    if (p.route === 3) {  /* dumped overboard through vents */
      const t = clamp((x - 0.385) / 0.06, 0, 1);
      return [lerp(pre, (BY ? 1.06 : 0.96) + 0.10 * u, t), S.Tt2, S.P0 * 1.5];
    }
    const cfrac = prof.c > 0 ? clamp(u / prof.c, 0, 1) : 0, bfrac = prof.b > 0 ? clamp((u - prof.c) / prof.b, 0, 1) : 0;
    const merged = p.route === 1 ? cfrac * prof.cs : prof.cs + bfrac * (1 - prof.cs);
    if (x >= 0.71) { const q = sample(prof.post, x); return [Math.sqrt(merged) * wallR(x) * 0.97, q[1], q[2]]; }
    const hub = spikeR(x);
    const mid = p.route === 1 ? hub + 0.02 + cfrac * (0.50 - hub - 0.02) : 0.60 + bfrac * 0.26;
    const q = sample(p.route === 1 ? prof.core : prof.byp, x);
    if (x < 0.42) return [lerp(pre, mid, (x - 0.385) / 0.035), q[1], q[2]];
    if (x > 0.66) return [lerp(mid, Math.sqrt(merged) * wallR(0.71) * 0.97, (x - 0.66) / 0.05), q[1], q[2]];
    return [mid, q[1], q[2]];
  }
  const speed = Pr => 0.15 * (1.55 - 1.25 * clamp(Math.log(Math.max(Pr, 2000) / 2000) / Math.log(600), 0, 1));

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2), r = cv.getBoundingClientRect();
    W = r.width; H = r.height; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    R = H * 0.295; cy = H * 0.5; padL = W * 0.02; padR = W * 0.035;
    const cs = getComputedStyle(document.documentElement);
    ['stage', 'stage-2', 'stage-ink', 'stage-ink2', 'stage-line', 'accent'].forEach(k => { col[k] = cs.getPropertyValue('--' + k).trim(); });
    const n = Math.round(clamp(W * 0.62, 240, 720));
    while (P.length < n) { const p = {}; spawn(p, Math.random() * 1.1); P.push(p); }
    P.length = n;
    if (S) draw(0);
  }
  function path(top, close) {  /* a symmetric body from a top profile [[x,r]...] */
    ctx.beginPath();
    top.forEach((p, i) => { i ? ctx.lineTo(X(p[0]), Y(p[1], 1)) : ctx.moveTo(X(p[0]), Y(p[1], 1)); });
    for (let i = top.length - 1; i >= 0; i--) ctx.lineTo(X(top[i][0]), Y(top[i][1], -1));
    if (close) ctx.closePath();
  }
  function band(pts) { [1, -1].forEach(s => { ctx.beginPath(); pts.forEach((p, i) => { i ? ctx.lineTo(X(p[0]), Y(p[1], s)) : ctx.moveTo(X(p[0]), Y(p[1], s)); }); ctx.closePath(); ctx.fill(); ctx.stroke(); }); }
  function door(x, rIn, rOut, open, hingeOuter) {
    [1, -1].forEach(s => {
      const len = (rOut - rIn) * R, ang = (1 - open) * Math.PI / 2;
      const hx = X(x), hy = Y(hingeOuter ? rOut : rIn, s), dir = hingeOuter ? -1 : 1;
      ctx.beginPath(); ctx.moveTo(hx, hy);
      ctx.lineTo(hx + Math.cos(ang) * len, hy - s * dir * Math.sin(ang) * len); ctx.stroke();
    });
  }
  function draw(dt) {
    if (!S) return;
    const s = S, lw = Math.max(1, W / 700);
    ctx.clearRect(0, 0, W, H); ctx.fillStyle = col.stage; ctx.fillRect(0, 0, W, H);
    // flames
    const core = s.m_core > 0.01 && isNum(s.Tt4);
    const ramHeat = clamp((s.Tt7 - s.Tt6) / 1300, 0, 1);
    if (ramHeat > 0.02) {
      const g = ctx.createLinearGradient(X(0.70), 0, X(1.12), 0);
      g.addColorStop(0, tcol(s.Tt7, 0)); g.addColorStop(0.18, tcol(s.Tt7, 0.42 * ramHeat)); g.addColorStop(0.62, tcol(s.Tt7, 0.30 * ramHeat)); g.addColorStop(1, tcol(s.T9, 0));
      const w70 = wallR(0.70) * 0.95, w84 = wallR(0.84) * 0.97;
      ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(X(0.70), Y(w70, 1));
      [[0.76, w84], [0.84, w84], [0.905, rT * 0.96], [1.0, rE * 0.96], [1.12, rE * 1.02]].forEach(p => ctx.lineTo(X(p[0]), Y(p[1], 1)));
      [[1.12, rE * 1.02], [1.0, rE * 0.96], [0.905, rT * 0.96], [0.84, w84], [0.76, w84], [0.70, w70]].forEach(p => ctx.lineTo(X(p[0]), Y(p[1], -1)));
      ctx.closePath(); ctx.fill();
    }
    if (core && s.Tt4 > s.Tt3 + 50) [1, -1].forEach(sg => {
      const g = ctx.createLinearGradient(X(0.535), 0, X(0.60), 0), a = clamp((s.Tt4 - s.Tt3) / 1100, 0, 1) * (s.door_core == null ? 1 : s.door_core);
      g.addColorStop(0, tcol(s.Tt4, 0)); g.addColorStop(0.5, tcol(s.Tt4, 0.55 * a)); g.addColorStop(1, tcol(s.Tt4, 0.15 * a));
      ctx.fillStyle = g; ctx.fillRect(X(0.535), Math.min(Y(0.24, sg), Y(0.48, sg)), X(0.60) - X(0.535), Math.abs(Y(0.48, sg) - Y(0.24, sg)));
    });
    // particles
    const rad = clamp(W / 520, 1.1, 2.3);
    for (const p of P) {
      let q = state(p);
      if (dt) { p.x += speed(q[2]) * dt; if (p.x > 1.12 || (p.route === 3 && p.x > 0.6)) { spawn(p, -0.02 * Math.random()); } q = state(p); }
      ctx.fillStyle = tcol(q[1], p.route === 3 ? 0.55 : 0.95);
      ctx.beginPath(); ctx.arc(X(p.x), Y(q[0], p.s), rad, 0, 6.2832); ctx.fill();
    }
    // structure
    ctx.lineWidth = lw; ctx.strokeStyle = col['stage-line']; ctx.fillStyle = col['stage-2']; ctx.lineJoin = 'round';
    band(G.skin.concat(G.wall.slice().reverse()));
    if (BY) band([[0.385, 0.55], [0.41, 0.52], [0.66, 0.52], [0.678, 0.55], [0.66, 0.58], [0.41, 0.58]]);
    path(G.spike, true); ctx.fill(); ctx.stroke();
    // blades
    phase = (phase + (dt || 0) * (0.4 + 2.2 * (s.n || 0)) * (core ? 1 : 0)) % 1;
    ctx.strokeStyle = col['stage-ink2']; ctx.lineWidth = lw * 1.2;
    const rows = [[0.418, 1], [0.436, 0], [0.454, 1], [0.472, 0], [0.49, 1], [0.508, 0], [0.602, 1], [0.622, 0], [0.642, 1]];
    rows.forEach(([x, rotor]) => [1, -1].forEach(sg => {
      const hub = spikeR(x) + 0.015, tip = 0.505;
      if (!rotor) { ctx.globalAlpha = 0.45; ctx.beginPath(); ctx.moveTo(X(x), Y(hub, sg)); ctx.lineTo(X(x), Y(tip, sg)); ctx.stroke(); ctx.globalAlpha = 1; return; }
      for (let j = 0; j < 4; j++) { const f = ((j / 4) + phase) % 1, r1 = hub + f * (tip - hub), r2 = Math.min(r1 + 0.05, tip); ctx.beginPath(); ctx.moveTo(X(x) - 2 * lw, Y(r1, sg)); ctx.lineTo(X(x) + 2 * lw, Y(r2, sg)); ctx.stroke(); }
    }));
    // doors, flame holders
    ctx.strokeStyle = col['stage-ink']; ctx.lineWidth = lw * 1.8;
    if (BY) { door(0.398, 0.205, 0.515, s.door_core == null ? 1 : s.door_core, false); door(0.398, 0.585, 0.875, s.door_bypass || 0, true); }
    ctx.lineWidth = lw * 1.4; ctx.strokeStyle = col['stage-ink2'];
    [0.3, 0.58, 0.82].forEach(f => [1, -1].forEach(sg => { const r = f * wallR(0.72) * 0.98, d = W * 0.008; ctx.beginPath(); ctx.moveTo(X(0.712) + d, Y(r, sg) - d * 0.7); ctx.lineTo(X(0.712), Y(r, sg)); ctx.lineTo(X(0.712) + d, Y(r, sg) + d * 0.7); ctx.stroke(); }));
    // shock waves
    if ((s.mach || 0) > 1.02) {
      ctx.strokeStyle = 'rgba(210,235,255,0.85)'; ctx.lineWidth = lw * 1.3;
      const betas = s.shock_betas || [];
      if (betas.length) {
        const b1 = betas[0] * Math.PI / 180, lip = X(0.235);
        [1, -1].forEach(sg => {
          let ex = X(xTip) + (0.80 * R) / Math.tan(b1), er = 0.80;
          if (ex > lip) { er = (lip - X(xTip)) * Math.tan(b1) / R; ex = lip; }
          ctx.beginPath(); ctx.moveTo(X(xTip), Y(0, sg)); ctx.lineTo(ex, Y(er, sg)); ctx.stroke();
          const kx = xTip + 0.55 * (0.27 - xTip), kr = spikeR(kx), b2 = (betas[1] + 8) * Math.PI / 180;
          let e2 = X(kx) + ((0.80 - kr) * R) / Math.tan(b2), r2 = 0.80; if (e2 > lip + 6) { r2 = kr + (lip + 6 - X(kx)) * Math.tan(b2) / R; e2 = lip + 6; }
          ctx.globalAlpha = 0.7; ctx.beginPath(); ctx.moveTo(X(kx), Y(kr, sg)); ctx.lineTo(e2, Y(Math.min(r2, 0.80), sg)); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(X(0.238), Y(0.80, sg)); ctx.lineTo(X(0.262), Y(spikeR(0.262), sg)); ctx.lineTo(X(0.285), Y(wallR(0.285), sg)); ctx.stroke(); ctx.globalAlpha = 1;
        });
      }
      const xs = betas.length ? 0.298 : 0.222;
      [1, -1].forEach(sg => { ctx.beginPath(); ctx.moveTo(X(xs), Y(spikeR(xs), sg)); ctx.lineTo(X(xs), Y(betas.length ? wallR(xs) : 0.84, sg)); ctx.stroke(); });
    }
    // dim everything but the highlighted part
    const hp = fault ? PARTS[HEALTH_PART[fault]] : PARTS[part];
    if (hp && !(part === 'twin' && !fault)) {
      ctx.fillStyle = col.stage; ctx.globalAlpha = 0.62;
      ctx.fillRect(0, 0, X(hp[0]), H); ctx.fillRect(X(hp[1]), 0, W - X(hp[1]), H);
      const key = fault ? HEALTH_PART[fault] : part;
      if (key === 'ram' && BY) ctx.fillRect(X(0.405), Y(0.515, 1), X(0.665) - X(0.405), 2 * 0.515 * R);
      if (key === 'compressor' || key === 'burner' || key === 'turbine') { ctx.fillRect(X(hp[0]), 0, X(hp[1]) - X(hp[0]), Y(0.585, 1)); ctx.fillRect(X(hp[0]), Y(0.585, -1), X(hp[1]) - X(hp[0]), H); }
      ctx.globalAlpha = 1;
      ctx.strokeStyle = col.accent; ctx.lineWidth = lw * 2;
      const top = cy - 1.12 * R, bot = cy + 1.12 * R;
      ctx.beginPath(); ctx.moveTo(X(hp[0]) + 8, top); ctx.lineTo(X(hp[0]), top); ctx.lineTo(X(hp[0]), bot); ctx.lineTo(X(hp[0]) + 8, bot);
      ctx.moveTo(X(hp[1]) - 8, top); ctx.lineTo(X(hp[1]), top); ctx.lineTo(X(hp[1]), bot); ctx.lineTo(X(hp[1]) - 8, bot); ctx.stroke();
      ctx.fillStyle = col.accent; ctx.font = '700 ' + clamp(W / 70, 10, 14) + 'px ui-monospace,Menlo,Consolas,monospace'; ctx.textBaseline = 'bottom';
      const label = hp[2], tw = ctx.measureText(label).width, mid = (X(hp[0]) + X(hp[1])) / 2;
      ctx.textAlign = 'left'; ctx.fillText(label, clamp(mid - tw / 2, 6, W - tw - 6), top - 6);
    }
    if (part === 'cooling') { ctx.strokeStyle = col.accent; ctx.lineWidth = lw * 2.2; [1, -1].forEach(sg => { ctx.beginPath(); G.skin.forEach((p, i) => { i ? ctx.lineTo(X(p[0]), Y(p[1], sg)) : ctx.moveTo(X(p[0]), Y(p[1], sg)); }); ctx.stroke(); ctx.beginPath(); ctx.moveTo(X(0.70), Y(wallR(0.70), sg)); [0.74, 0.84, 0.905, 1.0].forEach(x => ctx.lineTo(X(x), Y(wallR(x), sg))); ctx.stroke(); }); }
    if (part === 'twin') {   /* where the sensors sit */
      ctx.fillStyle = col.accent; ctx.strokeStyle = col.stage; ctx.lineWidth = 2;
      [[0.375, 0.6], [0.465, 0.52], [0.527, 0.36], [0.652, 0.36], [0.82, wallR(0.82)], [0.905, rT], [0.56, 0.52], [0.76, wallR(0.76)]].forEach(p => { ctx.beginPath(); ctx.arc(X(p[0]), Y(p[1], 1), clamp(W / 190, 3.5, 6), 0, 6.2832); ctx.fill(); ctx.stroke(); });
    }
    // part names and station probes
    if (W >= 880 && !hp) {
      ctx.fillStyle = col['stage-ink2']; ctx.font = '600 11px ui-monospace,Menlo,Consolas,monospace'; ctx.textAlign = 'center'; ctx.textBaseline = 'top';
      [['INLET', 0.20], ['COMPRESSOR', 0.463], ['BURNER', 0.562], ['TURBINE', 0.626], [BY ? 'RAM BURNER' : 'AFTERBURNER', 0.775], ['NOZZLE', 0.925]].forEach(l => ctx.fillText(l[0], X(l[1]), cy + 1.08 * R + 6));
      if (BY) { ctx.textBaseline = 'bottom'; ctx.fillText('RAM DUCT (AROUND THE CORE)', X(0.53), cy - 1.08 * R - 6); }
    }
    if (W >= 760 && document.getElementById('app').dataset.depth !== 'plain') {
      ctx.font = '600 11px ui-monospace,Menlo,Consolas,monospace'; ctx.textAlign = 'center'; ctx.textBaseline = 'top';
      [[0.37, s.Tt2], [0.527, s.Tt3], [0.59, s.Tt4], [0.655, s.Tt5], [0.82, s.Tt7], [0.985, s.T9]].forEach(p => {
        if (!isNum(p[1]) || (p[0] > 0.4 && p[0] < 0.7 && !core)) return;
        const t = fx(p[1]) + ' K', w = ctx.measureText(t).width + 10, x = X(p[0]), y = H - 22;
        ctx.fillStyle = col['stage-2']; ctx.fillRect(x - w / 2, y, w, 17); ctx.fillStyle = tcol(p[1]); ctx.fillRect(x - w / 2, y, 3, 17);
        ctx.fillStyle = col['stage-ink']; ctx.fillText(t, x + 1.5, y + 3);
      });
    }
  }
  function frame(now) {
    const dt = Math.min((now - last) / 1000, 0.05); last = now;
    if (!document.hidden) draw(dt);
    requestAnimationFrame(frame);
  }
  function readouts() {
    const s = S;
    $('#r-mach').textContent = 'Mach ' + fx(s.mach, 2);
    $('#r-alt').textContent = fx(s.alt / 1000, 1) + ' km';
    $('#r-thrust').textContent = fkN(s.thrust);
    $('#r-hot').textContent = fC(Math.max(s.Tt7 || 0, s.Tt4 || 0));
    $('#r-mode').textContent = MODE[s.mode] || s.mode;
  }
  window.addEventListener('resize', resize);
  if (window.ResizeObserver) new ResizeObserver(resize).observe(cv);
  const mq = window.matchMedia('(prefers-color-scheme: dark)'); if (mq.addEventListener) mq.addEventListener('change', resize);
  return {
    set(s) { S = s; geometry(); profiles(); readouts(); if (!W) resize(); for (const p of P) { if (p.route === 3 && p.x > 0.45) spawn(p, Math.random() * 0.38); p.route = 0; } if (reduce) { for (let i = 0; i < 240; i++) { for (const p of P) { p.x += speed(state(p)[2]) * 0.03; if (p.x > 1.12 || (p.route === 3 && p.x > 0.6)) spawn(p, 0); } } draw(0); } },
    part(p, f) { part = p || null; fault = f || null; if (S) draw(0); },
    start() { resize(); if (!reduce) requestAnimationFrame(t => { last = t; requestAnimationFrame(frame); }); },
    redraw() { if (S) draw(0); },
  };
})();

/* ---------- small line charts with a shared cursor ---------- */
function lineChart(host, cfg) {
  host.innerHTML = '<h4>' + cfg.title + '</h4>' + (cfg.series.length > 1 ? '<div class="key">' + cfg.series.map((s, i) => '<span><i style="background:var(--s' + (i + 1) + ')"></i>' + s.label + '</span>').join('') + '</div>' : '') + '<svg role="img" aria-label="' + cfg.title + '"></svg>';
  const svg = $('svg', host), m = { l: 46, r: 14, t: 10, b: 24 };
  let W = 0, Hh = cfg.h || 150, sx, sy, cur;
  const x0 = cfg.x[0], x1 = cfg.x[cfg.x.length - 1];
  let hi = Math.max.apply(null, cfg.series.map(s => Math.max.apply(null, s.y.filter(isNum))));
  const step = [1, 2, 2.5, 5, 10].map(k => k * Math.pow(10, Math.floor(Math.log10(hi / 3)))).find(k => hi / k <= 4.5) || hi;
  hi = Math.ceil(hi / step) * step;
  function render() {
    W = host.clientWidth - 28; if (W < 120) return;
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + Hh);
    sx = v => m.l + (v - x0) / (x1 - x0) * (W - m.l - m.r); sy = v => Hh - m.b - v / hi * (Hh - m.t - m.b);
    let h = '';
    (cfg.bands || []).forEach(b => { h += '<rect class="band" x="' + sx(b[0]) + '" y="' + m.t + '" width="' + (sx(b[1]) - sx(b[0])) + '" height="' + (Hh - m.t - m.b) + '"/><text x="' + ((sx(b[0]) + sx(b[1])) / 2) + '" y="' + (m.t + 12) + '" text-anchor="middle">' + b[2] + '</text>'; });
    for (let v = 0; v <= hi + 1e-9; v += step) h += '<line class="grid" x1="' + m.l + '" x2="' + (W - m.r) + '" y1="' + sy(v) + '" y2="' + sy(v) + '"/><text x="' + (m.l - 6) + '" y="' + (sy(v) + 4) + '" text-anchor="end">' + fx(v, step < 1 ? 1 : 0) + '</text>';
    const xt = cfg.xticks || 30;
    for (let v = 0; v <= x1; v += xt) h += '<text x="' + sx(v) + '" y="' + (Hh - 6) + '" text-anchor="middle">' + v + (v === 0 ? ' min' : '') + '</text>';
    cfg.series.forEach((s, i) => { let d = '', pen = false; s.y.forEach((v, j) => { if (!isNum(v)) { pen = false; return; } d += (pen ? 'L' : 'M') + sx(cfg.x[j]).toFixed(1) + ' ' + sy(Math.max(v, 0)).toFixed(1); pen = true; }); h += '<path class="p' + (i + 1) + '" d="' + d + '"/>'; });
    h += '<line class="cur" y1="' + m.t + '" y2="' + (Hh - m.b) + '"/>' + cfg.series.map((s, i) => '<circle class="d' + (i + 1) + ' ring" r="5"/>').join('');
    svg.innerHTML = h; cur = $('.cur', svg); setCursor(lastX);
  }
  let lastX = x0;
  function setCursor(xv) {
    lastX = xv; if (!cur) return;
    cur.setAttribute('x1', sx(xv)); cur.setAttribute('x2', sx(xv));
    $$('circle', svg).forEach((c, i) => { const r = rowInterp({ x: cfg.x, y: cfg.series[i].y.map(v => isNum(v) ? v : 0) }, 'x', xv); c.setAttribute('cx', sx(xv)); c.setAttribute('cy', sy(Math.max(r.y, 0))); });
  }
  function pick(e) { const r = svg.getBoundingClientRect(); const xv = clamp(x0 + ((e.clientX - r.left) / r.width * W - m.l) / (W - m.l - m.r) * (x1 - x0), x0, x1); if (cfg.onPick) cfg.onPick(xv); }
  svg.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' || e.buttons) pick(e); });
  svg.addEventListener('pointerdown', pick);
  render(); window.addEventListener('resize', render);
  return { setCursor, render };
}

/* ---------- code walk ---------- */
const EXPLAIN = {
  atmosphere: [['def isa', 'Give it a height in metres. It hands back temperature, pressure, density and the speed of sound.'],
    ['h = EARTH_RADIUS', 'Gravity weakens slightly with height. This converts real height into the adjusted height the standard tables use.'],
    ['T, p = T_SL, P_SL', 'Start at sea level: 15 °C and normal air pressure.'],
    ['for (h0, lapse)', 'The atmosphere is treated as a stack of layers. Walk up through them one at a time.'],
    ['top = min(h, h1)', 'Go to the top of this layer, or stop early if our height is inside it.'],
    ['if lapse:', 'In some layers the temperature changes steadily with height…'],
    ['p *= (T_top / T)', '…and there the pressure follows this power rule.'],
    ['p *= math.exp', 'In a layer of steady temperature, pressure drops by the same fraction for every metre climbed.'],
    ['rho = p /', 'Density from pressure and temperature: the gas law.'],
    ['a = math.sqrt', 'The speed of sound here. This is what "Mach 1" means at this height.']],
  inlet: [['def normal_shock_pt', 'How much pressure survives one shock wave. "mn" is the Mach number of the flow hitting the shock head-on.'],
    ['if mn <= 1.0', 'Slower than sound means no shock, so nothing is lost.'],
    ['a = ((G + 1)', 'The textbook formula for a shock, in two pieces. G is 1.4, a property of air.'],
    ['return a * b', 'Multiply the pieces: the fraction of pressure kept. At Mach 2 head-on this is 0.72; at Mach 1.3 it is 0.98.'],
    ['def recovery', 'The whole inlet: the fraction of available pressure that reaches the engine.'],
    ['s = self.shocks(mach)', 'Work out the set of shocks for this flight speed: several equal, slanted ones, then a weak final one.'],
    ['oblique = normal_shock_pt', 'Loss across one slanted shock, multiplied by itself once per shock.'],
    ['terminal = normal_shock_pt', 'Loss across the final shock, which sits just behind the narrowest point of the inlet.'],
    ['friction = 1.0', 'Air rubbing on the walls costs a little more, growing with speed.'],
    ['return oblique * terminal', 'Multiply every loss together. "health" lets the twin model a damaged inlet.']],
  compressor: [['def backbone', 'For a shaft speed nc (1.0 = full speed), how much air the compressor passes and how hard it squeezes.'],
    ['pr = (1.0 +', 'The work a fan does on air grows with the square of its speed. This turns that into a pressure ratio.'],
    ['if nc >= 0.5', 'Airflow at that speed, set so the compressor delivers the amount of gas the turbine can pass.'],
    ['return w, pr', 'Hand back relative airflow and pressure ratio.'],
    ['def compress', 'Now the physics: given a pressure ratio, how hot does the air get and what work does it take?'],
    ['T_ideal = gas.T_isentropic', 'The temperature a perfect, loss-free compressor would reach.'],
    ['work_ideal = gas.h(T_ideal)', 'The energy that perfect squeeze would need, per kilogram of air.'],
    ['work = work_ideal / efficiency', 'A real compressor wastes some, so it needs more. Efficiency is about 0.85.'],
    ['T_out = gas.T_from_h', 'All that work ends up as heat in the air. Find the temperature that matches.'],
    ['return T_out, work', 'Exit temperature, and the work the turbine will have to supply.']],
  burner: [['def fuel_to_reach', 'How much fuel heats a stream of gas from one temperature to another?'],
    ['heat_needed = ', 'The heat the gas must gain. "f_in" allows for fuel that was already burned upstream.'],
    ['heat_per_kg_fuel = ', 'The heat one kilogram of fuel gives, less what its own burned products carry away.'],
    ['return max(heat_needed', 'Divide one by the other: kilograms of fuel per kilogram of air.'],
    ['def temperature_after_fuel', 'The same balance run backwards: given the fuel, what temperature results?'],
    ['H = enthalpy_per_kg_air', 'Energy going in, plus the energy released by the fuel.'],
    ['return temperature_from_enthalpy', 'Find the temperature at which the gas holds that much energy.']],
  turbine: [['def expand', 'The compressor in reverse: let the gas expand and collect the work.'],
    ['T_ideal = gas.T_isentropic', 'The temperature a perfect turbine would leave the gas at.'],
    ['work_ideal = gas.h(T_in', 'The energy a perfect turbine would collect.'],
    ['work = efficiency * work_ideal', 'A real turbine collects a little less. Efficiency is about 0.89.'],
    ['T_out = gas.T_from_h', 'The gas leaves with whatever energy was not collected.'],
    ['return T_out, work', 'Exit temperature, and the work sent down the shaft.'],
    ['def flow_per_pressure', 'How much gas can squeeze through the turbine\'s first row of blades.'],
    ['return self.area_per_flow', 'Gas cannot be pushed through a gap faster than the speed of sound. It reaches that speed between these blades, so the gaps are passing all they can. "flow_health" lets the twin model worn blades.']],
  ramburner: [['def burn', 'The afterburner in one function.'],
    ['efficiency = self.eta', 'How completely the fuel burns. The twin can lower this to model a worn burner.'],
    ['T_out = max(T_target', 'Aim for the temperature the throttle asks for.'],
    ['f_add = fuel_to_reach', 'Use the same energy balance as the main burner to find the fuel.'],
    ['if f_in + f_add', 'Check that there is enough oxygen left for that much fuel.'],
    ['f_add = max(self.f_max', 'If not, burn only what the oxygen allows…'],
    ['T_out = temperature_after_fuel', '…and accept the lower temperature that gives.'],
    ['heating_loss = 0.5', 'Heating a moving gas costs pressure. Slower flow loses less.'],
    ['P_out = P_in', 'Exit pressure: a fixed loss from the hardware in the flow, and the heating loss.'],
    ['return T_out, P_out', 'Temperature, pressure and total fuel burned so far.']],
  nozzle: [['def ideal_exit', 'If the nozzle is exactly the right size, the gas leaves at the outside pressure.'],
    ['T_exit = gas.T_isentropic', 'Expanding gas cools. This is how cold it gets on the way from engine pressure to outside pressure.'],
    ['speed = math.sqrt', 'The heat it gave up has become speed.'],
    ['return T_exit, speed', 'Exit temperature and jet speed.'],
    ['def gross_thrust', 'The push on the engine from the gas leaving.'],
    ['momentum = cv', 'Mass of gas leaving each second, times its speed, trimmed by a small loss factor.'],
    ['leftover_pressure = ', 'If the gas leaves above or below the outside pressure, that difference pushes on the exit area.'],
    ['return momentum', 'Add the two: the total push from the jet.']],
  thermal: [['def fuel_temperature', 'How hot does the fuel get on its way to the burner?'],
    ['if fuel_flow <= 0.0', 'No fuel flowing means no coolant at all.'],
    ['rise = heat_load', 'Heat absorbed, divided by fuel flow and by how much heat each kilogram holds per degree.'],
    ['return a["fuel_t_tank"]', 'Add the rise to the temperature of the fuel in the tank.'],
    ['def heat_sink_available', 'The most heat the fuel could take before it reaches its limit.'],
    ['return fuel_flow', 'Fuel flow, times heat per degree, times the degrees between tank and limit.']],
  estimator: [['def predict', 'Ask the engine model: if the parts were worn by x, what would the sensors read? x is the list of health numbers, one per part.'],
    ['clean = read_model', 'Run the full engine at this flight condition with that wear.'],
    ['return np.array', 'Line the predicted readings up in the same order as the real ones.'],
    ['def kalman_update', 'The heart of the twin: improve the guess x using the latest readings.'],
    ['S = H @ P @ H.T + R', 'Each letter is a table of numbers, and @ multiplies tables. P is how unsure the twin is about each part. H says how much each reading moves when each part wears. R is each sensor\'s jitter. Together they give how far off the predicted readings could be.'],
    ['K = P @ H.T', 'K decides how far an unexpected reading should move the guess for each part: a lot when the sensor is precise and the twin is unsure, a little otherwise.'],
    ['x_new = x + K @ residual', '"residual" is real reading minus predicted reading. Move the guess to shrink it.'],
    ['P_new = ', 'Having learned something, the twin is now a little more certain.'],
    ['return x_new, P_new', 'The improved guess and its uncertainty, ready for the next second of data.']],
  airframe: [['abreast = seats_abreast', 'How many seats sit side by side: two up to 36 seats, three up to 72, four beyond.'],
    ['cabin_w = ', 'Cabin width: the seats, one aisle and a little clearance.'],
    ['d = cabin_w', 'Add the wall thickness to get the outside width of the body.'],
    ['rows = math.ceil', 'Number of rows, rounded up.'],
    ['cabin_l = ', 'Cabin length: rows times the space each row takes, plus room for doors, a galley and toilets.'],
    ['nose, deck, tail', 'A pointed nose, the flight deck, and a long tapering tail, each sized from the body width.'],
    ['length = nose', 'Add them up: the length of the aircraft.'],
    ['S = mtow', 'Wing area: take-off mass divided by how much each square metre of wing is asked to carry.'],
    ['span = math.sqrt', 'Wingspan, for a short, wide triangular wing of that area.'],
    ['c_root = ', 'Length of the wing where it meets the body.']],
  boom: [['def boom', 'Given speed, height, mass and length, how strong is the boom on the ground?'],
    ['cal = cal or', 'Load the one constant that was fitted to Concorde\'s measured boom.'],
    ['cutoff = cutoff_mach', 'Work out the speed below which the boom bends away at this height.'],
    ['if mach <= cutoff', 'Slower than that, nothing reaches the ground.'],
    ['if not cal.get', 'If the Concorde figure is missing, say so and do not guess.'],
    ['dp = cal["c"]', 'The formula: heavier, shorter, lower-flying aircraft make a stronger boom.'],
    ['if src("concorde_boom_pldb")', 'If Concorde\'s published loudness is available…'],
    ['pl = src("concorde_boom_pldb") +', '…scale it: doubling the pressure adds 6 decibels.'],
    ['"overpressure": dp', 'Hand back the pressure, the loudness and the boom-free speed.']],
  cost: [['k = {"low"', 'Pick the low, likely or high set of assumptions.'],
    ['fuel_price = src', 'Look up the published fuel price.'],
    ['fuel = trip_fuel', 'Fuel for the trip, times its price.'],
    ['maintenance = ', 'Upkeep for each hour of flying: mechanics, parts and the engines.'],
    ['crew = ', 'Two pilots and cabin crew, paid for the flight plus an hour on the ground.'],
    ['flights = ', 'How many of these flights one aircraft makes in a year.'],
    ['aircraft = price', 'The yearly cost of owning and insuring the aircraft, shared between those flights.'],
    ['other = 0.10', 'Overhead, airport charges and navigation fees.'],
    ['total = other_base', 'Everything one flight costs.'],
    ['paying = seats', 'Not every seat is sold. This is how many passengers share the bill.']],
  plan: [['{"id": "G3"', 'A gate has a name and the month it is due.'],
    ['"deliver":', 'What must exist by then.'],
    ['"status":', 'How realistic the date is, and which published evidence backs that label.'],
    ['"kill":', 'The test result that would stop the programme at this gate.']],
};
function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
$$('.code[data-snippet]').forEach(host => {
  const sn = D.snippets[host.dataset.snippet], ex = (EXPLAIN[host.dataset.snippet] || []).slice();
  let html = '<ol>';
  sn.code.split('\n').forEach(line => {
    if (!line.trim()) { html += '<li class="gap"></li>'; return; }
    const i = ex.findIndex(e => line.indexOf(e[0]) >= 0), say = i >= 0 ? ex.splice(i, 1)[0][1] : null;
    html += '<li' + (say ? ' class="has"' : '') + '><pre>' + esc(line) + '</pre>' + (say ? '<div class="say">' + say + '</div>' : '') + '</li>';
  });
  host.innerHTML = html + '</ol>';
  const local = location.protocol === 'file:' || /^(localhost|127\.)/.test(location.hostname);
  const w = document.createElement('p'); w.className = 'where';
  w.innerHTML = 'The real file: ' + (local ? '<a href="../' + sn.file + '"><code>' + sn.file + '</code></a>' : '<code>' + sn.file + '</code>') + ', starting at line ' + sn.line + '.';
  host.after(w);
});
$$('.d-numbers').forEach(b => { const p = document.createElement('p'); p.className = 'note'; p.style.marginTop = '8px'; p.textContent = 'K is kelvin: degrees Celsius plus 273. kPa is kilopascals: sea-level air pressure is about 101 kPa. kN is kilonewtons: one is roughly the weight of 100 kg.'; b.appendChild(p); });

/* ---------- chapters ---------- */
const SW = D.sweep;
const atMach = m => rowInterp(SW, 'mach', m);
const val = id => parseFloat($('#c-' + id).value);
const out = (id, t) => { $('#o-' + id).textContent = t; };
const big = (id, t) => { $('#n-' + id).textContent = t; };
const commonRows = s => [['Flight Mach number', fx(s.mach, 2)], ['Height', fx(s.alt / 1000, 1) + ' km'], ['Mode', MODE[s.mode] || s.mode],
  ['Net thrust, one engine', fkN(s.thrust)], ['Specific impulse', fx(s.isp) + ' s'], ['Fuel flow, one engine', fx(s.fuel_flow, 2) + ' kg/s']];
const TW = { comp: 'comp_eff', sev: 3, t: 59, timer: null };
const MS = { timer: null, charts: [] };
let playTimer = null;

const CH = [
  { id: 'start', nav: 'The engine', update() {
      const m = val('start'), s = atMach(m); out('start', 'Mach ' + fx(m, 2)); big('start', fkN(s.thrust));
      $('#l-start').innerHTML = 'thrust from one engine, in ' + (MODE[s.mode] || s.mode).toLowerCase() + ' mode';
      table('start', commonRows(s).concat([['Air through the core', fx(s.m_core, 1) + ' kg/s'], ['Air through the ram duct', fx(s.m_bypass, 1) + ' kg/s'],
        ['Take-off mass of the aircraft', fx(META.mtow / 1000, 1) + ' t'], ['Inlet capture area, one engine', fx(META.capture_area, 2) + ' m²']]));
      Stage.set(s); } },
  { id: 'atmosphere', nav: 'Atmosphere', update() {
      const km = val('atmosphere'), a = rowInterp(D.atmosphere, 'alt', km * 1000), a0 = rowAt(D.atmosphere, 0);
      out('atmosphere', fx(km, 1) + ' km'); big('atmosphere', fPct(a.rho / a0.rho, a.rho / a0.rho < 0.1 ? 1 : 0));
      setv('atm_T', fC(a.T)); setv('atm_p', fPct(a.p / a0.p, a.p / a0.p < 0.1 ? 1 : 0));
      table('atmosphere', [['Height', fx(km, 1) + ' km'], ['Temperature', fK(a.T)], ['Pressure', fkPa(a.p)], ['Density', fx(a.rho, 3) + ' kg/m³'], ['Speed of sound', fx(a.a) + ' m/s']]);
      Stage.set(rowInterp(SW, 'alt', km * 1000 + (km > 0 ? 0 : -1))); } },
  { id: 'inlet', nav: 'Inlet', update() {
      const m = val('inlet'), s = atMach(m); out('inlet', 'Mach ' + fx(m, 2)); big('inlet', fX(s.Pt2 / s.P0, s.Pt2 / s.P0 < 10 ? 1 : 0));
      setv('in_pr', fx(s.Pt2 / s.P0, s.Pt2 / s.P0 < 10 ? 1 : 0) + ' times'); setv('in_T', fC(s.Tt2)); setv('in_rec', fPct(s.pi_inlet)); setv('in_T3', fC(atMach(META.cruise_mach).Tt2));
      table('inlet', [['Flight Mach number', fx(s.mach, 2)], ['Outside pressure', fkPa(s.P0)], ['Outside temperature', fK(s.T0)], ['Pressure at engine face', fkPa(s.Pt2)],
        ['Temperature at engine face', fK(s.Tt2)], ['Pressure recovery', fx(s.pi_inlet, 3)], ['Slanted shock angles', (s.shock_betas || []).length ? s.shock_betas.map(b => fx(b) + '°').join(', ') : 'none'],
        ['Mach number at the final shock', fx(s.m_terminal, 2)], ['Share of the oncoming air captured', s.capture_ratio == null ? 'set by engine demand' : fPct(s.capture_ratio)]]);
      Stage.set(s); } },
  { id: 'compressor', nav: 'Compressor', update() {
      const s = rowAt(D.compressor, val('compressor')); out('compressor', fPct(s.n) + ' of full'); big('compressor', fX(s.pr_comp, 1));
      setv('c_flow', fx(s.m_core) + ' kg'); setv('c_T3', fC(s.Tt3)); setv('c_surge', fx(s.margin_surge) + '%');
      table('compressor', [['Shaft speed', fPct(s.n)], ['Pressure ratio', fx(s.pr_comp, 2)], ['Air temperature in', fK(s.Tt2)], ['Air temperature out', fK(s.Tt3)],
        ['Airflow', fx(s.m_core, 1) + ' kg/s'], ['Surge margin', fx(s.margin_surge, 1) + '%'], ['Burner temperature needed to hold this speed', fK(s.Tt4)], ['Thrust (no afterburner)', fkN(s.thrust)]]);
      Stage.set(s); } },
  { id: 'burner', nav: 'Burner', update() {
      const b = rowAt(D.burner, val('burner')), c = D.compressor, full = rowAt(c, c.n.length - 1);
      out('burner', fC(b.T4)); big('burner', fx(b.air_per_fuel));
      setv('b_afr', fx(b.air_per_fuel) + ' kg'); setv('b_T4', fC(b.T4)); setv('b_phi', fPct(b.phi));
      setv('b_power', fx(full.fuel_core * META.lhv / 1e6) + ' megawatts'); setv('lhv', fx(META.lhv / 1e6, 1) + ' MJ/kg');
      table('burner', [['Air temperature in', fK(b.T3)], ['Gas temperature out', fK(b.T4)], ['Fuel per kg of air', fx(b.f, 4) + ' kg'], ['Air per kg of fuel', fx(b.air_per_fuel, 1) + ' kg'],
        ['Share of the oxygen used', fPct(b.phi)], ['Fuel heating value', fx(META.lhv / 1e6, 1) + ' MJ/kg'], ['Turbine inlet limit', fK(LIM.t4_max)]]);
      let i = 0; c.Tt4.forEach((t, j) => { if (Math.abs(t - b.T4) < Math.abs(c.Tt4[i] - b.T4)) i = j; });
      Stage.set(rowAt(c, i)); } },
  { id: 'turbine', nav: 'Turbine', update() {
      const m = val('turbine'), s = atMach(m), s0 = atMach(0); out('turbine', 'Mach ' + fx(m, 2)); big('turbine', fX(s.epr, 2));
      setv('t_over', fx(Math.round((s0.Tt4 - LIM.blade_t_max) / 10) * 10) + ' degrees'); setv('t_epr0', fx(s0.epr, 1) + ' times'); setv('t_epr', fx(s.epr, 2) + ' times');
      setv('t_T4', fC(s.Tt4)); setv('t_T4max', fC(LIM.t4_max)); const s3 = atMach(META.cruise_mach); setv('t_epr3', fx(s3.epr, 1) + ' times'); setv('in_pr3', fx(s3.Pt2 / s3.P0) + ' times');
      table('turbine', [['Flight Mach number', fx(s.mach, 2)], ['Air temperature entering the core', fK(s.Tt2)], ['Compressor pressure ratio', fx(s.pr_comp, 2)], ['Turbine inlet temperature', fK(s.Tt4)],
        ['Turbine exit temperature', fK(s.Tt5)], ['Core pressure boost (out / in)', fx(s.epr, 2)], ['Shaft speed', fPct(s.n, 1)], ['Margin to turbine inlet limit', fx(s.margin_t4) + ' K'], ['Compressor surge margin', fx(s.margin_surge, 1) + '%']]);
      Stage.set(s); } },
  { id: 'ram', nav: 'Afterburner', update() {
      const s = rowAt(D.ram, val('ram')), off = rowAt(D.ram, 20), lvl = clamp(2 * s.throttle - 1, 0, 1);
      out('ram', fPct(lvl)); big('ram', (s.thrust >= off.thrust ? '+' : '−') + fPct(Math.abs(s.thrust / off.thrust - 1)));
      $('#l-ram').textContent = 'thrust, for ' + (s.fuel_flow >= off.fuel_flow ? '+' : '−') + fPct(Math.abs(s.fuel_flow / off.fuel_flow - 1)) + ' fuel';
      setv('r_gain', fPct(Math.abs(s.thrust / off.thrust - 1)) + (s.thrust >= off.thrust ? ' more' : ' less')); setv('r_fuel', fPct(Math.abs(s.fuel_flow / off.fuel_flow - 1)) + ' more');
      setv('r_isp', lvl > 0 ? fPct(1 - s.isp / off.isp) + ' less' : 'just as much'); setv('r_T7', fC(s.Tt7));
      setv('r_cruise', fPct(clamp(2 * META.cruise_throttle - 1, 0, 1)) + ' of full');
      table('ram', [['Afterburner level', fPct(lvl)], ['Gas temperature entering the afterburner', fK(s.Tt6)], ['Gas temperature leaving it', fK(s.Tt7)], ['Net thrust', fkN(s.thrust)],
        ['Thrust with the afterburner off', fkN(off.thrust)], ['Fuel flow', fx(s.fuel_flow, 2) + ' kg/s'], ['Specific impulse', fx(s.isp) + ' s'], ['Share of all oxygen used', fPct(s.phi)], ['Nozzle throat area', fx(s.a8, 2) + ' m²']]);
      Stage.set(s); } },
  { id: 'nozzle', nav: 'Nozzle', update() {
      const s = rowAt(D.nozzle, val('nozzle')), b = D.nozzle.best, bi = D.nozzle.thrust.indexOf(Math.max.apply(null, D.nozzle.thrust));
      out('nozzle', fX(s.area_ratio, 2)); big('nozzle', fkN(s.thrust));
      const st = { 'under-expanded': 'Too narrow: the gas leaves still squeezed', 'over-expanded': 'Too wide: outside air pushes back', 'full': 'Just right' }[s.expansion];
      $('#l-nozzle').textContent = 'thrust. ' + st + '.';
      $('#h-nozzle').textContent = 'The number is exit area divided by throat area. This design\'s nozzle can open to ' + fX(b.area_ratio, 1) + '.';
      setv('n_v9', fx(s.V9) + ' metres per second'); setv('n_p9', fx(D.nozzle.p_ratio[val('nozzle')], 2) + ' times');
      setv('n_best', fx(D.nozzle.area_ratio[bi], 1) + ' times'); setv('n_cap', fx(b.area_ratio, 1) + ' times'); setv('n_loss', fPct(1 - b.thrust / D.nozzle.thrust[bi], 1));
      table('nozzle', [['Exit area / throat area', fx(s.area_ratio, 2)], ['Pressure before the nozzle / outside pressure', fx(s.npr)], ['Jet speed', fx(s.V9) + ' m/s'], ['Flight speed', fx(s.V0) + ' m/s'],
        ['Exit pressure / outside pressure', fx(D.nozzle.p_ratio[val('nozzle')], 2)], ['Throat area', fx(s.a8, 2) + ' m²'], ['Exit area', fx(s.a9, 2) + ' m²'], ['Net thrust', fkN(s.thrust)], ['Best possible net thrust', fkN(D.nozzle.thrust[bi])]]);
      Stage.set(s); } },
  { id: 'cooling', nav: 'Cooling', update() {
      const s = rowAt(D.ram, val('cooling')), over = s.th_T_fuel > LIM.fuel_t_max; out('cooling', fPct(s.throttle));
      big('cooling', s.th_T_fuel >= 1999 ? 'over 1,700 °C' : fC(s.th_T_fuel));
      const dmin = Math.min.apply(null, D.mission.margin_fuel.filter(isNum));
      $('#cool-verdict').textContent = dmin < 0 ? 'On this mission the model shows the limit being broken on the way down. A real design would need to send warm fuel back to the tanks or keep the engines running harder in the descent.' : 'On this mission the fuel stays inside its limit all the way, with ' + fx(dmin) + ' degrees to spare at the worst moment.';
      $('#l-cooling').innerHTML = 'fuel temperature at the burner. ' + (over ? '<b style="color:var(--crit)">Over the ' + fC(LIM.fuel_t_max) + ' limit.</b>' : 'Limit: ' + fC(LIM.fuel_t_max) + '.');
      const cr = rowInterp(D.ram, 'throttle', META.cruise_throttle);
      setv('k_skin', fC(cr.th_T_skin)); setv('k_q', fx(cr.th_q_total / 1000) + ' kilowatts'); setv('k_T', s.th_T_fuel >= 1999 ? 'over 1,700 °C' : fC(s.th_T_fuel)); setv('k_lim', fC(LIM.fuel_t_max)); setv('k_thr', fPct(META.fuel_limit_throttle));
      table('cooling', [['Throttle', fPct(s.throttle)], ['Skin temperature', fK(s.th_T_skin)], ['Heat to remove, one engine', fx(s.th_q_total / 1000) + ' kW'], ['Fuel flow, one engine', fx(s.fuel_flow, 2) + ' kg/s'],
        ['Fuel temperature in the tank', fK(META.fuel_t_tank)], ['Fuel temperature at the burner', s.th_T_fuel >= 1999 ? 'over 2,000 K' : fK(s.th_T_fuel)], ['Fuel temperature limit', fK(LIM.fuel_t_max)],
        ['Share of the fuel\'s cooling capacity in use', isNum(s.th_heat_sink_used) ? fPct(s.th_heat_sink_used) : 'no fuel flowing'], ['Afterburner liner, margin to its limit', fx(s.margin_liner) + ' K'], ['Duct wall, margin to its limit', fx(s.margin_duct) + ' K']]);
      Stage.set(s); } },
  { id: 'twin', nav: 'The twin', update() { twinRender(); } },
  { id: 'mission', nav: 'Fly the mission', update() { missionRender(); } },
  { id: 'trust', nav: 'Trust and glossary', update() { Stage.set(rowInterp(D.ram, 'throttle', META.cruise_throttle)); } },
];

/* ---------- twin chapter ---------- */
const scenario = () => D.twin.scenarios.find(x => x.component === TW.comp && x.severity === TW.sev);
(function twinSetup() {
  const comps = []; D.twin.scenarios.forEach(s => { if (!comps.find(c => c.component === s.component)) comps.push(s); });
  $('#twin-parts').innerHTML = comps.map(c => '<button type="button" data-c="' + c.component + '" aria-pressed="' + (c.component === TW.comp) + '">' + c.story + '</button>').join('');
  $$('#twin-parts button').forEach(b => b.addEventListener('click', () => { TW.comp = b.dataset.c; $$('#twin-parts button').forEach(x => x.setAttribute('aria-pressed', x === b)); twinRun(); }));
  $('#c-twin').addEventListener('input', () => { TW.sev = val('twin'); twinRun(); });
  $('#p-twin').addEventListener('click', twinRun);
})();
function twinRun() {
  clearInterval(TW.timer); TW.t = 0;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { TW.t = 59; twinRender(); return; }
  TW.timer = setInterval(() => { TW.t += 1; if (TW.t >= 59) { TW.t = 59; clearInterval(TW.timer); } twinRender(); }, 70);
  twinRender();
}
function barRow(name, v, scale, text, mark, off) {
  const w = clamp(Math.abs(v) / scale, 0, 1) * 50, left = v < 0 ? 50 - w : 50;
  return '<div class="bar-row' + (off ? ' off' : '') + '"><span class="nm">' + name + '</span><span class="tr">' + (off ? '' : '<span class="fl" style="left:' + left + '%;width:' + w + '%"></span>') +
    (mark != null ? '<span class="mk" style="left:calc(' + (50 + clamp(mark / scale, -1, 1) * 50) + '% - 1.5px)"></span>' : '') + '</span><span class="v">' + text + '</span></div>';
}
function twinRender() {
  const sc = scenario(), t = TW.t, on = t >= sc.onset;
  out('twin', '−' + sc.severity + '%');
  const mean = a => { const lo = Math.max(0, t - 3); let s = 0; for (let i = lo; i <= t; i++) s += a[i]; return s / (t - lo + 1); };
  $('#twin-sensors').innerHTML = Object.keys(D.twin.sensors).map(k => {
    const live = sc.sensors.indexOf(k) >= 0, v = live ? mean(sc.drift_sigma[k]) : 0;
    return barRow(D.twin.sensors[k].label, v, 12, live ? (v >= 0 ? '+' : '−') + fx(Math.abs(v), 1) + '×' : 'silent', null, !live);
  }).join('');
  let top = null;
  $('#twin-est').innerHTML = D.twin.params.map(p => {
    const v = sc.estimate[p.key][t]; if (!top || Math.abs(v) > Math.abs(top.v)) top = { v, label: p.label };
    return barRow(p.label, v, 6, (v >= 0 ? '+' : '−') + fx(Math.abs(v), 1) + '%', p.key === sc.component && on ? -sc.severity : null, false);
  }).join('');
  if (Math.abs(top.v) < 0.5) { big('twin', on ? 'Working it out…' : 'Engine healthy'); $('#l-twin').textContent = on ? 'The readings have moved. The twin is narrowing it down.' : 'Second ' + t + ' of 60. The fault starts at second ' + sc.onset + '.'; }
  else { big('twin', top.label + ' ' + (top.v >= 0 ? '+' : '−') + fx(Math.abs(top.v), 1) + '%'); $('#l-twin').textContent = 'You set ' + sc.label.toLowerCase() + ' −' + sc.severity + '%. The twin was not told. Second ' + (t + 1) + ' of 60.'; }
  setv('tw_thrust', fx(Math.abs(sc.thrust_change_pct), 1) + '% ' + (sc.thrust_change_pct < 0 ? 'less' : 'more'));
  setv('tw_fuel', fx(Math.abs(sc.fuel_change_pct), 1) + '% ' + (sc.fuel_change_pct < 0 ? 'less' : 'more'));
  setv('tw_extra', isNum(sc.t4_change) ? 'Its turbine runs ' + fx(Math.abs(sc.t4_change)) + ' degrees ' + (sc.t4_change > 0 ? 'hotter' : 'cooler') + ' and its safety gap from surge ' + (sc.surge_change < 0 ? 'shrinks' : 'grows') + ' by ' + fx(Math.abs(sc.surge_change), 1) + ' percentage points.' : '');
  $('#tw-ram-note').textContent = 'This fault is shown at Mach ' + fx(sc.mach, 0) + (sc.at_cruise ? ', in cruise' : ', in the climb') + ', with the afterburner lit.';
  table('twin', D.twin.params.map(p => [p.label + (p.key === sc.component ? ' (fault set: −' + sc.severity + '%)' : ''), (sc.final[p.key] >= 0 ? '+' : '−') + fx(Math.abs(sc.final[p.key]), 2) + '% ± ' + fx(sc.final_sigma[p.key], 2)])
    .concat([['Thrust change', fx(sc.thrust_change_pct, 2) + '%'], ['Fuel flow change', fx(sc.fuel_change_pct, 2) + '%'], ['Largest error across all 25 fault cases', fx(META.twin_accuracy, 2) + ' points']]));
  const key = sc.at_cruise ? rowInterp(D.ram, 'throttle', sc.throttle) : atMach(sc.mach);
  Stage.set(key); Stage.part('twin', on ? sc.component : null);
}

/* ---------- mission chapter ---------- */
const MI = D.mission, tMin = MI.t.map(t => t / 60), tEnd = tMin[tMin.length - 1];
(function missionSetup() {
  const c = $('#c-mission'); c.max = Math.floor(tEnd * 2) / 2; c.step = 0.5; c.value = 0;
  const cruise = MI.phase.map((p, i) => p === 'cruise' ? tMin[i] : null).filter(isNum), band = [[cruise[0], cruise[cruise.length - 1], 'cruise']];
  const pick = x => { c.value = Math.round(x * 2) / 2; missionRender(); };
  const host = $('#mission-charts');
  [{ title: 'Height, km', series: [{ y: MI.alt.map(v => v / 1000) }] },
   { title: 'Thrust and drag, kN (both engines)', series: [{ y: MI.thrust_total.map(v => v / 1000), label: 'Thrust' }, { y: MI.drag.map(v => v / 1000), label: 'Drag' }] },
   { title: 'Fuel remaining, tonnes', series: [{ y: MI.mass.map(v => (v - META.masses.mtow + META.masses.fuel_total) / 1000) }] }]
    .forEach(cfg => { const d = document.createElement('div'); d.className = 'chart'; host.appendChild(d); MS.charts.push({ d, cfg: Object.assign({ x: tMin, bands: band, onPick: pick, h: 140 }, cfg) }); });
  const ph = p => MI.phase.indexOf(p), climbEnd = tMin[ph('cruise')];
  setv('m_climb_t', fx(META.time.climb / 60) + ' minutes'); setv('m_climb_f', fPct(META.fuel.climb / (META.masses.trip_fuel)));
  setv('m_cruise_t', fx(META.time.cruise / 60) + ' minutes'); setv('m_cruise_f', fPct(META.fuel.cruise / (META.masses.trip_fuel)));
  const ti = MI.mode.indexOf('afterburning turbojet', 1); setv('m_trans_t', 'minute ' + fx(tMin[Math.max(ti, 0)]));
  const fmin = Math.min.apply(null, MI.margin_fuel.filter(isNum));
  $('#m-fuel-note').innerHTML = fmin < 0 ? '<b>The descent breaks the fuel-temperature limit.</b> This is the cooling problem from part 8 showing up in the flight.' : '<b>The margins that get thin</b> are the turbine and the compressor exit, near the top of the climb. The fuel stays cool enough throughout.';
  $('#closure-note').textContent = META.closes_as_asked ? '' : 'The brief asked for ' + fx(META.range_asked) + ' km. At that range the fuel leaves too little room for passengers, so this flight is the longest that works with a sensible margin: ' + fx(META.range_design) + ' km, at a take-off mass of ' + fx(META.masses.mtow / 1000, 1) + ' tonnes with ' + fx(META.masses.fuel_total / 1000, 1) + ' tonnes of fuel. The design report shows what would restore the full range.';
  if (META.closes_as_asked) $('.callout').hidden = true;
})();
function meter(name, used, text, status, pill) {
  return '<div class="meter" data-s="' + status + '"><div class="top"><span>' + name + '<span class="pill">' + pill + '</span></span><b>' + text + '</b></div><div class="track"><div class="fill" style="width:' + clamp(used, 0, 1) * 100 + '%"></div></div></div>';
}
function missionRender() {
  if (!MS.charts[0].api) MS.charts.forEach(c => { c.api = lineChart(c.d, c.cfg); });
  const t = val('mission'), s = rowInterp(MI, 't', t * 60);
  out('mission', fx(t, 1) + ' min'); big('mission', 'Mach ' + fx(s.mach, 2));
  const fuel = (s.mass - META.masses.mtow + META.masses.fuel_total) / 1000;
  $('#l-mission').textContent = s.phase + ', ' + fx(s.alt / 1000, 1) + ' km up, ' + fx(s.dist / 1000) + ' km flown, ' + fx(fuel, 1) + ' t of fuel left';
  $('#h-mission').textContent = 'You can also point at any chart to jump to that moment.';
  MS.charts.forEach(c => c.api.setCursor(t));
  const st = (m, warn) => m < 0 ? ['crit', 'over limit'] : m < warn ? ['warn', 'close'] : ['good', 'ok'];
  let h = '';
  if (s.door_core > 0 && isNum(s.Tt4)) { let a = st(s.margin_t4, 30); h += meter('Turbine inlet temperature', s.Tt4 / LIM.t4_max, fC(s.Tt4), a[0], a[1]); a = st(s.margin_cit, 40); h += meter('Air entering the compressor', s.Tt2 / LIM.cit_max, fC(s.Tt2), a[0], a[1]); a = st(s.margin_surge - 5, 5); h += meter('Compressor, distance to surge', 1 - s.margin_surge / 30, fx(s.margin_surge) + '% spare', a[0], a[1]); }
  else { h += meter('Turbine inlet temperature', 0, 'core shut', 'off', 'not in use') + meter('Air entering the compressor', 0, 'core shut', 'off', 'not in use') + meter('Compressor, distance to surge', 0, 'core shut', 'off', 'not in use'); }
  let a = st(s.margin_material, 40); h += meter('Hottest part against its material limit', 1 - s.margin_material / 600, fx(Math.max(s.margin_material, 0)) + ' degrees spare', a[0], a[1]);
  a = st(s.margin_fuel, 40); h += meter('Fuel temperature', s.th_T_fuel / LIM.fuel_t_max, s.th_T_fuel >= 1999 ? 'far too hot' : fC(s.th_T_fuel), a[0], a[1]);
  if (isNum(s.margin_unstart)) h += meter('Inlet: room before its last shock is pushed out of the front', 0.5, fx(s.margin_unstart, 1) + '% spare', 'good', 'ok');
  $('#meters').innerHTML = h;
  table('mission', [['Time', fx(t, 1) + ' min'], ['Phase', s.phase]].concat(commonRows(s)).concat([['Thrust, both engines', fkN(s.thrust_total)], ['Drag', fkN(s.drag)], ['Lift-to-drag ratio', fx(s.ld, 2)],
    ['Aircraft mass', fx(s.mass / 1000, 1) + ' t'], ['Throttle', fPct(s.throttle)], ['Trip fuel, total', fx(META.masses.trip_fuel / 1000, 1) + ' t'], ['Distance, total', fx((META.dist['take-off'] + META.dist.climb + META.dist.cruise + META.dist.descent) / 1000) + ' km']]));
  Stage.set(s);
}

/* ---------- static, model-derived text ---------- */
(function statics() {
  const a0 = rowAt(D.atmosphere, 0), ev = rowInterp(D.atmosphere, 'alt', 8850), cr = rowInterp(D.atmosphere, 'alt', META.cruise_alt), s4 = atMach(META.cruise_mach);
  setv('everest', 'about ' + fPct(ev.rho / a0.rho)); setv('cruise_density', fPct(cr.rho / a0.rho, 1)); setv('cruise_alt', fx(META.cruise_alt / 1000) + ' km');
  setv('cruise_speed', fx(s4.V0 / 1000, 1) + ' km');
  setv('t_open', fx(META.transition.bypass_opens, 1)); setv('t_ram', fx(META.transition.ramjet_from, 1));
  const j = D.validation.filter(v => v.group === 'J58 engine').slice(0, 3);
  big('trust', fx(Math.max.apply(null, j.map(v => Math.abs(v.error_pct))), 0) + '%');
  $('#val-table').innerHTML = '<thead><tr><th>Check</th><th style="text-align:right">Model</th><th style="text-align:right">Known answer</th><th style="text-align:right">Error</th></tr></thead><tbody>' +
    D.validation.map(v => '<tr><td>' + v.check + '</td><td class="n">' + fx(v.model, Math.abs(v.model) < 10 ? 3 : 0) + '</td><td class="n">' + fx(v.reference, Math.abs(v.reference) < 10 ? 3 : 0) + ' ' + (v.unit === '-' ? '' : v.unit) + '</td><td class="n">' + (v.error_pct >= 0 ? '+' : '−') + fx(Math.abs(v.error_pct), Math.abs(v.error_pct) < 1 ? 3 : 1) + '%</td></tr>').join('') + '</tbody>';
})();

/* ---------- navigation ---------- */
let cur = 0;
const app = $('#app');
$('#steps').innerHTML = CH.map((c, i) => '<button type="button" title="' + c.nav + '" aria-label="' + (i + 1) + '. ' + c.nav + '"><i></i></button>').join('');
$$('#steps button').forEach((b, i) => b.addEventListener('click', () => go(i, true)));
function go(i, scroll) {
  i = clamp(i, 0, CH.length - 1); clearInterval(playTimer); clearInterval(MS.timer); clearInterval(TW.timer);
  $('#p-start').textContent = 'Play'; $('#p-mission').textContent = 'Play';
  cur = i; const c = CH[i], sec = $('#ch-' + c.id);
  $$('.chapter').forEach(s => { s.hidden = s !== sec; });
  let hasCtl = false; $$('#control .ctl').forEach(d => { d.hidden = d.dataset.for !== c.id; if (!d.hidden) hasCtl = true; });
  $('#control').hidden = !hasCtl;
  const noStage = sec.hasAttribute('data-nostage'); $('.stage').hidden = noStage; $('#viz').hidden = !noStage || !c.viz; if (!c.viz) $('#viz').innerHTML = '';
  $('#kicker').textContent = sec.dataset.kicker; $('#title').textContent = sec.dataset.title;
  $$('#steps button').forEach((b, j) => { b.className = j < i ? 'done' : j === i ? 'now' : ''; if (j === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
  $('#back').hidden = i === 0; $('#next').hidden = i === CH.length - 1;
  if (i > 0) $('#back-t').textContent = CH[i - 1].nav; if (i < CH.length - 1) $('#next-t').textContent = CH[i + 1].nav;
  Stage.part(sec.dataset.part || null, null);
  c.update();
  if (c.title) $('#title').textContent = c.title();
  if (c.id === 'twin') twinRun();
  try { if (location.hash.slice(1) !== c.id) history.replaceState(null, '', '#' + c.id); } catch (e) { /* hash routing is a convenience only */ }
  if (scroll) window.scrollTo({ top: 0, behavior: 'auto' });
}
$('#back').addEventListener('click', () => go(cur - 1, true));
$('#next').addEventListener('click', () => go(cur + 1, true));
CH.forEach(c => { const el = $('#c-' + c.id); if (el && c.id !== 'twin') el.addEventListener('input', () => { c.update(); if (c.title) $('#title').textContent = c.title(); }); });
['start', 'inlet', 'turbine'].forEach(id => { $('#c-' + id).max = META.cruise_mach; });
document.addEventListener('keydown', e => { if (e.target.matches('input,button,.term')) return; if (e.key === 'ArrowRight') go(cur + 1, true); if (e.key === 'ArrowLeft') go(cur - 1, true); });
$$('.depth button').forEach(b => b.addEventListener('click', () => {
  app.dataset.depth = b.dataset.depth; $$('.depth button').forEach(x => x.setAttribute('aria-pressed', x === b)); Stage.redraw();
  try { localStorage.setItem('m4-depth', b.dataset.depth); } catch (e) { /* storage is optional */ }
}));
try { const d = localStorage.getItem('m4-depth'); if (d) { const b = $('.depth button[data-depth="' + d + '"]'); if (b) b.click(); } } catch (e) { /* storage is optional */ }
function autoplay(id, btn, stepv, ms) {
  const el = $('#c-' + id);
  btn.addEventListener('click', () => {
    if (btn.textContent === 'Pause') { clearInterval(playTimer); btn.textContent = 'Play'; return; }
    if (parseFloat(el.value) >= parseFloat(el.max)) el.value = el.min;
    btn.textContent = 'Pause';
    playTimer = setInterval(() => { el.value = parseFloat(el.value) + stepv; CH[cur].update(); if (parseFloat(el.value) >= parseFloat(el.max)) { clearInterval(playTimer); btn.textContent = 'Play'; } }, ms);
  });
}
autoplay('start', $('#p-start'), 0.05, 110); autoplay('mission', $('#p-mission'), 0.5, 60);
window.addEventListener('hashchange', () => { const i = CH.findIndex(c => c.id === location.hash.slice(1)); if (i >= 0 && i !== cur) go(i, true); });
Stage.start();
go(Math.max(0, CH.findIndex(c => c.id === location.hash.slice(1))), false);
