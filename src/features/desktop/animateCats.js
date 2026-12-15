// Keep the same ink on screen from the resting pose through the whole flick.
let portraitCount = 0;
export function animateCats(element) {
  const key = "cat-ink-" + ++portraitCount;
  const eye = (
    x,
    y,
    angle,
    size
  ) => `<g transform="translate(${x} ${y}) rotate(${angle}) scale(${size})">
   <clipPath id="${key}-${x}"><ellipse rx="19.5" ry="18.5"/></clipPath>
   <g clip-path="url(#${key}-${x})"><path class="lids" fill="url(#${key})"/><path class="crease" d="M-14 0 Q0 12 14 0" fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round"/></g></g>`;
  element.innerHTML = `<svg aria-hidden="true" viewBox="0 0 1536 1024" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg">
   <defs><pattern id="${key}" width="13" height="13" patternUnits="userSpaceOnUse"><rect width="13" height="13" fill="#050505"/><path fill="#fff" d="M1 1h2v3H1zm6 6h3v3H7z"/></pattern></defs>
   <g class="mittens" opacity="0">${eye(789, 113, -3, 0.96)}${eye(857, 113, 3, 0.96)}</g>
   <g class="charcoal" opacity="0">${eye(1089, 409, 16, 1.04)}${eye(1154, 430, 17, 1.06)}</g>
   <g class="curl">
    <path fill="#fff" d="M1257 432H1420V552H1330V521H1257Z"/>
    <path class="silhouette" fill="#030303"/><path class="fur" fill="#fff"/>
   </g></svg>`;
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const parts = [...element.querySelector("svg").children].slice(1);
  let visible = false,
    frame,
    timer,
    running = false;
  function reset() {
    clearTimeout(timer);
    cancelAnimationFrame(frame);
    running = false;
    parts[0].setAttribute("opacity", "0");
    parts[1].setAttribute("opacity", "0");
    flick(0);
  }
  function blink(node, t) {
    const close = Math.min(1, t / 0.32, (1 - t) / 0.48),
      amount = close * close * (3 - 2 * close);
    const a = -23 + 24 * amount,
      b = 24 - 25 * amount;
    for (const path of node.querySelectorAll(".lids"))
      path.setAttribute(
        "d",
        `M-22 -22H22V${a}Q0 ${a + 13 * amount} -22 ${a}Z M-22 22H22V${b}Q0 ${b + 13 * amount} -22 ${b}Z`
      );
    for (const line of node.querySelectorAll(".crease"))
      line.setAttribute("opacity", Math.max(0, amount * 6 - 5));
  }
  // Center and radius of the last curl in the illustration's coordinate system.
  const curl = [
    [1289, 531, 25],
    [1290, 518, 25.5],
    [1294, 505, 25],
    [1301, 494, 25],
    [1311, 485, 25],
    [1323, 479, 24.6],
    [1335, 476, 24],
    [1347, 477, 23.5],
    [1358, 481, 22.5],
    [1366, 489, 21.6],
    [1371, 499, 20.5],
    [1373, 509, 20],
    [1371, 517, 19.5],
    [1367, 523, 18.5],
    [1361, 528, 17.5],
  ];
  function ease(t) {
    const x = Math.max(0, Math.min(1, t));
    return x * x * (3 - 2 * x);
  }
  // Fixed ink marks in each link's local coordinates, from shadow to highlight.
  const stipple = [];
  const rows = [
    [-0.48, 8, 1.65],
    [-0.25, 7, 1.85],
    [-0.03, 6, 2.05],
    [0.18, 6, 2.35],
    [0.38, 5.5, 2.65],
    [0.56, 5.4, 2.8],
    [0.71, 6, 2.25],
  ];
  rows.forEach(([offset, spacing, size], row) => {
    let at = 2 + ((row * 3) % 5);
    for (let i = 1; i < curl.length; i++) {
      const [x, y] = curl[i],
        prev = curl[i - 1];
      const span = Math.hypot(x - prev[0], y - prev[1]) * (1 + 0.49 * offset);
      for (; at < span; at += spacing) {
        const n = i * 7 + row * 19 + at,
          u = at / span;
        const fade = ease((i + u - 8) / 6),
          w = size * (1 + 0.15 * Math.cos(n)) * (1 - 0.19 * fade);
        const across = offset * (1 - 0.19 * fade) + 0.05 * Math.sin(n * 4);
        stipple.push([
          i,
          u,
          across,
          "l" +
            (w * 0.65).toFixed(1) +
            " " +
            (w * 0.55).toFixed(1) +
            " -" +
            (w * 0.56).toFixed(1) +
            " " +
            (w * 0.66).toFixed(1) +
            " -" +
            (w * 0.65).toFixed(1) +
            " -" +
            (w * 0.61).toFixed(1) +
            "Z",
        ]);
      }
      at -= span;
    }
  });
  const silhouette = parts[2].querySelector(".silhouette"),
    fur = parts[2].querySelector(".fur");
  function flick(t) {
    // Rotate fixed-length links. A small lift at the arch leads the opening of the tip.
    const bones = [curl[0]];
    for (let i = 1; i < curl.length; i++) {
      const [x, y, r] = curl[i],
        dx = x - curl[i - 1][0],
        dy = y - curl[i - 1][1];
      const s = (i - 0.5) / (curl.length - 1),
        p = t - 0.13 * s;
      const lift = ease(p / 0.245) * ease((0.87 - p) / 0.625);
      const angle =
        -lift * (0.13 * ease(s / 0.48) + 0.98 * ease((s - 0.48) / 0.56));
      const c = Math.cos(angle),
        k = Math.sin(angle),
        prev = bones[i - 1];
      bones.push([prev[0] + dx * c - dy * k, prev[1] + dx * k + dy * c, r]);
    }
    const edges = bones.map(([x, y, r], i) => {
      const before = bones[Math.max(0, i - 1)],
        after = bones[Math.min(bones.length - 1, i + 1)];
      const dx = after[0] - before[0],
        dy = after[1] - before[1],
        len = Math.hypot(dx, dy);
      const nx = i ? dy / len : -1,
        ny = i ? -dx / len : 0;
      return [
        [x + nx * r, y + ny * r],
        [x - nx * r, y - ny * r],
      ];
    });
    function contour(points) {
      let d = points[0].join(" ");
      for (let i = 1; i < points.length - 1; i++) {
        const [x, y] = points[i],
          next = points[i + 1];
        d +=
          " Q" +
          x +
          " " +
          y +
          " " +
          (x + next[0]) / 2 +
          " " +
          (y + next[1]) / 2;
      }
      return d + " L" + points.at(-1).join(" ");
    }
    const outer = edges.map((e) => e[0]),
      inner = edges.map((e) => e[1]).reverse();
    const radius = bones.at(-1)[2];
    silhouette.setAttribute(
      "d",
      "M" +
        contour(outer) +
        " A" +
        radius +
        " " +
        radius +
        " 0 0 1 " +
        contour(inner) +
        "Z"
    );
    let ink = "";
    for (const [i, u, offset, d] of stipple) {
      const [a, b] = edges[i - 1],
        [c, e] = edges[i],
        f = (1 + offset) / 2;
      const x =
        (a[0] * f + b[0] * (1 - f)) * (1 - u) + (c[0] * f + e[0] * (1 - f)) * u;
      const y =
        (a[1] * f + b[1] * (1 - f)) * (1 - u) + (c[1] * f + e[1] * (1 - f)) * u;
      ink += "M" + x.toFixed(1) + " " + y.toFixed(1) + d;
    }
    const [x, y] = bones.at(-1),
      [px, py] = bones.at(-2),
      length = Math.hypot(x - px, y - py);
    const dx = (x - px) / length,
      dy = (y - py) / length;
    for (const [along, across] of [
      [3, -5],
      [5, 2],
      [4, 8],
      [9, -1],
      [9, 5],
    ]) {
      ink +=
        "M" +
        (x + along * dx + across * dy).toFixed(1) +
        " " +
        (y + along * dy - across * dx).toFixed(1) +
        "l1.2 1-1 1.4-1.2-1Z";
    }
    fur.setAttribute("d", ink);
  }
  flick(0);
  function queue() {
    const time = performance.now(),
      next = parts.map(
        (p, i) => time + [1800, 5900, 3400][i] + Math.random() * 650
      );
    function wait() {
      const i = next.indexOf(Math.min(...next)),
        tail = i === 2;
      timer = setTimeout(
        () => {
          const node = parts[i],
            duration = tail ? 845 : i === 0 ? 285 : 235,
            start = performance.now();
          function draw(now) {
            const t = Math.min(1, Math.max(0, (now - start) / duration));
            if (t >= 1) {
              if (tail) flick(0);
              else node.setAttribute("opacity", "0");
              next[i] =
                now +
                (tail ? 13000 : 7400) +
                Math.random() * (tail ? 9500 : 5200);
              wait();
              return;
            }
            if (tail) flick(t);
            else {
              blink(node, t);
              node.setAttribute("opacity", "1");
            }
            frame = requestAnimationFrame(draw);
          }
          draw(start);
        },
        Math.max(120, next[i] - performance.now())
      );
    }
    wait();
  }
  const update = () => {
    if (!visible || document.hidden || motion.matches) {
      reset();
      return;
    }
    if (!running) {
      running = true;
      queue();
    }
  };
  const observer = new IntersectionObserver((entries) => {
    visible = entries.at(-1).isIntersecting;
    update();
  });
  observer.observe(element);
  motion.addEventListener("change", update);
  document.addEventListener("visibilitychange", update);
  return () => {
    visible = false;
    observer.disconnect();
    motion.removeEventListener("change", update);
    document.removeEventListener("visibilitychange", update);
    reset();
  };
}
