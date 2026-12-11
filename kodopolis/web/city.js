// Kodopolis – miasto z kodu. Każde repozytorium to dzielnica, każdy plik to budynek:
// wysokość = liczba linii, kolor = jak często plik się zmieniał. Dane i ustawienia przychodzą
// z aplikacji (Python) przez /api/state i /api/city na 127.0.0.1.
import * as THREE from "./vendor/three.module.min.js";

// ---------- style ----------

const STYLES = {
  noc: {
    sky: 0x070708, fog: 0x0a0a0c, ground: 0x0b0b0d, slab: 0x141418, edge: 0xff2a3d, grid: 0x222228,
    heat: ["#5a5a66", "#7a4a55", "#c22a3c", "#ff2a3d", "#ff9a8a"], window: "#ffcf9a", label: "#f5f5f6",
    accent: "#ff2a3d", ambient: 0.55, hemi: [0x30303a, 0x050506],
  },
  neon: {
    sky: 0x05060f, fog: 0x070a18, ground: 0x070a14, slab: 0x0c1226, edge: 0x00e5ff, grid: 0x111a33,
    heat: ["#34407a", "#3f5cc8", "#8a4cff", "#ff3cac", "#ffe066"], window: "#9fe8ff", label: "#e8f6ff",
    accent: "#00e5ff", ambient: 0.6, hemi: [0x2a3a7a, 0x05060f],
  },
  mono: {
    sky: 0x0b0b0c, fog: 0x0e0e10, ground: 0x0e0e10, slab: 0x151518, edge: 0x8a8a92, grid: 0x1c1c20,
    heat: ["#4a4a52", "#6a6a74", "#8e8e98", "#c2c2ca", "#ffffff"], window: "#fff6e0", label: "#f5f5f6",
    accent: "#f5f5f6", ambient: 0.6, hemi: [0x3a3a40, 0x050505],
  },
};
// ---------- teksty (język z ustawień aplikacji: settings.language, domyślnie angielski) ----------

const TEXTS = {
  en: {
    loading: "Loading the city…",
    chooseUser: "Choose a GitHub user in the menu.",
    districtSub: (files, lines) => `${files} files · ${lines} lines`,
    subtitle: (repos, files, lines) => `${repos} repositories · ${files} files · ${lines} lines of code`,
    rarely: "rarely changed",
    often: "often",
    locale: "en-US",
  },
  pl: {
    loading: "Ładowanie miasta…",
    chooseUser: "Wybierz użytkownika GitHub w menu.",
    districtSub: (files, lines) => `${files} plików · ${lines} linii`,
    subtitle: (repos, files, lines) => `${repos} repozytoriów · ${files} plików · ${lines} linii kodu`,
    rarely: "rzadko zmieniane",
    often: "często",
    locale: "pl-PL",
  },
};
const tr = () => TEXTS[settings.language] || TEXTS.en;

function applyLanguage() {
  const T = tr();
  document.documentElement.lang = settings.language === "pl" ? "pl" : "en";
  document.getElementById("legendRarely").textContent = T.rarely;
  document.getElementById("legendOften").textContent = T.often;
}

const SPEED = { stop: 0, slow: 0.018, normal: 0.04, fast: 0.09 };
const HEIGHT = { low: 0.6, normal: 1, high: 1.6 };

// ---------- scena ----------

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "low-power" });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.prepend(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.5, 4000);
const hemi = new THREE.HemisphereLight(0x30303a, 0x050506, 1.2);
const sun = new THREE.DirectionalLight(0xffffff, 1.4);
sun.position.set(-60, 120, 40);
const fill = new THREE.DirectionalLight(0xff4455, 0.35);
fill.position.set(80, 40, -60);
scene.add(hemi, sun, fill);

let city = null, style = STYLES.noc, settings = {}, cityGroup = null, buildingsMesh = null;
let beacons = [], riseStart = 0, version = 0, radius = 60, angle = 0.6;
const hud = document.getElementById("hud"), empty = document.getElementById("empty");

window.addEventListener("resize", () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------- tekstury ----------

/** Fasada (map, tonowana kolorem budynku) i świecące okna (emissiveMap) z tym samym rozkładem. */
function facadeTextures(windowColor) {
  const make = () => { const c = document.createElement("canvas"); c.width = 64; c.height = 128; return c; };
  const facade = make(), glow = make();
  const f = facade.getContext("2d"), g = glow.getContext("2d");
  f.fillStyle = "#b9b9c2"; f.fillRect(0, 0, 64, 128);
  g.fillStyle = "#000"; g.fillRect(0, 0, 64, 128);
  for (let y = 6; y < 128; y += 10) {
    for (let x = 6; x < 64; x += 12) {
      const lit = Math.random() < 0.3;
      f.fillStyle = lit ? "#d8d8de" : "#3a3a42";
      f.fillRect(x, y, 6, 5);
      if (lit) { g.fillStyle = windowColor; g.globalAlpha = 0.35 + Math.random() * 0.5; g.fillRect(x, y, 6, 5); g.globalAlpha = 1; }
    }
  }
  return [facade, glow].map((c) => {
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.magFilter = THREE.NearestFilter;
    return t;
  });
}

function heatColor(h) {
  const stops = style.heat.map((s) => new THREE.Color(s));
  const p = Math.min(0.9999, Math.max(0, h)) * (stops.length - 1);
  const i = Math.floor(p);
  return stops[i].clone().lerp(stops[i + 1], p - i);
}

function label(text, sub) {
  const c = document.createElement("canvas");
  const g = c.getContext("2d");
  const font = '700 64px "Space Grotesk", system-ui, sans-serif';
  const small = '500 26px "JetBrains Mono", ui-monospace, monospace';
  g.font = font;
  const tw = g.measureText(text).width;
  g.font = small;
  const sw = g.measureText(sub.toUpperCase()).width;
  const w = Math.ceil(Math.max(tw + 40, sw) + 48);
  c.width = w; c.height = 150;
  g.fillStyle = "rgba(7,7,8,0.72)";
  g.beginPath(); g.roundRect(0, 0, w, 150, 22); g.fill();
  g.strokeStyle = style.accent; g.globalAlpha = 0.65; g.lineWidth = 3;
  g.beginPath(); g.roundRect(1.5, 1.5, w - 3, 147, 21); g.stroke(); g.globalAlpha = 1;
  g.font = font; g.fillStyle = style.label; g.fillText(text, 24, 76);
  g.fillStyle = style.accent; g.fillText(".", 24 + tw, 76);
  g.font = small; g.fillStyle = "#8a8a94"; g.fillText(sub.toUpperCase(), 26, 122);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false }));
  const height = 1.5;
  sprite.scale.set(height * w / 150, height, 1);
  sprite.center.set(0.5, 0);
  return sprite;
}

// ---------- budowanie miasta ----------

/** Wysokość względem największego pliku w mieście – każde miasto ma ładną panoramę. */
function buildingHeight(lines) {
  const scale = HEIGHT[settings.height] || 1;
  const top = Math.max(1, city.maxLines);
  return (0.4 + 15 * Math.sqrt(lines / top)) * scale;
}

function buildCity() {
  if (cityGroup) {
    scene.remove(cityGroup);
    cityGroup.traverse((o) => { o.geometry?.dispose(); if (o.material) [].concat(o.material).forEach((m) => { m.map?.dispose(); m.dispose(); }); });
  }
  cityGroup = new THREE.Group();
  beacons = [];
  scene.add(cityGroup);
  scene.background = new THREE.Color(style.sky);
  scene.fog = new THREE.FogExp2(style.fog, 0.0045);
  hemi.color.setHex(style.hemi[0]);
  hemi.groundColor.setHex(style.hemi[1]);
  fill.color.set(style.accent);

  const size = Math.max(city.size, 20);
  radius = size * 0.74 + 20;
  scene.fog.density = 1.15 / (radius * 2.4);

  const ground = new THREE.Mesh(new THREE.PlaneGeometry(size * 6, size * 6), new THREE.MeshLambertMaterial({ color: style.ground }));
  ground.rotation.x = -Math.PI / 2;
  cityGroup.add(ground);
  const grid = new THREE.GridHelper(size * 6, Math.round(size * 6 / 4), style.grid, style.grid);
  grid.position.y = 0.01;
  cityGroup.add(grid);

  const all = city.districts.flatMap((d) => d.buildings.map((b) => [d, b]));
  const box = new THREE.BoxGeometry(city.footprint, 1, city.footprint);
  box.translate(0, 0.5, 0);
  // Dach bez okien: tekstura tylko na ścianach (UV dachu ściągnięte do ciemnego piksela).
  const uv = box.attributes.uv;
  for (let face = 0; face < 6; face++) {
    if (face === 2 || face === 3) for (let v = 0; v < 4; v++) uv.setXY(face * 4 + v, 0.02, 0.98);
  }
  const [facade, glow] = facadeTextures(style.window);
  const material = new THREE.MeshLambertMaterial({ map: facade, emissiveMap: glow, emissive: 0xffffff, emissiveIntensity: 0.9 });
  material.onBeforeCompile = (shader) => {
    // Powtórzenie okien zgodne z wysokością budynku (atrybut na instancję).
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nattribute float floors;")
      .replace("#include <uv_vertex>", "#include <uv_vertex>\n#ifdef USE_MAP\nvMapUv.y *= floors;\n#endif\n#ifdef USE_EMISSIVEMAP\nvEmissiveMapUv.y *= floors;\n#endif");
  };
  buildingsMesh = new THREE.InstancedMesh(box, material, Math.max(1, all.length));
  const floors = new Float32Array(Math.max(1, all.length));
  const m = new THREE.Matrix4();
  all.forEach(([d, b], i) => {
    const h = buildingHeight(b.lines);
    m.makeScale(1, h, 1).setPosition(d.x + b.x, 0.25, d.z + b.z);
    buildingsMesh.setMatrixAt(i, m);
    buildingsMesh.setColorAt(i, heatColor(b.heat));
    floors[i] = Math.max(0.15, h / 6);
    b._h = h; b._x = d.x + b.x; b._z = d.z + b.z; b._delay = Math.random() * 1.6 + Math.hypot(b._x, b._z) / (size * 1.2);
  });
  box.setAttribute("floors", new THREE.InstancedBufferAttribute(floors, 1));
  buildingsMesh.instanceColor.needsUpdate = true;
  cityGroup.add(buildingsMesh);
  buildingsMesh.userData.all = all;

  // Dzielnice: płyta, obrys w kolorze akcentu i nazwa.
  const edgeMat = new THREE.LineBasicMaterial({ color: style.edge, transparent: true, opacity: 0.55 });
  for (const d of city.districts) {
    const slab = new THREE.Mesh(new THREE.BoxGeometry(d.width, 0.25, d.depth), new THREE.MeshLambertMaterial({ color: style.slab }));
    slab.position.set(d.x + d.width / 2, 0.125, d.z + d.depth / 2);
    cityGroup.add(slab);
    const edge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(d.width, d.depth)), edgeMat);
    edge.rotation.x = -Math.PI / 2;
    edge.position.set(d.x + d.width / 2, 0.27, d.z + d.depth / 2);
    cityGroup.add(edge);
    if (settings.show_labels !== false) {
      const sub = tr().districtSub(d.buildings.length, d.lines.toLocaleString(tr().locale));
      const l = label(d.name, sub);
      const tallest = Math.max(...d.buildings.map((b) => b._h));
      l.position.set(d.x + d.width / 2, tallest + 0.9, d.z + d.depth / 2);
      cityGroup.add(l);
    }
  }

  // Sygnalizatory nad najczęściej zmienianymi plikami (pulsują).
  const hot = all.filter(([, b]) => b.heat > 0.82).sort((a, b) => b[1].heat - a[1].heat).slice(0, 24);
  const beaconGeo = new THREE.SphereGeometry(0.22, 10, 8);
  for (const [, b] of hot) {
    const s = new THREE.Mesh(beaconGeo, new THREE.MeshBasicMaterial({ color: style.accent, transparent: true }));
    s.position.set(b._x, b._h + 0.75, b._z);
    s.userData.phase = Math.random() * Math.PI * 2;
    s.userData.b = b;
    cityGroup.add(s);
    beacons.push(s);
  }
  riseStart = performance.now();
  updateHud();
}

// ---------- napisy ----------

function updateHud(status) {
  const hasUser = !!settings.user;
  const T = tr();
  applyLanguage();
  empty.classList.toggle("hidden", !!city);
  if (!city) {
    document.getElementById("emptyText").textContent = status?.busy ? status.text
      : status?.error || (hasUser ? T.loading : T.chooseUser);
  }
  hud.classList.toggle("hidden", !city);
  if (!city) return;
  document.getElementById("kicker").textContent = status?.busy ? status.text : `Kodopolis · ${city.generated || ""}`;
  document.getElementById("title").innerHTML = `@${city.user}<b>.</b>`;
  document.getElementById("subtitle").textContent =
    T.subtitle(city.districts.length, city.totalFiles, city.totalLines.toLocaleString(T.locale));
  document.getElementById("legendBar").style.background = `linear-gradient(90deg, ${style.heat.join(",")})`;
}

// ---------- dane z aplikacji ----------

let cityId = "";

async function poll() {
  try {
    const state = await (await fetch("/api/state", { cache: "no-store" })).json();
    if (state.version !== version) {
      version = state.version;
      const settingsChanged = JSON.stringify(settings) !== JSON.stringify(state.settings);
      settings = state.settings;
      style = STYLES[settings.style] || STYLES.noc;
      if (state.cityId && state.cityId !== cityId) {
        city = await (await fetch("/api/city", { cache: "no-store" })).json();
        cityId = state.cityId;
        buildCity();
      } else if (settingsChanged && city) {
        buildCity();
      }
      updateHud(state.status);
    }
  } catch (e) {
    // aplikacja się zamyka albo jeszcze startuje – spróbujemy za chwilę
  }
  setTimeout(poll, 1000);
}

// ---------- animacja ----------

let last = 0;
const tmp = new THREE.Matrix4();

function frame(now) {
  requestAnimationFrame(frame);
  const fps = settings.fps || 30;
  if (now - last < 1000 / fps - 2 || document.hidden) return;
  const dt = Math.min(0.1, (now - last) / 1000);
  last = now;

  angle += dt * (SPEED[settings.speed] ?? SPEED.slow);
  const t = now / 1000;
  const elevation = 0.3 + Math.sin(t * 0.05) * 0.07;
  camera.position.set(Math.cos(angle) * radius, radius * elevation + 6, Math.sin(angle) * radius);
  camera.lookAt(0, 3, 0);

  if (buildingsMesh && city) {
    const elapsed = (now - riseStart) / 1000;
    if (elapsed < 4.5) {
      // Budynki „wyrastają” po kolei od środka miasta.
      buildingsMesh.userData.all.forEach(([, b], i) => {
        const k = Math.min(1, Math.max(0, (elapsed - b._delay * 0.9) / 0.9));
        const e = 1 - Math.pow(1 - k, 3);
        tmp.makeScale(1, Math.max(0.001, b._h * e), 1).setPosition(b._x, 0.25, b._z);
        buildingsMesh.setMatrixAt(i, tmp);
      });
      buildingsMesh.instanceMatrix.needsUpdate = true;
    }
    for (const s of beacons) {
      const ready = elapsed > s.userData.b._delay + 1;
      s.visible = ready;
      const p = 0.5 + 0.5 * Math.sin(t * 2.2 + s.userData.phase);
      s.material.opacity = 0.35 + 0.65 * p;
      s.scale.setScalar(0.8 + 0.5 * p);
    }
  }
  renderer.render(scene, camera);
}

scene.background = new THREE.Color(style.sky);
poll();
requestAnimationFrame(frame);
