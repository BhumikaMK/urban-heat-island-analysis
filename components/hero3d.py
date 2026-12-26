"""Animated 3D banner: a hot built-up block that turns into a green one."""

import json

import streamlit as st

from backend.analysis import area_averages

PAGE = r"""
<!doctype html><meta charset="utf-8">
<style>
 html,body{margin:0;height:100%;overflow:hidden;font-family:Inter,system-ui,sans-serif;color:#eef4ff}
 #wrap{position:relative;height:100%;border-radius:18px;overflow:hidden;
   background:radial-gradient(circle at 70% 45%,#17304a,#070d1a 70%);transition:background 1s}
 canvas{position:absolute;inset:0;cursor:grab}
 #text{position:absolute;left:32px;top:30px;max-width:42%;pointer-events:none;text-shadow:0 2px 12px #000}
 h1{margin:0;font-size:38px;line-height:1.1}
 #sub{color:#3ee0b5;margin:10px 0 26px;font-weight:600}
 #temp{font-size:58px;font-weight:800;line-height:1}
 #what{opacity:.8;margin-top:6px}
 #btns{position:absolute;left:32px;bottom:26px;display:flex;gap:10px}
 button{border:1px solid #ffffff40;background:#ffffff12;color:#fff;border-radius:99px;padding:9px 18px;cursor:pointer;font:inherit}
 button.on{background:#fff;color:#07101f}
 #note{position:absolute;right:16px;bottom:10px;font-size:11px;opacity:.55}
 @media(max-width:700px){#text{max-width:90%;left:18px}h1{font-size:26px}#temp{font-size:36px}#btns{left:18px}#note{display:none}}
</style>
<div id="wrap">
 <div id="text">
  <h1>Urban Heat Intelligence</h1>
  <div id="sub">Bengaluru's Urban Heat Island Effect</div>
  <div id="temp"></div><div id="what"></div>
 </div>
 <div id="btns"><button id="b0">Built-up</button><button id="b1">Green</button></div>
 <div id="note">Illustration only. Temperatures are satellite surface averages. Drag to rotate.</div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const DATA = __DATA__;
const $ = id => document.getElementById(id);
let goal = 0, mix = 0, last = 0;
function show(g){
  goal = g;
  const v = g ? DATA.green : DATA.built;
  $("temp").textContent = v === null ? "-- °C" : v.toFixed(1) + " °C";
  $("temp").style.color = g ? "#5dffb0" : "#ff8a4c";
  $("what").textContent = g ? "Average of green sites" : "Average of built-up sites";
  $("b0").className = g ? "" : "on"; $("b1").className = g ? "on" : "";
}
$("b0").onclick = () => { show(0); last = performance.now() + 8000; };
$("b1").onclick = () => { show(1); last = performance.now() + 8000; };
show(0);

if (window.THREE) {
  const T = THREE, wrap = $("wrap");
  const renderer = new T.WebGLRenderer({antialias:true, alpha:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  wrap.insertBefore(renderer.domElement, wrap.firstChild);
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(35, 1, .1, 100);
  const world = new T.Group(); scene.add(world);
  scene.add(new T.HemisphereLight(0xcfe4ff, 0x1a1020, .75));
  const sun = new T.DirectionalLight(0xfff0d8, .9);
  sun.position.set(5, 9, 4); sun.castShadow = true; scene.add(sun);
  const glow = new T.PointLight(0xff5a1f, 1.6, 14); glow.position.set(0, 2.5, 0); world.add(glow);
  const mat = (c, o) => new T.MeshStandardMaterial(Object.assign({color:c, flatShading:true}, o));
  const add = (geo, m, x, y, z, parent) => {
    const me = new T.Mesh(geo, m); me.position.set(x, y, z);
    me.castShadow = me.receiveShadow = true; (parent || world).add(me); return me;
  };
  // Floating island
  const top = mat(0x5a5660);
  add(new T.CylinderGeometry(3.3, 3.3, .3, 48), top, 0, -.15, 0);
  add(new T.CylinderGeometry(3.3, 1.5, 1.5, 48), mat(0x7a4a32), 0, -1.05, 0);

  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const buildings = [], trees = [];
  const trunk = mat(0x6b4226), leaves = [0x2fbf71, 0x46d98a, 0x1f9d5c, 0x8be04e].map(c => mat(c));
  const wall = mat(0xd9cfc4, {emissive:0xff5a1f, emissiveIntensity:.3});
  const roof = mat(0xc4583a, {emissive:0xff3b0a, emissiveIntensity:.6});
  for (let x = -2.4; x <= 2.41; x += .8) for (let z = -2.4; z <= 2.41; z += .8) {
    if (Math.hypot(x, z) > 2.9) continue;
    const h = .4 + rnd() * 1.5, g = new T.Group(); g.position.set(x, 0, z); world.add(g);
    add(new T.BoxGeometry(.52, h, .52), wall, 0, h / 2, 0, g);
    add(new T.BoxGeometry(.56, .08, .56), roof, 0, h + .04, 0, g);
    // Every other plot becomes a tree in the green scene
    const park = rnd() < .62;
    buildings.push({g, park});
    const t = new T.Group(); t.position.set(x + (park ? 0 : .38), 0, z + (park ? 0 : .38)); world.add(t);
    add(new T.CylinderGeometry(.05, .09, .5, 6), trunk, 0, .25, 0, t);
    for (let i = 0; i < 4; i++)
      add(new T.IcosahedronGeometry(.2 + rnd() * .16, 0), leaves[i % 4],
          (rnd() - .5) * .28, .6 + i * .15, (rnd() - .5) * .28, t);
    trees.push({t, delay: rnd() * .5, size: park ? 1.15 : .6});
  }

  const N = 450, pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    pos[i*3] = (rnd() - .5) * 14; pos[i*3+1] = rnd() * 8 - 2; pos[i*3+2] = (rnd() - .5) * 10;
  }
  const pg = new T.BufferGeometry(); pg.setAttribute("position", new T.BufferAttribute(pos, 3));
  const pm = new T.PointsMaterial({size:.06, transparent:true, opacity:.85});
  scene.add(new T.Points(pg, pm));

  let spin = 0, drag = null;
  renderer.domElement.onpointerdown = e => drag = e.clientX;
  onpointerup = () => drag = null;
  onpointermove = e => { if (drag !== null) { spin += (e.clientX - drag) * .01; drag = e.clientX; } };

  function size(){
    const w = wrap.clientWidth, h = wrap.clientHeight, narrow = w < 700;
    renderer.setSize(w, h); cam.aspect = w / h;
    cam.position.set(0, 5.6, narrow ? 19 : 12.5); cam.lookAt(0, .2, 0);
    // Keep the island to the right of the text
    cam.setViewOffset(w, h, narrow ? 0 : -w * .2, narrow ? -h * .2 : 0, w, h);
  }
  new ResizeObserver(size).observe(wrap); size();

  const hot = new T.Color(0xffa04a), cool = new T.Color(0x7dffc0), c0 = new T.Color(0x5a5660), c1 = new T.Color(0x3f8f4f);
  const smooth = v => v * v * (3 - 2 * v), clamp = v => Math.min(1, Math.max(0, v));
  let prev = performance.now(); last = prev;
  (function frame(now){
    const dt = Math.min(.05, (now - prev) / 1000 || 0); prev = now;
    if (now - last > 5000) { show(1 - goal); last = now; }
    mix += clamp(Math.abs(goal - mix) / (dt * .6 || 1)) * Math.sign(goal - mix) * dt * .6;
    mix = clamp(mix);
    buildings.forEach(b => { if (b.park) { const s = Math.max(.001, 1 - smooth(clamp(mix * 1.6))); b.g.scale.set(s, s, s); } });
    trees.forEach((o, i) => {
      const s = Math.max(.001, smooth(clamp((mix - o.delay) * 2)) * o.size);
      o.t.scale.set(s, s, s); o.t.rotation.z = Math.sin(now / 900 + i) * .04;
    });
    top.color.copy(c0).lerp(c1, mix);
    wall.emissiveIntensity = .3 * (1 - mix); roof.emissiveIntensity = .6 * (1 - mix);
    glow.intensity = 1.6 * (1 - mix);
    pm.color.copy(hot).lerp(cool, mix);
    // Embers rise when hot, leaves drift down when green
    const v = (1 - 2 * mix) * dt * .9;
    for (let i = 0; i < N; i++) {
      let y = pos[i*3+1] + v;
      if (y > 6) y = -2; if (y < -2) y = 6;
      pos[i*3+1] = y; pos[i*3] += Math.sin(now / 700 + i) * .002;
    }
    pg.attributes.position.needsUpdate = true;
    if (drag === null) spin += dt * .18;
    world.rotation.y = spin; world.position.y = Math.sin(now / 1400) * .1;
    renderer.render(scene, cam);
    requestAnimationFrame(frame);
  })(prev);
}
</script>
"""


def build_page(df):
    """The banner's HTML, with the averages from the loaded dataset."""
    averages = {"built_up": None, "green": None} if df is None else area_averages(df)
    data = {
        name: None if value is None else round(float(value), 2)
        for name, value in (("built", averages["built_up"]), ("green", averages["green"]))
    }
    return PAGE.replace("__DATA__", json.dumps(data))


def render_hero(df):
    st.iframe(build_page(df), height=480)