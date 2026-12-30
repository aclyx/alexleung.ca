import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

import { decals, finish, finishes } from "./finishes";
import {
  balanceRibbon,
  catchRibbon,
  escapeLevels,
  escapementPhase,
  fingerTip,
  flexCamJumper,
  flexHammerSpring,
  flexLockSpring,
  flexMinuteLeaf,
  flexSelectorSpring,
  flexSettingFinger,
  hairspring,
  handLevels,
  hookRegistration,
  hourLink,
  mainspringIndices,
  mainspringRibbon,
  meshPoint,
  mountReturnLeaf,
  notchPosition,
  pivots,
  pose,
  primerClock,
  pusherDirection,
  resetStroke,
  ribbonIndices,
  springSpec,
  stopPivot,
  stopTip,
  stopTipAt,
  takeUp,
  trainLevels,
  type Clock,
} from "./mechanism";
import {
  caseGroups,
  chronographFitting,
  cutaways,
  explosion,
  hourDriveView,
  isHand,
  openingDuration,
  openingOffset,
  regulatorView,
  tracePath,
  type Fitting,
  type FittingSeat,
  type Hand,
  type Part,
  type View,
} from "./parts";

// The label anchor is the working face, even on the rear of a tilted watch.
const tracePlane: Record<string, number> = {
  escape: escapeLevels.pinionFace,
  intermediate: trainLevels.intermediate + 0.097,
  coil: 0.04,
  barrel: -0.54,
  center: trainLevels.center + 0.12,
  third: trainLevels.third + 0.15,
  fourth: trainLevels.fourth + 0.15,
  cannon: -2.23,
  motion: -2.23,
  hourWheel: -2.44,
  drive: 2.66,
  coupling: 2.66,
  runner: 2.66,
  finger: 2.36,
  transfer: 2.37,
  counter: 2.37,
  hourClutch: -2.675,
  hourRecorder: -2.7,
  ...handLevels,
};
type Callout = { tag: HTMLElement; x: number; y: number; preferred: string };

// The dot stays on the projected part. Use the measured caption width, including
// the current hand-path text, and extend the leader if adjacent parts crowd it.
function placeCallouts(active: Callout[], width: number, height: number) {
  if (!active.length) return;
  const sizes = active.map(({ tag }) => ({
    w: tag.offsetWidth + 1,
    h: tag.offsetHeight + 1,
  }));
  const placed: {
    left: number;
    top: number;
    right: number;
    bottom: number;
    side: string;
    shift: number;
    reach: number;
  }[] = [];
  const margin = 7;
  // Even a short viewport has a full-height camera and playback row.
  const controls = Math.min(64, Math.max(56, height * 0.18));
  // A later caption may need the only free side of a previous one.
  // Bound backtracking for arbitrary camera rotations and dense exploded stacks.
  let attempts = 0;
  let best: typeof placed = [];
  function arrange(i: number, avoidDots: boolean): boolean {
    if (i === active.length) return true;
    if (++attempts > 128) return false;
    const { x, y, preferred } = active[i];
    const { w, h } = sizes[i];
    const canPlace = (side: string, reach = 26): boolean => {
      const vertical = side === "up" || side === "down";
      const left = vertical
        ? Math.min(width - margin - w, Math.max(margin, x - w / 2))
        : side === "left"
          ? x - 13 - w
          : x + 13;
      const top = vertical
        ? side === "up"
          ? y - reach - h
          : y + reach
        : y - h / 2;
      const right = left + w,
        bottom = top + h;
      if (
        left < margin ||
        right > width - margin ||
        top < controls ||
        bottom > height - controls
      )
        return false;
      if (
        placed.some(
          (b) =>
            left < b.right + 4 &&
            right > b.left - 4 &&
            top < b.bottom + 4 &&
            bottom > b.top - 4
        )
      )
        return false;
      if (
        avoidDots &&
        active.some(
          (p) =>
            p.x > left - 8 &&
            p.x < right + 8 &&
            p.y > top - 8 &&
            p.y < bottom + 8
        )
      )
        return false;
      placed.push({
        left,
        top,
        right,
        bottom,
        side,
        shift: vertical ? left + w / 2 - x : 0,
        reach,
      });
      if (arrange(i + 1, avoidDots)) return true;
      if (placed.length > best.length) best = placed.slice();
      placed.pop();
      return false;
    };
    for (const direction of [preferred, "up", "down", "left", "right"]) {
      if (canPlace(direction)) return true;
    }
    for (let gap = 26 + h + 4; gap < height; gap += h + 4) {
      if (canPlace("up", gap) || canPlace("down", gap)) return true;
    }
    return false;
  }
  if (!arrange(0, true)) {
    attempts = 0;
    if (!arrange(0, false)) placed.push(...best);
  }
  active.forEach(({ tag }, i) => {
    const box = placed[i];
    if (!box) {
      tag.hidden = true;
      return;
    }
    tag.dataset.side = box.side;
    tag.style.setProperty("--shift", box.shift + "px");
    tag.style.setProperty("--reach", box.reach + "px");
  });
}
type Callbacks = {
  pick: (id: Part | null, fitting?: Fitting) => void;
  trace: (hand: Hand) => void;
  zoom: (percent: number) => void;
  progress: (percent: number | undefined) => void;
  ready: () => void;
  failure: () => void;
};
function dispose(obj: T.Object3D) {
  obj.traverse((o) => {
    if (o instanceof T.Mesh || o instanceof T.LineSegments) {
      o.geometry.dispose();
      o.material.map?.dispose();
      o.material.dispose();
    }
  });
}

// Keep one indexed mesh and deform the strip itself. Its outer end stays
// on the barrel and its inner end follows the arbor through a wind.
function mountSpring(node: T.Object3D) {
  const mesh = node.children[0];
  if (!(mesh instanceof T.Mesh)) throw Error("Missing mainspring mesh");
  const vertices = mainspringRibbon(0);
  const positions = new T.BufferAttribute(vertices, 3);
  positions.setUsage(T.DynamicDrawUsage);
  const geometry = new T.BufferGeometry();
  geometry.setAttribute("position", positions);
  geometry.setIndex(mainspringIndices());
  mesh.geometry.dispose();
  mesh.geometry = geometry;
  mesh.frustumCulled = false;
  // Color just the terminal turns. A solid disc here would extend
  // across several coils and into the arbor or drum.
  const mark = (r: number, sweep: number, color: number) => {
    const marker = new T.Mesh(
      new T.RingGeometry(
        r - 0.029,
        r + 0.029,
        24,
        1,
        Math.min(0, sweep),
        Math.abs(sweep)
      ),
      new T.MeshBasicMaterial({ color })
    );
    marker.position.z = 0.0655;
    node.add(marker);
    return marker;
  };
  const inner = mark(springSpec.inner + 0.004, 0.48, 0x45f6cc);
  const outer = mark(springSpec.outer - 0.003, -0.09, 0xff8962);
  let previous = -1;
  let lastRelease = -1;
  return (level: number, release: number) => {
    if (Math.abs(level - previous) < 1e-7 && release === lastRelease) return;
    previous = level;
    lastRelease = release;
    const xyz = mainspringRibbon(level, vertices, release);
    const lift = release * springSpec.endLift;
    inner.scale.setScalar(1 + lift / (springSpec.inner + 0.004));
    outer.scale.setScalar(1 - lift / (springSpec.outer - 0.003));
    inner.rotation.z = Math.atan2(xyz[1], xyz[0]);
    positions.needsUpdate = true;
    geometry.computeVertexNormals();
    geometry.computeBoundingSphere();
  };
}

function mountRearBlade(node: T.Object3D, flex: typeof flexSelectorSpring) {
  const strip = mountFlexingSpring(node, flex);
  const toe = mountFlexingSpring(node, flex, 1);
  return (angle: number) => {
    strip(angle);
    toe(angle);
  };
}
function mountFlexingSpring(
  node: T.Object3D,
  flex: typeof flexSelectorSpring,
  index = 0
) {
  const wire = node.children.filter((m) => !m.userData.fixed)[index];
  if (!(wire instanceof T.Mesh)) throw Error("Missing spring strip");
  const geo: T.BufferGeometry = wire.geometry;
  const positions = geo.getAttribute("position");
  const xyz = positions.array;
  if (!(positions instanceof T.BufferAttribute && xyz instanceof Float32Array))
    throw Error("Expected a float position buffer on the spring strip");
  positions.setUsage(T.DynamicDrawUsage);
  const rest = xyz.slice();
  let previous = NaN;
  return (angle: number) => {
    if (angle === previous) return;
    previous = angle;
    flex(rest, angle, xyz);
    positions.needsUpdate = true;
    geo.computeVertexNormals();
    geo.computeBoundingBox();
    geo.computeBoundingSphere();
  };
}

function mountYokeSpring(node: T.Object3D) {
  const strip = node.children[0];
  if (!(strip instanceof T.Mesh) || node.children.length !== 1)
    throw Error("Expected one continuous yoke return spring");
  const geo: T.BufferGeometry = strip.geometry;
  const positions = geo.getAttribute("position");
  const xyz = positions.array;
  if (!(positions instanceof T.BufferAttribute && xyz instanceof Float32Array))
    throw Error("Expected a float position buffer on the yoke return spring");
  positions.setUsage(T.DynamicDrawUsage);
  const bend = mountReturnLeaf(xyz.slice());
  let previousAngle = NaN,
    previousLift = NaN;
  return (angle: number, lift: number) => {
    if (angle === previousAngle && lift === previousLift) return;
    previousAngle = angle;
    previousLift = lift;
    bend(notchPosition(angle, lift), xyz);
    positions.needsUpdate = true;
    geo.computeVertexNormals();
    geo.computeBoundingBox();
    geo.computeBoundingSphere();
  };
}

function mountRibbon(node: T.Object3D, ribbon: typeof balanceRibbon) {
  const strip = node.children.find(
    (o) => o instanceof T.Mesh && o.material.name === "steel"
  );
  if (!(strip instanceof T.Mesh)) throw Error(`Missing spring in ${node.name}`);
  const vertices = ribbon(node.rotation.z);
  const positions = new T.BufferAttribute(vertices, 3).setUsage(
    T.DynamicDrawUsage
  );
  const geo = new T.BufferGeometry();
  geo.setAttribute("position", positions);
  const indices = ribbonIndices(vertices.length / 12 - 1);
  // The fixed arc already closes this end of the catch ribbon.
  if (ribbon === catchRibbon) indices.splice(-12, 6);
  geo.setIndex(indices);
  strip.geometry.dispose();
  strip.geometry = geo;
  strip.frustumCulled = false;
  let previous = NaN;
  return (angle: number) => {
    if (previous === angle) return;
    previous = angle;
    ribbon(angle, vertices);
    positions.needsUpdate = true;
    geo.computeVertexNormals();
    geo.computeBoundingSphere();
  };
}

export function mount(canvas: HTMLCanvasElement, events: Callbacks) {
  const renderer = new T.WebGLRenderer({
    canvas,
    alpha: true,
    antialias: true,
    powerPreference: "low-power",
  });

  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.8));
  let shadowDirty = true;
  const target = new T.WebGLRenderTarget(768, 768);
  target.depthTexture = new T.DepthTexture(768, 768);
  const depthCamera = new T.OrthographicCamera(-16, 16, 16, -16, 0, 80);
  depthCamera.position.z = 40;
  const depthMaterial = new T.MeshBasicMaterial();
  // Capture the loose bridge once in its own coordinates. The normal
  // shadow pass sees the opposite face and is off when parts separate.
  const underside = new T.WebGLRenderTarget(1024, 1024);
  underside.depthTexture = new T.DepthTexture(1024, 1024);
  function captureUnderside(bridge: T.Object3D) {
    const camera = new T.OrthographicCamera(-14, 14, 14, -14, 0, 5);
    camera.position.z = -1;
    camera.lookAt(0, 0, 0);
    const deck = new T.Group();
    for (const mesh of bridge.children) {
      if (mesh instanceof T.Mesh && !mesh.userData.fixed)
        deck.add(new T.Mesh(mesh.geometry, depthMaterial));
    }
    renderer.setRenderTarget(underside);
    renderer.render(deck, camera);
    renderer.setRenderTarget(null);
  }
  const scene = new T.Scene();
  const watch = new T.Group();
  scene.add(watch);
  // The six arbors are real mesh geometry. Only the scales are drawn here.
  const scales = new T.Group();
  watch.add(scales);
  const scalesSpec: readonly [readonly [number, number], number, number][] = [
    [pivots.center, 14.82, 60],
    [pivots.fourth, 4.36, 60],
    [pivots.counter, 4.36, 30],
    [pivots.hourRecorder, 4.36, 12],
  ];
  for (const [axis, radius, count] of scalesSpec) {
    const lines = [];
    for (let i = 0; i < count; i++) {
      const a = (2 * Math.PI * i) / count;
      for (const r of [
        radius,
        radius - (i % (count === 12 ? 3 : 5) ? 0.2 : 0.48),
      ])
        lines.push(axis[0] + Math.cos(a) * r, axis[1] + Math.sin(a) * r, 3.94);
    }
    const geometry = new T.BufferGeometry();
    geometry.setAttribute("position", new T.Float32BufferAttribute(lines, 3));
    const ticks = new T.LineSegments(
      geometry,
      new T.LineBasicMaterial({ color: 0x8792a1 })
    );
    ticks.layers.set(1);
    ticks.userData.hour = axis === pivots.hourRecorder;
    scales.add(ticks);
  }
  const camera = new T.OrthographicCamera(-20, 20, 20, -20, 0.1, 470);
  camera.layers.enable(1);
  camera.position.set(0, 0, 210);
  // Fit from evidence/perspective.py and the .004 rear photograph. OrbitControls
  // continues to own the target and zoom. The derived lens also projects
  // labels and provides the picking ray, including after a drag or resize.
  const macroLens = new T.PerspectiveCamera();
  macroLens.layers.enable(1);
  const macroZoom = 1.440266;
  const macroAxis = new T.Vector3(-0.3881, -0.096544, 0.916547);
  let activeCamera: T.Camera = camera;
  function lens(v: View) {
    if (v.angle !== "Macro" || !framed(v)) return camera;
    const distance = 114.727;
    const aspect = camera.right / camera.top;
    macroLens.aspect = aspect;
    macroLens.fov = T.MathUtils.radToDeg(2 * Math.atan(camera.top / distance));
    macroLens.zoom = camera.zoom;
    macroLens.position.copy(controls.target);
    macroLens.quaternion.copy(camera.quaternion);
    macroLens.rotateZ(-0.0612225);
    macroLens.translateZ(distance);
    macroLens.translateX(2.21221);
    macroLens.translateY(-0.054287);
    macroLens.updateProjectionMatrix();
    // The principal point is (342,310) in the upright 624px crop.
    const size = camera.zoom / (macroZoom * 624);
    macroLens.projectionMatrix.elements[8] -=
      60 * size * Math.min(1, 1 / aspect);
    macroLens.projectionMatrix.elements[9] -= 4 * size * Math.min(1, aspect);
    macroLens.projectionMatrixInverse.copy(macroLens.projectionMatrix).invert();
    return macroLens;
  }
  const controls = new OrbitControls(camera, canvas);
  controls.minZoom = 0.65;
  controls.maxZoom = 22;
  controls.zoomSpeed = 0.86;
  controls.rotateSpeed = 0.65;
  controls.zoomToCursor = true;
  controls.enableDamping = false;
  const updateZoom = () => events.zoom(Math.round(camera.zoom * 100));
  controls.addEventListener("change", updateZoom);
  const nodes: Record<string, T.Object3D> = {};
  // Dial, mainplate and train bridge heights, plus the exploded finish mix.
  const plates = new T.Vector4(0, 0, 0, 0);
  const seats: { mesh: T.Mesh; drive: T.Object3D; seat: T.Object3D }[] = [];
  const meshes: T.Mesh<T.BufferGeometry, T.ShaderMaterial>[] = [];
  let anchor: T.Mesh;
  let updateYokeSpring: (angle: number, lift: number) => void;
  let updateMinuteLeaf: (angle: number) => void;
  let updateSelectorSpring: (angle: number) => void;
  let updateCamJumper: (angle: number) => void;
  let updateHammerSpring: (angle: number) => void;
  let updateLockSpring: (angle: number) => void;
  let updateSettingFinger: (angle: number) => void;
  let updateCatch: (angle: number) => void;
  let updateHair: (angle: number) => void;
  let updateSpring: (level: number, release: number) => void;
  let springRelease = 0;
  let loaded = false,
    disposed = false,
    dirty = true;
  let previous: View | undefined;
  let last = performance.now(),
    separating = false;
  let explodedHalf = 28;
  let layerOffsets: Record<string, number> = {};
  const buttonOffsets: Record<string, string> = {
    upperPusher: "right",
    lowerPusher: "right",
    cam: "down",
    hammer: "left",
    brake: "up",
    coupling: "right",
  };
  const startSequence: Record<string, number> = {
    upperPusher: 0.1,
    upperPusherRod: 0.14,
    upperLever: 0.2,
    pawl: 0.25,
    resetTrip: 0.26,
    tripSpring: 0.27,
    cam: 0.31,

    switchTail: 0.39,
    brake: 0.46,
    arm: 0.5,
  };
  const repeatSequence: Record<string, number> = {
    lowerPusher: 0.1,
    lowerPusherRod: 0.14,
    lowerLever: 0.2,
    hammerBolt: 0.21,
    boltSpring: 0.22,
    hourSlide: 0.66,
    hourHammer: 0.76,
    hourLock: 0.72,
    lockSpring: 0.74,
  };
  const resetSequence: Record<string, number> = {
    ...repeatSequence,
    brake: 0.25,
    hammer: 0.38,
    hammerFeet: 0.38,
    heart: 0.49,
    minuteHeart: 0.49,
  };
  const offsets: Record<string, string> = {
    third: "up",
    coupling: "right",
    counter: "left",
    transfer: "up",
    intermediate: "right",
    motion: "left",
    hourRecorder: "down",
    brake: "down",
    center: "left",
    runner: "left",
    drive: "right",
    fourth: "right",
    escape: "right",
    balance: "right",
    cam: "left",
    second: "up",
    minutes: "up",
    hours: "down",
    barrel: "up",
  };
  const labelRoot = canvas.parentElement!;
  const contact = labelRoot.querySelector<HTMLElement>("[data-contact]")!;
  const tags = Array.from(
    labelRoot.querySelectorAll<HTMLElement>("[data-part]")
  );
  const ray = new T.Raycaster();
  const pointer = new T.Vector2();
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const overview = (v: View) =>
    v.mode === "Explore" && v.section === "full" && !v.dial && v.spread > 0;
  function resizeCamera(w: number, h: number, v?: View, opening = 1) {
    const size = Math.min(w, h);
    const outside =
      v &&
      ((v.dial && !v.spread) ||
        framed(v) ||
        (v.section === "chronograph" && !v.spread));
    const half = v?.spread ? explodedHalf : outside ? 26.4 : 16.6;
    let scale = half / size;
    if (v && overview(v)) {
      // Frame the horizontal stack by width. On a phone, use the spare
      // side margins but keep the lugs clear of both rows of controls.
      const compact = 1 - T.MathUtils.smoothstep(w, 400, 560);
      const span = Math.min(w * (1 + 0.08 * compact), h * 1.48);
      const clearHeight = Math.max(h * 0.5, h - 112);
      const fit = Math.max(half / span, 26.4 / Math.min(w, clearHeight));
      // Start at the assembled scale and ease out to the final bounds.
      scale = T.MathUtils.lerp(
        26.4 / size,
        fit,
        T.MathUtils.smoothstep(opening, 0, 1)
      );
    }
    camera.top = scale * h;
    camera.right = scale * w;
    camera.left = -camera.right;
    camera.bottom = -camera.top;
    camera.updateProjectionMatrix();
  }
  const observer = new ResizeObserver(() => {
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    if (!w || !h) return;
    resizeCamera(w, h, previous);
    if (previous && hourReset(previous)) orient(previous);
    renderer.setSize(w, h, false);
    dirty = true;
  });
  observer.observe(canvas);
  let inFrame = true;
  const visibility = new IntersectionObserver(([e]) => {
    inFrame = e.isIntersecting;
    dirty = true;
  });
  visibility.observe(canvas);
  const invalidate = () => {
    dirty = true;
  };
  controls.addEventListener("change", invalidate);
  const loader = new GLTFLoader(new T.LoadingManager()).setMeshoptDecoder(
    MeshoptDecoder
  );
  const compressed = MeshoptDecoder.supported;
  // FileLoader counts decoded bytes even when Content-Length counts gzip bytes.
  const bytes = Number(
    compressed
      ? process.env.MOONWATCH_VIEWER_BYTES
      : process.env.MOONWATCH_SOURCE_BYTES
  );
  let lastPercent: number | undefined;
  // The complete GLB is available before scene construction, even when
  // a cache hit or a missing Content-Length skipped byte progress.
  loader.register(() => ({
    name: "MovementDownload",
    beforeRoot() {
      if (disposed) return null;
      events.progress(100);
      // Let the browser paint the preparation message before building the scene.
      return new Promise<void>((resolve) => {
        requestAnimationFrame(() => requestAnimationFrame(() => resolve()));
      });
    },
  }));
  loader.load(
    compressed
      ? "/assets/moonwatch/movement.viewer.glb"
      : "/assets/moonwatch/movement.glb",
    (gltf) => {
      if (disposed) {
        dispose(gltf.scene);
        return;
      }
      gltf.scene.traverse((o) => {
        if (o.userData.part) nodes[o.name] = o;
      });
      for (const n of Object.values(nodes)) {
        let r = 0,
          lo = Infinity,
          hi = -Infinity;
        n.traverse((o) => {
          if (!(o instanceof T.Mesh)) return;
          if (o.userData.seat)
            seats.push({ mesh: o, drive: n, seat: nodes[o.userData.seat] });
          const p = o.geometry.getAttribute("position");
          for (let i = 0; i < p.count; i++) {
            r = Math.max(r, p.getX(i) ** 2 + p.getY(i) ** 2);
            lo = Math.min(lo, p.getZ(i));
            hi = Math.max(hi, p.getZ(i));
          }
        });
        n.userData.radius = Math.sqrt(r);
        n.userData.halfDepth = (hi - lo) / 2;
        n.userData.midZ = (lo + hi) / 2;
      }
      captureUnderside(nodes.bridge);
      decals(nodes);
      for (const node of Object.values(nodes)) {
        node.userData.z = node.position.z;
        node.traverse((o) => {
          if (o instanceof T.Mesh && o.material.isMeshStandardMaterial) {
            o.material = finish(
              o.material,
              target.depthTexture!,
              plates,
              node.name,
              o.userData.contact,
              underside.depthTexture!
            );
            o.renderOrder = -node.userData.layer;
            if (o.material.name === "sapphire") {
              o.layers.set(1);
              o.renderOrder = 8;
            }
            o.userData.part = node.userData.part;

            meshes.push(o);
          }
        });
      }
      updateSpring = mountSpring(nodes.coil);
      updateHair = mountRibbon(nodes.spring, balanceRibbon);
      updateYokeSpring = mountYokeSpring(nodes.tripSpring);
      updateMinuteLeaf = mountFlexingSpring(nodes.minuteLeaf, flexMinuteLeaf);
      updateSelectorSpring = mountFlexingSpring(
        nodes.yokeSpring,
        flexSelectorSpring
      );
      updateSettingFinger = mountFlexingSpring(
        nodes.settingBridge,
        flexSettingFinger
      );
      updateHammerSpring = mountRearBlade(nodes.hammerSpring, flexHammerSpring);
      updateCamJumper = mountRearBlade(nodes.camJumper, flexCamJumper);
      updateLockSpring = mountFlexingSpring(nodes.lockSpring, flexLockSpring);
      updateCatch = mountRibbon(nodes.boltSpring, catchRibbon);
      anchor = new T.Mesh(
        new T.CylinderGeometry(0.116, 0.116, 0.056, 24),
        new T.MeshBasicMaterial({ color: 0x45f6cc })
      );
      anchor.rotation.x = Math.PI / 2;
      anchor.position.set(hairspring.inner, 0, 2.105);
      nodes.balance.add(anchor);
      watch.add(gltf.scene);
      loaded = true;
    },
    ({ lengthComputable, loaded }) => {
      if (disposed || !lengthComputable || !(bytes > loaded)) return;
      const percent = Math.floor((loaded * 100) / bytes);
      if (percent === lastPercent) return;
      lastPercent = percent;
      events.progress(percent);
    },
    () => {
      if (!disposed) events.failure();
    }
  );

  let transition: {
    a: T.Spherical;
    b: T.Spherical;
    opening: boolean;
    start: number;
    from: T.Vector3;
    to: T.Vector3;
    zoom: number;
    goal: number;
    rollFrom: number;
    rollTo: number;
  } | null = null;
  const detail = (v: View) =>
    v.mode === "Chronograph" &&
    !v.dial &&
    (v.clutchView === "Clutch" || v.clutchView === "Teeth");
  const pushers = (v: View) =>
    v.mode === "Chronograph" && !v.dial && v.clutchView === "Pushers";
  const inputPath = (v: View) => pushers(v) && v.selected === "upperLever";
  const winding = (v: View) =>
    !v.dial &&
    v.section !== "mainspring" &&
    (v.mode === "Crown" || v.section === "keyless" || v.section === "hack");
  const hearts = (v: View) =>
    v.mode === "Chronograph" && !v.dial && v.clutchView === "Hearts";
  const springLesson = (v: View) => v.section === "mainspring" && !v.dial;
  const hourReset = (v: View) => hearts(v) && v.hourSide;
  const hourLive = (v: View) => hourDriveView(v) && v.mode === "Chronograph";
  const braking = (v: View) =>
    v.mode === "Chronograph" &&
    !v.dial &&
    (v.clutchView === "Brakes" || v.clutchView === "Hammer lift");
  const lifting = (v: View) => braking(v) && v.clutchView === "Hammer lift";
  const settingView = (v: View) =>
    v.mode === "Crown" && !v.dial && v.section === "motion";
  const hack = (v: View) => winding(v) && v.section === "hack";
  // From directly above the dial the minute hand cap covers the entire
  // pinion. Look along the tube for this step and restore the flat trace
  // when the visitor moves on. Leave the physical stack untouched.
  const tracingPinion = (v: View) =>
    v.section === "hands" && tracePath(v).wheels[v.traceStep] === "cannon";
  function orient(v: View, focus = false) {
    const exploded = v.spread > 0;
    const preset =
      (v.mode === "Explore" ||
        (v.mode === "Chronograph" && v.clutchView === "Movement")) &&
      v.section === "full" &&
      !exploded &&
      !focus
        ? v.angle
        : "Straight";
    const flank = preset === "Left side" || preset === "Crown side";
    const trace = v.section === "hands";
    const traceAxis =
      v.study?.runner === "back"
        ? new T.Vector3(0, 0, 90)
        : tracingPinion(v)
          ? new T.Vector3(-78, -10, -52)
          : new T.Vector3(0, 0, -90);
    const a = new T.Spherical().setFromVector3(
      camera.position.clone().sub(controls.target)
    );
    const b = new T.Spherical().setFromVector3(
      flank
        ? new T.Vector3(0, -90, -17)
        : preset === "Macro"
          ? macroAxis
          : preset === "Oblique"
            ? new T.Vector3(-51, -40, v.dial ? -72 : 72)
            : trace || hourReset(v) || hourLive(v)
              ? traceAxis
              : v.dial && exploded
                ? new T.Vector3(-18, 75, -35)
                : winding(v) && exploded
                  ? new T.Vector3(-28, 70, -45)
                  : settingView(v)
                    ? new T.Vector3(22, -24, -86)
                    : winding(v)
                      ? new T.Vector3(2, 6, -90)
                      : v.dial || v.section === "motion"
                        ? new T.Vector3(0, 0, -90)
                        : exploded
                          ? new T.Vector3(-68, 23, -56)
                          : new T.Vector3(0, 0, 90)
    );
    if (b.theta - a.theta > Math.PI) b.theta -= Math.PI * 2;
    if (a.theta - b.theta > Math.PI) b.theta += Math.PI * 2;
    const to =
      focus && v.selected
        ? nodes[v.selected].position.clone()
        : new T.Vector3();
    if (focus && v.selected === "bridge") to.add(new T.Vector3(-5, 4, 2));
    if (focus && v.selected === "rim") to.y += 12;
    if (focus && v.selected === "caseBand") to.set(10, 15, 0);
    if (inputPath(v)) to.set(-9.93, -0.53, 1.9);
    if (focus && v.selected === "switchTail") to.set(4.84, -5.7, 2.83);
    if (flank) to.z = -0.8;
    if (preset === "Macro") to.z = 3;
    if (focus && v.selected === "balanceStop") to.set(...stopTip, 1.46);
    if (!focus && v.section === "index")
      to.set(pivots.counter[0] / 2, 0.55, 2.38);
    if (v.section === "hairspring") to.set(...pivots.balance, 1.92);
    if (regulatorView(v) && !focus) {
      if (v.selected === "intermediate")
        to.set(5.35, 5.82, tracePlane.intermediate);
      else to.set(4.17, 7.77, escapeLevels.short);
    }
    if (hourDriveView(v)) to.set(hourLive(v) ? 0.46 : -2.33, -5.07, -2.7);
    // The catch is left of the minute heart, outside the seconds brake close-up.
    if (lifting(v)) to.set(-4.45, -4.25, 2.5);
    else if (braking(v)) to.set(0.72, -3.48, 2.5);
    if (!focus && detail(v)) {
      if (v.clutchView === "Teeth") to.set(...meshPoint(1), 2.65);
      else to.set(4.08, -3.2, 2.65);
    }
    if (!focus && pushers(v) && !inputPath(v)) to.set(-6.7, -0.65, 2);
    if (!focus && winding(v) && !exploded) to.set(-8.45, 1.15, -1);
    if (!focus && settingView(v)) to.set(-3.87, 1.12, -2.1);
    if (!focus && hack(v)) to.set(0.18, 6.17, 1.5);
    if (!focus && hourReset(v)) to.set(-7.52, -7.18, -2.9);
    else if (!focus && hearts(v))
      to.set(canvas.clientWidth < 560 ? -3.6 : -4.45, -3.72, 2.8);
    if (springLesson(v)) to.set(...pivots.barrel, 0);
    if (!focus && winding(v) && exploded) to.set(-6, 2, 0);
    transition = {
      a,
      b,
      opening:
        overview(v) && !!previous && !previous.spread && springRelease === 0,
      start: performance.now(),
      from: controls.target.clone(),
      to,
      zoom: camera.zoom,
      rollFrom: watch.rotation.z,
      rollTo: flank ? (preset === "Left side" ? -Math.PI / 2 : Math.PI / 2) : 0,
      goal:
        v.section === "hairspring"
          ? focus
            ? 3.65
            : 2.55
          : regulatorView(v) && !focus
            ? v.selected === "intermediate"
              ? 3.45
              : 4.35
            : hourLive(v)
              ? 1.51
              : hourDriveView(v)
                ? 1.95
                : braking(v)
                  ? lifting(v)
                    ? 1.62
                    : 1.85
                  : springLesson(v)
                    ? 2.25
                    : preset === "Macro"
                      ? macroZoom
                      : flank
                        ? Math.max(
                            1,
                            Math.min(
                              1.45,
                              canvas.clientWidth / canvas.clientHeight
                            )
                          )
                        : inputPath(v)
                          ? Math.min(
                              1.175,
                              (1.08 * canvas.clientWidth) / canvas.clientHeight
                            )
                          : focus && v.selected === "switchTail"
                            ? Math.min(
                                2.18,
                                (1.98 * canvas.clientWidth) /
                                  canvas.clientHeight
                              )
                            : trace
                              ? 1
                              : hourReset(v)
                                ? Math.min(
                                    2.42,
                                    Math.max(
                                      1,
                                      canvas.clientWidth / canvas.clientHeight
                                    ) * 1.09
                                  )
                                : !focus && hearts(v)
                                  ? canvas.clientWidth < 560
                                    ? 1.62
                                    : 1.9
                                  : !focus && settingView(v)
                                    ? 2.18
                                    : !focus && hack(v)
                                      ? 1.79
                                      : !focus && winding(v)
                                        ? exploded
                                          ? 1
                                          : Math.min(
                                              0.985,
                                              (canvas.clientWidth /
                                                canvas.clientHeight) *
                                                0.895
                                            )
                                        : !focus && pushers(v)
                                          ? Math.min(
                                              1.045,
                                              (canvas.clientWidth /
                                                canvas.clientHeight) *
                                                0.91
                                            )
                                          : !focus && v.dial && exploded
                                            ? 1
                                            : focus && v.selected === "cam"
                                              ? 3.45
                                              : focus
                                                ? v.section === "regulator"
                                                  ? v.selected === "escape"
                                                    ? 6
                                                    : 4.1
                                                  : detail(v)
                                                    ? 4
                                                    : 2.1
                                                : detail(v)
                                                  ? v.clutchView === "Teeth"
                                                    ? 13.5
                                                    : 1.94
                                                  : exploded
                                                    ? 1
                                                    : v.section === "regulator"
                                                      ? 3.45
                                                      : v.section === "index"
                                                        ? 1.96
                                                        : 1,
    };

    if (tracingPinion(v) && !focus) {
      to.z = tracePlane.cannon;
      transition.goal = 1.05;
    }
    if (v.study) {
      const {
        roll,
        span,
        target: [x, y],
      } = v.study;
      transition.rollTo = roll;
      transition.goal = 52.8 / span;
      to.set(
        x * Math.cos(roll) - y * Math.sin(roll),
        x * Math.sin(roll) + y * Math.cos(roll),
        0
      );
    }
    dirty = true;
  }
  function animateCamera(now: number) {
    if (!transition) return;
    const { a, b, start, from, to, zoom, goal, opening } = transition;
    const t = reduced.matches
      ? 1
      : T.MathUtils.clamp(
          (now - start) / (opening ? openingDuration : 650),
          0,
          1
        );
    const s = t * t * (3 - 2 * t);
    watch.rotation.z = T.MathUtils.lerp(
      transition.rollFrom,
      transition.rollTo,
      s
    );
    if (transition.rollFrom !== transition.rollTo) shadowDirty = true;
    controls.target.lerpVectors(from, to, s);
    camera.position
      .setFromSphericalCoords(
        210,
        T.MathUtils.lerp(a.phi, b.phi, s),
        T.MathUtils.lerp(a.theta, b.theta, s)
      )
      .add(controls.target);
    camera.zoom = T.MathUtils.lerp(zoom, goal, s);
    updateZoom();
    camera.updateProjectionMatrix();
    controls.update();
    if (t === 1) transition = null;
    return opening ? t : undefined;
  }
  const cancel = () => {
    transition = null;
  };
  controls.addEventListener("start", cancel);
  function zoom(factor: number) {
    cancel();
    camera.zoom = T.MathUtils.clamp(
      camera.zoom * factor,
      controls.minZoom,
      controls.maxZoom
    );
    camera.updateProjectionMatrix();
    updateZoom();
    dirty = true;
  }
  function rotate(x: number, y: number) {
    cancel();
    const dir = new T.Spherical().setFromVector3(
      camera.position.clone().sub(controls.target)
    );
    camera.position
      .setFromSphericalCoords(
        dir.radius,
        T.MathUtils.clamp(dir.phi + y, 0.02, Math.PI - 0.02),
        dir.theta + x
      )
      .add(controls.target);
    controls.update();
  }

  let start: T.Vector2 | null = null;
  function down(e: PointerEvent) {
    start =
      e.isPrimary && e.button === 0
        ? new T.Vector2(e.clientX, e.clientY)
        : null;
  }
  function up(e: PointerEvent) {
    if (
      !start ||
      !loaded ||
      start.distanceTo(pointer.set(e.clientX, e.clientY)) > 5
    )
      return;
    const rect = canvas.getBoundingClientRect();
    pointer.set(
      ((e.clientX - rect.left) * 2) / rect.width - 1,
      1 - ((e.clientY - rect.top) * 2) / rect.height
    );
    ray.setFromCamera(pointer, activeCamera);
    const picked = ray.intersectObjects(
      meshes.filter(
        (o) => o.visible && o.parent?.visible && o.material.name !== "sapphire"
      ),
      false
    )[0];
    const name = picked?.object.parent?.name;
    if (previous?.section === "hands") return;
    if (
      previous?.mode === "Explore" &&
      previous.dial &&
      !previous.spread &&
      name &&
      isHand(name)
    ) {
      events.trace(name);
      return;
    }
    // Surface-local coordinates include the actual layer separation,
    // carrier motion and the fixed head inside the turning crown wheel.
    const fittings: FittingSeat[] | undefined =
      picked?.object.parent?.userData.fittings;
    const local =
      picked && fittings
        ? picked.object.worldToLocal(picked.point.clone())
        : null;
    const fitting = local
      ? fittings?.find(
          ({ x, y, z, r, height }) =>
            local.z >= z - 0.001 &&
            local.z <= z + height + 0.001 &&
            Math.hypot(local.x - x, local.y - y) <= r + 0.001
        )
      : undefined;
    const part = picked?.object.userData.part ?? null;
    const detail = picked?.object.userData.contact ?? name;
    events.pick(
      part,
      part === "supports" && detail
        ? chronographFitting(detail, fittings, fitting)
        : fitting
    );
  }
  canvas.addEventListener("pointerdown", down);
  canvas.addEventListener("pointerup", up);
  canvas.addEventListener("webglcontextlost", events.failure);
  function framed(v: View) {
    return (
      (v.mode === "Explore" ||
        (v.mode === "Chronograph" && v.clutchView === "Movement")) &&
      v.section === "full" &&
      !v.spread &&
      !v.dial &&
      (!v.selected ||
        [
          "cam",
          "hammer",
          "brake",
          "counter",
          "runner",
          "supports",
          "bridge",
          "rim",
          "caseBand",
          "drive",
          "coupling",
          "balance",
          "crown",
          "upperPusher",
          "lowerPusher",
        ].includes(v.selected))
    );
  }
  let lastContact = false;
  function configure(v: View, engaged: boolean, setting: boolean) {
    if (transition?.opening && previous !== v) cancel();
    lastContact = engaged;
    lastSetting = setting;
    const stack = v.spread ? explosion(v) : undefined;
    layerOffsets = stack?.offsets ?? {};
    const isolated = stack?.layers.find(
      (layer) => layer.name === v.spaceAround
    );
    separating = true;
    if (
      !previous ||
      v.dial !== previous.dial ||
      !!v.spread !== !!previous.spread ||
      v.section !== previous.section ||
      framed(v) !== framed(previous)
    ) {
      resizeCamera(canvas.clientWidth || 1, canvas.clientHeight || 1, v);
    }
    const lesson = springLesson(v) || v.section === "goingTrain";
    const show = lesson ? cutaways[v.section].tags : [];
    const path = tracePath(v);
    const follower = pushers(v) && v.selected === "switchTail";
    scales.visible =
      (v.section === "hands" && !v.study?.runner) ||
      hourReset(v) ||
      hourLive(v);
    if (scales.visible) {
      for (const scale of scales.children)
        scale.visible =
          (!hourReset(v) && !hourDriveView(v)) || scale.userData.hour;
    }
    for (const [name, o] of Object.entries(nodes)) {
      const { layer, section } = o.userData;
      const exterior = [
        "caseBand",
        "upperSleeve",
        "lowerSleeve",
        "upperPusher",
        "lowerPusher",
        "crown",
      ].includes(name);
      const encased = framed(v) || v.dial;
      if (v.study) o.visible = v.study.visible.includes(name);
      else if (v.spread) o.visible = Object.hasOwn(layerOffsets, name);
      else if (v.section === "hairspring")
        o.visible = name === "balance" || name === "spring";
      else if (regulatorView(v))
        o.visible = [
          "intermediate",
          "escape",
          "roller",
          "fork",
          "plate",
        ].includes(name);
      else if (lifting(v))
        o.visible = [
          "hammer",
          "hammerFeet",
          "hammerSpring",
          "hammerBolt",
          "boltSpring",
          "boltGuide",
          "lowerPusherRod",
          "lowerLever",
          "cam",
          "camPivot",
          "camJumper",
          "runner",
          "heart",
          "counter",
          "minuteHeart",
        ].includes(name);
      else if (braking(v))
        o.visible = [
          "lowerPusherRod",
          "lowerLever",
          "hammerBolt",
          "boltSpring",
          "boltGuide",
          "buttonScrews",
          "runner",
          "heart",
          "brake",
          "brakePivot",
          "hammer",
          "hammerFeet",
          "hammerSpring",
          "camJumper",
          "cam",
          "camPivot",
          "coupling",
          "arm",
          "clutchSpring",
          "levers",
          "bridge",
          "intermediateBridge",
          "centerBridge",
          "drive",
          "switchTail",
          "minuteHeart",
          "minuteJumper",
          "minuteLeaf",
          "jumperSeat",
          "counter",
        ].includes(name);
      else if (hourLive(v))
        o.visible = [
          "switchTail",
          "cam",
          "camPivot",
          "supports",
          "barrel",
          "arbor",
          "hourClutch",
          "hourRecorder",
          "hourLock",
          "lockSpring",
          "hourSwitch",
          "hourHammer",
          "hourSlide",
          "hours",
        ].includes(name);
      else if (v.section === "hands") {
        const selected = path.wheels[v.traceStep];
        // Hide the coaxial parts that mask the selection. The angled
        // pinion view keeps its driving arbor visible inside the tube.
        const stacked = [
          ["coil", "barrel"],
          ["fourth", "drive"],
          ["center", "runner", "finger", "cannon", "hourWheel"],
        ];
        const obscures = stacked.some(
          (stack) => stack.includes(selected) && stack.includes(name)
        );
        o.visible =
          name === v.hand ||
          (v.hand === "minutes" &&
            ["minuteJumper", "minuteLeaf", "jumperSeat"].includes(name) &&
            ["finger", "transfer", "counter"].includes(selected)) ||
          (name === "arbor" && (selected === "coil" || v.hand === "hours")) ||
          (v.hand === "hours" &&
            (name === "hourLock" ||
              name === "hourSwitch" ||
              name === "lockSpring")) ||
          (path.wheels.includes(name) &&
            !(
              v.timing &&
              v.hand === "hours" &&
              hourDriveView(v) &&
              ["escape", "intermediate", "fourth", "third", "center"].includes(
                name
              )
            ) &&
            !(selected === "coil" && name === "hourClutch") &&
            (name !== "coil" || selected === name) &&
            (!obscures ||
              selected === name ||
              (selected === "cannon" && name === "center")));
      } else if (name === "frontGlass" || name === "rearGlass")
        o.visible = encased && v[name];
      else if (inputPath(v))
        o.visible = [
          "upperPusher",
          "upperPusherRod",
          "upperSleeve",
          "upperLever",
          "pawl",
          "resetTrip",
          "tripSpring",
          "buttonScrews",
          "cam",
          "camPivot",
          "startPivot",
        ].includes(name);
      else if (follower)
        o.visible = ["switchTail", "cam", "camPivot", "supports"].includes(
          name
        );
      else if (hourReset(v))
        o.visible = [
          "hourHammer",
          "hourSlide",
          "hourLock",
          "lockSpring",
          "hourSwitch",
          "arbor",
          "hourClutch",
          "barrel",
          "lowerPusher",
          "lowerPusherRod",
          "lowerLever",
          "lowerSleeve",
          "hours",
          "hourRecorder",
        ].includes(name);
      else if (hearts(v))
        o.visible = [
          "heart",
          "minuteHeart",
          "minuteJumper",
          "minuteLeaf",
          "jumperSeat",
          "hammer",
          "hammerFeet",
          "hammerSpring",
          "resetScale",
          "runner",
          "counter",
          "lowerPusherRod",
          "lowerLever",
          "hammerBolt",
          "boltSpring",
          "boltGuide",
          "brakePivot",
          "brake",
        ].includes(name);
      else if (pushers(v))
        o.visible =
          section === "switching" ||
          [
            "upperPusher",
            "lowerPusher",
            "upperSleeve",
            "lowerSleeve",
            "upperLever",
            "upperPusherRod",
            "pawl",
            "resetTrip",
            "tripSpring",
            "hammerBolt",
            "boltSpring",
            "boltGuide",
            "startPivot",
            "buttonScrews",
            "cam",
            "camPivot",
            "brakePivot",
            "hammerFeet",
            "hammerSpring",
            "camJumper",
            "switchTail",
            "supports",
            "hammer",
            "minuteHeart",
            "minuteJumper",
            "minuteLeaf",
            "jumperSeat",
            "heart",
            "runner",
            "drive",
            "coupling",
            "counter",
            "arm",
            "clutchSpring",
            "levers",
            "bridge",
            "intermediateBridge",
            "centerBridge",
            "brake",
          ].includes(name);
      else if (settingView(v))
        o.visible = [
          "center",
          "cannon",
          "motion",
          "hourWheel",
          "settingIdler",
          "settingGear",
          "slidingPinion",
          "windingPinion",
          "stem",
          "yoke",
          "settingLever",
          "yokeSpring",
        ].includes(name);
      else if (hack(v))
        o.visible = ["balance", "spring", "balanceStop"].includes(name);
      else if (winding(v))
        o.visible =
          section === "keyless" ||
          [
            "crown",
            "balance",
            "spring",
            "cannon",
            "hourWheel",
            "motion",
            "coil",
            "arbor",
            "barrel",
          ].includes(name);
      else if (section === "keyless")
        o.visible =
          v.dial ||
          (v.section === "full" && !lesson && !detail(v)) ||
          (v.section === "motion" &&
            [
              "settingGear",
              "settingIdler",
              "settingLever",
              "yoke",
              "yokeSpring",
              "slidingPinion",
              "stem",
            ].includes(name)) ||
          (v.section === "train" &&
            [
              "windingWheel",
              "ratchet",
              "click",
              "clickSpring",
              "stem",
              "windingPinion",
              "slidingPinion",
            ].includes(name));
      else if (section === "hourReset")
        o.visible =
          v.dial ||
          v.section === "motion" ||
          (v.section === "full" && !lesson && !detail(v));
      else if (section === "switching")
        o.visible =
          !lesson &&
          !detail(v) &&
          (v.dial || v.section === "full" || v.section === "chronograph");
      else if (section) o.visible = false;
      // Dedicated cutaways above keep their own hardware, including the
      // sleeves in the pusher linkage. The crystals have separate switches.
      else if (
        !v.showCase &&
        (v.dial || v.section === "full") &&
        caseGroups.has(name)
      )
        o.visible = false;
      else if (name === "rim") o.visible = encased;
      else if (exterior)
        o.visible =
          framed(v) ||
          v.dial ||
          (v.mode === "Chronograph" && v.clutchView === "Movement") ||
          (v.section === "chronograph" &&
            !v.spread &&
            !v.dial &&
            name !== "caseBand");
      else if (detail(v))
        o.visible = (
          v.clutchView === "Teeth"
            ? ["runner", "coupling", "drive", "heart"]
            : [
                "runner",
                "coupling",
                "drive",
                "heart",
                "arm",
                "clutchSpring",
                "levers",
                "camJumper",
                "bridge",
                "intermediateBridge",
                "centerBridge",
                "cam",
                "camPivot",
                "brake",
                "brakePivot",
              ]
        ).includes(name);
      else if (springLesson(v))
        o.visible = name === "coil" || name === "arbor" || name === "barrel";
      else if (v.dial) o.visible = true;
      else if (v.section === "plate")
        o.visible = name === "plate" || name === "dialPlate";
      else if (v.section === "motion")
        o.visible = layer <= -2 && layer > -2.58 && o.userData.part !== "dial";
      else if (v.section === "train" || v.section === "goingTrain")
        o.visible = layer < 1 && layer > -2 && name !== "upperPusherRod";
      else if (v.section === "index")
        o.visible = [
          "transfer",
          "counter",
          "finger",
          "minuteJumper",
          "minuteLeaf",
          "jumperSeat",
          "runner",
        ].includes(name);
      // The assembled rear view retains the bridge in both modes. Only
      // lifting it in the chronograph cutaway exposes the concealed works.
      else o.visible = name !== "works" || v.section !== "chronograph";
    }
    for (const m of meshes) {
      // In the regulator cutaway keep only the two fixed banking pins
      // from the mainplate. Restore the plate on leaving this view.
      if (m.parent?.name === "plate")
        m.visible =
          !!v.study ||
          v.spread > 0 ||
          !regulatorView(v) ||
          m.userData.contact === "bankNegative" ||
          m.userData.contact === "bankPositive";
      // Show the actual pivot, retaining screw and leaf anchor in the
      // open linkage without exposing unrelated bridge furniture.
      if (
        m.parent?.name === "bridge" ||
        m.parent?.name === "centerBridge" ||
        m.parent?.name === "intermediateBridge" ||
        m.parent?.name === "levers"
      )
        m.visible =
          !!v.study ||
          v.spread > 0 ||
          !(braking(v) || detail(v) || pushers(v)) ||
          !!m.userData.fixed;
      // The teaching index is absent from the real cam.
      if (m.parent?.name === "cam" && m.material.name === "ruby")
        m.visible = pushers(v) || braking(v);
      if (["heart", "minuteHeart"].includes(m.parent?.name ?? "")) {
        // The removed 3861 hearts look silver. Reserve gold for the lesson.
        if (m.material.name === "brushed")
          m.material.uniforms.finish.value = finishes.indexOf(
            hearts(v) || lifting(v) ? "gold" : "brushed"
          );
        if (["lume", "dark"].includes(m.material.name))
          m.visible = hearts(v) || pushers(v) || v.section === "chronograph";
      }
      if (m.parent?.name === "hourRecorder" && m.material.name === "brushed")
        m.material.uniforms.finish.value = finishes.indexOf(
          hourReset(v) || hourDriveView(v) ? "gold" : "brushed"
        );
      const id = m.userData.part;
      const timing =
        !v.dial &&
        !hearts(v) &&
        !lifting(v) &&
        ((v.mode === "Chronograph" && v.clutchView !== "Movement") ||
          (v.section === "chronograph" && !v.spread));
      const active =
        winding(v) && !v.selected
          ? (setting
              ? ["slidingPinion", "settingGear", "motion"]
              : ["windingWheel", "ratchet", "slidingPinion", "barrel"]
            ).includes(id)
          : timing && id === "runner"
            ? engaged
            : v.selected
              ? id === v.selected &&
                (!v.fitting?.detail ||
                  v.fitting.detail === (m.userData.contact ?? m.parent?.name))
              : lesson
                ? show.includes(id)
                : timing && (id === "drive" || id === "coupling");
      const u = m.material.uniforms;
      u.recessed.value =
        m.parent?.name === "subplate" && nodes.dial.visible && !v.spread;
      u.highlight.value.set(
        ...(active
          ? timing && engaged && id === "runner"
            ? [0.015, 0.27, 0.19]
            : [0.34, 0.12, 0]
          : [0, 0, 0])
      );
      const partName = m.parent?.name;
      const seat = Object.hasOwn(layerOffsets, m.userData.seat)
        ? m.userData.seat
        : partName;
      if (isolated && !v.selected) {
        if (isolated.members.includes(seat))
          u.highlight.value.set(-0.34, 0.29, 0.21);
        else u.highlight.value.set(0, 0, 0);
      }
      u.sectioned.value = !settingView(v)
        ? 0
        : partName === "hourWheel"
          ? 2
          : partName === "cannon"
            ? 1
            : 0;
      if (settingView(v)) {
        if (partName === "cannon") u.highlight.value.set(-0.45, 0.25, 0.15);
        if (partName === "center") u.highlight.value.set(0.1, -0.04, -0.16);
      }
      if (springLesson(v)) {
        u.highlight.value.set(0, 0, 0);
        if (m.parent?.name === "coil") u.highlight.value.set(0.21, 0.25, 0.33);
      }
      if (inputPath(v)) {
        if (m.parent?.name === "upperPusherRod" && m.material.name !== "dark")
          u.highlight.value.set(0.51, 0.115, -0.12);
        if (m.parent?.name === "upperLever")
          u.highlight.value.set(-0.42, 0.19, 0.095);
        if (m.parent?.name === "pawl") u.highlight.value.set(0.44, 0.07, -0.32);
        if (m.parent?.name === "resetTrip")
          u.highlight.value.set(-0.25, 0.04, 0.54);
        if (m.parent?.name === "tripSpring")
          u.highlight.value.set(-0.14, 0.15, 0.41);
        if (id === "cam") u.highlight.value.set(0.28, 0.035, 0.01);
      }
      if (follower && id === "switchTail")
        u.highlight.value.set(0.015, 0.37, 0.31);
      if (follower && id === "cam") u.highlight.value.set(0.38, 0.12, 0);
      if ((hourReset(v) || hourLive(v)) && m.parent?.name === "hours")
        u.highlight.value.set(-0.38, 0.39, 0.3);
      if (v.section === "hands") {
        if (m.parent?.name === v.hand) u.highlight.value.set(-0.38, 0.39, 0.3);
        else if (m.parent?.name === path.wheels[v.traceStep])
          u.highlight.value.set(-0.52, 0.5, 0.4);
      }
      const group = m.parent?.name;
      if (group === "clutchSpring" && detail(v))
        u.highlight.value.set(-0.14, 0.29, 0.24);
      if (hourDriveView(v) || hourReset(v)) {
        if (group === "hourSwitch" || group === "switchTail")
          u.highlight.value.set(-0.13, 0.27, 0.28);
        if (group === "hourLock") u.highlight.value.set(0.59, 0.035, -0.06);
        if (group === "hourSlide") u.highlight.value.set(0.48, 0.24, -0.21);
        if (group === "hourHammer") u.highlight.value.set(-0.08, 0.19, 0.5);
        if (group === "barrel" && ["polish", "gold"].includes(m.material.name))
          u.highlight.value.set(0.72, 0.29, -0.04);
        if (group === "hourClutch" && m.material.name !== "ruby")
          u.highlight.value.set(-0.49, 0.39, 0.29);
      }
      if (v.section === "hairspring") {
        u.highlight.value.set(0, 0, 0);
        if (group === "spring" && m.material.name === "gold")
          u.highlight.value.set(0.59, 0.22, -0.21);
        if (group === "spring" && m.material.name === "steel")
          u.highlight.value.set(0.06, 0.26, 0.4);
      }
      if (lifting(v)) {
        if (group === "cam") u.highlight.value.set(0.44, 0.19, -0.07);
        if (group === "hammerBolt" || group === "boltSpring")
          u.highlight.value.set(0.62, 0.026, -0.04);
      }
      if (braking(v)) {
        if (group === "brake") u.highlight.value.set(0.76, 0.05, -0.1);
        if (group === "hammer" || group === "hammerFeet")
          u.highlight.value.set(-0.1, 0.27, 0.53);
      }
      if (braking(v) || hearts(v) || pushers(v) || detail(v)) {
        if (group === "hammerSpring" && !m.userData.fixed)
          u.highlight.value.set(-0.16, 0.45, 0.52);
        if (group === "camJumper" && !m.userData.fixed)
          u.highlight.value.set(0.51, 0.21, -0.095);
      }
      if (regulatorView(v)) u.highlight.value.set(0, 0, 0);
      if (
        (hourLive(v) || hourReset(v)) &&
        group === "hourRecorder" &&
        m.material.name === "brushed"
      )
        u.highlight.value.set(0.5, 0.22, -0.12);
      if (m.parent?.name === "resetScale" && m.material.name === "ruby")
        u.highlight.value.set(0.8, 0.23, 0.17);
      u.shade.value = regulatorView(v)
        ? group === "intermediate"
          ? 0.27
          : 1
        : hourDriveView(v) || hourReset(v)
          ? group === "barrel" && !["polish", "gold"].includes(m.material.name)
            ? 0.36
            : 1
          : braking(v) && group === "runner"
            ? 0.74
            : v.section === "hands" &&
                m.parent?.name !== v.hand &&
                m.parent?.name !== path.wheels[v.traceStep]
              ? 0.38
              : hourReset(v) &&
                  m.parent?.name === "hourRecorder" &&
                  m.material.name !== "brushed"
                ? 0.19
                : hearts(v) &&
                    ["runner", "counter"].includes(m.parent?.name ?? "")
                  ? 0.1
                  : lesson && !active
                    ? 0.18
                    : !hearts(v) && timing && id === "runner" && !engaged
                      ? 0
                      : 1;
      if (v.study?.cover) {
        u.highlight.value.set(0, 0, 0);
        if (group === "settingLever") {
          if (v.study.cover === "lifted" || m.material.name === "polish")
            u.highlight.value.set(0.42, 0.035, -0.38);
          else u.shade.value = 0.52;
        }
        if (
          v.study.cover === "lifted" &&
          ["settingGear", "settingIdler"].includes(group ?? "")
        )
          u.highlight.value.set(-0.24, -0.21, -0.16);
        if (group === "dialPlate" || group === "plate") u.shade.value = 0.54;
        if (group === "settingBridge" && !m.userData.fixed)
          u.highlight.value.set(-0.49, 0.29, 0.19);
        if (v.study.cover === "lifted" && group === "yoke")
          u.highlight.value.set(-0.49, 0.29, 0.19);
      }
      if (v.study?.highlight) {
        if (group === v.study.highlight)
          u.highlight.value.set(-0.34, 0.4, 0.29);
        else u.shade.value = 0.32;
      }
      u.occlusion.value =
        !!v.study ||
        v.dial ||
        scales.visible ||
        winding(v) ||
        pushers(v) ||
        v.section === "motion" ||
        v.spread ||
        m.parent?.name === "balance" ||
        // The shadow map covers only the movement. Sampling its clamped
        // edge on the case band made the brushed walls appear nearly black.
        ["upperPusher", "lowerPusher", "crown", "caseBand", "rim"].includes(
          id
        ) ||
        id === "dial"
          ? 0
          : 1;
    }
    if (
      !previous ||
      previous.reset !== v.reset ||
      previous.angle !== v.angle ||
      previous.dial !== v.dial ||
      !!previous.spread !== !!v.spread ||
      previous.mode !== v.mode ||
      previous.clutchView !== v.clutchView ||
      previous.section !== v.section ||
      previous.study?.runner !== v.study?.runner ||
      previous.study?.cover !== v.study?.cover ||
      hourDriveView(previous) !== hourDriveView(v) ||
      tracingPinion(previous) !== tracingPinion(v) ||
      previous.focus !== v.focus
    )
      orient(v, !!v.selected && !!previous && v.focus !== previous.focus);
    previous = v;
    dirty = true;
    shadowDirty = true;
  }
  function labels(v: View) {
    const active: Callout[] = [];
    const width = canvas.clientWidth,
      height = canvas.clientHeight;
    const guide = springLesson(v) || v.section === "goingTrain";
    const follower = pushers(v) && v.selected === "switchTail";
    const names: readonly string[] = lifting(v)
      ? ["cam", "hammer", "hammerBolt"]
      : regulatorView(v)
        ? ["roller", "fork", "escape"]
        : braking(v)
          ? ["brake", "runner", "hammer"]
          : hourLive(v)
            ? ["hourLock", "hourClutch", "hourHammer"]
            : inputPath(v)
              ? ["upperPusher", "upperLever", "pawl", "cam"]
              : follower
                ? ["cam", "switchTail", "nose"]
                : v.section === "hands"
                  ? [tracePath(v).wheels[v.traceStep]]
                  : v.dial
                    ? ["second", "hours", "minutes"]
                    : hourReset(v)
                      ? ["hourHammer", "hourSlide", "hourLock"]
                      : hearts(v)
                        ? ["heart", "minuteHeart", "hammer"]
                        : settingView(v)
                          ? ["slidingPinion", "motion", "cannon", "hourWheel"]
                          : hack(v)
                            ? ["balance", "balanceStop"]
                            : guide
                              ? cutaways[v.section].tags
                              : winding(v)
                                ? lastSetting
                                  ? [
                                      "crown",
                                      "slidingPinion",
                                      "settingGear",
                                      "balanceStop",
                                    ]
                                  : [
                                      "crown",
                                      "slidingPinion",
                                      "ratchet",
                                      "windingWheel",
                                    ]
                                : pushers(v)
                                  ? [
                                      "upperPusher",
                                      "lowerPusher",
                                      "cam",
                                      "hammer",
                                      "coupling",
                                      "brake",
                                    ]
                                  : v.mode === "Chronograph"
                                    ? v.clutchView === "Teeth"
                                      ? []
                                      : detail(v)
                                        ? ["drive", "coupling", "runner"]
                                        : [
                                            "drive",
                                            "coupling",
                                            "runner",
                                            "cam",
                                            "brake",
                                          ]
                                    : v.spread
                                      ? [
                                          "crown",
                                          "plate",
                                          "barrel",
                                          "balance",
                                          "drive",
                                          "bridge",
                                        ]
                                      : cutaways[v.section].tags;
    for (const tag of tags) {
      const id = tag.dataset.part!;
      const node = nodes[id === "nose" ? "switchTail" : id];
      const enabled =
        !v.study?.runner &&
        !springLesson(v) &&
        !(pushers(v) && v.selected === "cam") &&
        (v.section === "hands" ||
          regulatorView(v) ||
          v.labels ||
          guide ||
          winding(v) ||
          (v.mode === "Chronograph" &&
            v.clutchView !== "Movement" &&
            !v.dial)) &&
        names.includes(id) &&
        !(
          winding(v) &&
          width < 535 &&
          ["settingGear", "windingWheel"].includes(id)
        ) &&
        !(
          pushers(v) &&
          width < 535 &&
          ["hammer", "brake", "coupling"].includes(id)
        ) &&
        node.visible;
      tag.hidden = !enabled;
      if (!enabled) continue;
      const p = node.position.clone();
      p.z += id === "dial" || v.dial ? -3 : id === "plate" ? -1 : 2;
      if (detail(v)) p.z = 2.8;
      if (winding(v)) p.z = node.position.z - 1;
      if (hearts(v) && (id === "heart" || id === "minuteHeart")) {
        p.set(0, 1.08, 3.13)
          .applyQuaternion(node.quaternion)
          .add(node.position);
      }
      if (hourReset(v) && id === "hourSlide") {
        const [dx, dy] = pusherDirection(-1);
        p.x += -2.3 * dx - hourLink.foldCenter * dy;
        p.y += -2.3 * dy + hourLink.foldCenter * dx;
      }
      if (id === "hourLock")
        p.set(-3.33, 4.96, -3.08)
          .applyQuaternion(node.quaternion)
          .add(node.position);
      if (id === "hourHammer")
        p.set(3.27, 0.92, -2.91)
          .applyQuaternion(node.quaternion)
          .add(node.position);
      if (hourReset(v) || hourLive(v)) p.z = -2.86;
      if (id === "hourClutch") p.y += 0.61;
      if (regulatorView(v) && id === "escape") p.y += 0.42;
      if (regulatorView(v)) p.z = tracePlane[id] ?? escapeLevels.short;
      if (braking(v) && id === "brake") p.y += 0.58;
      if (v.section === "hands") {
        // Project the label onto the actual highlighted plane when tilted.
        p.z = tracePlane[id] ?? -3.826;
        if (id === "finger")
          p.set(...fingerTip, 2.41)
            .applyQuaternion(node.quaternion)
            .add(node.position);
      }
      if (id === "balanceStop") {
        const [x, y] = stopTipAt(0);
        p.set(x - stopPivot[0], y - stopPivot[1], 1.58)
          .applyQuaternion(node.quaternion)
          .add(node.position);
      }
      if (winding(v) && id === "slidingPinion") p.z = node.position.z + 0.68;
      if (settingView(v)) {
        if (id === "hourWheel") p.set(-0.4, -2.18, -2.55);
        if (id === "cannon") p.set(-0.31, 0.15, -2.38);
        if (id === "motion") p.z = -2.36;
      }
      if (winding(v) && id === "ratchet") p.y += 2.14;
      if (winding(v) && id === "windingWheel") p.y += 1.28;
      if (inputPath(v) && id === "pawl")
        p.set(1.86, -1.15, 2.19)
          .applyQuaternion(node.quaternion)
          .add(node.position);
      if (inputPath(v) && id === "upperLever")
        p.set(-0.52, 3.4, 2.76)
          .applyQuaternion(node.quaternion)
          .add(node.position);
      if (follower && id === "nose")
        p.set(0.29 - node.position.x, -10.24 - node.position.y, 3.05)
          .applyQuaternion(node.quaternion)
          .add(node.position);
      if (id === "bridge") p.add(new T.Vector3(-6, 6, 0));
      if (id === "plate") p.x = -6;
      p.applyMatrix4(watch.matrixWorld).project(activeCamera);
      if (Math.abs(p.x) > 0.96 || Math.abs(p.y) > 0.91) {
        tag.hidden = true;
        continue;
      }
      tag.style.left = 50 + 50 * p.x + "%";
      tag.style.top = 50 - 50 * p.y + "%";
      let side = offsets[id] ?? (p.x > 0 ? "left" : "right");
      if (winding(v))
        side =
          id === "crown"
            ? "up"
            : id === "ratchet"
              ? "up"
              : id === "windingWheel"
                ? "right"
                : id === "settingGear"
                  ? "left"
                  : "down";

      if (settingView(v))
        side =
          id === "motion"
            ? "up"
            : id === "cannon"
              ? width < 540
                ? "right"
                : "left"
              : "down";
      if (id === "balanceStop") side = hack(v) ? "right" : "down";
      if (pushers(v)) side = buttonOffsets[id] ?? "up";
      if (detail(v))
        side = id === "coupling" ? "down" : id === "runner" ? "right" : "left";
      if (p.x > 0.57 && side === "right") side = "left";
      if (p.x < -0.57 && side === "left") side = "right";
      if (p.y > 0.62 && side === "up") side = "down";
      if (p.y < -0.62 && side === "down") side = "up";
      if (hearts(v))
        side =
          id === "hammer" ? "right" : id === "minuteHeart" ? "left" : "right";
      if (hourReset(v) || hourLive(v))
        side =
          id === "hourLock" ? "left" : id === "hourHammer" ? "right" : "up";
      if (regulatorView(v))
        side = id === "roller" ? "up" : id === "fork" ? "left" : "up";
      if (lifting(v)) side = id === "cam" ? "up" : "left";
      else if (braking(v))
        side =
          id === "runner" || id === "hammer"
            ? "up"
            : id === "brake"
              ? "left"
              : "down";
      if (v.section === "hands")
        side = p.y > 0.3 && !hourDriveView(v) ? "down" : "up";
      if (inputPath(v))
        side =
          id === "cam" && p.x > 0.67
            ? "down"
            : id === "pawl"
              ? "left"
              : "right";
      if (follower)
        side = id === "cam" ? "up" : id === "nose" ? "down" : "left";
      active.push({
        tag,
        x: ((1 + p.x) * width) / 2,
        y: ((1 - p.y) * height) / 2,
        preferred: side,
      });
    }
    placeCallouts(active, width, height);
  }
  let lastSetting = false,
    lastStroke = -1,
    lastTurns = -1,
    lastLift = -1,
    lastOffset = 0;
  let lastArm = -1;
  let lastStatus: Clock["status"] | undefined;
  let lastRecorded = 0;
  let lastSelector: Clock["selector"] | undefined;
  let lastHammer = 0;
  let lastPause = false,
    lastMinuteCarry = -1,
    lastRelease = -1;
  function draw(v: View, c: Clock, now: number) {
    // A below-the-fold control can change a cutaway while the canvas is
    // offscreen. Update its projected buttons once, then suspend rendering.
    if (!loaded || (!inFrame && previous === v && !transition)) return;
    const firstFrame = !previous;
    if (lifting(v)) c = primerClock(v.resetPhase);
    const engaged = c.engaged === 1;
    if (previous !== v || lastContact !== engaged || lastSetting !== c.setting)
      configure(v, engaged, c.setting);
    const dt = Math.max(0, now - last);
    last = now;
    // A full reset can fit between draws while the train is paused or
    // exhausted. A subsequent start and stop can even restore the status.
    const recorderChanged =
      c.status !== lastStatus ||
      (c.releases === lastRelease && c.recorded !== lastRecorded);
    if (
      !recorderChanged &&
      !dirty &&
      !transition &&
      (c.paused || c.setting) &&
      c.releases === lastRelease &&
      // The jumper can finish a step after the crown stops the train.
      c.minuteCarry === lastMinuteCarry &&
      c.stroke === lastStroke &&
      c.turns === lastTurns &&
      c.offset === lastOffset &&
      c.lift === lastLift &&
      // Two reversals between draws can restore the same lift with
      // the selector bearing on the opposite sides of its clearances.
      c.selector === lastSelector &&
      !separating &&
      c.engaged === lastArm &&
      !c.hammer &&
      !lastHammer &&
      lastPause
    )
      return;
    const opening = animateCamera(now);
    if (
      recorderChanged ||
      lastStroke !== c.stroke ||
      lastMinuteCarry !== c.minuteCarry ||
      lastTurns !== c.turns ||
      lastLift !== c.lift ||
      lastSelector !== c.selector ||
      lastOffset !== c.offset
    )
      shadowDirty = true;
    lastStroke = c.stroke;
    lastTurns = c.turns;
    lastLift = c.lift;
    lastSelector = c.selector;
    lastOffset = c.offset;
    if (separating) {
      const step = reduced.matches ? 1 : dt / 95;
      if (v.spread) springRelease = Math.min(1, springRelease + step);
      separating = !!v.spread && springRelease < 1;
      // Opening shares the camera clock. Once interrupted, ordinary gap
      // interpolation takes over from the actual on-screen positions.
      const offset = (z = 0) =>
        opening === undefined ? z : openingOffset(z, opening);
      let mix =
        opening !== undefined || reduced.matches
          ? 1
          : separating
            ? 0
            : 1 - Math.exp(-dt / 125);
      if (opening !== undefined && opening < 1) separating = true;
      // Snap the whole stack on one frame. Individual rounding can
      // leave a seat inside its shaft just before the two meet.
      if (
        mix > 0 &&
        mix < 1 &&
        Object.values(nodes).every(
          (n) =>
            Math.abs(
              n.position.z - n.userData.z - (layerOffsets[n.name] ?? 0)
            ) *
              (1 - mix) <
            0.001
        )
      )
        mix = 1;
      // Only Z changes. A per-assembly gap must never shear a wheel
      // from its pinion or a hammer from its two contact faces.
      let half = v.dial ? 17 : winding(v) ? 19 : 27;
      for (const [name, n] of Object.entries(nodes)) {
        const z = layerOffsets[name] ?? 0;
        const goal = n.userData.z + offset(z);
        n.position.z =
          mix === 1 ? goal : T.MathUtils.lerp(n.position.z, goal, mix);
        if (n.position.z !== goal) separating = true;
        if (v.spread && n.visible) {
          const { radius, halfDepth, midZ } = n.userData;
          // Bound the orbit of each part about its shaft, including
          // the exposed ends of its staff. Keep room to rotate the stack.
          const distance = winding(v)
            ? Math.hypot(n.position.x + 6, n.position.y - 2)
            : Math.hypot(n.position.x, n.position.y);
          half = Math.max(
            half,
            Math.hypot(
              radius + distance,
              Math.abs(
                (opening === undefined ? n.position.z : n.userData.z + z) + midZ
              ) + halfDepth
            )
          );
        }
      }
      // In the open crown cutaway there is no lid layer. The wall and
      // its catch stay on the barrel even when the local gap changes.
      for (const { mesh, drive, seat } of seats) {
        const target = Object.hasOwn(layerOffsets, seat.name)
          ? offset(layerOffsets[seat.name]) - offset(layerOffsets[drive.name])
          : 0;
        mesh.position.z = separating
          ? T.MathUtils.lerp(mesh.position.z, target, mix)
          : target;
      }
      if (!v.spread && !separating && springRelease > 0) {
        springRelease = Math.max(0, springRelease - step);
        separating = springRelease > 0;
      }
      if (v.spread) {
        explodedHalf = half * 1.055;
        resizeCamera(
          canvas.clientWidth || 1,
          canvas.clientHeight || 1,
          v,
          opening
        );
      }
      shadowDirty = true;
    }
    plates.set(
      nodes.dial.position.z - 3.32,
      nodes.plate.position.z - 2,
      nodes.bridge.position.z + 2,
      overview(v)
        ? T.MathUtils.smoothstep(Math.abs(nodes.dial.position.z), 0, 12)
        : 0
    );
    const { rotation, coupling, translation, axial, compaction } = pose(
      c,
      hearts(v) ? v.resetPhase : undefined
    );
    for (const [name, [x, y]] of Object.entries(translation)) {
      nodes[name].position.x = x;
      nodes[name].position.y = y;
    }
    for (const [name, x] of Object.entries(axial)) nodes[name].rotation.x = x;
    for (const [name, angle] of Object.entries(rotation))
      nodes[name].rotation.z = angle;

    if (nodes.tripSpring.visible)
      updateYokeSpring(
        rotation.resetTrip,
        nodes.resetTrip.position.z - nodes.tripSpring.position.z
      );
    if (nodes.minuteLeaf.visible) updateMinuteLeaf(rotation.minuteJumper);
    if (nodes.yokeSpring.visible) updateSelectorSpring(rotation.yokeSpring);
    if (nodes.settingBridge.visible) updateSettingFinger(rotation.settingLever);
    if (nodes.camJumper.visible) updateCamJumper(rotation.camJumper);
    if (nodes.hammerSpring.visible) updateHammerSpring(rotation.hammerSpring);
    if (nodes.lockSpring.visible) updateLockSpring(rotation.lockSpring);
    if (nodes.boltSpring.visible) updateCatch(rotation.boltSpring);
    if (nodes.coil.visible) updateSpring(compaction, springRelease);
    const activeStroke = c.stroke > 0 && !v.spread;
    const progress = 1 - c.stroke;
    const impulse = escapementPhase(c);
    for (const mesh of meshes) {
      const name = mesh.parent?.name ?? "";
      if (mesh.userData.fixed && mesh.parent)
        mesh.rotation.z = -mesh.parent.rotation.z;
      if (mesh.userData.contact === "windingHook")
        mesh.rotation.z = hookRegistration(c.preload);
      if (mesh.userData.contact === "runnerStaff")
        mesh.rotation.z = rotation.heart - rotation.runner;
      const u = mesh.material.uniforms;

      let pulse = 0;
      if (hourReset(v)) {
        if (
          ["lowerPusher", "lowerPusherRod"].includes(name) &&
          v.resetPhase > 0 &&
          v.resetPhase < 0.64
        )
          pulse = 0.64;
        if (name === "hourSlide" && resetStroke(v.resetPhase) >= takeUp)
          pulse = 0.78;
        if (name === "hourHammer" && v.resetPhase > 0.61 && v.resetPhase < 0.85)
          pulse = 0.54;
      } else if (hearts(v)) {
        const t = v.resetPhase;
        if (
          t > 0.03 &&
          t < 0.8 &&
          (t < 0.18
            ? ["lowerLever", "hammerBolt", "boltSpring"].includes(name)
            : t < 0.42
              ? name === "hammer" || name === "hammerFeet"
              : name === "heart" || name === "minuteHeart")
        )
          pulse = name === "heart" || name === "minuteHeart" ? 0.12 : 0.6;
      } else if (activeStroke && (pushers(v) || v.section === "chronograph")) {
        const sequence =
          c.pusher === "upper"
            ? startSequence
            : c.hammer > 0
              ? resetSequence
              : repeatSequence;
        const at = sequence[name];
        if (at !== undefined)
          pulse = Math.max(0, 1 - Math.abs(progress - at) / 0.365) * 0.87;
      }
      if (winding(v) && name === "balanceStop") pulse = c.setting ? 0.92 : 0.35;
      if (winding(v)) {
        if (
          c.lift > 0 &&
          c.lift < 1 &&
          ["settingLever", "yoke", "slidingPinion", "stem", "crown"].includes(
            name
          )
        )
          pulse = 0.7;
        if (
          c.turns !== c.turnsTarget &&
          [
            "crown",
            "stem",
            "ratchet",
            "arbor",
            "windingWheel",
            "windingPinion",
            "click",
            "clickSpring",
          ].includes(name)
        )
          pulse = 0.6;
        if (
          c.offset !== c.offsetTarget &&
          [
            "crown",
            "stem",
            "settingGear",
            "settingIdler",
            "cannon",
            "hourWheel",
            "motion",
          ].includes(name)
        )
          pulse = 0.57;
      }
      if (regulatorView(v)) {
        const face = mesh.userData.contact;
        if (face) {
          const active =
            impulse.locked || impulse.unlocking
              ? [impulse.direct ? "entry" : "exit", "long"]
              : impulse.direct
                ? ["long", "direct"]
                : ["short", "middle", "pin", "hornLeft", "hornRight"];
          if (impulse.unlocking) active.push("pin", "hornLeft", "hornRight");
          if (impulse.locked)
            active.push(
              rotation.fork < 0 ? "bankNegative" : "bankPositive",
              "forkTail"
            );
          if (active.includes(face)) pulse = impulse.locked ? 0.46 : 0.8;
        }
      }
      u.pulse.value = pulse;
    }
    anchor.visible = v.section === "hairspring";
    if (nodes.spring.visible) updateHair(rotation.balance);
    nodes.coupling.position.set(...coupling, nodes.coupling.position.z);
    if (lastArm !== c.engaged || c.hammer || lastHammer || c.stroke)
      shadowDirty = true;
    lastArm = c.engaged;
    lastStatus = c.status;
    lastRecorded = c.recorded;
    lastHammer = c.hammer;
    lastMinuteCarry = c.minuteCarry;
    lastRelease = c.releases;
    lastPause = c.paused || c.setting;
    if (shadowDirty && !v.study && !v.dial && !v.spread && !scales.visible) {
      scene.overrideMaterial = depthMaterial;
      renderer.setRenderTarget(target);
      renderer.render(scene, depthCamera);
      renderer.setRenderTarget(null);
      scene.overrideMaterial = null;
      shadowDirty = false;
    }
    activeCamera = lens(v);
    renderer.render(scene, activeCamera);
    if (firstFrame) events.ready();
    labels(v);
    contact.hidden = true;
    if (
      ((v.mode === "Chronograph" && v.clutchView !== "Teeth") ||
        (v.section === "chronograph" && !v.spread)) &&
      !v.dial &&
      !hearts(v) &&
      !hourLive(v) &&
      !braking(v) &&
      (v.clutchView !== "Movement" || v.labels) &&
      !inputPath(v) &&
      v.selected !== "switchTail"
    ) {
      const p = new T.Vector3(...meshPoint(c.engaged), 2.67).project(
        activeCamera
      );
      if (Math.abs(p.x) < 0.91 && Math.abs(p.y) < 0.82) {
        contact.style.left = 50 + 50 * p.x + "%";
        contact.style.top = 50 - 50 * p.y + "%";
        contact.hidden = false;
      }
    }
    dirty = false;
  }
  function destroy() {
    disposed = true;
    loader.manager.abort();
    canvas.removeEventListener("pointerdown", down);
    canvas.removeEventListener("pointerup", up);
    canvas.removeEventListener("webglcontextlost", events.failure);
    observer.disconnect();
    visibility.disconnect();
    controls.dispose();
    dispose(scene);
    depthMaterial.dispose();
    target.dispose();
    underside.dispose();
    renderer.dispose();
  }
  return { draw, destroy, zoom, rotate };
}
