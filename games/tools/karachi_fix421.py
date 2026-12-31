import sys
f=sys.argv[1]; D='/tmp/claude-0/s/466858583335/scratchpad/k9tool/patch/'
s=open(f).read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a)
    if n!=cnt: sys.exit('count %d for %r'%(n,a[:90]))
    s=s.replace(a,b)
def after_line(anchor, text):
    global s
    if s.count(anchor)!=1: sys.exit('anchor count %d %r'%(s.count(anchor),anchor[:80]))
    i=s.index(anchor); j=s.index('\n',i); s=s[:j+1]+text+s[j+1:]
W=open(D+'water.js').read(); BJ=open(D+'boats.js').read()
# routing
rep("const n = NODES[nid]; if (n.fly) continue; const d = Math.hypot(n.x - x, n.z - z); if (d < bd) { bd = d; best = n; }",
    "const n = NODES[nid]; if (n.fly || RC[nid] !== RC.main) continue; const d = Math.hypot(n.x - x, n.z - z); if (d < bd) { bd = d; best = n; }")
rep("function nearestNode(x, z) {\n  let best = null, bd = 1e9;\n","function nearestNode(x, z) {   // (4.2.1: only nodes of the main road network, so routes never start on a cut-off bit)\n  let best = null, bd = 1e9; const RC = roadComp();\n")
after_line("function nearestNode(x, z) {", "")  # sanity
i=s.index("function nearestNode(x, z) {"); j=s.index("\n}\n",i); s=s[:j+3]+W+s[j+3:]
rep("function dijkstra(a, b) {\n","function dijkstra(a, b) { let p = dijkstra0(a, b); if (!p.length && a !== b) { RT_SOFT = true; p = dijkstra0(a, b); RT_SOFT = false; } return p; }\nfunction dijkstra0(a, b) {\n")
rep("if (e.ow && e.a !== u) continue; const w = other(e, u), nd = dist[u] + e.len;","if (e.ow && e.a !== u && !RT_SOFT) continue; const w = other(e, u), nd = dist[u] + e.len * (e.ow && e.a !== u ? 4 : 1);")
rep("function astar(a, b) {\n","function astar(a, b) { let p = astar0(a, b); if (!p.length && a !== b) { RT_SOFT = true; p = astar0(a, b); RT_SOFT = false; } return p; }\nfunction astar0(a, b) {\n")
rep("if (e.ow && e.a !== u) continue; const w = other(e, u); if (cl[w]) continue; const nd = g[u] + e.len;","if (e.ow && e.a !== u && !RT_SOFT) continue; const w = other(e, u); if (cl[w]) continue; const nd = g[u] + e.len * (e.ow && e.a !== u ? 4 : 1);")
rep("  pts.push([x1, z1, 0]); if (tail) for (const q of tail)","  if (pts.length < 3 && a.id !== b.id) { let sea = 0; for (let i = 1; i < 20; i++) if (isSea(lerp(x0, x1, i / 20), lerp(z0, z1, i / 20))) sea++; if (sea) gpsRoute.boat = true; }\n  pts.push([x1, z1, 0]); if (tail) for (const q of tail)")
rep("  try { GPS.route = gpsRoute(PL.x, PL.z, x, z, GPS.tail); } catch (e) { GPS.route = null; }\n","  gpsRoute.boat = false; try { GPS.route = gpsRoute(PL.x, PL.z, x, z, GPS.tail); } catch (e) { GPS.route = null; }\n")
rep("  flash('GPS: ' + (GPS.name || areaName(x, z)), gpsDistTxt() + ' · neeli teer ke saath chalo', 2200);\n","  flash('GPS: ' + (GPS.name || areaName(x, z)), gpsDistTxt() + ' · neeli teer ke saath chalo', 2200);\n  if (gpsRoute.boat) setTimeout(() => flash('Manzil paani ke paar hai', 'Jetty se KASHTI lo (GAARI dabao)', 2600), 2300);\n")
rep("  pts.push([x1, z1, 0]); if (tail) for (const q of tail)","  { let L = 0; for (let i = 1; i < pts.length; i++) L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L += Math.hypot(x1 - pts[pts.length - 1][0], z1 - pts[pts.length - 1][1]); if (directOK(x0, z0, x1, z1, L)) pts.length = 1; }\n  pts.push([x1, z1, 0]); if (tail) for (const q of tail)")
rep("STORY.route = p.length ? [[a.x, a.z]].concat(p.map(([e, from]) => { const n = NODES[other(e, from)]; return [n.x, n.z]; })) : null; }",
    "STORY.route = p.length ? [[a.x, a.z]].concat(p.map(([e, from]) => { const n = NODES[other(e, from)]; return [n.x, n.z]; })) : null;\n      { const R = STORY.route, tg = STORY.tgt; let L = 0; if (R) for (let i = 1; i < R.length; i++) L += Math.hypot(R[i][0] - R[i - 1][0], R[i][1] - R[i - 1][1]); if (directOK(PL.x, PL.z, tg[0], tg[1], R ? L + Math.hypot(PL.x - a.x, PL.z - a.z) : 1e9)) STORY.route = [[PL.x, PL.z], [tg[0], tg[1]]]; } }")
# water limits
rep("function worldLimit(o, r, y, prev) {","function worldLimit(o, r, y, prev, who) {")
rep("  if (groundBase(o.x, o.z) < SEA - (r > .6 ? .35 : .9) && !inPort(o.x, o.z) && !(bridgeAt(o.x, o.z, y))) { o.x = prev[0]; o.z = prev[1]; return true; }\n",
"""  if (who === 'veh') {   // cars stop at the water's edge (an invisible kerb along every quay and shore): no rolling deeper into the water
    const gN = groundBase(o.x, o.z);
    if (gN < SEA + .05 && !inPort(o.x, o.z) && !bridgeAt(o.x, o.z, y)) { const gP = inPort(prev[0], prev[1]) || bridgeAt(prev[0], prev[1], y) ? .09 : groundBase(prev[0], prev[1]); if (gN < gP - .005) { o.x = prev[0]; o.z = prev[1]; return true; } }
  } else if (who !== 'pl' && groundBase(o.x, o.z) < SEA - (r > .6 ? .35 : .9) && !inPort(o.x, o.z) && !(bridgeAt(o.x, o.z, y))) { o.x = prev[0]; o.z = prev[1]; return true; }   // people stay out of deep water (the player can swim)
""")
rep("      if (worldLimit(o, r, v.y, [prev[0] + fx * off, prev[1] + fz * off])) {","      if (worldLimit(o, r, v.y, [prev[0] + fx * off, prev[1] + fz * off], 'veh')) {")
rep("  const o = { x: PL.x, z: PL.z }; if (worldLimit(o, .35, PL.y, prev)) { PL.x = o.x; PL.z = o.z; }","  const o = { x: PL.x, z: PL.z }; if (worldLimit(o, .35, PL.y, prev, 'pl')) { PL.x = o.x; PL.z = o.z; }")
rep("    if (v.hidden) { writeVeh(v, false); continue; }\n    const d = Math.hypot(v.x - px, v.z - pz);\n","    if (v.hidden) { writeVeh(v, false); continue; }\n    const d = Math.hypot(v.x - px, v.z - pz);\n    if ((frameNo + v.id) % 6 === 0 && d < 400) { vehWater(v, dt * 6); if (v.hidden) { writeVeh(v, false); continue; } }   // fell in the water (4.2.1)\n")
# swimming
rep("  if (LIFE.lock) { PL.vx = PL.vz = 0; PL.spd = 0; return; }\n","  if (LIFE.lock) { PL.vx = PL.vz = 0; PL.spd = 0; return; }\n  if (PL.climb) { climbStep(dt); return; }\n")
rep("    const run = keys.ShiftLeft || keys.ShiftRight || mag > .93, sp = ","    const run = keys.ShiftLeft || keys.ShiftRight || mag > .93; let sp = ")
rep("* (LIFE.carry ? .8 : 1);\n","* (LIFE.carry ? .8 : 1);\n    if (PL.swim) sp = Math.min(sp, 1.7) + (PL.strokeT > 0 ? 2.4 : 0); else if (PL.wade) sp *= .62;\n")
rep("""  const gy = groundAt(PL.x, PL.z, PL.y + .3);
  PL.vy -= 18 * dt; PL.y += PL.vy * dt;
  if (PL.y <= gy) { PL.y = gy; PL.vy = 0; PL.onG = true; } else if (PL.y - gy > .05) PL.onG = false;
""","""  const gy = groundAt(PL.x, PL.z, PL.y + .3);
  swimStep(dt, gy, mag); if (PL.climb) return;
  PL.vy -= 18 * dt; PL.y += PL.vy * dt;
  if (PL.swim) { const fy = SEA - .62 + Math.sin(time * 2.3) * .04; if (PL.y <= fy) { if (PL.vy < -4) splashAt(PL.x, PL.z, 1.5); PL.y = fy; PL.vy = 0; } PL.onG = false; }
  else if (PL.y <= gy) { PL.y = gy; PL.vy = 0; PL.onG = true; } else if (PL.y - gy > .05) PL.onG = false;
""")
rep("function jump() { if (state === 'play' && PL.mode === 'foot' && PL.onG",
    "function jump() {\n  if (state === 'play' && PL.mode === 'foot' && PL.swim) { if (PL.strokeT < -.2) { PL.strokeT = .45; PL.swimE = Math.max(0, PL.swimE - 3); PL.vx += Math.sin(PL.h) * 2; PL.vz += Math.cos(PL.h) * 2; splashAt(PL.x + Math.sin(PL.h), PL.z + Math.cos(PL.h), 1); tone(240, 110, .16, 'sine', .04); } return; }\n  if (state === 'play' && PL.mode === 'foot' && PL.onG")
rep("  if (LIFE.pose || LIFE.carry || CGM.on) lifePose(_ppose);\n  _ep.set(plBody.rotation.x, PL.h, 0);",
"""  if (LIFE.pose || LIFE.carry || CGM.on) lifePose(_ppose);
  if (PL.swim) { const k = time * (PL.strokeT > 0 ? 7.5 : 4.4); _ppose.fill(0); _ppose[P.uaLX] = -1.7 + Math.sin(k) * 1.35; _ppose[P.uaRX] = -1.7 - Math.sin(k) * 1.35; _ppose[P.faL] = _ppose[P.faR] = -.3; _ppose[P.uaLZ] = .2; _ppose[P.uaRZ] = -.2;
    _ppose[P.thL] = Math.sin(k * 2) * .3; _ppose[P.thR] = -Math.sin(k * 2) * .3; _ppose[P.shL] = _ppose[P.shR] = .25; _ppose[P.hdX] = -.55; }
  if (PL.climb) { const k = PL.climb.t; _ppose[P.uaLX] = _ppose[P.uaRX] = -2.8 * (1 - k) - .2; _ppose[P.faL] = _ppose[P.faR] = -.3; _ppose[P.thL] = -1.3 * Math.sin(k * Math.PI); _ppose[P.shL] = 1.4 * Math.sin(k * Math.PI); }
  _ep.set(PL.swim ? 1.0 : plBody.rotation.x, PL.h, 0);""")
# boats
after_line("const DOCK_K = dockAt(KMJ, MNJ), DOCK_M = dockAt(MNJ, KMJ);", "const BDOCKS = [DOCK_K, DOCK_M];   // every place a boat can be left (4.2.1: more boats and docks)\n")
after_line("const BOATTAG = (() => {", BJ)
rep("function boatStep(c, dt, ix, iy) {\n  const up = BTN.fu, dn = BTN.fd;","function boatStep(c, dt, ix, iy) {\n  const up = BTN.fu, dn = BTN.fd, bt = c.bt || BTYPE.launch;")
rep("* Math.sign(fwd || 1) * -1;","* Math.sign(fwd || 1) * -1 * bt.turn;")
rep("let acc = c.thr * 7.5 - .045 * fwd * Math.abs(fwd);","let acc = c.thr * bt.acc - bt.drag * fwd * Math.abs(fwd);")
rep("for (const [ox, oz] of [[fx * 4.4, fz * 4.4], [fz * 1.4, -fx * 1.4], [-fz * 1.4, fx * 1.4], [-fx * 4, -fz * 4]])","for (const [ox, oz] of [[fx * bt.hl, fz * bt.hl], [fz * bt.hw, -fx * bt.hw], [-fz * bt.hw, fx * bt.hw], [-fx * bt.hl * .9, -fz * bt.hl * .9]])")
rep("w.m.position.set(c.x - fx * 4.3, SEA + .1, c.z - fz * 4.3);","w.m.position.set(c.x - fx * bt.hl, SEA + .1, c.z - fz * bt.hl);")
rep("  const t = 'Kashti · ' + Math.round(hs * 3.6)","  const t = bt.name + ' · ' + Math.round(hs * 3.6)")
rep("(boatDockNear(c) ? ' · Jetty: UTRO' : '');","(boatDockNear(c) ? ' · Jetty: UTRO' : boatShoreC(c) ? ' · Kinara: UTRO' : '');")
rep("function boatDockNear(c) { for (const d of [DOCK_K, DOCK_M]) if (Math.hypot(c.x - d.x, c.z - d.z) < 26) return d; return null; }",
    "function boatDockNear(c) { for (const d of BDOCKS) if (Math.hypot(c.x - d.x, c.z - d.z) < 26) return d; return null; }\nfunction boatShoreC(c) { if ((c.shT = (c.shT || 0) - 1) <= 0) { c.shT = 12; c.sh = boatShore(c); } return c.sh; }")
rep("""  const c = BOAT; if (AIR.c !== c) { c.y = SEA + Math.sin(time * 1.5) * .08; c.roll = Math.sin(time * 1.1) * .04; c.pitch = 0; }
  const show = AIR.c !== c && Math.hypot(c.x - PL.x, c.z - PL.z) < 120; BOATTAG.visible = show; if (show) BOATTAG.position.set(c.x, c.y + 4.2, c.z);""",
"""  for (const c of BOATS) { const ph = c.home.x * .013; if (AIR.c !== c) { c.y = SEA + Math.sin(time * 1.5 + ph) * .08; c.roll = Math.sin(time * 1.1 + ph) * .04; c.pitch = 0; }
    const show = AIR.c !== c && Math.hypot(c.x - PL.x, c.z - PL.z) < 120 && Math.hypot(c.x - cam.position.x, c.z - cam.position.z) > 10; c.tag.visible = show; if (show) c.tag.position.set(c.x, c.y + (c.bt === BTYPE.launch ? 4.2 : 2.8), c.z); }
  polBoatStep(dt);""")
rep("ac.kind === 'boat' ? 'GAARI dabao: kashti chalao'","ac.kind === 'boat' ? 'GAARI dabao: KASHTI baitho'")
rep("  if (STORY.cur && !(STORY.cur.air && STORY.cur.air === c.kind)) {","  if (STORY.cur && c.kind !== 'boat' && !(STORY.cur.air && STORY.cur.air === c.kind)) {")
rep("  policeClear(true); if (LIFE.job) endJob('Kaam chhor kar udaan');","  if (c.kind !== 'boat') policeClear(true); if (LIFE.job) endJob('Kaam chhor kar udaan'); PL.swim = PL.wade = false; PL.climb = null;")
rep("flash('Kashti: TEZ dabao', 'Joystick se mudo · AAHISTA se peeche', 2400);","flash((c.bt ? c.bt.name : 'Kashti') + ': TEZ dabao', 'Joystick se mudo · AAHISTA se peeche · UTRO: jetty ya kinare par', 2400);")
rep("""    const d = boatDockNear(c); if (!force && !d) { flash('Yahan paani hai', 'Jetty ke paas aa kar UTRO', 1200); return; }
    if (!force && Math.hypot(c.vx, c.vz) > 2.5) { flash('Pehle ruko', 'AAHISTA dabao', 1000); return; }
    const L = (d || DOCK_K).land;""","""    const d = boatDockNear(c), sh = d ? null : boatShore(c);
    if (!force && Math.hypot(c.vx, c.vz) > 2.5) { flash('Pehle ruko', 'AAHISTA dabao', 1000); return; }
    if (!force && !d && !sh) {   // open water: jump in and swim
      const bt = c.bt || BTYPE.launch; AIR.c = null; PL.air = null; PL.mode = 'foot'; document.body.classList.remove('fly'); document.body.classList.add('foot'); c.thr = 0; c.vx = c.vz = 0;
      PL.x = c.x + Math.cos(c.yaw) * (bt.hw + 1.3); PL.z = c.z - Math.sin(c.yaw) * (bt.hw + 1.3); PL.y = SEA + .4; PL.vx = PL.vz = PL.vy = 0; PL.h = c.yaw; camDistT = 5.5; splashAt(PL.x, PL.z, 1.4);
      flash('Paani mein kood gaye!', 'Tair kar kinare jao · kashti ke paas GAARI = wapas', 2400); return; }
    const L = d ? d.land : sh || DOCK_K.land;""")
# PHANS GAYE
rep('<h2>Kahani: Faraz ka Karachi</h2>','<h2 style="display:flex;align-items:center;gap:8px">Kahani: Faraz ka Karachi<button class="tog" id="mStuck" type="button" style="margin-left:auto;font-size:13px;padding:6px 12px;border-color:#ff8a4a">PHANS GAYE?</button></h2>')
rep("$('mClose').addEventListener('click', () => $('mlist').classList.remove('on'));","$('mClose').addEventListener('click', () => $('mlist').classList.remove('on'));\n$('mStuck').addEventListener('click', () => { $('mlist').classList.remove('on'); unstuck(); });   // 4.2.1: anti-stuck")
open(f,'w').write(s); print('patched', f)
