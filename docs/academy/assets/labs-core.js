(() => {
  "use strict";

  const LABS = (window.LABS = window.LABS || {});
  const FONT_SANS = 'ui-sans-serif, "Segoe UI", Roboto, Helvetica, Arial, sans-serif';
  const FONT_MONO = 'ui-monospace, "Cascadia Code", Menlo, Consolas, monospace';

  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

  const palette = () => ({
    bg: css("--lab-bg"),
    grid: css("--lab-grid"),
    ink: css("--lab-ink"),
    muted: css("--lab-muted"),
    panel: css("--lab-panel"),
    brand: css("--brand"),
    brand2: css("--brand-2"),
    accent: css("--accent"),
    accent2: css("--accent-2"),
    ok: css("--ok"),
    warn: css("--warn"),
    bad: css("--bad")
  });

  function roundRect(ctx, x, y, w, h, r) {
    const radius = Math.max(0, Math.min(r, w / 2, h / 2));
    ctx.beginPath();
    ctx.moveTo(x + radius, y);
    ctx.arcTo(x + w, y, x + w, y + h, radius);
    ctx.arcTo(x + w, y + h, x, y + h, radius);
    ctx.arcTo(x, y + h, x, y, radius);
    ctx.arcTo(x, y, x + w, y, radius);
    ctx.closePath();
  }

  function text(ctx, value, x, y, opts = {}) {
    const { size = 13, weight = 500, color = "#fff", align = "left", baseline = "middle", mono = false } = opts;
    ctx.font = `${weight} ${size}px ${mono ? FONT_MONO : FONT_SANS}`;
    ctx.fillStyle = color;
    ctx.textAlign = align;
    ctx.textBaseline = baseline;
    ctx.fillText(value, x, y);
  }

  function box(ctx, x, y, w, h, opts = {}) {
    const { fill = "transparent", stroke = "transparent", radius = 8, lineWidth = 1.5, dash = null } = opts;
    ctx.save();
    if (dash) ctx.setLineDash(dash);
    roundRect(ctx, x, y, w, h, radius);
    if (fill && fill !== "transparent") {
      ctx.fillStyle = fill;
      ctx.fill();
    }
    if (stroke && stroke !== "transparent") {
      ctx.strokeStyle = stroke;
      ctx.lineWidth = lineWidth;
      ctx.stroke();
    }
    ctx.restore();
  }

  function chip(ctx, x, y, w, h, value, opts = {}) {
    const { fill, stroke, color, size = 13, mono = false, weight = 600, radius = 7 } = opts;
    box(ctx, x, y, w, h, { fill, stroke, radius });
    text(ctx, value, x + w / 2, y + h / 2 + 0.5, { size, color, align: "center", mono, weight });
  }

  function arrow(ctx, x1, y1, x2, y2, color, width = 1.5) {
    const angle = Math.atan2(y2 - y1, x2 - x1);
    ctx.save();
    ctx.strokeStyle = color;
    ctx.fillStyle = color;
    ctx.lineWidth = width;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - 7 * Math.cos(angle - 0.42), y2 - 7 * Math.sin(angle - 0.42));
    ctx.lineTo(x2 - 7 * Math.cos(angle + 0.42), y2 - 7 * Math.sin(angle + 0.42));
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function fmt(value) {
    if (!isFinite(value)) return "∞";
    if (value >= 1e12) return "10^" + Math.round(Math.log10(value));
    if (value >= 1e6) return (value / 1e6).toFixed(1).replace(/\.0$/, "") + "M";
    if (value >= 1000) return Math.round(value).toLocaleString("en-US");
    return String(Math.round(value * 100) / 100);
  }

  /* ------------------------------------------------------------------ player */

  function createLab(mount, spec) {
    const steps = spec.steps || [];
    mount.classList.add("lab-card");
    mount.innerHTML = `
      <div class="lab-head">
        <div>
          <h3><span class="lab-dot"></span>${spec.title}</h3>
          <p>${spec.subtitle || ""}</p>
        </div>
        <div class="lab-controls">
          <button class="lab-btn" type="button" data-act="reset" aria-label="Reset" title="Reset">&#8634;</button>
          <button class="lab-btn" type="button" data-act="prev" aria-label="Previous step" title="Previous step">&#8249;</button>
          <button class="lab-btn primary" type="button" data-act="play">&#9654; Play</button>
          <button class="lab-btn" type="button" data-act="next" aria-label="Next step" title="Next step">&#8250;</button>
          <label class="lab-speed">Speed<input type="range" min="1" max="5" step="1" value="3" aria-label="Animation speed"></label>
        </div>
      </div>
      <div class="lab-canvas-wrap"><canvas tabindex="0" aria-label="${spec.title} animation"></canvas></div>
      <div class="lab-caption"></div>
      <div class="lab-foot">
        <div class="lab-dots"></div>
        <span class="lab-step-label"></span>
      </div>`;

    const canvas = mount.querySelector("canvas");
    const ctx = canvas.getContext("2d");
    const caption = mount.querySelector(".lab-caption");
    const dots = mount.querySelector(".lab-dots");
    const stepLabel = mount.querySelector(".lab-step-label");
    const playButton = mount.querySelector('[data-act="play"]');
    const speedInput = mount.querySelector('input[type="range"]');

    let index = 0;
    let speed = Number(speedInput.value);
    let timer = null;
    let width = 0;
    let height = 0;

    if (steps.length <= 40) {
      steps.forEach((_, i) => {
        const dot = document.createElement("button");
        dot.type = "button";
        dot.className = "lab-dot-btn";
        dot.setAttribute("aria-label", `Step ${i + 1}`);
        dot.addEventListener("click", () => { stop(); go(i); });
        dots.appendChild(dot);
      });
    }

    const delay = () => 1500 - speed * 210;

    function stop() {
      if (timer) clearInterval(timer);
      timer = null;
      playButton.innerHTML = "&#9654; Play";
    }

    function go(next) {
      index = Math.max(0, Math.min(steps.length - 1, next));
      render();
    }

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      width = Math.max(320, Math.floor(rect.width));
      height = Math.max(240, Math.floor(rect.height));
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function render() {
      resize();
      const pal = palette();
      ctx.clearRect(0, 0, width, height);
      ctx.fillStyle = pal.bg;
      ctx.fillRect(0, 0, width, height);
      try {
        spec.draw(ctx, width, height, steps[index], pal, index, steps);
      } catch (error) {
        text(ctx, "Animation error: " + error.message, 20, 30, { color: pal.bad, size: 13 });
      }
      caption.innerHTML = steps[index]?.note || "";
      stepLabel.textContent = `step ${index + 1} / ${steps.length}`;
      Array.from(dots.children).forEach((dot, i) => {
        dot.classList.toggle("active", i === index);
        dot.classList.toggle("done", i < index);
      });
    }

    function play() {
      if (timer) { stop(); return; }
      if (index >= steps.length - 1) index = 0;
      playButton.innerHTML = "&#10073;&#10073; Pause";
      timer = setInterval(() => {
        if (index >= steps.length - 1) { stop(); return; }
        go(index + 1);
      }, delay());
      render();
    }

    mount.querySelector('[data-act="reset"]').addEventListener("click", () => { stop(); go(0); });
    mount.querySelector('[data-act="prev"]').addEventListener("click", () => { stop(); go(index - 1); });
    mount.querySelector('[data-act="next"]').addEventListener("click", () => { stop(); go(index + 1); });
    playButton.addEventListener("click", play);
    speedInput.addEventListener("input", () => { speed = Number(speedInput.value); });

    canvas.addEventListener("keydown", (event) => {
      if (event.key === "ArrowRight") { event.preventDefault(); stop(); go(index + 1); }
      if (event.key === "ArrowLeft") { event.preventDefault(); stop(); go(index - 1); }
      if (event.key === " ") { event.preventDefault(); play(); }
    });

    document.addEventListener("academy:theme", render);
    if ("ResizeObserver" in window) new ResizeObserver(() => render()).observe(canvas.parentElement);
    else window.addEventListener("resize", render);

    render();
    return { go, stop };
  }

  window.createLab = createLab;

  /* ========================================================================
     01 - Growth of functions
     ===================================================================== */

  const growthFunctions = [
    { name: "2ⁿ", key: "bad", value: (n) => Math.pow(2, n) },
    { name: "n²", key: "warn", value: (n) => n * n },
    { name: "n log n", key: "accent", value: (n) => n * Math.log2(n) },
    { name: "n", key: "brand2", value: (n) => n },
    { name: "log n", key: "ok", value: (n) => Math.log2(n) },
    { name: "1", key: "muted", value: () => 1 }
  ];

  LABS.growth = {
    title: "Work grows at different speeds",
    subtitle: "Operations for an input of size n, on a log scale capped at a trillion.",
    steps: [8, 16, 32, 64, 128, 256, 512, 1024].map((n) => ({
      n,
      note: `<strong>n = ${n}.</strong> Doubling the input multiplies the work of an O(n²) algorithm by four, and an O(2ⁿ) algorithm by the square of everything before. The flat lines barely notice.`
    })),
    draw(ctx, w, h, step, pal) {
      const left = 58;
      const right = 18;
      const top = 22;
      const bottom = 42;
      const plotW = w - left - right;
      const plotH = h - top - bottom;
      const maxLog = 12;
      const minN = 8;
      const maxN = 1024;
      const xOf = (n) => left + ((Math.log2(n) - Math.log2(minN)) / (Math.log2(maxN) - Math.log2(minN))) * plotW;
      const yOf = (value) => top + plotH - (Math.min(Math.log10(Math.max(value, 1)), maxLog) / maxLog) * plotH;

      for (let decade = 0; decade <= maxLog; decade += 3) {
        const y = top + plotH - (decade / maxLog) * plotH;
        ctx.strokeStyle = pal.grid;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(left, y);
        ctx.lineTo(left + plotW, y);
        ctx.stroke();
        text(ctx, decade === 0 ? "1" : `10^${decade}`, left - 10, y, { size: 11, color: pal.muted, align: "right", mono: true });
      }
      text(ctx, "input size n (log scale)", left + plotW, h - 16, { size: 11, color: pal.muted, align: "right" });
      text(ctx, "operations", left - 46, top + 4, { size: 11, color: pal.muted, align: "left" });

      growthFunctions.forEach((fn) => {
        const color = pal[fn.key] || pal.ink;
        ctx.strokeStyle = color;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        let started = false;
        let clipped = false;
        for (let n = minN; n <= step.n; n *= 1.03) {
          const value = fn.value(n);
          if (Math.log10(Math.max(value, 1)) > maxLog) { clipped = true; break; }
          const x = xOf(n);
          const y = yOf(value);
          if (!started) { ctx.moveTo(x, y); started = true; } else ctx.lineTo(x, y);
        }
        ctx.stroke();
        if (clipped) {
          const x = xOf(step.n);
          text(ctx, "↑", x + 4, top + 10, { size: 13, color, weight: 700 });
        }
      });

      const cardX = w - 246;
      const cardY = top + 6;
      box(ctx, cardX, cardY, 228, 26 + growthFunctions.length * 22, { fill: pal.panel, stroke: pal.grid, radius: 10 });
      text(ctx, `at n = ${step.n}`, cardX + 12, cardY + 15, { size: 11.5, weight: 700, color: pal.muted });
      growthFunctions.forEach((fn, i) => {
        const y = cardY + 36 + i * 22;
        ctx.fillStyle = pal[fn.key] || pal.ink;
        ctx.beginPath();
        ctx.arc(cardX + 17, y, 4, 0, Math.PI * 2);
        ctx.fill();
        text(ctx, fn.name, cardX + 28, y, { size: 12, color: pal.ink, weight: 600 });
        text(ctx, fmt(fn.value(step.n)), cardX + 216, y, { size: 12, color: pal.muted, align: "right", mono: true });
      });
    }
  };

  /* ========================================================================
     02 - Buffered I/O pipeline
     ===================================================================== */

  const ioSteps = [
    { fillIn: 0, scan: 0, queued: 0, fillOut: 0, flush: false, note: "A program starts with an empty input buffer and an empty output buffer. Nothing has been read yet." },
    { fillIn: 1, scan: 0, queued: 0, fillOut: 0, flush: false, note: "One bulk read pulls the whole stream into memory. One system call, not one per line." },
    { fillIn: 1, scan: 0.45, queued: 3, fillOut: 0, flush: false, note: "A hand-written scanner walks the buffer with a single index, turning digit runs into integers." },
    { fillIn: 1, scan: 0.8, queued: 5, fillOut: 0.3, flush: false, note: "Each answer is appended to the output buffer as text. No write happens yet." },
    { fillIn: 1, scan: 1, queued: 6, fillOut: 0.75, flush: false, note: "The output buffer keeps growing. Writing per number would enter the kernel once per line." },
    { fillIn: 1, scan: 1, queued: 6, fillOut: 1, flush: true, note: "Buffer full: one block write flushes 128 KiB at once. That is the only expensive call." },
    { fillIn: 0.4, scan: 0.2, queued: 2, fillOut: 0.2, flush: false, note: "The cycle repeats: refill, scan, append. The block size caps memory no matter how long the output is." },
    { fillIn: 0, scan: 0, queued: 0, fillOut: 0.35, flush: true, note: "At end of input, one final flush writes the remainder. Total kernel writes: a handful, not thousands." }
  ];

  LABS.io = {
    title: "The buffered I/O pipeline",
    subtitle: "Why reading once and writing in blocks beats line-by-line I/O.",
    steps: ioSteps,
    draw(ctx, w, h, step, pal) {
      const boxes = [
        { label: "stdin", sub: "bytes" },
        { label: "input buffer", sub: "one read()" },
        { label: "scanner", sub: "digit walk" },
        { label: "output buffer", sub: "text" },
        { label: "stdout", sub: "block writes" }
      ];
      const gap = 20;
      const boxW = Math.min(150, (w - 40 - gap * (boxes.length - 1)) / boxes.length);
      const totalW = boxW * boxes.length + gap * (boxes.length - 1);
      const startX = (w - totalW) / 2;
      const y = 78;
      const boxH = 74;

      boxes.forEach((item, i) => {
        const x = startX + i * (boxW + gap);
        const active =
          (i === 0 && step.fillIn < 1) ||
          (i === 1 && step.fillIn === 1) ||
          (i === 2 && step.scan > 0 && step.scan < 1) ||
          (i === 3 && step.fillOut > 0) ||
          (i === 4 && step.flush);
        box(ctx, x, y, boxW, boxH, {
          fill: active ? pal.brand : pal.panel,
          stroke: active ? pal.brand2 : pal.grid,
          radius: 12,
          lineWidth: active ? 2 : 1.5
        });
        text(ctx, item.label, x + boxW / 2, y + 26, { size: 12.5, weight: 700, color: active ? "#fff" : pal.ink, align: "center" });
        text(ctx, item.sub, x + boxW / 2, y + 47, { size: 10.5, color: active ? "rgba(255,255,255,.75)" : pal.muted, align: "center", mono: true });
        if (i < boxes.length - 1) {
          arrow(ctx, x + boxW + 3, y + boxH / 2, x + boxW + gap - 3, y + boxH / 2, pal.muted, 1.2);
        }
      });

      const innerY = y + boxH + 30;
      const innerH = 110;
      box(ctx, startX, innerY, w - startX * 2, innerH, { fill: pal.panel, stroke: pal.grid, radius: 12 });

      const barX = startX + 18;
      const barY = innerY + 22;
      const barW = w - startX * 2 - 36;
      text(ctx, "input buffer", barX, barY - 8, { size: 11, weight: 700, color: pal.muted });
      const cellCount = 24;
      const cellW = barW / cellCount;
      for (let i = 0; i < cellCount; i++) {
        const filled = i / cellCount < step.fillIn;
        box(ctx, barX + i * cellW + 1, barY, cellW - 2, 20, {
          fill: filled ? pal.brand : "transparent",
          stroke: pal.grid,
          radius: 3,
          lineWidth: 1
        });
      }
      if (step.fillIn > 0) {
        const pointerX = barX + step.scan * barW;
        ctx.strokeStyle = pal.accent;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(pointerX, barY - 4);
        ctx.lineTo(pointerX, barY + 24);
        ctx.stroke();
        text(ctx, "scan", pointerX, barY + 36, { size: 10, color: pal.accent, align: "center", mono: true });
      }

      const outY = innerY + 62;
      text(ctx, "output buffer (128 KiB)", barX, outY - 6, { size: 11, weight: 700, color: pal.muted });
      for (let i = 0; i < cellCount; i++) {
        const filled = i / cellCount < step.fillOut;
        box(ctx, barX + i * cellW + 1, outY, cellW - 2, 20, {
          fill: filled ? (step.flush ? pal.accent : pal.brand2) : "transparent",
          stroke: pal.grid,
          radius: 3,
          lineWidth: 1
        });
      }
      if (step.flush) {
        arrow(ctx, barX + barW + 2, outY + 10, barX + barW + 26, outY + 10, pal.accent, 2);
        text(ctx, "write()", barX + barW + 14, outY + 26, { size: 10, color: pal.accent, align: "center", mono: true });
      }

      const queuedY = innerY + innerH + 22;
      text(ctx, `parsed cases waiting: ${step.queued}`, startX, queuedY, { size: 12, color: pal.muted, mono: true });
      for (let i = 0; i < step.queued; i++) {
        chip(ctx, startX + 150 + i * 34, queuedY - 11, 28, 22, "(N,D)", { fill: pal.brand, stroke: "transparent", color: "#fff", size: 9.5, mono: true, radius: 5 });
      }
    }
  };

  /* ========================================================================
     03 - Big integer limbs
     ===================================================================== */

  LABS.limbs = {
    title: "Multiplying a big number, one limb at a time",
    subtitle: "Base 10⁹ limbs: 123456789987654321 × 1000.",
    steps: [
      { i: -1, carry: 0, parts: [987654321, 123456789], note: "The number lives in limbs, least significant first. Each limb holds nine decimal digits, so a 64-bit carry can never overflow." },
      { i: 0, carry: 987, parts: [654321000, 123456789], product: "987654321 × 1000 = 987654321000", note: "Limb 0: multiply and add the carry. Keep the low nine digits, pass 987 upward." },
      { i: 1, carry: 123, parts: [654321000, 456789987], product: "123456789 × 1000 + 987 = 123456789987", note: "Limb 1: the incoming carry joins the product. Keep 456789987, pass 123 upward." },
      { i: 2, carry: 0, parts: [654321000, 456789987, 123], product: "carry 123 becomes a new limb", note: "After the last limb, a non-zero carry becomes a new most significant limb." },
      { i: -1, carry: 0, parts: [654321000, 456789987, 123], final: true, note: "Print the top limb bare, then every lower limb zero-padded to nine digits: 123456789987654321000. The same loop handles 1000^2500, which needs 834 limbs." }
    ],
    draw(ctx, w, h, step, pal) {
      const limbW = 150;
      const limbH = 54;
      const gap = 12;
      const total = step.parts.length * limbW + (step.parts.length - 1) * gap;
      const startX = (w - total) / 2;
      const y = 58;
      text(ctx, "limbs (least significant first)", startX, y - 16, { size: 11, weight: 700, color: pal.muted });
      step.parts.forEach((value, i) => {
        const x = startX + i * (limbW + gap);
        const active = i === step.i;
        box(ctx, x, y, limbW, limbH, {
          fill: active ? pal.brand : pal.panel,
          stroke: active ? pal.accent : pal.grid,
          radius: 12,
          lineWidth: active ? 2.5 : 1.5
        });
        text(ctx, String(value).padStart(9, "0"), x + limbW / 2, y + limbH / 2, {
          size: 17, weight: 700, color: active ? "#fff" : pal.ink, align: "center", mono: true
        });
        text(ctx, `10^${9 * i}`, x + limbW / 2, y + limbH + 14, { size: 10.5, color: pal.muted, align: "center", mono: true });
      });

      const formulaY = y + limbH + 56;
      box(ctx, 30, formulaY - 22, w - 60, 44, { fill: pal.panel, stroke: pal.grid, radius: 10 });
      text(ctx, step.product || "carry starts at zero", w / 2, formulaY, { size: 13.5, color: pal.ink, align: "center", mono: true });

      const carryY = formulaY + 52;
      chip(ctx, w / 2 - 62, carryY - 15, 124, 30, `carry = ${step.carry}`, {
        fill: step.carry ? pal.warn : pal.panel,
        stroke: pal.grid,
        color: step.carry ? "#1a1204" : pal.muted,
        mono: true,
        size: 12.5
      });

      if (step.final) {
        const groups = [];
        for (let i = step.parts.length - 1; i >= 0; i--) groups.push(String(step.parts[i]).padStart(i === step.parts.length - 1 ? 1 : 9, "0"));
        text(ctx, groups.join(" "), w / 2, carryY + 44, { size: 15, weight: 700, color: pal.accent, align: "center", mono: true });
      }
    }
  };

  /* ========================================================================
     04 - Binary search invariant
     ===================================================================== */

  const searchArray = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91];
  const searchTarget = 23;

  function binarySearchSteps() {
    const steps = [];
    let lo = 0;
    let hi = searchArray.length - 1;
    steps.push({ lo, hi, mid: null, done: false, note: `Target ${searchTarget}. The only fact we keep is the invariant: if the target exists, it is inside [lo, hi].` });
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      const value = searchArray[mid];
      if (value === searchTarget) {
        steps.push({ lo, hi, mid, found: true, note: `a[${mid}] = ${value} equals the target. Found it, and the invariant was true at every step.` });
        break;
      }
      if (value < searchTarget) {
        steps.push({ lo, hi, mid, move: "right", note: `a[${mid}] = ${value} is too small, so everything at or left of mid is impossible. Move lo to mid + 1.` });
        lo = mid + 1;
      } else {
        steps.push({ lo, hi, mid, move: "left", note: `a[${mid}] = ${value} is too large, so everything at or right of mid is impossible. Move hi to mid - 1.` });
        hi = mid - 1;
      }
    }
    return steps;
  }

  LABS.binarysearch = {
    title: "Binary search, guarded by an invariant",
    subtitle: "Ten sorted values, one target, and a range that always contains the answer.",
    steps: binarySearchSteps(),
    draw(ctx, w, h, step, pal) {
      const cellW = Math.min(64, (w - 60) / searchArray.length);
      const cellH = 56;
      const startX = (w - cellW * searchArray.length) / 2;
      const y = 92;
      text(ctx, "sorted array", startX, y - 18, { size: 11, weight: 700, color: pal.muted });
      searchArray.forEach((value, i) => {
        const inside = i >= step.lo && i <= step.hi;
        const isMid = i === step.mid;
        const isFound = step.found && isMid;
        box(ctx, startX + i * cellW + 2, y, cellW - 4, cellH, {
          fill: isFound ? pal.ok : isMid ? pal.brand : inside ? pal.panel : "transparent",
          stroke: isFound ? pal.ok : isMid ? pal.accent : pal.grid,
          radius: 8,
          lineWidth: isMid ? 2.5 : 1.2
        });
        text(ctx, String(value), startX + i * cellW + cellW / 2, y + cellH / 2, {
          size: 16, weight: 700, align: "center", mono: true,
          color: isFound ? "#04120c" : isMid ? "#fff" : inside ? pal.ink : pal.muted
        });
        text(ctx, String(i), startX + i * cellW + cellW / 2, y + cellH + 15, { size: 10, color: pal.muted, align: "center", mono: true });
        if (!inside) {
          ctx.strokeStyle = pal.muted;
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(startX + i * cellW + 10, y + cellH - 10);
          ctx.lineTo(startX + i * cellW + cellW - 10, y + 10);
          ctx.stroke();
        }
      });

      const rangeY = y + cellH + 44;
      const x1 = startX + step.lo * cellW;
      const x2 = startX + (step.hi + 1) * cellW;
      ctx.strokeStyle = pal.accent;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(x1, rangeY);
      ctx.lineTo(x2, rangeY);
      ctx.moveTo(x1, rangeY - 6);
      ctx.lineTo(x1, rangeY + 6);
      ctx.moveTo(x2, rangeY - 6);
      ctx.lineTo(x2, rangeY + 6);
      ctx.stroke();
      text(ctx, `invariant: answer ∈ [${step.lo}, ${step.hi}]`, (x1 + x2) / 2, rangeY + 22, { size: 12, color: pal.accent, align: "center", mono: true });

      if (step.mid !== null) {
        const midX = startX + step.mid * cellW + cellW / 2;
        arrow(ctx, midX, y - 10, midX, y - 2, pal.accent, 1.5);
        text(ctx, "mid", midX, y - 18, { size: 11, color: pal.accent, align: "center", mono: true });
      }
    }
  };
})();
