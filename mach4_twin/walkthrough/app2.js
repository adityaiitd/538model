/* ---------- the aircraft chapters: at a glance, body, boom and noise, cost, plan ---------- */
const P = D.program;
const usd = v => !isNum(v) ? 'not found' : v >= 1e9 ? '$' + fx(v / 1e9, 1) + ' billion' : v >= 1e6 ? '$' + fx(v / 1e6) + ' million' : '$' + fx(v);
const SRC_LABEL = {
  faa_boom_limit_pa: 'FAA proposed overland rule', faa_law_today: '14 CFR 91.817 (law today)', concorde_boom_pa: 'NASA boom fact sheet (Concorde, SR-71)',
  concorde_boom_pldb: 'NASA: Concorde loudness', x59_pldb: 'NASA: X-59 target', boomless_mach: 'Boom: boom-free speed range', concorde_noise_lateral_epndb: 'FAA: Concorde noise levels',
  stage3_rule: '14 CFR Part 36 limits', supersonic_noise_rule: 'FAA: no supersonic airport-noise rule yet', jet_fuel_usd_per_kg: 'EIA jet fuel price',
  fare_nyc_lon: 'Fare, New York to London', fare_mia_gru: 'Fare, Miami to Sao Paulo', fare_sea_tyo: 'Fare, Seattle to Tokyo', overture_price_usd: 'Boom Overture price',
  overture_dev_cost_company: 'Boom development estimate', overture_dev_cost_analysts: 'Analyst estimate for Boom', a350_dev_cost: 'Airbus A350 development cost', cpi_latest: 'US consumer prices (BLS)',
  xb1_timeline: 'Boom XB-1 timeline', cert_time: 'FAA certification times', hermeus_chimera: 'Hermeus Chimera engine', boom_symphony: 'Boom Symphony engine', concorde_mtow_kg: 'Concorde figures', sr71_mtow_kg: 'SR-71 figures',
};
function sources(id, keys, extra) {
  const parts = keys.filter(k => P.sources[k] && P.sources[k].url).map(k => '<a href="' + P.sources[k].url + '" target="_blank" rel="noopener">' + (SRC_LABEL[k] || k) + '</a> (' + P.sources[k].date + ')');
  $('#' + id).innerHTML = 'Sources: ' + parts.concat(extra || []).join(' · ') + '.';
}
const vizW = () => Math.max(($('#viz').clientWidth || 700) - 34, 280);
const svg = (w, h, inner, label) => '<svg viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="' + label + '">' + inner + '</svg>';
const pts = a => a.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ');

/* a number line with labelled markers; `lim` items are drawn as vertical limit lines */
function markerBar(w, cfg) {
  const rows = w < 600 ? 5 : 3, x0 = 12, x1 = w - 12, y = 16 + rows * 14, sx = v => x0 + (clamp(v, cfg.min, cfg.max) - cfg.min) / (cfg.max - cfg.min) * (x1 - x0);
  let h = '<line class="gnd" x1="' + x0 + '" x2="' + x1 + '" y1="' + y + '" y2="' + y + '"/>';
  for (let v = cfg.min; v <= cfg.max + 1e-9; v += cfg.step) h += '<line class="gridl" x1="' + sx(v) + '" x2="' + sx(v) + '" y1="' + (y - 4) + '" y2="' + (y + 4) + '"/><text x="' + sx(v) + '" y="' + (y + 17) + '" text-anchor="middle">' + fx(v) + '</text>';
  h += '<text x="' + x1 + '" y="' + (y + 31) + '" text-anchor="end">' + (w < 600 && cfg.unitShort ? cfg.unitShort : cfg.unit) + '</text>';
  const items = cfg.items.filter(i => isNum(i.v)).sort((a, b) => a.v - b.v);
  items.forEach((it, i) => {
    const x = sx(it.v), up = 14 + (i % rows) * 14, anchor = x > w * 0.6 ? 'end' : x < w * 0.4 ? 'start' : 'middle';
    if (it.lim) h += '<line class="lim" x1="' + x + '" x2="' + x + '" y1="' + up + '" y2="' + (y + 6) + '"/>';
    else h += '<line class="gridl" x1="' + x + '" x2="' + x + '" y1="' + up + '" y2="' + y + '"/><circle class="' + (it.cls || 'refd') + '" cx="' + x + '" cy="' + y + '" r="6" stroke="var(--surface)" stroke-width="2"/>';
    h += '<text class="' + (it.cls === 'us' || it.lim ? 'k' : '') + '" x="' + (x + (anchor === 'start' ? 4 : anchor === 'end' ? -4 : 0)) + '" y="' + (up - 3) + '" text-anchor="' + anchor + '">' + it.label + '</text>';
  });
  return svg(w, y + 36, h, cfg.title);
}

/* ---- the body ---- */
function halfWidth(g, x) {
  const d = g.diameter, nose = 3 * d, tail = 4.5 * d, L = g.length;
  if (x < nose) return 0.5 * d * Math.sqrt(Math.max(1 - Math.pow(1 - x / nose, 2), 0));
  if (x > L - tail) return 0.5 * d * Math.pow(Math.max((L - x) / tail, 0.02), 0.7);
  return 0.5 * d;
}
function bodyViz() {
  const r = P.growth[val('body')], g = r.geometry, g0 = P.growth[0].geometry, w = vizW(), narrow = w < 640;
  const sc = (w - 10) / (narrow ? 70 : 150), half = 16 * sc, n = Math.min(r.baseline_engines_needed, 4);
  const xs = Array.from({ length: 41 }, (_, i) => g.length * i / 40);
  function top(ox, oy) {
    let h = '';
    const wing = s => [[g.wing_apex, 0], [g.wing_apex + g.root_chord - g.tip_chord, s * g.span / 2], [g.wing_apex + g.root_chord, s * g.span / 2], [g.wing_apex + g.root_chord, 0]];
    [1, -1].forEach(s => { h += '<polygon class="wing" points="' + pts(wing(s).map(p => [ox + p[0] * sc, oy + p[1] * sc])) + '"/>'; });
    const ny = n === 2 ? [0.3] : n === 3 ? [0.34] : [0.26, 0.52], xe = g.wing_apex + g.root_chord - 0.8 * g0.nacelle_length;
    ny.forEach(f => [1, -1].forEach(s => { h += '<rect class="eng" x="' + (ox + xe * sc) + '" y="' + (oy + s * f * g.span / 2 * sc - g0.nacelle_diameter * sc / 2) + '" width="' + g0.nacelle_length * sc + '" height="' + g0.nacelle_diameter * sc + '"/>'; }));
    h += '<polygon class="body" points="' + pts(xs.map(x => [ox + x * sc, oy - halfWidth(g, x) * sc]).concat(xs.slice().reverse().map(x => [ox + x * sc, oy + halfWidth(g, x) * sc]))) + '"/>';
    if (n === 3) h += '<rect class="eng" x="' + (ox + (g.length - 1.5 * g0.nacelle_length) * sc) + '" y="' + (oy - g0.nacelle_diameter * sc / 2) + '" width="' + g0.nacelle_length * sc + '" height="' + g0.nacelle_diameter * sc + '"/>';
    return h;
  }
  function side(ox, oy) {
    const d = g.diameter, tail = 4.5 * d, L = g.length;
    const bot = x => x > L - tail ? 0.5 * d - d * Math.pow(Math.max((L - x) / tail, 0.03), 0.8) : -halfWidth(g, x) * (x < 3 * d ? 1 : 1);
    const up = x => x > L - tail ? 0.5 * d : halfWidth(g, x);
    let h = '<polygon class="wing" points="' + pts([[L - 0.9 * g.fin_height - 2.2 * d, 0.5 * d], [L - 0.6 * d, 0.5 * d + g.fin_height], [L - 0.1 * d, 0.5 * d + g.fin_height], [L - 0.5 * d, 0.5 * d]].map(p => [ox + p[0] * sc, oy - p[1] * sc])) + '"/>';
    h += '<polygon class="body" points="' + pts(xs.map(x => [ox + x * sc, oy - up(x) * sc]).concat(xs.slice().reverse().map(x => [ox + x * sc, oy - bot(x) * sc]))) + '"/>';
    h += '<line class="ink" stroke-width="2.5" x1="' + (ox + g.wing_apex * sc) + '" x2="' + (ox + (g.wing_apex + g.root_chord) * sc) + '" y1="' + (oy + 0.32 * d * sc) + '" y2="' + (oy + 0.38 * d * sc) + '"/>';
    h += '<rect class="eng" x="' + (ox + (g.wing_apex + g.root_chord - 0.8 * g0.nacelle_length) * sc) + '" y="' + (oy + 0.42 * d * sc) + '" width="' + g0.nacelle_length * sc + '" height="' + g0.nacelle_diameter * sc + '"/>';
    for (let i = 0; i < g.rows; i++) h += '<rect class="seat" x="' + (ox + (g.cabin_start + 2 + i * 0.97) * sc - 1) + '" y="' + (oy - 0.14 * d * sc) + '" width="2" height="2"/>';
    return h;
  }
  let h = '', H;
  if (narrow) { h += top(5, half + 6) + side(5, 2 * half + 34 + 6 * sc); H = 2 * half + 60 + 10 * sc; }
  else { h += top(5, half + 6) + side(5 + 78 * sc, half + 6); H = 2 * half + 14; }
  h += '<line class="ink" stroke-width="2" x1="' + (w - 8 - 10 * sc) + '" x2="' + (w - 8) + '" y1="' + (H - 6) + '" y2="' + (H - 6) + '"/><text x="' + (w - 8 - 5 * sc) + '" y="' + (H - 11) + '" text-anchor="middle">10 m</text>';
  // cabin cross-section, drawn larger
  const cs = 30, cr = g.diameter / 2 * cs, cw = 2 * cr + 16;
  let x = '<circle class="body" cx="' + (cw / 2) + '" cy="' + (cr + 6) + '" r="' + cr + '"/><line class="gridl" x1="' + (cw / 2 - cr * 0.93) + '" x2="' + (cw / 2 + cr * 0.93) + '" y1="' + (cr + 6 + 0.36 * cr) + '" y2="' + (cr + 6 + 0.36 * cr) + '"/>';
  const left = Math.floor(g.abreast / 2), seatW = 0.50 * cs, total = g.abreast * 0.56 * cs + 0.5 * cs;
  for (let i = 0; i < g.abreast; i++) { const off = i * 0.56 * cs + (i >= left ? 0.5 * cs : 0); x += '<rect class="seat" rx="3" x="' + (cw / 2 - total / 2 + off + 0.03 * cs) + '" y="' + (cr + 6 - 0.5 * cs) + '" width="' + seatW + '" height="' + (0.86 * cs) + '"/>'; }
  // real aircraft at the same scale
  let c = '', cx = 5, cy0 = 0; const ch = 17 * sc, rowH = 2 * ch + 40;
  P.compare.forEach(a => {
    const L = a.length * sc, b = a.span * sc, wing = a.swept ? [[0.40, 0], [0.62, 1], [0.68, 1], [0.56, 0]] : [[0.36, 0], [0.86, 1], [0.93, 1], [0.93, 0]];
    if (cx + L > w - 4 && cx > 5) { cx = 5; cy0 += rowH; }
    [1, -1].forEach(s => { c += '<polygon class="ref" points="' + pts(wing.map(p => [cx + p[0] * L, cy0 + ch + s * p[1] * b / 2])) + '"/>'; });
    c += '<line class="ref" stroke-width="3" stroke-linecap="round" x1="' + cx + '" x2="' + (cx + L) + '" y1="' + (cy0 + ch) + '" y2="' + (cy0 + ch) + '"/>';
    c += '<text class="k" x="' + cx + '" y="' + (cy0 + 2 * ch + 14) + '">' + a.name + '</text><text x="' + cx + '" y="' + (cy0 + 2 * ch + 28) + '">' + fx(a.length) + ' m long, ' + fx(a.span) + ' m span' + (a.seats ? ', ' + fx(a.seats) + ' seats' : '') + '</text>';
    cx += Math.max(L, 150) + 22;
  });
  $('#viz').innerHTML = '<div><h4>This design, ' + r.seats + ' seats: from above' + (narrow ? ', then from the side' : ' (left) and from the side (right)') + '</h4>' + svg(w, H, h, 'Top and side view of the aircraft') + '</div>'
    + '<div><h4>Cabin, ' + g.abreast + ' across</h4>' + '<svg viewBox="0 0 ' + cw + ' ' + (2 * cr + 12) + '" style="width:' + cw + 'px" role="img" aria-label="Cabin cross-section">' + x + '</svg></div>'
    + '<div><h4>Real aircraft at the same scale (length and span as published; outlines simplified)</h4>' + svg(w, cy0 + rowH - 6, c, 'Concorde, Boom Overture and Gulfstream G700 outlines') + '</div>';
}
function bodyUpdate() {
  const i = val('body'), r = P.growth[i], g = r.geometry, b = P.growth[0];
  out('body', r.seats + ' seats'); big('body', fx(r.mtow / 1000) + ' tonnes');
  setv('bd_dims', fx(g.length) + ' m long with a ' + fx(g.span) + ' m wing'); setv('bd_abreast', g.abreast);
  setv('bd_changes', r.changes.join('; '));
  $('#bd-per-seat').innerHTML = r === b ? 'This is the 30-seat baseline: each seat burns <b>' + fx(1000 * r.fuel_per_seat_km) + ' grams</b> of fuel per kilometre and the break-even ticket is <b>' + usd(r.ticket) + '</b> one way. Move the slider to compare.'
    : 'Here each seat burns <b>' + fx(1000 * r.fuel_per_seat_km) + ' grams</b> of fuel per kilometre, against <b>' + fx(1000 * b.fuel_per_seat_km) + ' grams</b> at 30 seats, and the break-even ticket is <b>' + usd(r.ticket) + '</b> one way against <b>' + usd(b.ticket) + '</b>.';
  setv('bd_same', Math.max.apply(null, P.growth.filter(x => x.closed && x.baseline_engines_needed <= 4).map(x => x.seats)));
  bodyViz();
}
(function bodySetup() {
  const el = $('#c-body'); el.max = P.growth.length - 1;
  const first = f => { const r = P.growth.find(f); return r ? r.seats : null; }, marks = [];
  const w3 = first(r => r.geometry.abreast === 3), w4 = first(r => r.geometry.abreast === 4), e3 = first(r => r.baseline_engines_needed === 3), e4 = first(r => r.baseline_engines_needed === 4), e5 = first(r => r.baseline_engines_needed > 4);
  if (w3) marks.push('wider body from ' + w3 + ' seats'); if (w4) marks.push('wider again from ' + w4);
  if (e3) marks.push('three of the 30-seat engines (or two larger) from ' + e3); if (e4) marks.push('four from ' + e4); if (e5) marks.push('a new, larger engine from ' + e5);
  $('#h-body').textContent = 'Where the design changes: ' + marks.join('; ') + '. Every size needs its own wing.';
  const row = r => '<tr><td>' + r.seats + '</td><td class="n">' + fx(r.mtow / 1000) + ' t</td><td class="n">' + fx(r.geometry.length) + ' m</td><td class="n">' + fx(r.geometry.span) + ' m</td><td class="n">' + r.baseline_engines_needed + '</td><td class="n">' + fx(1000 * r.fuel_per_seat_km) + ' g</td><td class="n">' + usd(r.ticket) + '</td></tr>';
  const head = '<thead><tr><th>Seats</th><th style="text-align:right">Take-off mass</th><th style="text-align:right">Length</th><th style="text-align:right">Span</th><th style="text-align:right">30-seat engines</th><th style="text-align:right">Fuel per seat-km</th><th style="text-align:right">Break-even ticket</th></tr></thead>';
  $('#t-body').innerHTML = head + '<tbody>' + P.growth.filter(r => [30, 50, 80, 120].indexOf(r.seats) >= 0).map(row).join('') + '</tbody>';
  $('#t-body-all').innerHTML = '<thead><tr><th>Seats</th><th style="text-align:right">Take-off mass</th><th style="text-align:right">Seats across</th><th style="text-align:right">Wing area</th><th style="text-align:right">Fuel volume needed</th><th style="text-align:right">Tank volume available</th><th>What changes</th></tr></thead><tbody>'
    + P.growth.map(r => '<tr><td>' + r.seats + '</td><td class="n">' + fx(r.mtow / 1000) + ' t</td><td class="n">' + r.geometry.abreast + '</td><td class="n">' + fx(r.wing_area) + ' m²</td><td class="n">' + fx(r.geometry.fuel_volume_needed) + ' m³</td><td class="n">' + fx(r.geometry.fuel_volume_available) + ' m³</td><td>' + r.changes.join('; ') + '</td></tr>').join('') + '</tbody>';
  sources('s-body', [], P.compare.map(a => '<a href="' + a.url + '" target="_blank" rel="noopener">' + a.name + ' dimensions</a> (' + a.date + ')'));
})();

/* ---- sonic boom and airport noise ---- */
const BM = { route: 'quiet over land' };
function boomViz() {
  const b = P.boom, r = b.by_mach[val('boom')], w = vizW(), ax = w * 0.80, kmpx = Math.min(7.6, (ax - 70) / 66), gy = 24 + 24 * kmpx + 6, H = gy + 36, ay = gy - r.alt / 1000 * kmpx;
  let h = '<line class="gnd" x1="0" x2="' + w + '" y1="' + gy + '" y2="' + gy + '"/><text x="6" y="' + (gy + 16) + '">ground</text>';
  [10, 20].forEach(k => { h += '<line class="gridl" x1="0" x2="' + w + '" y1="' + (gy - k * kmpx) + '" y2="' + (gy - k * kmpx) + '"/><text x="6" y="' + (gy - k * kmpx - 4) + '">' + k + ' km</text>'; });
  h += '<polygon class="acc" points="' + pts([[ax + 26, ay], [ax - 10, ay - 5], [ax - 16, ay - 12], [ax - 20, ay - 5], [ax - 26, ay], [ax - 20, ay + 3]]) + '"/>';
  h += '<text class="k" x="' + (ax + 26) + '" y="' + (ay - 16) + '" text-anchor="end">Mach ' + fx(r.mach, 1) + ', ' + fx(r.alt / 1000) + ' km up</text>';
  if (r.mach > 1.001) {
    const mu = Math.asin(1 / r.mach), run = (gy - ay) / Math.tan(mu);
    if (r.reaches_ground) {
      const gx = Math.max(ax - run, 4), gyy = gx === 4 ? ay + (ax - 4) * Math.tan(mu) : gy;
      h += '<line class="accs" x1="' + ax + '" y1="' + ay + '" x2="' + gx + '" y2="' + gyy + '"/>';
      if (gx > 4) h += '<line x1="' + Math.max(gx - 60, 0) + '" x2="' + (gx + 60) + '" y1="' + gy + '" y2="' + gy + '" stroke="var(--crit)" stroke-width="6" stroke-linecap="round"/><text class="k" x="' + clamp(gx, 90, w - 90) + '" y="' + (gy + 30) + '" text-anchor="middle">boom lands here: ' + fx(r.overpressure) + ' Pa</text>';
    } else {
      const turn = ay + 0.62 * (gy - ay), x1 = ax - 0.62 * run;
      h += '<path class="accs" d="M' + ax + ' ' + ay + ' Q' + x1 + ' ' + (turn + 16) + ' ' + (x1 - 0.5 * run - 40) + ' ' + (turn - 26) + '"/>';
      h += '<text class="k" x="' + clamp(x1 - 20, 120, w - 120) + '" y="' + (turn + 34) + '" text-anchor="middle">the boom bends away before it lands</text>';
    }
  }
  const lim = b.limit_pa;
  const pb = markerBar(w, { title: 'Boom pressure on the ground', min: 0, max: 100, step: 20, unit: 'pressure of the boom on the ground, pascals (Pa)', unitShort: 'boom pressure on the ground, Pa', items: [
    { v: r.reaches_ground ? r.overpressure : 0, label: 'this design: ' + (r.reaches_ground ? fx(r.overpressure) + ' Pa' : 'no boom'), cls: r.reaches_ground ? 'us' : 'ok' },
    { v: b.concorde_pa, label: 'Concorde ' + fx(b.concorde_pa) }, { v: b.sr71_pa, label: 'SR-71 ' + fx(b.sr71_pa) }, { v: lim, label: 'proposed limit ' + fx(lim, 1), lim: true }] });
  const n = P.noise;
  const nb = n.ok ? markerBar(w, { title: 'Take-off noise', min: 80, max: 120, step: 10, unit: 'take-off noise beside the runway, decibels on the aircraft-noise scale', unitShort: 'take-off noise, decibels', items: [
    { v: n.level, label: 'this design: ' + fx(n.level), cls: 'us' }, { v: n.level_with_afterburner, label: 'with afterburner ' + fx(n.level_with_afterburner) }, { v: n.concorde_level, label: 'Concorde ' + fx(n.concorde_level) },
    { v: n.stage5_guide, label: 'today\'s standard ' + fx(n.stage5_guide), lim: true }, { v: n.stage3_lateral, label: 'older standard ' + fx(n.stage3_lateral), lim: true }] }) : '<p class="note">Not found: a reference noise figure is missing.</p>';
  // route strip
  const rt = P.route, cse = rt.cases[BM.route], total = rt.distance;
  let s = '';
  if (cse) cse.segments.forEach(g => { const x = 4 + g.from_km * 1000 / total * (w - 8), ww = (g.to_km - g.from_km) * 1000 / total * (w - 8);
    s += '<rect class="' + g.kind + '" x="' + x + '" y="20" width="' + (ww - 2) + '" height="26" rx="3"/><text class="k" x="' + (x + ww / 2) + '" y="14" text-anchor="middle">Mach ' + fx(g.mach, g.mach < 2 ? 2 : 0) + '</text><text x="' + (x + ww / 2) + '" y="62" text-anchor="middle">' + (ww > 150 ? g.where + ', ' : '') + fx(g.to_km - g.from_km) + ' km</text>'; });
  $('#viz').innerHTML = '<div><h4>The boom, from the aircraft to the ground (heights to scale)</h4>' + svg(w, H, h, 'Aircraft, shock wave and ground') + '</div><div><h4>How strong is it?</h4>' + pb + '</div>'
    + '<div><h4>' + rt.route + ': speed over land and sea</h4>' + svg(w, 70, s, 'Route strip') + '<div class="vkey"><span><i style="background:var(--s2)"></i>land</span><span><i style="background:var(--s1)"></i>sea</span></div></div>'
    + '<div><h4>How loud is take-off?</h4>' + nb + '</div>';
}
function boomUpdate() {
  const b = P.boom, r = b.by_mach[val('boom')], lim = b.limit_pa;
  out('boom', 'Mach ' + fx(r.mach, 1));
  if (!r.reaches_ground) { big('boom', 'No boom'); $('#l-boom').textContent = 'reaches the ground at this speed'; setv('bm_now', 'no boom reaches the ground. The shock waves bend upward before they land.'); }
  else { big('boom', '×' + fx(r.overpressure / lim) + ' the limit'); $('#l-boom').textContent = fx(r.overpressure) + ' Pa on the ground, against a proposed limit of ' + fx(lim, 1) + ' Pa';
    setv('bm_now', 'the boom reaches the ground at about ' + fx(r.overpressure) + ' pascals (a unit of pressure; that is about ' + fx(100 * r.overpressure / D.atmosphere.p[0], 2) + '% of normal air pressure, arriving as a sudden thump), ' + fx(r.overpressure / lim) + ' times the proposed limit' + (isNum(r.pldb) ? ' (about ' + fx(r.pldb) + ' on the loudness scale used for booms, where Concorde was ' + fx(b.concorde_pldb) + ' and NASA\'s quiet X-59 aims for ' + fx(b.x59_pldb) + ')' : '') + '.'); }
  setv('bm_limit', fx(lim, 1) + ' pascals (0.11 pounds per square foot)'); setv('bm_cut', fx(b.cutoff_mach, 2) + ' in still air'); setv('bm_quiet', fx(P.route.quiet_mach, 1));
  const rt = P.route, c = rt.cases[BM.route];
  setv('rt_now', c ? rt.route + ', flown "' + BM.route + '", takes ' + fx(c.time / 3600, 1) + ' hours and ' + fx(c.fuel / 1000, 1) + ' tonnes of fuel' + (c.fuel > rt.fuel_available ? ', which is more than this design carries for the trip (' + fx(rt.fuel_available / 1000, 1) + ' t). It does not fit.' : '. That fits in the tanks.') + ' Today\'s airliners take ' + fx(rt.airliner_time / 3600, 1) + ' hours.' : 'The aircraft cannot hold that speed.');
  const n = P.noise; if (n.ok) { setv('nz_v', fx(n.jet_speed) + ' metres per second'); setv('nz_over', 'roughly ' + fx(n.over_stage3) + ' to ' + fx(n.over_stage5) + ' decibels'); setv('nz_need', fx(Math.round(n.jet_speed_needed / 10) * 10) + ' metres per second');
    setv('nz_air', n.extra_air_needed > 0.85 && n.extra_air_needed < 1.2 ? 'pulls in about as much outside air again as the engine itself passes' : 'pulls in outside air equal to about ' + fPct(n.extra_air_needed) + ' of what the engine passes'); }
  boomViz();
}
(function boomSetup() {
  const el = $('#c-boom'); el.max = P.boom.by_mach.length - 1; el.value = el.max;
  $('#route-chips').innerHTML = Object.keys(P.route.cases).map(k => '<button type="button" data-k="' + k + '" aria-pressed="' + (k === BM.route) + '">' + k.charAt(0).toUpperCase() + k.slice(1) + '</button>').join('');
  $$('#route-chips button').forEach(bt => bt.addEventListener('click', () => { BM.route = bt.dataset.k; $$('#route-chips button').forEach(x => x.setAttribute('aria-pressed', x === bt)); boomUpdate(); }));
  const b = P.boom;
  $('#t-boom').innerHTML = '<thead><tr><th>Cruise Mach</th><th style="text-align:right">Height</th><th style="text-align:right">Boom on the ground</th><th style="text-align:right">Against the limit</th></tr></thead><tbody>' +
    b.by_mach.filter(r => Math.round(r.mach * 10) % 4 === 0 || r.mach < 1.25).map(r => '<tr><td>' + fx(r.mach, 1) + '</td><td class="n">' + fx(r.alt / 1000, 1) + ' km</td><td class="n">' + (r.reaches_ground ? fx(r.overpressure) + ' Pa' : 'none') + '</td><td class="n">' + (r.reaches_ground ? fx(r.overpressure / b.limit_pa) + ' times over' : 'inside') + '</td></tr>').join('') + '</tbody>';
  $('#boom-method').textContent = 'Boom: a standard first-order formula with one constant fitted to Concorde\'s published boom' + (b.check ? '; checked against the SR-71\'s published boom, it is ' + fx(Math.abs(b.check.error_pct)) + '% ' + (b.check.error_pct > 0 ? 'high' : 'low') : '') + '. Good to about ±' + b.accuracy_pct + '%. Noise: jet noise scaled from Concorde\'s certificated level by thrust and exhaust speed, good to about ±' + (P.noise.accuracy_db || 5) + ' dB; only the point beside the runway is modelled. "Today\'s standard" is the subsonic Stage 5 level, used because no supersonic limit exists yet. Everyday-sound comparisons are left off the bars because no sourced values were found.';
  sources('s-boom', ['faa_law_today', 'faa_boom_limit_pa', 'concorde_boom_pa', 'concorde_boom_pldb', 'x59_pldb', 'boomless_mach', 'concorde_noise_lateral_epndb', 'stage3_rule', 'supersonic_noise_rule']);
})();

/* ---- cost ---- */
const COST_PARTS = [['fuel', 'Fuel', 'f1'], ['aircraft', 'The aircraft itself', 'f2'], ['maintenance', 'Maintenance', 'f3'], ['crew', 'Crew', 'f4'], ['other', 'Fees and overhead', 'f5']];
function costUpdate() {
  const c = P.cost, r = c.by_quantity[val('cost')], f = r.likely.flight, paying = c.seats * c.load_factor, w = vizW();
  out('cost', r.quantity + ' built'); big('cost', usd(f.ticket)); $('#l-cost').textContent = 'one way to break even (' + usd(r.low.flight.ticket) + ' to ' + usd(r.high.flight.ticket) + ')';
  const max = Math.max.apply(null, c.by_quantity.map(q => q.high.flight.ticket)) * 1.04, sx = v => 8 + v / max * (w - 16);
  let h = '', x = 0, top = COST_PARTS[0];
  COST_PARTS.forEach(p => { const v = f[p[0]] / paying; if (f[p[0]] > f[top[0]]) top = p;
    h += '<rect class="' + p[2] + '" x="' + (sx(x) + 1) + '" y="46" width="' + Math.max(sx(x + v) - sx(x) - 2, 1) + '" height="30" rx="3"/>';
    if (sx(x + v) - sx(x) > 46) h += '<text x="' + (sx(x) + 6) + '" y="65" style="fill:#fff;font-weight:600">$' + fx(v) + '</text>'; x += v; });
  h += '<line class="lim" stroke-width="1.5" x1="' + sx(r.low.flight.ticket) + '" x2="' + sx(r.high.flight.ticket) + '" y1="36" y2="36"/><circle cx="' + sx(f.ticket) + '" cy="36" r="4.5" style="fill:var(--ink)"/>';
  const narrow = w < 600;
  if (narrow) h += '<text class="k" x="' + (w / 2) + '" y="24" text-anchor="middle">range ' + usd(r.low.flight.ticket) + ' to ' + usd(r.high.flight.ticket) + '</text>';
  else h += '<text class="k" x="' + sx(r.low.flight.ticket) + '" y="28">low ' + usd(r.low.flight.ticket) + '</text><text class="k" x="' + sx(r.high.flight.ticket) + '" y="28" text-anchor="end">high ' + usd(r.high.flight.ticket) + '</text>';
  P.fares.forEach((fa, i) => { const fxp = sx(fa.one_way); h += '<line class="lim" stroke-width="1.5" x1="' + fxp + '" x2="' + fxp + '" y1="42" y2="' + (narrow ? 84 : 92 + i * 14) + '"/>' + (narrow ? '<text x="' + fxp + '" y="96" text-anchor="middle">' + (i + 1) + '</text>' : '<text x="' + (fxp + 5) + '" y="' + (96 + i * 14) + '">business class, ' + fa.route + ': ' + usd(fa.one_way) + '</text>'); });
  for (let v = 0; v <= max; v += (narrow ? 4000 : 2000)) h += '<text x="' + sx(v) + '" y="150" text-anchor="middle">$' + fx(v) + '</text><line class="gridl" x1="' + sx(v) + '" x2="' + sx(v) + '" y1="136" y2="140"/>';
  $('#viz').innerHTML = '<div><h4>One ticket, one way, and what it pays for</h4>' + svg(w, 156, h, 'Ticket cost breakdown') + '<div class="vkey">' + COST_PARTS.map(p => '<span><i class="' + p[2] + '" style="background:' + ({ f1: '#257de0', f2: '#f47230', f3: '#00b894', f4: '#f2a600', f5: '#ee7fac' })[p[2]] + '"></i>' + p[1] + ' ' + fPct(f[p[0]] / f.total) + '</span>').join('') + '</div>' + (narrow ? '<p class="note" style="margin-top:8px">Business-class fares today, one way: ' + P.fares.map((fa, i) => '(' + (i + 1) + ') ' + fa.route + ' ' + usd(fa.one_way)).join('; ') + '.</p>' : '') + '</div>';
  setv('ct_q', r.quantity); setv('ct_dev', usd(r.likely.development) + ' (' + usd(r.low.development) + ' to ' + usd(r.high.development) + ')'); setv('ct_price', usd(r.likely.price));
  setv('ct_ticket', usd(f.ticket) + ' (' + usd(r.low.flight.ticket) + ' to ' + usd(r.high.flight.ticket) + ')');
  const fa = P.fares[0]; setv('ct_vs', fa ? 'Business class from ' + fa.route + ' is about ' + usd(fa.one_way) + ' today, so this is ' + fx(f.ticket / fa.one_way, 1) + ' times that.' : '');
  setv('ct_big', top[1].toLowerCase() + ', at ' + fPct(f[top[0]] / f.total) + ' of the ticket');
  const q = k => c.by_quantity.find(x => x.quantity === k), t50 = q(50), t200 = q(200), t500 = q(500);
  if (t50 && t200 && t500) setv('ct_lever', 'from 50 to 200 built the ticket falls by about ' + usd(t50.likely.flight.ticket - t200.likely.flight.ticket) + ', from 200 to 500 by only about ' + usd(t200.likely.flight.ticket - t500.likely.flight.ticket));
  setv('ct_concorde', (P.sources.concorde_built && P.sources.concorde_built.text) || 'Very few supersonic airliners have ever been sold');
}
(function costSetup() {
  const c = P.cost;
  $('#t-cost').innerHTML = '<thead><tr><th>Built</th><th style="text-align:right">Development</th><th style="text-align:right">Price per aircraft</th><th style="text-align:right">Ticket, low</th><th style="text-align:right">Ticket, likely</th><th style="text-align:right">Ticket, high</th></tr></thead><tbody>' +
    c.by_quantity.map(r => '<tr><td>' + r.quantity + '</td><td class="n">' + usd(r.likely.development) + '</td><td class="n">' + usd(r.likely.price) + '</td><td class="n">' + usd(r.low.flight.ticket) + '</td><td class="n">' + usd(r.likely.flight.ticket) + '</td><td class="n">' + usd(r.high.flight.ticket) + '</td></tr>').join('') + '</tbody>';
  $('#cost-method').textContent = 'Development and production use a standard set of cost formulas (DAPCA IV, from Raymer\'s aircraft design textbook) that predict labour hours from empty weight, top speed and number built, brought to today\'s dollars with US consumer prices (factor ' + fx(c.inflation, 2) + '). The development figure itself grows a little with the number built, because the formulas include the engineering that supports a longer production run. The formula coefficients were reproduced from memory and must be checked against the book before the absolute numbers are relied on. Added on top, all assumed: civil certification, hot structure, a new engine programme, cabin and avionics, and a 15% margin. The ticket assumes ' + fPct(c.load_factor) + ' of seats sold and fuel at $' + fx(c.fuel_price, 2) + ' per kilogram. Fares are from travel sites, not airline quotes.';
  const S = P.sources, a = [['Boom Overture and engine, company estimate', 'overture_dev_cost_company'], ['Boom Overture, analysts (midpoint of 10 to 15 billion)', 'overture_dev_cost_analysts'], ['Airbus A350', 'a350_dev_cost'], ['Boom Overture list price', 'overture_price_usd']];
  $('#t-cost-anchors').innerHTML = '<thead><tr><th>Published figure, for scale</th><th style="text-align:right">Value</th></tr></thead><tbody>' + a.map(x => '<tr><td>' + x[0] + '</td><td class="n">' + usd(S[x[1]].value) + '</td></tr>').join('') + '</tbody>';
  sources('s-cost', ['jet_fuel_usd_per_kg', 'cpi_latest', 'fare_nyc_lon', 'fare_mia_gru', 'fare_sea_tyo', 'overture_dev_cost_company', 'overture_dev_cost_analysts', 'a350_dev_cost', 'overture_price_usd']);
})();

/* ---- the plan ---- */
const STC = s => s === 'proven' ? 'proven' : s === 'plausible' ? 'plausible' : 'needs';
function planUpdate() {
  const pl = P.plan, i = val('plan'), g = pl.gates[i], next = pl.gates[i + 1], w = vizW();
  out('plan', g.id); big('plan', next ? (next.month - g.month) + ' months' : 'In service'); $('#l-plan').textContent = next ? 'from this gate to the next one' : 'this is the last gate';
  const last = pl.gates[pl.gates.length - 1].month, sx = m => 18 + Math.sqrt(m / last) * (w - 36);
  let h = '<line class="gnd" x1="14" x2="' + (w - 14) + '" y1="70" y2="70"/>';
  [6, 12].forEach(m => { h += '<line class="lim" x1="' + sx(m) + '" x2="' + sx(m) + '" y1="18" y2="120"/><text class="k" x="' + (sx(m) + 4) + '" y="' + (m === 6 ? 120 : 26) + '">month ' + m + '</text>'; });
  [0, 1, 2, 4, 6, 9].filter(y => y * 12 <= last).forEach(y => { h += '<line class="gridl" x1="' + sx(y * 12) + '" x2="' + sx(y * 12) + '" y1="84" y2="90"/><text x="' + sx(y * 12) + '" y="102" text-anchor="middle">' + (y ? 'year ' + y : 'start') + '</text>'; });
  pl.gates.forEach((q, j) => { const x = sx(q.month), c = STC(q.status), sel = j === i;
    h += (c === 'proven' ? '<circle class="st-' + c + '" cx="' + x + '" cy="70" r="8"/>' : c === 'plausible' ? '<rect class="st-' + c + '" x="' + (x - 7.5) + '" y="62.5" width="15" height="15"/>' : '<polygon class="st-' + c + '" points="' + pts([[x, 60], [x + 10, 78], [x - 10, 78]]) + '"/>');
    if (sel) h += '<circle class="accs" cx="' + x + '" cy="70" r="15"/>';
    h += '<text class="' + (sel ? 'k' : '') + '" x="' + x + '" y="' + (j % 2 ? 52 : 44) + '" text-anchor="middle">' + q.id + '</text>'; });
  const progs = pl.programs.filter(p => p.start && p.milestones.length), rowH = 24, yr = 26, px = y => 150 + clamp(y, 0, yr) / yr * (w - 164);
  let t = '';
  progs.forEach((p, k) => { const y = 14 + k * rowH, end = Math.max.apply(null, p.milestones.map(m => m.year)) - p.start;
    t += '<text x="0" y="' + (y + 4) + '">' + p.name.split(' (')[0].slice(0, 22) + '</text><rect class="gridl" style="fill:var(--sunk)" x="' + px(0) + '" y="' + (y - 7) + '" width="' + (px(end) - px(0)) + '" height="14" rx="2"/>';
    p.milestones.forEach(m => { t += '<line class="ink" stroke-width="2" x1="' + px(m.year - p.start) + '" x2="' + px(m.year - p.start) + '" y1="' + (y - 8) + '" y2="' + (y + 8) + '"><title>' + m.date + ': ' + m.what.replace(/[<>&"]/g, '') + '</title></line>'; }); });
  for (let y = 0; y <= yr; y += 5) t += '<text x="' + px(y) + '" y="' + (26 + progs.length * rowH) + '" text-anchor="middle">' + y + (y ? '' : ' years') + '</text>';
  $('#viz').innerHTML = '<div><h4>This plan, from today to the first passengers (the early years are stretched so they can be read)</h4>' + svg(w, 124, h, 'Timeline of gates') + '<div class="vkey"><span><svg width="14" height="14" style="display:inline;width:14px;vertical-align:-2px"><circle class="st-proven" cx="7" cy="7" r="6"/></svg> proven</span><span><svg width="14" height="14" style="display:inline;width:14px;vertical-align:-2px"><rect class="st-plausible" x="1" y="1" width="12" height="12"/></svg> plausible</span><span><svg width="14" height="14" style="display:inline;width:14px;vertical-align:-2px"><polygon class="st-needs" points="7,1 13,13 1,13"/></svg> needs a breakthrough</span></div></div>'
    + '<div><h4>How long earlier programmes took, from their start (each tick is a dated milestone)</h4>' + svg(w, 34 + progs.length * rowH, t, 'Earlier programmes') + '</div>';
  const card = $('#gate-card'); card.className = 'gatecard ' + STC(g.status);
  card.innerHTML = '<p><b>' + g.id + ', month ' + g.month + ': ' + g.name + '.</b> <span class="verdict ' + ({ proven: 'yes', plausible: 'close', needs: 'no' })[STC(g.status)] + '">' + g.status + '</span></p><p>' + g.deliver + '</p><p><b>Why that label:</b> ' + (g.url ? '<a href="' + g.url + '" target="_blank" rel="noopener">' + g.evidence + '</a> (' + g.date + ')' : g.evidence) + (g.caveat ? ' ' + g.caveat : '') + '</p><p><b>The test that would stop the programme here:</b> ' + g.kill + '</p>';
}
(function planSetup() {
  const pl = P.plan; $('#c-plan').max = pl.gates.length - 1;
  setv('pl_6', pl.in_6_months); setv('pl_12', pl.in_12_months); setv('pl_not', pl.not_in_12_months); setv('pl_labels', pl.labels);
  setv('pl_hist', [P.sources.xb1_timeline, P.sources.cert_time].filter(x => x && x.text).map(x => x.text + '.').join(' '));
  const cs = pl.causes;
  $('#t-causes').innerHTML = '<thead><tr><th>Programme</th>' + cs.map(c => '<th>' + c + '</th>').join('') + '</tr></thead><tbody>' +
    pl.programs.map(p => '<tr><td>' + p.name.split(' (')[0] + (p.start ? ', ' + p.start : '') + '</td>' + cs.map(c => '<td>' + (p.causes[c] ? '<span class="dot" title="' + (p.causes[c].why || '').replace(/"/g, '') + '"></span><span style="position:absolute;left:-9999px">yes</span>' : '') + '</td>').join('') + '</tr>').join('') +
    '<tr><td><b>This design: still applies?</b></td>' + cs.map(c => '<td><b>' + pl.still_applies[c][0] + '</b></td>').join('') + '</tr></tbody>';
  $('#still').innerHTML = cs.map(c => '<p><b>' + c.charAt(0).toUpperCase() + c.slice(1) + ': ' + pl.still_applies[c][0] + '.</b> ' + pl.still_applies[c][1] + '</p>').join('');
  $('#t-win').innerHTML = '<thead><tr><th>Cause</th><th>The claim</th><th>The strongest argument against</th><th>What would settle it</th></tr></thead><tbody>' + pl.why_we_win.map(x => '<tr><td>' + x.cause + '</td><td>' + x.claim + '</td><td>' + x.counter + '</td><td>' + x.settles + '</td></tr>').join('') + '</tbody>';
  $('#t-changed').innerHTML = '<thead><tr><th>What changed</th><th>What it saves</th><th>How solid</th><th>What it does not fix</th></tr></thead><tbody>' + pl.what_changed.map(x => '<tr><td>' + (x.url ? '<a href="' + x.url + '" target="_blank" rel="noopener">' + x.what + '</a>' : x.what) + '</td><td>' + x.saves + '</td><td>' + x.real + '</td><td>' + x.does_not_fix + '</td></tr>').join('') + '</tbody>';
  const seen = {}, links = [];
  pl.programs.forEach(p => Object.keys(p.causes).forEach(c => { const u = p.causes[c].url; if (u && !seen[p.name]) { seen[p.name] = 1; links.push('<a href="' + u + '" target="_blank" rel="noopener">' + p.name.split(' (')[0] + '</a> (' + p.causes[c].date + ')'); } }));
  sources('s-plan', ['xb1_timeline', 'cert_time', 'hermeus_chimera', 'boom_symphony', 'faa_boom_limit_pa'], links);
})();

/* ---- at a glance ---- */
(function glanceSetup() {
  $('#tiles').innerHTML = P.glance.map(t => '<button type="button" class="tile" data-ch="' + t.chapter + '"><span class="verdict ' + t.status + '">' + t.status + '</span><span class="q">' + t.q + '</span><span class="a">' + t.answer + '</span><span class="go">See why →</span></button>').join('');
  $$('#tiles .tile').forEach(b => b.addEventListener('click', () => go(CH.findIndex(c => c.id === b.dataset.ch), true)));
  const air = P.checks.filter(c => c.ok);
  $('#air-table').innerHTML = '<thead><tr><th>Whole-aircraft check: fuel as a share of take-off mass</th><th style="text-align:right">Model</th><th style="text-align:right">Published</th><th style="text-align:right">Error</th></tr></thead><tbody>' +
    air.map(c => '<tr><td>' + c.aircraft + ', Mach ' + fx(c.mach, 1) + ', ' + fx(c.range_km) + ' km</td><td class="n">' + fPct(c.fuel_fraction_model, 1) + '</td><td class="n">' + fPct(c.fuel_fraction_published, 1) + '</td><td class="n">' + (c.error_pct >= 0 ? '+' : '−') + fx(Math.abs(c.error_pct)) + '%</td></tr>').join('') + '</tbody>';
})();

CH.unshift({ id: 'glance', nav: 'At a glance', update() {} });
CH.splice(CH.findIndex(c => c.id === 'trust'), 0,
  { id: 'body', nav: 'Body and seats', viz: true, update: bodyUpdate, title: () => { const r = P.growth[val('body')]; return r.seats + ' seats needs a ' + fx(r.mtow / 1000) + ' tonne aircraft'; } },
  { id: 'boom', nav: 'Boom and noise', viz: true, update: boomUpdate, title: () => { const r = P.boom.by_mach[val('boom')]; return r.reaches_ground ? 'At Mach ' + fx(r.mach, 1) + ' the boom is ' + fx(r.overpressure / P.boom.limit_pa) + ' times the proposed limit' : 'At Mach ' + fx(r.mach, 1) + ' no boom reaches the ground'; } },
  { id: 'cost', nav: 'What it costs', viz: true, update: costUpdate, title: () => 'A one-way ticket has to cost about ' + usd(P.cost.by_quantity[val('cost')].likely.flight.ticket) },
  { id: 'plan', nav: 'The plan', viz: true, update: planUpdate, title: () => 'Twelve months might get a demonstrator engine running, not a passenger aircraft' });
window.addEventListener('resize', () => { const c = CH[cur]; if (c && c.viz) c.update(); });
