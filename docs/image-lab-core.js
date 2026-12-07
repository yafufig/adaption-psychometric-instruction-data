(() => {
  const TAU = 2 * Math.PI;
  const DIMS = ["E", "A", "ES", "O", "extremity", "acquiescence"];
  const NAMES = {E: "Extraversion", A: "Agreeableness", ES: "Emotional stability", O: "Openness", extremity: "Extreme answers", acquiescence: "Agreement bias"};
  const clamp = (x, lo = -1, hi = 1) => Math.max(lo, Math.min(hi, x));
  const lerp = (t, lo, hi) => lo + (hi - lo) * (clamp(t) + 1) / 2;
  const to15 = z => 3 + 2 * z;
  const palette = (t, a, b, c, d) => a.map((v, i) => clamp(v + b[i] * Math.cos(TAU * (c[i] * t + d[i])), 0, 1));
  const superformula = (t, m, n1, n2, n3) => Math.pow(Math.pow(Math.abs(Math.cos(m * t / 4)), n2) + Math.pow(Math.abs(Math.sin(m * t / 4)), n3) + 1e-9, -1 / n1);

  function rng(seed) {
    let state = seed >>> 0;
    const uniform = () => {
      state += 0x6D2B79F5;
      let x = state;
      x = Math.imul(x ^ x >>> 15, x | 1);
      x ^= x + Math.imul(x ^ x >>> 7, x | 61);
      return ((x ^ x >>> 14) >>> 0) / 4294967296;
    };
    const normal = () => {
      const u = Math.max(uniform(), 1e-12), v = uniform();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(TAU * v);
    };
    return {uniform, normal};
  }

  function prep(canvas) {
    const ctx = canvas.getContext("2d");
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.fillStyle = "#fff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    return ctx;
  }

  function poly(ctx, points, fill = "#444", stroke = null, width = 1) {
    if (!points.length) return;
    ctx.beginPath();
    ctx.moveTo(points[0][0], points[0][1]);
    for (let i = 1; i < points.length; i++) ctx.lineTo(points[i][0], points[i][1]);
    ctx.closePath();
    if (fill) {ctx.fillStyle = fill; ctx.fill();}
    if (stroke) {ctx.strokeStyle = stroke; ctx.lineWidth = width; ctx.stroke();}
  }

  function hls(h, l, s) {
    h = ((h % 1) + 1) % 1;
    if (s === 0) {const v = Math.round(l * 255); return [v, v, v];}
    const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
    const p = 2 * l - q;
    const f = t => {
      t = ((t % 1) + 1) % 1;
      if (t < 1 / 6) return p + (q - p) * 6 * t;
      if (t < 1 / 2) return q;
      if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6;
      return p;
    };
    return [f(h + 1 / 3), f(h), f(h - 1 / 3)].map(v => Math.round(clamp(v, 0, 1) * 255));
  }

  function profileFromRatings(items, ratings) {
    const z = {E: 0, A: 0, ES: 0, O: 0, extremity: 0, acquiescence: 0};
    const domains = new Set(items.map(item => item.domain));
    for (const domain of domains) {
      const subset = items.map((item, i) => ({item, rating: ratings[i]})).filter(row => row.item.domain === domain);
      const keyed = subset.reduce((sum, row) => sum + (row.item.key > 0 ? row.rating : 6 - row.rating), 0) / subset.length;
      const short = {Extraversion: "E", Agreeableness: "A", "Emotional Stability": "ES", Openness: "O"}[domain];
      if (short) z[short] = (keyed - 3) / 2;
    }
    z.extremity = 2 * ratings.filter(value => value === 1 || value === 5).length / ratings.length - 1;
    z.acquiescence = ratings.reduce((sum, value) => sum + value, 0) / ratings.length / 2 - 1.5;
    return Object.fromEntries(DIMS.map(key => [key, clamp(z[key])]));
  }

  function renderL0(canvas, z) {
    const ctx = prep(canvas);
    ctx.fillStyle = "#222";
    ctx.font = "15px monospace";
    ctx.textBaseline = "middle";
    DIMS.forEach((key, i) => ctx.fillText(`${NAMES[key]}: ${to15(z[key]).toFixed(1)} / 5`, 24, 54 + i * 48));
  }

  function renderL1a(canvas, z, state) {
    const ctx = prep(canvas);
    const ratings = state.ratings;
    const items = state.items;
    const left = Math.min(212, canvas.width * 0.56), top = 14, row = (canvas.height - 34) / 20;
    const width = canvas.width - left - 20;
    ctx.font = "7px sans-serif";
    ctx.textBaseline = "middle";
    for (let tick = 1; tick <= 5; tick++) {
      const x = left + width * (tick - 0.5) / 5;
      ctx.strokeStyle = "#ddd";
      ctx.lineWidth = 0.7;
      ctx.beginPath();ctx.moveTo(x, 8);ctx.lineTo(x, canvas.height - 20);ctx.stroke();
      ctx.fillStyle = "#555";
      ctx.font = tick === 1 || tick === 5 ? "7px sans-serif" : "8px sans-serif";
      ctx.fillText(tick === 1 ? "1\ndisagree" : tick === 5 ? "5\nagree" : String(tick), x - 5, canvas.height - 10);
    }
    ratings.forEach((rating, i) => {
      const y = top + i * row;
      const bar = width * (rating - 0.5) / 5;
      ctx.fillStyle = "#555";
      ctx.fillRect(left, y, bar, row * 0.65);
      ctx.fillStyle = "#222";
      const statement = items[i] ? `${i + 1}. ${items[i].text_en}` : `${i + 1}. Item`;
      ctx.fillText(statement, 5, y + row * 0.34, left - 8);
    });
    ctx.strokeStyle = "#aaa";
    ctx.strokeRect(left, 8, width, canvas.height - 28);
  }

  function renderL1Agg(canvas, z) {
    const ctx = prep(canvas);
    const labels = ["E", "A", "ES", "O", "ext", "acq"];
    DIMS.forEach((key, i) => {
      const y = 34 + i * 54;
      ctx.fillStyle = "#555";
      ctx.fillRect(92, y, to15(z[key]) * 47, 24);
      ctx.fillStyle = "#222";
      ctx.font = "12px sans-serif";
      ctx.fillText(labels[i], 20, y + 13);
      ctx.font = "10px sans-serif";
      ctx.fillText(to15(z[key]).toFixed(1), 335, y + 13);
    });
    ctx.strokeStyle = "#999";
    for (let tick = 1; tick <= 5; tick++) {
      const x = 92 + tick * 47;
      ctx.beginPath();ctx.moveTo(x, 18);ctx.lineTo(x, 344);ctx.stroke();
      ctx.fillStyle = "#666";ctx.fillText(String(tick), x - 3, 362);
    }
  }

  function renderRadar(canvas, z) {
    const ctx = prep(canvas), cx = canvas.width / 2, cy = canvas.height / 2, radius = canvas.width * 0.34;
    const angles = DIMS.map((_, i) => i * TAU / 6 - Math.PI / 2);
    for (const level of [0.25, 0.5, 0.75, 1]) {
      poly(ctx, angles.map(angle => [cx + radius * level * Math.cos(angle), cy + radius * level * Math.sin(angle)]), null, "#ddd", 0.8);
    }
    angles.forEach(angle => {
      ctx.beginPath();ctx.moveTo(cx, cy);ctx.lineTo(cx + radius * Math.cos(angle), cy + radius * Math.sin(angle));ctx.strokeStyle = "#ddd";ctx.stroke();
    });
    poly(ctx, angles.map((angle, i) => {
      const r = radius * (z[DIMS[i]] + 1) / 2;
      return [cx + r * Math.cos(angle), cy + r * Math.sin(angle)];
    }), "rgba(30,100,180,.45)", "#174a80", 2);
    ctx.font = "12px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    angles.forEach((angle, i) => {
      ctx.fillStyle = "#222";
      ctx.fillText(["E", "A", "ES", "O", "ext", "acq"][i], cx + (radius + 25) * Math.cos(angle), cy + (radius + 25) * Math.sin(angle));
    });
    ctx.textAlign = "left";
  }

  function renderFace(canvas, z) {
    const ctx = prep(canvas), cx = canvas.width / 2, cy = canvas.height / 2 + 10, scale = canvas.width / 300;
    ctx.save();ctx.translate(cx, cy);ctx.scale(scale, scale);
    const head = 0.85 + 0.12 * z.E;
    ctx.fillStyle = "#fae0bd";ctx.strokeStyle = "#555";ctx.lineWidth = 1.5;
    ctx.beginPath();ctx.ellipse(0, 0, head * 85, head * 100, 0, 0, TAU);ctx.fill();ctx.stroke();
    const eyeH = 0.08 + 0.1 * (z.E + 1) / 2;
    for (const side of [-1, 1]) {
      ctx.fillStyle = "#fff";
      ctx.beginPath();ctx.ellipse(side * 30, -20, 11, eyeH * 50, 0, 0, TAU);ctx.fill();ctx.stroke();
      ctx.fillStyle = "#222";
      ctx.beginPath();ctx.ellipse(side * 30, -20, 4, Math.min(4, eyeH * 50), 0, 0, TAU);ctx.fill();
      const tilt = -0.12 * z.ES;
      ctx.beginPath();ctx.moveTo(side * 45, -42);ctx.lineTo(side * 15, -42 + tilt * 50 * side);ctx.stroke();
    }
    ctx.strokeStyle = "#993333";ctx.lineWidth = 2.5;
    ctx.beginPath();
    for (let i = 0; i <= 50; i++) {
      const t = -0.35 + 0.7 * i / 50;
      const y = 40 - z.A * 0.6 * (0.35 ** 2 - t ** 2) * 200;
      if (i === 0) ctx.moveTo(t * 100, y); else ctx.lineTo(t * 100, y);
    }
    ctx.stroke();
    const count = Math.floor(3 + 9 * (z.O + 1) / 2);
    ctx.strokeStyle = "#444";ctx.lineWidth = 1.2;
    for (let i = 0; i < count; i++) {
      const x0 = -60 + 120 * i / Math.max(count - 1, 1);
      ctx.beginPath();
      for (let j = 0; j <= 30; j++) {
        const t = j / 30, x = x0 + 8 * Math.sin(t * (2 + 6 * (z.O + 1) / 2) * Math.PI) * t;
        const y = -head * 92 - 25 * t;
        if (j === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    ctx.restore();
  }

  function renderAndrews(canvas, z) {
    const ctx = prep(canvas), x = DIMS.map(key => z[key]);
    ctx.strokeStyle = "#19733c";ctx.lineWidth = 2;
    ctx.beginPath();
    for (let i = 0; i <= 300; i++) {
      const t = -Math.PI + TAU * i / 300;
      const f = x[0] / Math.sqrt(2) + x[1] * Math.sin(t) + x[2] * Math.cos(t) + x[3] * Math.sin(2 * t) + x[4] * Math.cos(2 * t) + x[5] * Math.sin(3 * t);
      const px = 20 + (canvas.width - 40) * i / 300, py = canvas.height / 2 - f * canvas.height / 8;
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.stroke();
    ctx.strokeStyle = "#ddd";ctx.lineWidth = 1;
    ctx.beginPath();ctx.moveTo(20, canvas.height / 2);ctx.lineTo(canvas.width - 20, canvas.height / 2);ctx.stroke();
  }

  function renderColour(canvas, z) {
    const ctx = prep(canvas), image = ctx.createImageData(100, 100);
    const light = 0.5 + 0.3 * (0.6 * z.E + 0.4 * z.ES);
    const sat = 0.45 + 0.45 * z.E;
    const hue = z.A > 0 ? 0.08 : 0.6;
    for (let y = 0; y < 100; y++) for (let x = 0; x < 100; x++) {
      const g = -1 + 2 * x / 99;
      const rgb = hls(hue + 0.05 * z.O * g, clamp(light + 0.1 * g * z.extremity, 0, 1), clamp(sat, 0, 1));
      const i = (y * 100 + x) * 4;
      image.data[i] = rgb[0];image.data[i + 1] = rgb[1];image.data[i + 2] = rgb[2];image.data[i + 3] = 255;
    }
    ctx.putImageData(image, 0, 0);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(canvas, 0, 0, 100, 100, 0, 0, canvas.width, canvas.height);
  }

  function renderL4v1(canvas, z) {
    const ctx = prep(canvas), points = [];
    for (let i = 0; i < 600; i++) {
      const th = i / 600 * TAU;
      const spike = (1 - z.A) / 2 * 0.55, jag = (1 - z.ES) / 2 * 0.06;
      let r = 1 + 0.18 * Math.cos(3 * th) * (1 - spike) + spike * (Math.abs(((7 * th / TAU) % 1) - 0.5) * 2 - 0.5) * 2;
      r += jag * Math.sin(40 * th);
      points.push([canvas.width / 2 + r * 0.7 * 110 * Math.cos(th), canvas.height / 2 + r * 0.7 * 110 * Math.sin(th)]);
    }
    poly(ctx, points, "#444");
  }

  function starRadius(th) {
    const k = 7, inner = 0.38, seg = Math.PI / k, phi0 = Math.PI / 2;
    const j = Math.floor((((th - phi0) % TAU + TAU) % TAU) / seg);
    const a0 = phi0 + j * seg, a1 = phi0 + (j + 1) * seg;
    const r0 = j % 2 === 0 ? 1 : inner, r1 = j % 2 === 0 ? inner : 1;
    const p0 = [r0 * Math.cos(a0), r0 * Math.sin(a0)], d = [r1 * Math.cos(a1) - p0[0], r1 * Math.sin(a1) - p0[1]];
    const u = [Math.cos(th), Math.sin(th)];
    const cross = (a, b) => a[0] * b[1] - a[1] * b[0];
    return cross(p0, d) / cross(u, d);
  }

  const RAG_FREQS = [29, 37, 43, 53, 61, 71];
  const RAG_PHASES = [0.37, 2.11, 4.02, 1.29, 5.53, 3.18];
  function rag(th, freqs = RAG_FREQS) {
    const value = t => freqs.reduce((sum, f, i) => sum + Math.sin(f * t + RAG_PHASES[i]), 0);
    let norm = 0;
    for (let i = 0; i < 4000; i++) norm = Math.max(norm, Math.abs(value(i / 4000 * TAU)));
    return value(th) / (norm || 1);
  }

  function renderL4v23(canvas, z, normalizeArea) {
    const ctx = prep(canvas), s = clamp((1 - z.A) / 2, 0, 1), g = 0.09 * clamp((1 - z.ES) / 2, 0, 1);
    const raw = [];
    for (let i = 0; i < 1400; i++) {
      const th = i / 1400 * TAU, r = (1 - s) + s * starRadius(th);
      raw.push(r);
    }
    const areaScale = normalizeArea ? Math.sqrt(Math.PI / (0.5 * raw.reduce((sum, r) => sum + r * r, 0) / raw.length * TAU)) : 1;
    const scale = normalizeArea ? 0.66 : 1;
    const points = raw.map((r0, i) => {
      const th = i / raw.length * TAU, r = r0 * areaScale * (1 + g * rag(th)) * scale * 110;
      return [canvas.width / 2 + r * Math.cos(th), canvas.height / 2 + r * Math.sin(th)];
    });
    poly(ctx, points, "#444");
  }

  function renderL4v45(canvas, z, version) {
    const ctx = prep(canvas), s = clamp((1 - z.A) / 2, 0, 1), o = clamp(z.O);
    const lobes = o > 0 ? 5 : 2, raggedAmp = version === 5 ? 0.22 : 0.09;
    const freqs = version === 5 ? [11, 13, 17, 19, 23, 29] : RAG_FREQS;
    const raw = [];
    for (let i = 0; i < 1400; i++) {
      const th = i / 1400 * TAU;
      let r = (1 - s) + s * starRadius(th);
      r *= 1 + 0.25 * Math.abs(o) * Math.cos(lobes * (th - Math.PI / 2));
      raw.push(r);
    }
    const areaScale = Math.sqrt(Math.PI / (0.5 * raw.reduce((sum, r) => sum + r * r, 0) / raw.length * TAU));
    const size = 0.38 + (0.58 - 0.38) * (z.E + 1) / 2;
    const g = raggedAmp * clamp((1 - z.ES) / 2, 0, 1);
    const points = raw.map((r0, i) => {
      const th = i / raw.length * TAU, r = r0 * areaScale * (1 + g * rag(th, freqs));
      let x = size * r * Math.cos(th) * 115, y = size * r * Math.sin(th) * 115;
      x += 0.3 * clamp(z.acquiescence) * y;
      return [canvas.width / 2 + x, canvas.height / 2 + y];
    });
    const t = (z.extremity + 1) / 2;
    const width = version === 5 ? 0.3 + 1.7 * t : 0.3 + 3.2 * t;
    const grey = Math.round(255 * (0.5 - 0.5 * t));
    poly(ctx, points, "#777", `rgb(${grey},${grey},${grey})`, width);
  }

  function renderComposition(canvas, z, state) {
    const ctx = prep(canvas), random = rng(state.seed);
    const count = Math.round(lerp(z.E, 3, 25)), sides = lerp(z.O, 3, 9), shift = lerp(-z.ES, 0, 0.3);
    for (let i = 0; i < count; i++) {
      const c = [random.normal() * 0.18 + shift, random.normal() * 0.18 + shift];
      const s = 0.04 + random.uniform() * 0.08, m = Math.floor(3 + random.uniform() * (Math.floor(sides) - 2));
      const rotation = random.uniform() * TAU + shift * random.normal() * 2;
      const points = [];
      for (let j = 0; j < m; j++) {
        const a = rotation + j / m * TAU;
        points.push([canvas.width * (0.5 + c[0] + s * Math.cos(a)), canvas.height * (0.5 + c[1] + s * Math.sin(a))]);
      }
      ctx.globalAlpha = 0.85;
      poly(ctx, points, "#444");
    }
    ctx.globalAlpha = 1;
  }

  function quaternion(random) {
    const q = [random.normal(), random.normal(), random.normal(), random.normal()];
    const norm = Math.hypot(...q);
    return q.map(v => v / norm);
  }

  function rotation(random) {
    const [w, x, y, z] = quaternion(random);
    return [
      [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ];
  }

  function smoothNoise(p, freqs, phases) {
    return freqs.reduce((sum, f, i) => sum + Math.sin(p[0] * f[0] + p[1] * f[1] + p[2] * f[2] + phases[i]), 0) / freqs.length;
  }

  function sceneParams(z, nuisance, seed, overrides = {}) {
    const random = rng(seed), jit = (s = 1) => nuisance * s * (random.uniform() * 2 - 1);
    const enabled = name => overrides[name] && overrides[name].enabled;
    const value = name => overrides[name].value;
    let count = Math.round(clamp(Math.round(lerp(z.E, 2, 7) + 2 * jit()), 1, 9));
    if (enabled("count")) count = Math.round(1 + 8 * value("count"));
    const objects = [];
    for (let i = 0; i < count; i++) {
      let n1 = Math.exp(lerp(z.A, Math.log(0.35), Math.log(4)) + 0.6 * jit());
      if (enabled("roundness")) n1 = Math.exp(Math.log(0.35) + Math.log(4 / 0.35) * value("roundness"));
      let m1 = Math.round(clamp(Math.round(lerp(z.O, 3, 9) + 3 * jit()), 2, 12));
      let m2 = Math.round(clamp(Math.round(lerp(z.O, 2, 6) + 2 * jit()), 1, 8));
      if (enabled("points")) {m1 = Math.round(2 + 10 * value("points"));m2 = Math.max(1, Math.round(m1 * 0.66));}
      let warp = lerp(-z.ES, 0.03, 0.28) * (1 + 0.5 * jit());
      if (enabled("irregularity")) warp = 0.3 * value("irregularity");
      let scale = lerp(z.acquiescence, 0.42, 0.55) * lerp(-z.E, 0.8, 1.15) * (1 + 0.35 * jit());
      if (enabled("size")) scale *= 0.5 + value("size");
      const hue = (random.uniform() + (enabled("warmth") ? (value("warmth") - 0.5) * 0.6 : 0) + 1) % 1;
      objects.push({
        center: [random.uniform() * 1.8 - 0.9, random.uniform() * 1.8 - 0.9, random.uniform() * 0.8 - 0.4].map(v => v * lerp(z.acquiescence, 0.9, 0.6)),
        scale,
        rot: rotation(random), m1, m2, n1,
        warp_amp: warp,
        warp_freq: lerp(-z.ES, 1.5, 5),
        warp_phase: [random.uniform() * TAU, random.uniform() * TAU, random.uniform() * TAU],
        gloss: enabled("gloss") ? value("gloss") : clamp(lerp(z.E, 0.1, 1) + 0.3 * jit(), 0, 1),
        fur: enabled("fur") ? value("fur") : clamp(lerp(z.A, 0, 0.9) + 0.3 * jit(), 0, 1),
        mask_freqs: Array.from({length: 3}, () => Array.from({length: 3}, () => random.normal() * 2.5)),
        mask_phases: Array.from({length: 3}, () => random.uniform() * TAU), hue,
      });
    }
    const gridN = 400;
    for (const object of objects) {
      object.r1max = Math.max(...Array.from({length: gridN}, (_, i) => superformula(i / (gridN - 1) * TAU, object.m1, object.n1, 1.7, 1.7)));
      object.r2max = Math.max(...Array.from({length: gridN}, (_, i) => superformula(-Math.PI / 2 + i / (gridN - 1) * Math.PI, object.m2, object.n1, 1.7, 1.7)));
    }
    const pal = {
      a: Array(3).fill(lerp(z.E + 0.5 * z.ES, 0.35, 0.62)),
      b: Array(3).fill(lerp(z.E, 0.18, 0.45) * lerp(z.extremity, 0.8, 1.2)),
      c: Array(3).fill(lerp(z.O, 0.4, 1.6)),
      d: [0, 0.33, 0.67].map(v => v * lerp(z.O, 0.3, 1) + (z.E > 0 ? 0 : 0.5) + jit(0.1)),
    };
    if (enabled("brightness")) pal.b = pal.b.map(v => v * (0.5 + value("brightness")));
    if (enabled("variety")) pal.c = pal.c.map(() => 0.2 + 2 * value("variety"));
    return {
      objects, pal,
      bg: enabled("background") ? value("background") : lerp(z.ES, 0.12, 0.85),
      smooth_k: enabled("merging") ? 0.01 + 0.14 * value("merging") : lerp(z.A, 0.015, 0.09),
      saturation: enabled("saturation") ? 0.2 + 1.3 * value("saturation") : 1,
    };
  }

  function objectSDF(p, object) {
    const center = object.center;
    const diff = [p[0] - center[0], p[1] - center[1], p[2] - center[2]];
    const r = object.rot;
    let q = [
      (diff[0] * r[0][0] + diff[1] * r[1][0] + diff[2] * r[2][0]) / object.scale,
      (diff[0] * r[0][1] + diff[1] * r[1][1] + diff[2] * r[2][1]) / object.scale,
      (diff[0] * r[0][2] + diff[1] * r[1][2] + diff[2] * r[2][2]) / object.scale,
    ];
    q = q.map((v, i) => v + object.warp_amp * Math.sin(object.warp_freq * q[(i + 1) % 3] + object.warp_phase[i]));
    const radius = Math.hypot(...q) + 1e-9;
    const th = Math.atan2(q[1], q[0]), ph = Math.asin(clamp(q[2] / radius));
    const r1 = superformula(th, object.m1, object.n1, 1.7, 1.7) / object.r1max;
    const r2 = superformula(ph, object.m2, object.n1, 1.7, 1.7) / object.r2max;
    const R = 0.55 * r2 * Math.hypot(r1 * Math.cos(ph), Math.sin(ph));
    return (radius - R) * object.scale * 0.45;
  }

  function sceneSDF(p, params, withID = false) {
    const distances = params.objects.map(object => objectSDF(p, object));
    const k = params.smooth_k;
    const d = -k * Math.log(distances.reduce((sum, value) => sum + Math.exp(-value / k), 0) + 1e-12);
    if (withID) {
      let index = 0;
      for (let i = 1; i < distances.length; i++) if (distances[i] < distances[index]) index = i;
      return [d, index];
    }
    return d;
  }

  function dot(a, b) {return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];}
  function normalize(v) {const n = Math.hypot(...v) + 1e-12;return v.map(x => x / n);}
  function add(a, b) {return a.map((v, i) => v + b[i]);}
  function scale(v, s) {return v.map(x => x * s);}

  function renderRich3D(canvas, params, seed) {
    const size = 80, ctx = prep(canvas), image = ctx.createImageData(size, size), L = normalize([-0.5, 0.7, 0.6]);
    const masks = Array.from({length: size * size}, () => 0), basecols = Array.from({length: size * size}, () => [0, 0, 0]);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const nx = -1 + 2 * x / (size - 1), ny = 1 - 2 * y / (size - 1), index = y * size + x;
      const ro = [nx * 1.05, ny * 1.05, 2.5], rd = normalize([nx * 0.15, ny * 0.15, -1]);
      let t = 0, hit = false;
      for (let step = 0; step < 110; step++) {
        const d = sceneSDF(add(ro, scale(rd, t)), params);
        t += Math.max(d, 0.001);
        if (d < 0.002) {hit = true;break;}
        if (t > 6) break;
      }
      let rgb = palette(0.5 + 0.25 * ny, params.pal.a.map(() => params.bg), params.pal.b.map(v => v * 0.25), params.pal.c, params.pal.d);
      if (hit) {
        const p = add(ro, scale(rd, t)), e = 0.0015;
        const n = normalize([0, 1, 2].map(axis => {
          const plus = p.map((v, i) => v + (i === axis ? e : 0));
          const minus = p.map((v, i) => v - (i === axis ? e : 0));
          return sceneSDF(plus, params) - sceneSDF(minus, params);
        }));
        const [, objectIndex] = sceneSDF(p, params, true), object = params.objects[objectIndex];
        const V = scale(rd, -1), H = normalize(add(L, V));
        const mval = smoothNoise(p, object.mask_freqs, object.mask_phases);
        const fm = clamp((mval - (1 - 2 * object.fur)) * 3, 0, 1) * (object.fur > 0.05 ? 1 : 0);
        const tcol = object.hue + 0.35 * dot(n, [0.3, 0.8, 0.5]) + 0.25 * smoothNoise(p, [[1.3, -0.7, 0.9]], [0]);
        const base = palette(tcol, params.pal.a, params.pal.b, params.pal.c, params.pal.d);
        const diff = clamp(dot(n, L), 0, 1), wrap = clamp((dot(n, L) + 0.6) / 1.6, 0, 1);
        const spec = Math.pow(clamp(dot(n, H), 0, 1), 8 + 240 * object.gloss) * (0.3 + 1.2 * object.gloss);
        const fres = Math.pow(1 - clamp(dot(n, V), 0, 1), 4) * (0.15 + 0.6 * object.gloss);
        const ao = clamp(0.55 + 0.45 * n[1], 0, 1);
        const shiny = base.map(v => v * (0.18 + 0.82 * diff) * ao + spec + fres);
        const furry = base.map(v => v * (0.25 + 0.65 * wrap));
        rgb = shiny.map((v, i) => clamp((1 - fm) * v + fm * furry[i], 0, 1));
        masks[index] = fm;
        basecols[index] = base.map(v => v * (0.35 + 0.65 * wrap));
      }
      const offset = index * 4;
      image.data[offset] = Math.round(clamp(rgb[0], 0, 1) * 255 * params.saturation);
      image.data[offset + 1] = Math.round(clamp(rgb[1], 0, 1) * 255 * params.saturation);
      image.data[offset + 2] = Math.round(clamp(rgb[2], 0, 1) * 255 * params.saturation);
      image.data[offset + 3] = 255;
    }
    const source = document.createElement("canvas");source.width = source.height = size;
    source.getContext("2d").putImageData(image, 0, 0);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(source, 0, 0, ctx.canvas.width, ctx.canvas.height);
    addFur(ctx, size, masks, basecols, seed, 0.5);
    return canvas;
  }

  function distanceMap(mask, size) {
    const distance = Array.from({length: size * size}, (_, i) => mask[i] ? 1e6 : 0);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const i = y * size + x;
      if (!mask[i]) continue;
      if (x > 0) distance[i] = Math.min(distance[i], distance[i - 1] + 1);
      if (y > 0) distance[i] = Math.min(distance[i], distance[i - size] + 1);
      if (x > 0 && y > 0) distance[i] = Math.min(distance[i], distance[i - size - 1] + 1.414);
      if (x < size - 1 && y > 0) distance[i] = Math.min(distance[i], distance[i - size + 1] + 1.414);
    }
    for (let y = size - 1; y >= 0; y--) for (let x = size - 1; x >= 0; x--) {
      const i = y * size + x;
      if (!mask[i]) continue;
      if (x < size - 1) distance[i] = Math.min(distance[i], distance[i + 1] + 1);
      if (y < size - 1) distance[i] = Math.min(distance[i], distance[i + size] + 1);
      if (x < size - 1 && y < size - 1) distance[i] = Math.min(distance[i], distance[i + size + 1] + 1.414);
      if (x > 0 && y < size - 1) distance[i] = Math.min(distance[i], distance[i + size - 1] + 1.414);
    }
    return distance;
  }

  function renderRich2D(canvas, params, seed, relief) {
    const size = 80, ctx = prep(canvas), random = rng(seed + 7), image = ctx.createImageData(size, size);
    const masks = Array.from({length: size * size}, () => 0), basecols = Array.from({length: size * size}, () => [0, 0, 0]);
    for (let i = 0; i < size * size; i++) {
      const x = i % size, y = Math.floor(i / size), nx = -1 + 2 * x / (size - 1), ny = 1 - 2 * y / (size - 1);
      const rgb = palette(0.5 + 0.25 * ny, params.pal.a.map(() => params.bg), params.pal.b.map(v => v * 0.25), params.pal.c, params.pal.d);
      image.data.set(rgb.map(v => Math.round(clamp(v, 0, 1) * 255 * params.saturation)).concat(255), i * 4);
    }
    for (const object of params.objects) {
      const local = document.createElement("canvas");local.width = local.height = size;
      const lctx = local.getContext("2d");
      lctx.fillStyle = "#fff";lctx.fillRect(0, 0, size, size);
      const points = [], k = object.m1, smooth = 1.2 + 1.5 * Math.min(object.n1, 4) / 4;
      const sx = 0.7 + 0.7 * random.uniform(), sy = 1, rot = random.uniform() * TAU;
      for (let j = 0; j < 720; j++) {
        const th = j / 720 * TAU;
        let r = 1 + 0.35 * Math.cos(k * th + object.warp_phase[0]) * (object.n1 < 1.5 ? 1 : 0.5);
        for (let h = 2; h <= 8; h++) r += object.warp_amp * 1.5 * random.normal() / Math.pow(h, smooth) * Math.cos(h * th + random.uniform() * TAU);
        r = Math.max(r, 0.15);
        const cx = object.center[0] * 0.85, cy = object.center[1] * 0.85;
        points.push([(cx + object.scale * r * sx * Math.cos(th + rot) + 1) / 2 * size, (1 - (cy + object.scale * r * sy * Math.sin(th + rot))) / 2 * size]);
      }
      poly(lctx, points, "#fff");
      const mask = lctx.getImageData(0, 0, size, size).data.filter((_, i) => i % 4 === 3).map(v => v > 0);
      const dist = distanceMap(mask, size), max = Math.max(...dist.filter(v => v < 1e6), 1e-9);
      for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
        const index = y * size + x;
        if (!mask[index]) continue;
        const h = relief ? Math.sqrt(dist[index] / max) : 0.5;
        const gx = (x > 0 && x < size - 1 ? (dist[index + 1] - dist[index - 1]) / max : 0) * 8;
        const gy = (y > 0 && y < size - 1 ? (dist[index + size] - dist[index - size]) / max : 0) * 8;
        const n = normalize([-gx, gy, 1]), L = normalize([-0.5, 0.7, 0.6]), H = normalize(add(L, [0, 0, 1]));
        const diff = clamp(dot(n, L), 0, 1), spec = Math.pow(clamp(dot(n, H), 0, 1), 8 + 240 * object.gloss) * (0.3 + 1.2 * object.gloss);
        const nx = -1 + 2 * x / (size - 1), ny = 1 - 2 * y / (size - 1);
        const tcol = object.hue + 0.4 * h + 0.2 * Math.sin(3 * nx + 2 * ny + object.warp_phase[1]);
        const base = palette(tcol, params.pal.a, params.pal.b, params.pal.c, params.pal.d);
        const mval = Math.sin(object.mask_freqs[0][0] * nx * 2 + object.mask_phases[0]) * Math.cos(object.mask_freqs[1][1] * ny * 2 + object.mask_phases[1]);
        const fm = clamp((mval - (1 - 2 * object.fur)) * 3, 0, 1) * (object.fur > 0.05 ? 1 : 0);
        const shiny = base.map(v => v * (0.2 + 0.8 * diff) + spec);
        const rgb = shiny.map((v, i) => clamp((1 - fm) * v + fm * base[i] * 0.85, 0, 1));
        image.data.set(rgb.map(v => Math.round(clamp(v, 0, 1) * 255 * params.saturation)).concat(255), index * 4);
        masks[index] = fm;
        basecols[index] = base.map(v => v * 0.9);
      }
    }
    const source = document.createElement("canvas");source.width = source.height = size;
    source.getContext("2d").putImageData(image, 0, 0);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(source, 0, 0, ctx.canvas.width, ctx.canvas.height);
    addFur(ctx, size, masks, basecols, seed, 0.35);
    return canvas;
  }

  function addFur(ctx, size, masks, basecols, seed, density) {
    const random = rng(seed), scale = ctx.canvas.width / size;
    ctx.save();
    ctx.lineWidth = Math.max(0.7, scale * 0.45);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const index = y * size + x, fm = masks[index];
      if (fm <= 0.3 || random.uniform() > density) continue;
      const length = (2 + 5 * fm) * scale * (0.6 + 0.8 * random.uniform());
      const angle = random.normal() * 0.35, curl = random.normal() * 0.25;
      const base = basecols[index], tip = base.map(v => clamp(v * 1.35 + 0.08, 0, 1));
      ctx.strokeStyle = `rgba(${tip.map(v => Math.round(v * 255)).join(",")},0.67)`;
      ctx.beginPath();
      let px = x * scale, py = y * scale;
      ctx.moveTo(px, py);
      for (let part = 1; part <= 3; part++) {
        const a = angle + curl * part;
        px += Math.cos(a) * length / 3;py += Math.sin(a) * length / 3;
        ctx.lineTo(px, py);
      }
      ctx.stroke();
    }
    ctx.restore();
  }

  const METHODS = [
    {id: "L0", title: "L0 · Text in image", kind: "classic"},
    {id: "L1a", title: "L1a · Twenty response bars", kind: "classic"},
    {id: "L1a-agg", title: "L1a-agg · Six aggregate bars", kind: "classic"},
    {id: "L1b", title: "L1b · Radar", kind: "classic"},
    {id: "L2a", title: "L2a · Chernoff face", kind: "classic"},
    {id: "L2b", title: "L2b · Andrews curve", kind: "classic"},
    {id: "L3", title: "L3 · Colour field", kind: "classic"},
    {id: "L4v1", title: "L4 v1 · Original shape (diagnostic)", kind: "diagnostic"},
    {id: "L4v2", title: "L4 v2 · Constant-area shape (diagnostic)", kind: "diagnostic"},
    {id: "L4v3", title: "L4 v3 · No area normalisation (diagnostic)", kind: "diagnostic"},
    {id: "L4v4", title: "L4 v4 · Six-dimensional shape (diagnostic)", kind: "diagnostic"},
    {id: "L4v5", title: "L4 v5 · Coarse raggedness (diagnostic)", kind: "diagnostic"},
    {id: "L5", title: "L5 · Composition", kind: "classic"},
    {id: "L6-3d", title: "L6 · Procedural 3D", kind: "rich"},
    {id: "L6-2.5d", title: "L6 · Procedural 2.5D", kind: "rich"},
    {id: "L6-2d", title: "L6 · Procedural 2D", kind: "rich"},
  ];

  function render(method, canvas, state) {
    const z = state.mapping === "anti" ? Object.fromEntries(DIMS.map(key => [key, -state.profile[key]])) : state.profile;
    if (method === "L0") return renderL0(canvas, z);
    if (method === "L1a") return renderL1a(canvas, z, state);
    if (method === "L1a-agg") return renderL1Agg(canvas, z);
    if (method === "L1b") return renderRadar(canvas, z);
    if (method === "L2a") return renderFace(canvas, z);
    if (method === "L2b") return renderAndrews(canvas, z);
    if (method === "L3") return renderColour(canvas, z);
    if (method === "L4v1") return renderL4v1(canvas, z);
    if (method === "L4v2") return renderL4v23(canvas, z, true);
    if (method === "L4v3") return renderL4v23(canvas, z, false);
    if (method === "L4v4") return renderL4v45(canvas, z, 4);
    if (method === "L4v5") return renderL4v45(canvas, z, 5);
    if (method === "L5") return renderComposition(canvas, z, state);
    const params = sceneParams(z, state.nuisance, state.seed, state.overrides);
    if (method === "L6-3d") return renderRich3D(canvas, params, state.seed);
    if (method === "L6-2.5d") return renderRich2D(canvas, params, state.seed, true);
    if (method === "L6-2d") return renderRich2D(canvas, params, state.seed, false);
    throw new Error(`Unknown renderer: ${method}`);
  }

  window.ImageLabCore = {METHODS, DIMS, NAMES, render, profileFromRatings, clamp, lerp, superformula};
})();
