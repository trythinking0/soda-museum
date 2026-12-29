import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
async function decode() {
  const raw = Uint8Array.from(
    atob(document.getElementById("payload").textContent.trim()),
    (c) => c.charCodeAt(0),
  );
  const bytes = await new Response(
    new Blob([raw]).stream().pipeThrough(new DecompressionStream("gzip")),
  ).arrayBuffer();
  const length = new DataView(bytes).getUint32(0, true);
  const items = JSON.parse(
    new TextDecoder().decode(new Uint8Array(bytes, 4, length)),
  );
  const array = ([offset, n], Type = Float32Array) =>
    new Type(bytes, 4 + length + offset, n);
  return items.map((o) => {
    const g = new T.BufferGeometry();
    for (const key of ["position", "normal", "uv"])
      if (o[key])
        g.setAttribute(
          key,
          new T.BufferAttribute(array(o[key]), key === "uv" ? 2 : 3),
        );
    g.setIndex(new T.BufferAttribute(array(o.index, Uint32Array), 1));
    return { geo: g, kind: o.kind, instances: o.matrices && array(o.matrices) };
  });
}
function room(renderer) {
  const stage = new T.Scene();
  stage.background = new T.Color(0.095, 0.106, 0.12);
  const board = new T.PlaneGeometry(1, 1);
  function card(x, y, z, w, h, p, c = 0xffffff) {
    const m = new T.MeshBasicMaterial({
      color: new T.Color(c).multiplyScalar(p),
      side: T.DoubleSide,
    });
    const o = new T.Mesh(board, m);
    o.position.set(x, y, z);
    o.scale.set(w, h, 1);
    o.lookAt(0, 0, 0);
    stage.add(o);
  }
  card(-4, 1.3, 3.8, 2.1, 7.8, 3.7, 0xfff6eb);
  card(-4, 0, 1.1, 0.48, 6.1, 3.2);
  card(4, 0.3, 2.6, 1.35, 7.5, 2.8, 0xffefd6);
  card(3.6, 0.6, -1.7, 0.75, 7.2, 5.3, 0xe3f6ff);
  card(-3.5, 1.2, -2.8, 1.55, 6.8, 4.6, 0xe7f4ff);
  card(1, 5, 0, 5.7, 3.8, 2.9);
  card(-1.3, -4.5, 0.4, 4.7, 3.1, 1.75);
  card(0, -2.7, -4, 4, 1.9, 1.48);
  card(0, 0.3, -5, 2.5, 5, 0.75);
  card(-1.6, 2.5, 3.6, 0.6, 0.75, 11);
  const gen = new T.PMREMGenerator(renderer);
  const env = gen.fromScene(stage, 0.018, 0.1, 40, { size: 256 });
  gen.dispose();
  board.dispose();
  stage.children.forEach((o) => o.material.dispose());
  return env.texture;
}
function grain(radial) {
  let seed = 28764;
  const rand = () =>
    (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const n = 512,
    data = new Uint8Array(n * n);
  for (let i = 0; i < n; ++i)
    for (let j = 0; j < n; ++j) {
      const ring = radial
        ? Math.sin(2.62 * Math.hypot(i - 256, j - 256))
        : Math.sin(i * 2.35);
      data[i * n + j] = Math.round(128 + ring * 26 + (rand() - 0.5) * 122);
    }
  const tex = new T.DataTexture(data, n, n, T.RedFormat);
  tex.magFilter = T.LinearFilter;
  tex.minFilter = T.LinearMipMapLinearFilter;
  tex.generateMipmaps = true;
  tex.wrapS = tex.wrapT = T.RepeatWrapping;
  if (!radial) tex.repeat.set(3, 3);
  tex.needsUpdate = true;
  return tex;
}
function softShadow(scene) {
  const cnv = document.createElement("canvas");
  cnv.width = cnv.height = 256;
  const ctx = cnv.getContext("2d"),
    g = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
  for (const [x, a] of [
    [0, 0.88],
    [0.25, 0.78],
    [0.34, 0.53],
    [0.395, 0.25],
    [0.52, 0.11],
    [0.73, 0.038],
    [1, 0],
  ])
    g.addColorStop(x, "rgba(19,15,12," + a + ")");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 256, 256);
  const obj = new T.Mesh(
    new T.PlaneGeometry(142, 142),
    new T.MeshBasicMaterial({
      map: new T.CanvasTexture(cnv),
      transparent: true,
      depthWrite: false,
      toneMapped: false,
    }),
  );
  obj.rotation.x = -Math.PI * 0.5;
  obj.position.y = -73.035;
  scene.add(obj);
  return obj;
}
async function start() {
  const canvas = document.getElementById("view"),
    ui = window.ui;
  const file = decode(),
    keyArt = new T.TextureLoader().loadAsync(
      "data:image/png;base64," +
        document.getElementById("print").textContent.trim(),
    );
  const renderer = new T.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true,
    powerPreference: "high-performance",
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.94;
  renderer.outputColorSpace = T.SRGBColorSpace;
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(17, 1, 2.5, 2200);
  scene.environment = room(renderer);
  const lights = [];
  function area(pos, c, p) {
    const light = new T.DirectionalLight(c, p);
    light.position.set(...pos);
    scene.add(light);
    lights.push(light);
  }
  area([-3, 6, 4], 0xfff4e3, 1.42);
  area([3, -1.3, 5], 0xfff9ee, 0.7);
  area([3, 3, -4], 0xd4eaff, 2.42);
  scene.add(new T.HemisphereLight(0xfffaf3, 0xd7e2ee, 0.39));
  const [shapes, map] = await Promise.all([file, keyArt]);
  map.colorSpace = T.SRGBColorSpace;
  map.wrapS = T.RepeatWrapping;
  const anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  map.anisotropy = anisotropy;
  const mat = {
    ink: new T.MeshPhysicalMaterial({
      map,
      metalness: 0.45,
      roughness: 0.28,
      clearcoat: 0.35,
      clearcoatRoughness: 0.2,
      bumpMap: grain(false),
      bumpScale: 0.013,
    }),
    text: new T.MeshStandardMaterial({
      color: 0xfffef6,
      roughness: 0.32,
      metalness: 0.105,
      polygonOffset: true,
      polygonOffsetFactor: -0.7,
      polygonOffsetUnits: -1,
    }),
    metal: new T.MeshStandardMaterial({
      color: 0xe6e9ea,
      metalness: 0.92,
      roughness: 0.22,
      bumpMap: grain(true),
      bumpScale: 0.018,
    }),
    score: new T.MeshStandardMaterial({
      color: 0x626664,
      metalness: 0.92,
      roughness: 0.32,
    }),
    drop: new T.MeshPhysicalMaterial({
      color: 0xffffff,
      transmission: 0.95,
      ior: 1.333,
      roughness: 0.03,
      metalness: 0,
      thickness: 0.5,
      specularIntensity: 1,
      envMapIntensity: 1.35,
    }),
  };
  mat.mist = mat.drop;
  const layers = [];
  for (const { geo, kind, instances } of shapes) {
    let part;
    if (instances) {
      part = new T.InstancedMesh(geo, mat[kind], instances.length / 16);
      part.instanceMatrix.array.set(instances);
      part.instanceMatrix.needsUpdate = true;
      part.frustumCulled = false;
      part.userData.capacity = part.count;
      layers.push(part);
    } else part = new T.Mesh(geo, mat[kind]);
    part.name = kind;
    scene.add(part);
  }
  const choices = [...document.querySelectorAll("[data-brand]")];
  let activeBrand = "print";
  const lettering = scene.getObjectByName("text");
  let selection = 0;
  for (const button of choices)
    button.onclick = async () => {
      const brand = button.dataset.brand;
      const token = ++selection;
      if (brand === activeBrand) return;
      // Release the previous 8K allocation rather than retaining three GPU mip chains.
      const next = await new T.TextureLoader().loadAsync(
        "data:image/png;base64," +
          document.getElementById(brand).textContent.trim(),
      );
      if (token !== selection) {
        next.dispose();
        return;
      }
      activeBrand = brand;
      mat.ink.map.dispose();
      next.colorSpace = T.SRGBColorSpace;
      next.wrapS = T.RepeatWrapping;
      next.anisotropy = anisotropy;
      mat.ink.map = next;
      lettering.visible = brand === "print";
      canvas.setAttribute(
        "aria-label",
        "Interactive " +
          button.textContent +
          " can. Drag to rotate and pinch or scroll to zoom.",
      );
      for (const choice of choices)
        choice.setAttribute("aria-pressed", String(choice === button));
      if (!reduce)
        canvas.animate(
          [
            { opacity: 0.55, transform: "scale(.97)" },
            { opacity: 1, transform: "scale(1)" },
          ],
          { duration: 320, easing: "ease-out" },
        );
      dirty = true;
    };
  const shadow = softShadow(scene);
  const orbit = new OrbitControls(camera, canvas);
  orbit.enableDamping = true;
  orbit.dampingFactor = 0.05;
  orbit.enablePan = false;
  orbit.minPolarAngle = 0.001;
  orbit.maxPolarAngle = Math.PI - 0.001;
  orbit.maxDistance = 1220;
  orbit.zoomSpeed = 1.45;
  orbit.rotateSpeed = 0.55;
  const V = T.Vector3,
    pi = Math.PI,
    clamp = T.MathUtils.clamp;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const poses = {
    front: [0.0576, 0, 620, -0.65],
    back: [0.073, pi, 620, -0.65],
    top: [1.065, 0.16, 326, 48],
    base: [-1.1, -0.15, 327, -48],
  };
  let spinning = false,
    speed = 1,
    mood = 0,
    wantMood = 0,
    density = 1,
    wantDensity = 1,
    flight = null,
    dirty = true,
    quality = 1;
  let previous = 0,
    frames = 0,
    lastFPS = 0,
    activeFrames = 0,
    activeTime = 0;
  function setPose(e, a, r, h) {
    orbit.target.set(0, h, 0);
    camera.position.setFromSphericalCoords(r, pi / 2 - e, a).add(orbit.target);
    camera.lookAt(orbit.target);
    dirty = true;
  }
  function resize() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    if (!w || !h) return;
    const available = Math.max(
      0.56,
      Math.min(0.73, 1 - (w <= 780 ? 240 : 202) / h),
    );
    const fit = Math.max(146 / available, (86 * h) / w);
    camera.aspect = w / h;
    camera.fov = (360 / pi) * Math.atan(fit / (2 * 620));
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * quality);
    renderer.setSize(w, h, false);
    renderer.transmissionResolutionScale = Math.min(
      1,
      1.14 / renderer.getPixelRatio(),
    );
    dirty = true;
  }
  function clearMomentum() {
    const pos = camera.position.clone();
    orbit.enableDamping = false;
    orbit.update();
    orbit.enableDamping = true;
    camera.position.copy(pos);
    camera.lookAt(orbit.target);
  }
  function stop() {
    flight = null;
    if (spinning) {
      spinning = false;
      ui.spin(false);
    }
    ui.angle("");
    dirty = true;
  }
  function jump(key) {
    stop();
    clearMomentum();
    const [e, a, r, h] = poses[key],
      a0 = orbit.getAzimuthalAngle(),
      d = a - a0;
    flight = {
      start: performance.now(),
      from: [
        pi / 2 - orbit.getPolarAngle(),
        a0,
        orbit.getDistance(),
        orbit.target.y,
      ],
      to: [e, a0 + Math.atan2(Math.sin(d), Math.cos(d)), r, h],
    };
    ui.angle(key);
  }
  window.studio = {
    angle: jump,
    reset: () => jump("front"),
    spin(v) {
      flight = null;
      spinning = v;
      ui.spin(v);
      if (v) ui.angle("");
      dirty = true;
    },
    speed(v) {
      speed = +v;
    },
    density(v) {
      wantDensity = clamp(+v, 0, 1);
      dirty = true;
    },
    theme(v) {
      wantMood = v ? 1 : 0;
      dirty = true;
    },
  };
  orbit.addEventListener("start", stop);
  orbit.addEventListener("change", () => (dirty = true));
  canvas.addEventListener("dblclick", window.studio.reset);
  canvas.addEventListener(
    "wheel",
    (e) => {
      if (
        !e.ctrlKey &&
        Math.abs(e.deltaX) > Math.abs(e.deltaY) * 0.75 &&
        Math.abs(e.deltaX) > 0
      ) {
        e.preventDefault();
        e.stopImmediatePropagation();
        stop();
        orbit._rotateLeft(e.deltaX * 0.004);
        orbit._rotateUp(e.deltaY * 0.003);
      }
    },
    { capture: true, passive: false },
  );
  addEventListener("keydown", (e) => {
    if (
      e.target.matches("input,textarea,select") ||
      e.metaKey ||
      e.altKey ||
      e.ctrlKey
    )
      return;
    const k = e.key;
    if (k === "Home" || k === "0") {
      e.preventDefault();
      jump("front");
      return;
    }
    if (!k.startsWith("Arrow")) return;
    e.preventDefault();
    stop();
    if (k === "ArrowLeft" || k === "ArrowRight")
      orbit._rotateLeft(k === "ArrowLeft" ? 0.22 : -0.22);
    else orbit._rotateUp(k === "ArrowUp" ? 0.165 : -0.165);
  });
  const dir = new V();
  function safeDistance() {
    dir.copy(camera.position).sub(orbit.target);
    const r = dir.length();
    dir.normalize();
    const min =
      31.2 * Math.hypot(dir.x, dir.z) +
      73 * Math.abs(dir.y) -
      orbit.target.y * dir.y +
      6;
    orbit.minDistance = min;
    if (r < min) {
      camera.position.copy(orbit.target).addScaledVector(dir, min);
      dirty = true;
    }
    shadow.material.opacity =
      T.MathUtils.smoothstep(camera.position.y, -70, 0) * (1 - 0.3 * mood);
    shadow.visible = shadow.material.opacity > 0.001;
  }
  function frame(now) {
    requestAnimationFrame(frame);
    const dt = previous ? Math.min((now - previous) / 1000, 0.065) : 0.01667;
    previous = now;
    let moving = false;
    if (flight) {
      const f = clamp((now - flight.start) / (reduce ? 1 : 760), 0, 1),
        t = f * f * f * (10 + f * (-15 + 6 * f));
      const values = flight.from.map((v, i) =>
        T.MathUtils.lerp(v, flight.to[i], t),
      );
      values[2] +=
        Math.sin(f * pi) *
        Math.max(0, 245 - Math.min(flight.from[2], flight.to[2]));
      setPose(...values);
      if (f >= 1) flight = null;
      moving = true;
    } else {
      orbit.autoRotate = spinning;
      orbit.autoRotateSpeed = speed * 1.65;
      moving = orbit.update(dt) || spinning;
    }
    const ease = reduce ? 1 : 1 - Math.exp(-dt * 13);
    if (wantMood !== mood) {
      mood += (wantMood - mood) * ease;
      if (Math.abs(mood - wantMood) < 0.002) mood = wantMood;
      scene.environmentIntensity = 1 - 0.48 * mood;
      lights[0].intensity = 1.42 - 0.56 * mood;
      lights[1].intensity = 0.7 - 0.49 * mood;
      lights[2].intensity = 2.42 + mood;
      renderer.toneMappingExposure = 0.94 - 0.11 * mood;
      dirty = true;
    }
    if (density !== wantDensity) {
      density += (wantDensity - density) * ease;
      if (Math.abs(density - wantDensity) < 0.001) density = wantDensity;
      for (const o of layers) {
        o.count = Math.round(o.userData.capacity * density);
        o.visible = o.count > 0;
      }
      dirty = true;
    }
    if (moving || dirty) {
      safeDistance();
      renderer.render(scene, camera);
      dirty = false;
      if (moving && frames > 0) {
        activeFrames++;
        activeTime += dt;
      }
    }
    frames++;
    if (now - lastFPS > 740) {
      const actual = (1000 * frames) / (now - lastFPS);
      ui.fps(Math.round(activeFrames > 8 ? activeFrames / activeTime : actual));
      if (
        activeTime > 0.52 &&
        activeFrames / activeTime < 49 &&
        quality > 0.69
      ) {
        quality = Math.max(0.68, quality - 0.12);
        resize();
      }
      lastFPS = now;
      frames = 0;
      activeTime = 0;
      activeFrames = 0;
    }
  }
  setPose(...poses.front);
  resize();
  safeDistance();
  orbit.update();
  addEventListener("resize", resize);
  renderer.render(scene, camera);
  ui.ready();
  lastFPS = performance.now();
  requestAnimationFrame(frame);
}
start().catch((e) => {
  console.error(e);
  window.ui.error(
    "This viewer needs WebGL 2. Open it in a current version of Safari or Chrome.",
  );
});
