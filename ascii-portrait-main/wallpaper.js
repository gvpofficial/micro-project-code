(() => {
  const canvas = document.getElementById("wallpaper");
  const ctx = canvas.getContext("2d");
  const fileInput = document.getElementById("file");
  const captureInput = document.getElementById("capture");
  const downloadBtn = document.getElementById("download");

  // Dark → bright, chosen so ink coverage rises steadily. Brightness is also
  // carried by opacity, so a short ramp keeps edges clean instead of noisy.
  const RAMP = " .:-=+*#%@";
  const STORAGE_KEY = "living-ascii-portrait:v2";
  const SOURCE_WIDTH = 360; // brightness map resolution kept in memory / storage
  const THEME_KEY = "ascii-portrait:theme";

  // Glyph colour on a background; brightness still comes from glyph + opacity.
  const THEMES = {
    mono: { label: "Mono", bg: "#050505", fg: "#ffffff" },
    matrix: { label: "Matrix", bg: "#020a04", fg: "#3dff74" },
    amber: { label: "Amber", bg: "#0a0602", fg: "#ffb24a" },
    ice: { label: "Ice", bg: "#02060c", fg: "#86dcff" },
    rose: { label: "Rose", bg: "#0b0307", fg: "#ff7eaa" },
  };

  function loadTheme() {
    try {
      const t = localStorage.getItem(THEME_KEY);
      if (t && THEMES[t]) return t;
    } catch (_) {
      /* storage unavailable */
    }
    return "mono";
  }

  const state = {
    theme: loadTheme(),
    isPlaceholder: false,
    source: null, // { w, h, data: Uint8Array }
    particles: [],
    cell: 6,
    dpr: 1,
    W: 0,
    H: 0,
    start: 0,
    atlas: null,
    mouse: { x: -9999, y: -9999, active: false },
  };

  // ---------- source loading ----------

  function decodeBase64(b64) {
    const bin = atob(b64);
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  function encodeBase64(bytes) {
    let bin = "";
    for (let i = 0; i < bytes.length; i += 0x8000) {
      bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    }
    return btoa(bin);
  }

  // ---------- person cutout ----------

  // MediaPipe's selfie segmenter (~250 KB model) finds the person so the room
  // behind them can be blacked out. Loaded lazily; if it can't load (offline),
  // we fall back to the plain-backdrop heuristic below.
  const MP_VERSION = "0.10.14";
  const MP_BASE = `https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@${MP_VERSION}`;
  const SEG_MODEL =
    "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/1/selfie_segmenter.tflite";
  let segmenterPromise = null;

  function getSegmenter() {
    if (!segmenterPromise) {
      segmenterPromise = (async () => {
        const vision = await import(`${MP_BASE}/vision_bundle.mjs`);
        const fileset = await vision.FilesetResolver.forVisionTasks(`${MP_BASE}/wasm`);
        return vision.ImageSegmenter.createFromOptions(fileset, {
          baseOptions: { modelAssetPath: SEG_MODEL, delegate: "CPU" },
          runningMode: "IMAGE",
          outputConfidenceMasks: true,
          outputCategoryMask: false,
        });
      })().catch((err) => {
        console.warn("Person segmentation unavailable, using fallback:", err);
        return null;
      });
    }
    return segmenterPromise;
  }

  // Returns a 0..1 "is person" map the size of `work`, or null.
  async function personMask(work) {
    const seg = await getSegmenter();
    if (!seg) return null;
    try {
      const res = seg.segment(work);
      const masks = res.confidenceMasks || [];
      const m = masks[masks.length - 1]; // last channel = person
      const data = m ? Float32Array.from(m.getAsFloat32Array()) : null;
      res.close();
      return data;
    } catch (err) {
      console.warn("Segmentation failed, using fallback:", err);
      return null;
    }
  }

  // Bounding box of mask > 0.5, or null if there's barely any person.
  function maskBounds(mask, w, h) {
    let x0 = w, y0 = h, x1 = -1, y1 = -1, count = 0;
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        if (mask[y * w + x] > 0.5) {
          count++;
          if (x < x0) x0 = x;
          if (x > x1) x1 = x;
          if (y < y0) y0 = y;
          if (y > y1) y1 = y;
        }
      }
    }
    if (count < w * h * 0.01) return null;
    return { x0, y0, x1: x1 + 1, y1: y1 + 1 };
  }

  // Draw a region of `pic` into a new dw×dh canvas. Large photos are halved step
  // by step: a single big downscale skips most pixels, and phone-camera grain
  // turns into random bright specks.
  function drawScaled(pic, sx, sy, sw, sh, dw, dh) {
    let src = pic;
    let x = sx, y = sy, w = sw, h = sh;
    while (w > dw * 2 && h > dh * 2) {
      const step = document.createElement("canvas");
      step.width = Math.round(w / 2);
      step.height = Math.round(h / 2);
      const sx2 = step.getContext("2d");
      sx2.imageSmoothingQuality = "high";
      sx2.drawImage(src, x, y, w, h, 0, 0, step.width, step.height);
      src = step;
      x = 0;
      y = 0;
      w = step.width;
      h = step.height;
    }
    const out = document.createElement("canvas");
    out.width = dw;
    out.height = dh;
    const ox = out.getContext("2d", { willReadFrequently: true });
    ox.imageSmoothingQuality = "high";
    ox.drawImage(src, x, y, w, h, 0, 0, dw, dh);
    return out;
  }

  // Photo → brightness map. Cut out the person (or a bright plain backdrop),
  // crop to them so they fill the screen, sharpen, and set exposure from the
  // subject only so a dim face in a bright room still reads clearly.
  // `pic` is anything drawImage accepts (an <img>, a <canvas>); picW/picH are its size.
  async function imageToSource(pic, picW, picH) {
    // 1. Work copy for segmentation.
    const WW = Math.min(640, picW);
    const WH = Math.round((WW * picH) / picW);
    const work = drawScaled(pic, 0, 0, picW, picH, WW, WH);
    const wx = work.getContext("2d", { willReadFrequently: true });

    let mask = await personMask(work);
    let box = mask && maskBounds(mask, WW, WH);
    if (!box) {
      const bg = backgroundMask(wx.getImageData(0, 0, WW, WH).data, WW, WH);
      mask = bg.map((v) => 1 - v);
      box = maskBounds(mask, WW, WH) || { x0: 0, y0: 0, x1: WW, y1: WH };
    }

    // 2. Crop to the subject with a little breathing room.
    const padX = (box.x1 - box.x0) * 0.08;
    const padY = (box.y1 - box.y0) * 0.06;
    const bx = Math.max(0, box.x0 - padX);
    const by = Math.max(0, box.y0 - padY);
    const bw = Math.min(WW, box.x1 + padX) - bx;
    const bh = Math.min(WH, box.y1 + padY) - by;

    const w = SOURCE_WIDTH;
    const h = Math.round((w * bh) / bw);
    const k = picW / WW; // work → original pixel scale
    const crop = drawScaled(pic, bx * k, by * k, bw * k, bh * k, w, h);
    const px = crop.getContext("2d", { willReadFrequently: true }).getImageData(0, 0, w, h).data;

    // 3. Resample the mask into the crop and soften its edge.
    let m = new Float32Array(w * h);
    for (let y = 0; y < h; y++) {
      const sy = Math.min(WH - 1, Math.floor(by + ((y + 0.5) * bh) / h));
      for (let x = 0; x < w; x++) {
        const sx = Math.min(WW - 1, Math.floor(bx + ((x + 0.5) * bw) / w));
        m[y * w + x] = mask[sy * WW + sx];
      }
    }
    m = boxBlur(m, w, h, 1);

    const lum = new Float32Array(w * h);
    for (let i = 0; i < w * h; i++) {
      lum[i] = 0.2126 * px[i * 4] + 0.7152 * px[i * 4 + 1] + 0.0722 * px[i * 4 + 2];
    }
    return { w, h, data: toneMap(unsharp(lum, w, h, 0.8), m) };
  }

  // The fallback when no person is found: if the photo has a bright, fairly
  // plain backdrop, flood-fill it in from the edges and return a soft 0..1 mask of it.
  function backgroundMask(px, w, h) {
    const mask = new Float32Array(w * h);
    const border = [];
    for (let x = 0; x < w; x++) border.push(x, (h - 1) * w + x);
    for (let y = 1; y < h - 1; y++) border.push(y * w, y * w + w - 1);

    let mr = 0, mg = 0, mb = 0;
    for (const i of border) {
      mr += px[i * 4];
      mg += px[i * 4 + 1];
      mb += px[i * 4 + 2];
    }
    mr /= border.length;
    mg /= border.length;
    mb /= border.length;
    const meanLum = 0.2126 * mr + 0.7152 * mg + 0.0722 * mb;
    if (meanLum < 90) return mask; // already dark — leave it alone

    // Grow from edge pixels into neighbours of similar colour (local tolerance so
    // gradients and soft shadows on a wall are followed).
    const TOL = 30;
    const seen = new Uint8Array(w * h);
    const stack = [];
    const dist = (a, b) =>
      Math.abs(px[a * 4] - px[b * 4]) + Math.abs(px[a * 4 + 1] - px[b * 4 + 1]) + Math.abs(px[a * 4 + 2] - px[b * 4 + 2]);
    const nearMean = (i) =>
      Math.abs(px[i * 4] - mr) + Math.abs(px[i * 4 + 1] - mg) + Math.abs(px[i * 4 + 2] - mb) < 150;
    for (const i of border) {
      if (nearMean(i) && !seen[i]) {
        seen[i] = 1;
        stack.push(i);
      }
    }
    while (stack.length) {
      const i = stack.pop();
      mask[i] = 1;
      const x = i % w;
      const y = (i / w) | 0;
      const nb = [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, y > 0 ? i - w : -1, y < h - 1 ? i + w : -1];
      for (const j of nb) {
        if (j < 0 || seen[j]) continue;
        if (dist(i, j) < TOL && nearMean(j)) {
          seen[j] = 1;
          stack.push(j);
        }
      }
    }
    // Feather the edge so hair and shoulders fade instead of being cut out.
    return boxBlur(boxBlur(mask, w, h, 2), w, h, 2);
  }

  function boxBlur(src, w, h, r) {
    const tmp = new Float32Array(w * h);
    const out = new Float32Array(w * h);
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        let s = 0, n = 0;
        for (let k = -r; k <= r; k++) {
          const xx = x + k;
          if (xx >= 0 && xx < w) { s += src[y * w + xx]; n++; }
        }
        tmp[y * w + x] = s / n;
      }
    }
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        let s = 0, n = 0;
        for (let k = -r; k <= r; k++) {
          const yy = y + k;
          if (yy >= 0 && yy < h) { s += tmp[yy * w + x]; n++; }
        }
        out[y * w + x] = s / n;
      }
    }
    return out;
  }

  // Boost local edges (eyes, lips, hair strands) so they survive the downsample.
  function unsharp(lum, w, h, amount) {
    const blur = boxBlur(lum, w, h, 2);
    const out = new Float32Array(w * h);
    for (let i = 0; i < w * h; i++) out[i] = lum[i] + amount * (lum[i] - blur[i]);
    return out;
  }

  // Exposure from the subject only: stretch the subject's 1st–99th percentile to
  // full range, then gamma-correct so its median sits mid-grey (lifts dim webcam
  // faces, tames blown-out ones). Everything outside the mask goes black.
  function toneMap(lum, mask) {
    const vals = [];
    for (let i = 0; i < lum.length; i++) if (mask[i] > 0.5) vals.push(lum[i]);
    if (vals.length < 50) for (let i = 0; i < lum.length; i++) vals.push(lum[i]);
    vals.sort((a, b) => a - b);
    const lo = vals[Math.floor(vals.length * 0.01)];
    const hi = vals[Math.floor(vals.length * 0.99)];
    const span = Math.max(1, hi - lo);
    const median = Math.min(0.95, Math.max(0.05, (vals[vals.length >> 1] - lo) / span));
    const gamma = Math.min(2, Math.max(0.35, Math.log(0.5) / Math.log(median)));
    const out = new Uint8Array(lum.length);
    for (let i = 0; i < lum.length; i++) {
      const v = Math.min(1, Math.max(0, (lum[i] - lo) / span));
      out[i] = Math.round(Math.pow(v, gamma) * 255 * mask[i]);
    }
    return out;
  }

  function placeholderSource() {
    const w = SOURCE_WIDTH;
    const h = Math.round(w * 0.6);
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    const cx = c.getContext("2d", { willReadFrequently: true });
    cx.fillStyle = "#000";
    cx.fillRect(0, 0, w, h);
    cx.fillStyle = "#fff";
    cx.textAlign = "center";
    cx.textBaseline = "middle";
    cx.font = `900 ${Math.round(w * 0.13)}px Helvetica, Arial, sans-serif`;
    cx.fillText("CHOOSE A", w / 2, h * 0.38);
    cx.fillText("PHOTO", w / 2, h * 0.62);
    const px = cx.getImageData(0, 0, w, h).data;
    const data = new Uint8Array(w * h);
    for (let i = 0; i < w * h; i++) data[i] = px[i * 4];
    return { w, h, data };
  }

  function loadInitialSource() {
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
      if (saved && saved.data) return { w: saved.w, h: saved.h, data: decodeBase64(saved.data) };
    } catch (_) {
      /* storage unavailable — fall through */
    }
    const baked = window.PORTRAIT_DATA;
    if (baked && baked.data) return { w: baked.w, h: baked.h, data: decodeBase64(baked.data) };
    state.isPlaceholder = true;
    return placeholderSource();
  }

  function saveSource(src) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({ w: src.w, h: src.h, data: encodeBase64(src.data) }));
    } catch (_) {
      /* storage full or blocked — portrait still shows for this visit */
    }
  }

  function loadFile(file) {
    if (!file || !file.type.startsWith("image/")) return;
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      URL.revokeObjectURL(url);
      usePicture(img, img.naturalWidth, img.naturalHeight);
    };
    img.src = url;
  }

  async function usePicture(pic, w, h) {
    const buttons = document.querySelectorAll("#actions button");
    buttons.forEach((b) => (b.disabled = true));
    document.body.classList.add("busy");
    try {
      state.source = await imageToSource(pic, w, h);
      state.isPlaceholder = false;
      saveSource(state.source);
      build();
      downloadBtn.hidden = false;
    } finally {
      buttons.forEach((b) => (b.disabled = false));
      document.body.classList.remove("busy");
    }
  }

  // Bake the current portrait into the site so every visitor sees it:
  // run downloadPortraitData() in the browser console, then replace
  // portrait-data.js with the downloaded file.
  window.downloadPortraitData = () => {
    const src = state.source;
    const js =
      "// Generated by downloadPortraitData() — do not edit by hand.\n" +
      `window.PORTRAIT_DATA = ${JSON.stringify({ w: src.w, h: src.h, data: encodeBase64(src.data) })};\n`;
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([js], { type: "text/javascript" }));
    a.download = "portrait-data.js";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };

  // ---------- camera ----------

  const cam = {
    overlay: document.getElementById("cam"),
    video: document.getElementById("cam-video"),
    error: document.getElementById("cam-error"),
    shoot: document.getElementById("cam-shoot"),
    flip: document.getElementById("cam-flip"),
    stream: null,
    facing: "user",
  };

  function stopCamera() {
    if (cam.stream) cam.stream.getTracks().forEach((t) => t.stop());
    cam.stream = null;
    cam.video.srcObject = null;
  }

  async function startCamera() {
    stopCamera();
    cam.error.hidden = true;
    cam.video.hidden = false;
    cam.shoot.disabled = true;
    cam.overlay.classList.toggle("rear", cam.facing !== "user");
    try {
      cam.stream = await navigator.mediaDevices.getUserMedia({
        // Ask for HD so the full-screen preview stays sharp.
        video: { facingMode: cam.facing, width: { ideal: 1920 }, height: { ideal: 1080 } },
        audio: false,
      });
      cam.video.srcObject = cam.stream;
      await cam.video.play();
      cam.shoot.disabled = false;
    } catch (err) {
      cam.video.hidden = true;
      cam.error.hidden = false;
      cam.error.textContent =
        err && err.name === "NotAllowedError"
          ? "Camera access was blocked. Allow the camera for this site in your browser settings, or use Choose photo instead."
          : "Couldn't open a camera on this device. Use Choose photo instead.";
    }
  }

  async function openCamera() {
    // No live-camera API (old browser or insecure http page): fall back to the
    // OS camera picker, which on phones opens the camera app directly.
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      captureInput.click();
      return;
    }
    cam.overlay.hidden = false;
    // Offer Flip only when there is more than one camera.
    try {
      const devices = await navigator.mediaDevices.enumerateDevices();
      cam.flip.hidden = devices.filter((d) => d.kind === "videoinput").length < 2;
    } catch (_) {
      cam.flip.hidden = true;
    }
    startCamera();
  }

  function closeCamera() {
    stopCamera();
    cam.overlay.hidden = true;
  }

  function takePicture() {
    const v = cam.video;
    if (!v.videoWidth) return;
    // The full-screen preview crops the frame to fit the screen (object-fit:
    // cover), so capture exactly the part that was visible.
    const vw = v.videoWidth;
    const vh = v.videoHeight;
    const scale = Math.max(v.clientWidth / vw, v.clientHeight / vh);
    const sw = Math.round(Math.min(vw, v.clientWidth / scale));
    const sh = Math.round(Math.min(vh, v.clientHeight / scale));
    const sx = Math.round((vw - sw) / 2);
    const sy = Math.round((vh - sh) / 2);
    const c = document.createElement("canvas");
    c.width = sw;
    c.height = sh;
    const cx = c.getContext("2d");
    // Keep the photo mirrored like the preview the person just posed in.
    if (cam.facing === "user") {
      cx.translate(c.width, 0);
      cx.scale(-1, 1);
    }
    cx.drawImage(v, sx, sy, sw, sh, 0, 0, sw, sh);
    closeCamera();
    usePicture(c, c.width, c.height);
  }

  // ---------- layout ----------

  function buildAtlas(cell) {
    const size = Math.ceil(cell * state.dpr);
    const atlas = document.createElement("canvas");
    atlas.width = size * RAMP.length;
    atlas.height = size;
    const ax = atlas.getContext("2d");
    ax.fillStyle = THEMES[state.theme].fg;
    ax.textAlign = "center";
    ax.textBaseline = "middle";
    ax.font = `700 ${Math.round(size * 1.2)}px ui-monospace, "SF Mono", Menlo, Consolas, monospace`;
    for (let i = 0; i < RAMP.length; i++) ax.fillText(RAMP[i], i * size + size / 2, size / 2 + 0.5);
    return { canvas: atlas, size };
  }

  // Average brightness (0..1) of the source pixels under each cell of a cols×rows grid.
  function sampleGrid(src, cols, rows) {
    const out = new Float32Array(cols * rows);
    for (let r = 0; r < rows; r++) {
      const sy0 = Math.floor((r / rows) * src.h);
      const sy1 = Math.max(sy0 + 1, Math.floor(((r + 1) / rows) * src.h));
      for (let c = 0; c < cols; c++) {
        const sx0 = Math.floor((c / cols) * src.w);
        const sx1 = Math.max(sx0 + 1, Math.floor(((c + 1) / cols) * src.w));
        let sum = 0;
        let n = 0;
        for (let y = sy0; y < sy1; y++) {
          for (let x = sx0; x < sx1; x++) {
            sum += src.data[y * src.w + x];
            n++;
          }
        }
        out[r * cols + c] = sum / n / 255;
      }
    }
    return out;
  }

  function build() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const W = window.innerWidth;
    const H = window.innerHeight;
    state.dpr = dpr;
    state.W = W;
    state.H = H;
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);

    // Small cells = more detail; roughly 160 rows on a laptop screen.
    const cell = Math.max(4, Math.min(7, Math.round(Math.min(W, H) / 160)));
    state.cell = cell;
    state.atlas = buildAtlas(cell);

    const src = state.source;
    const scale = Math.min((W * 0.96) / src.w, (H * 0.96) / src.h);
    const cols = Math.floor((src.w * scale) / cell);
    const rows = Math.floor((src.h * scale) / cell);
    const offX = (W - cols * cell) / 2;
    const offY = (H - rows * cell) / 2;

    const grid = sampleGrid(src, cols, rows);
    const particles = [];
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const b = grid[r * cols + c];
        if (b < 0.06) continue;

        const hx = offX + c * cell;
        const hy = offY + r * cell;
        const angle = Math.random() * Math.PI * 2;
        const dist = 60 + Math.random() * Math.max(W, H) * 0.5;
        particles.push({
          hx,
          hy,
          x: hx + Math.cos(angle) * dist,
          y: hy + Math.sin(angle) * dist + H * 0.25,
          vx: 0,
          vy: 0,
          b,
          base: Math.max(1, Math.round(b * (RAMP.length - 1))),
          glyph: Math.floor(Math.random() * RAMP.length),
          // Rows assemble from top to bottom, with a ragged edge.
          delay: (r / rows) * 2 + Math.random() * 0.5,
          settled: false,
        });
      }
    }
    state.particles = particles;
    state.start = performance.now();
  }

  function scatter(cx, cy) {
    for (const p of state.particles) {
      const dx = p.x - cx;
      const dy = p.y - cy;
      const d = Math.hypot(dx, dy) || 1;
      const force = 700 / (d * 0.02 + 1);
      p.vx += (dx / d) * force * (0.6 + Math.random() * 0.8);
      p.vy += (dy / d) * force * (0.6 + Math.random() * 0.8);
    }
  }

  // ---------- animation ----------

  const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3);

  let last = performance.now();
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    const t = (now - state.start) / 1000;
    const { W, H, dpr, atlas, mouse } = state;
    const size = atlas.size;

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = THEMES[state.theme].bg;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    const repelR = Math.min(W, H) * 0.1;
    const repelR2 = repelR * repelR;

    for (const p of state.particles) {
      let x;
      let y;

      if (!p.settled) {
        const local = t - p.delay;
        if (local <= 0) {
          // Not launched yet: faint drifting dust.
          ctx.globalAlpha = 0.06 * p.b;
          ctx.drawImage(atlas.canvas, p.glyph * size, 0, size, size, p.x * dpr, p.y * dpr, size, size);
          continue;
        }
        const k = Math.min(1, local / 1.2);
        const e = easeOutCubic(k);
        x = p.x + (p.hx - p.x) * e;
        y = p.y + (p.hy - p.y) * e;
        if (k >= 1) {
          p.settled = true;
          p.x = p.hx;
          p.y = p.hy;
          p.glyph = p.base;
        } else if (Math.random() < 0.2) {
          p.glyph = Math.floor(Math.random() * RAMP.length);
        }
        ctx.globalAlpha = p.b * (0.3 + 0.7 * e);
        ctx.drawImage(atlas.canvas, p.glyph * size, 0, size, size, x * dpr, y * dpr, size, size);
        continue;
      }

      // Settled: spring home, get pushed by the cursor.
      if (mouse.active) {
        const dx = p.x - mouse.x;
        const dy = p.y - mouse.y;
        const d2 = dx * dx + dy * dy;
        if (d2 < repelR2) {
          const d = Math.sqrt(d2) || 1;
          const f = (1 - d / repelR) * 1200;
          p.vx += (dx / d) * f * dt;
          p.vy += (dy / d) * f * dt;
        }
      }
      p.vx += (p.hx - p.x) * 30 * dt;
      p.vy += (p.hy - p.y) * 30 * dt;
      p.vx *= 1 - 6 * dt;
      p.vy *= 1 - 6 * dt;
      p.x += p.vx * dt;
      p.y += p.vy * dt;

      // "Living" shimmer: a rare one-step glyph flicker and a soft light wave.
      if (Math.random() < 0.004) {
        p.glyph = Math.max(1, Math.min(RAMP.length - 1, p.base + (Math.random() < 0.5 ? -1 : 1)));
      } else if (p.glyph !== p.base && Math.random() < 0.08) {
        p.glyph = p.base;
      }
      const wave = Math.sin((p.hx + p.hy) * 0.01 - t * 1.4) * 0.5 + 0.5;
      ctx.globalAlpha = Math.min(1, p.b * (0.92 + wave * 0.16));
      ctx.drawImage(atlas.canvas, p.glyph * size, 0, size, size, p.x * dpr, p.y * dpr, size, size);
    }
    ctx.globalAlpha = 1;
    requestAnimationFrame(frame);
  }

  // ---------- download studio ----------

  const DETAILS = {
    fine: { label: "Fine", cols: 150 },
    medium: { label: "Medium", cols: 105 },
    bold: { label: "Bold", cols: 70 },
  };
  const SIZES = {
    photo: { label: "Photo" }, // follows the portrait's own shape
    square: { label: "Square", w: 1080, h: 1080 },
    story: { label: "Story 9:16", w: 1080, h: 1920 },
  };

  const studio = {
    overlay: document.getElementById("studio"),
    canvas: document.getElementById("studio-canvas"),
    status: document.getElementById("studio-status"),
    share: document.getElementById("share"),
    opts: { detail: "fine", size: "photo" },
    file: null, // last rendered PNG, ready for sharing
  };

  // Static, high-resolution render of the portrait with the given options.
  function renderExport({ theme, detail, size }) {
    const src = state.source;
    const t = THEMES[theme];
    let W, H;
    if (SIZES[size].w) {
      W = SIZES[size].w;
      H = SIZES[size].h;
    } else {
      W = 1600;
      H = Math.round((W * src.h) / src.w);
      if (H > 2400) {
        H = 2400;
        W = Math.round((H * src.w) / src.h);
      }
    }

    // Fit the portrait inside a margin, then lay a square-cell grid over it.
    const margin = Math.round(Math.min(W, H) * 0.05);
    const fit = Math.min((W - margin * 2) / src.w, (H - margin * 2) / src.h);
    const cols = DETAILS[detail].cols;
    const cell = (src.w * fit) / cols;
    const rows = Math.max(1, Math.round((src.h * fit) / cell));
    const offX = (W - cols * cell) / 2;
    const offY = (H - rows * cell) / 2;
    const grid = sampleGrid(src, cols, rows);

    const c = document.createElement("canvas");
    c.width = W;
    c.height = H;
    const g = c.getContext("2d");
    g.fillStyle = t.bg;
    g.fillRect(0, 0, W, H);
    g.fillStyle = t.fg;
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = `700 ${(cell * 1.2).toFixed(2)}px ui-monospace, "SF Mono", Menlo, Consolas, monospace`;
    for (let r = 0; r < rows; r++) {
      for (let col = 0; col < cols; col++) {
        const b = grid[r * cols + col];
        if (b < 0.06) continue;
        g.globalAlpha = b;
        const ch = RAMP[Math.max(1, Math.round(b * (RAMP.length - 1)))];
        g.fillText(ch, offX + (col + 0.5) * cell, offY + (r + 0.5) * cell);
      }
    }
    g.globalAlpha = 1;
    return c;
  }

  // Plain-text version. Characters are about twice as tall as wide, so use half
  // as many rows to keep the face from stretching.
  function renderText(detail) {
    const src = state.source;
    const cols = DETAILS[detail].cols;
    const rows = Math.max(1, Math.round((cols * src.h) / src.w / 2));
    const grid = sampleGrid(src, cols, rows);
    const lines = [];
    for (let r = 0; r < rows; r++) {
      let line = "";
      for (let col = 0; col < cols; col++) {
        const b = grid[r * cols + col];
        line += b < 0.06 ? " " : RAMP[Math.max(1, Math.round(b * (RAMP.length - 1)))];
      }
      lines.push(line.replace(/\s+$/, ""));
    }
    while (lines.length && !lines[0]) lines.shift();
    while (lines.length && !lines[lines.length - 1]) lines.pop();
    return lines.join("\n");
  }

  function setStatus(msg) {
    studio.status.textContent = msg;
  }

  function fileName() {
    return `ascii-portrait-${state.theme}-${studio.opts.size}.png`;
  }

  function refreshPreview() {
    const out = renderExport({ theme: state.theme, ...studio.opts });
    // Shrink to the on-screen size ourselves (step by step) — letting CSS
    // squeeze a 1600px character grid causes a checkered moiré pattern.
    const box = studio.canvas.parentElement;
    const narrow = window.innerWidth <= 720;
    const maxW = Math.max(200, box.clientWidth - 16);
    const maxH = window.innerHeight * (narrow ? 0.5 : 0.72);
    const scale = Math.min(1, maxW / out.width, maxH / out.height);
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const cssW = Math.round(out.width * scale);
    const cssH = Math.round(out.height * scale);
    const preview = drawScaled(out, 0, 0, out.width, out.height, Math.round(cssW * dpr), Math.round(cssH * dpr));
    studio.canvas.width = preview.width;
    studio.canvas.height = preview.height;
    studio.canvas.style.width = cssW + "px";
    studio.canvas.style.height = cssH + "px";
    studio.canvas.getContext("2d").drawImage(preview, 0, 0);
    // Pre-build the PNG so Share can run straight from the click (browsers
    // only allow sharing directly inside a user gesture).
    studio.file = null;
    out.toBlob((blob) => {
      if (blob) studio.file = new File([blob], fileName(), { type: "image/png" });
    }, "image/png");
  }

  function chipGroup(el, options, current, onPick, swatch) {
    el.innerHTML = "";
    for (const [key, opt] of Object.entries(options)) {
      const b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-pressed", String(key === current));
      if (swatch) {
        const dot = document.createElement("span");
        dot.className = "swatch";
        dot.style.background = opt.fg;
        b.appendChild(dot);
      }
      b.appendChild(document.createTextNode(opt.label));
      b.addEventListener("click", () => {
        el.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
        onPick(key);
        setStatus("");
        refreshPreview();
      });
      el.appendChild(b);
    }
  }

  function setTheme(key) {
    state.theme = key;
    try {
      localStorage.setItem(THEME_KEY, key);
    } catch (_) {
      /* storage unavailable — theme lasts for this visit */
    }
    document.body.style.background = THEMES[key].bg;
    state.atlas = buildAtlas(state.cell); // recolour the live view in place
  }

  function openStudio() {
    chipGroup(document.getElementById("opt-style"), THEMES, state.theme, setTheme, true);
    chipGroup(document.getElementById("opt-detail"), DETAILS, studio.opts.detail, (k) => (studio.opts.detail = k));
    chipGroup(document.getElementById("opt-size"), SIZES, studio.opts.size, (k) => (studio.opts.size = k));
    // Share needs the Web Share API with file support (most phones, Safari, Edge).
    const probe = new File([""], "probe.png", { type: "image/png" });
    studio.share.hidden = !(navigator.canShare && navigator.canShare({ files: [probe] }));
    setStatus("");
    studio.overlay.hidden = false;
    refreshPreview();
    document.getElementById("save-png").focus();
  }

  function closeStudio() {
    studio.overlay.hidden = true;
    downloadBtn.focus();
  }

  function savePng() {
    const out = renderExport({ theme: state.theme, ...studio.opts });
    out.toBlob((blob) => {
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = fileName();
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
      setStatus("Saved " + a.download);
    }, "image/png");
  }

  async function sharePng() {
    if (!studio.file) {
      setStatus("Still preparing the image, try again in a second.");
      return;
    }
    try {
      await navigator.share({ files: [studio.file], title: "My ASCII portrait" });
      setStatus("Shared!");
    } catch (err) {
      if (err && err.name !== "AbortError") setStatus("Couldn't share here. Use Download PNG instead.");
    }
  }

  async function copyText() {
    try {
      await navigator.clipboard.writeText(renderText(studio.opts.detail));
      setStatus("Copied. Paste it in a monospace font (code block, notes app).");
    } catch (_) {
      setStatus("Couldn't reach the clipboard in this browser.");
    }
  }

  downloadBtn.addEventListener("click", openStudio);
  document.getElementById("studio-close").addEventListener("click", closeStudio);
  document.getElementById("save-png").addEventListener("click", savePng);
  studio.share.addEventListener("click", sharePng);
  document.getElementById("copy-text").addEventListener("click", copyText);
  studio.overlay.addEventListener("click", (e) => {
    if (e.target === studio.overlay) closeStudio();
  });
  window.addEventListener("keydown", (e) => {
    if (!studio.overlay.hidden && e.key === "Escape") closeStudio();
  });

  // ---------- input ----------

  canvas.addEventListener("pointermove", (e) => {
    state.mouse.x = e.clientX;
    state.mouse.y = e.clientY;
    state.mouse.active = true;
  });
  canvas.addEventListener("pointerleave", () => (state.mouse.active = false));
  canvas.addEventListener("click", (e) => scatter(e.clientX, e.clientY));

  document.getElementById("pick").addEventListener("click", () => fileInput.click());
  for (const input of [fileInput, captureInput]) {
    input.addEventListener("change", () => {
      loadFile(input.files[0]);
      input.value = "";
    });
  }

  document.getElementById("camera").addEventListener("click", openCamera);
  document.getElementById("cam-cancel").addEventListener("click", closeCamera);
  cam.shoot.addEventListener("click", takePicture);
  cam.flip.addEventListener("click", () => {
    cam.facing = cam.facing === "user" ? "environment" : "user";
    startCamera();
  });
  window.addEventListener("keydown", (e) => {
    if (cam.overlay.hidden) return;
    if (e.key === "Escape") closeCamera();
    if (e.key === " " || e.key === "Enter") {
      e.preventDefault();
      takePicture();
    }
  });

  let resizeTimer;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(build, 150);
  });

  state.source = loadInitialSource();
  downloadBtn.hidden = state.isPlaceholder;
  document.body.style.background = THEMES[state.theme].bg;
  build();
  requestAnimationFrame(frame);
  // Warm up the person-cutout model so the first photo is quick.
  setTimeout(getSegmenter, 500);
})();
