(() => {
  "use strict";

  const FONT_SANS = 'ui-sans-serif, "Segoe UI", Roboto, Helvetica, Arial, sans-serif';
  const FONT_MONO = 'ui-monospace, "Cascadia Code", Menlo, Consolas, monospace';

  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const palette = () => ({
    bg: css("--lab-bg"), grid: css("--lab-grid"), ink: css("--lab-ink"),
    muted: css("--lab-muted"), panel: css("--lab-panel"), brand: css("--brand"),
    brand2: css("--brand-2"), accent: css("--accent"), accent2: css("--accent-2"),
    ok: css("--ok"), warn: css("--warn"), bad: css("--bad")
  });

  const txt = (ctx, s, x, y, o = {}) => {
    const { size = 12, weight = 600, color = "#fff", align = "center", mono = true } = o;
    ctx.font = `${weight} ${size}px ${mono ? FONT_MONO : FONT_SANS}`;
    ctx.fillStyle = color;
    ctx.textAlign = align;
    ctx.textBaseline = "middle";
    ctx.fillText(s, x, y);
  };

  const rrect = (ctx, x, y, w, h, r) => {
    const rr = Math.max(0, Math.min(r, w / 2, h / 2));
    ctx.beginPath();
    ctx.moveTo(x + rr, y);
    ctx.arcTo(x + w, y, x + w, y + h, rr);
    ctx.arcTo(x + w, y + h, x, y + h, rr);
    ctx.arcTo(x, y + h, x, y, rr);
    ctx.arcTo(x, y, x + w, y, rr);
    ctx.closePath();
  };

  const box = (ctx, x, y, w, h, o = {}) => {
    const { fill = "transparent", stroke = "transparent", r = 7, lw = 1.4 } = o;
    rrect(ctx, x, y, w, h, r);
    if (fill !== "transparent") { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke !== "transparent") { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }
  };

  const arrow = (ctx, x1, y1, x2, y2, color, lw = 1.6) => {
    const a = Math.atan2(y2 - y1, x2 - x1);
    ctx.save();
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = lw;
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - 7 * Math.cos(a - 0.42), y2 - 7 * Math.sin(a - 0.42));
    ctx.lineTo(x2 - 7 * Math.cos(a + 0.42), y2 - 7 * Math.sin(a + 0.42));
    ctx.closePath(); ctx.fill();
    ctx.restore();
  };

  const stateColor = (pal, state) => ({
    active: pal.accent, compare: pal.warn, done: pal.ok, pivot: pal.bad,
    muted: pal.panel, normal: pal.brand, sorted: pal.ok
  }[state] || pal.panel);

  /* ------------------------------------------------------------------ draw */

  function drawBars(ctx, w, h, frame, pal) {
    const values = frame.values || [];
    const n = values.length || 1;
    const slot = Math.min(72, (w - 80) / n);
    const baseY = h - 46;
    const maxV = Math.max(...values.map((v) => Math.abs(v)), 1);
    const scale = (h - 96) / maxV;
    values.forEach((v, i) => {
      const x = (w - slot * n) / 2 + i * slot;
      const bh = Math.max(6, Math.abs(v) * scale);
      const state = (frame.state || [])[i] || "normal";
      const fill = state === "normal" ? pal.brand : stateColor(pal, state);
      box(ctx, x + 3, baseY - bh, slot - 6, bh, { fill, r: 5 });
      txt(ctx, String(v), x + slot / 2, baseY - bh - 11, {
        size: 11, color: state === "normal" ? pal.muted : pal.ink
      });
      if (frame.labels !== false) {
        txt(ctx, String(i), x + slot / 2, baseY + 13, { size: 10, color: pal.muted, weight: 500 });
      }
    });
    if (frame.pointers) {
      Object.entries(frame.pointers).forEach(([label, idx]) => {
        if (idx == null || idx < 0 || idx >= n) return;
        const x = (w - slot * n) / 2 + idx * slot + slot / 2;
        arrow(ctx, x, baseY + 30, x, baseY + 4, pal.accent, 1.5);
        txt(ctx, label, x, baseY + 40, { size: 10.5, color: pal.accent });
      });
    }
    if (frame.range) {
      const [lo, hi] = frame.range;
      const x1 = (w - slot * n) / 2 + lo * slot;
      const x2 = (w - slot * n) / 2 + (hi + 1) * slot;
      ctx.strokeStyle = pal.accent;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(x1, h - 62); ctx.lineTo(x2, h - 62);
      ctx.stroke();
    }
  }

  function drawArray(ctx, w, h, frame, pal) {
    const cells = frame.cells || [];
    const n = Math.max(cells.length, 1);
    const slot = Math.min(64, (w - 60) / n);
    const y = 62;
    const cellH = 44;
    cells.forEach((cell, i) => {
      const value = typeof cell === "string" ? cell : cell.v;
      const state = typeof cell === "string" ? "normal" : (cell.state || "normal");
      const x = (w - slot * n) / 2 + i * slot;
      box(ctx, x + 3, y, slot - 6, cellH, {
        fill: state === "normal" ? pal.panel : stateColor(pal, state),
        stroke: state === "normal" ? pal.grid : "transparent"
      });
      txt(ctx, String(value), x + slot / 2, y + cellH / 2, {
        size: 12.5, color: state === "normal" ? pal.ink : "#06121a"
      });
      txt(ctx, String(i), x + slot / 2, y + cellH + 14, { size: 10, color: pal.muted, weight: 500 });
    });
    if (frame.pointers) {
      Object.entries(frame.pointers).forEach(([label, idx]) => {
        if (idx == null || idx < 0 || idx >= n) return;
        const x = (w - slot * n) / 2 + idx * slot + slot / 2;
        arrow(ctx, x, y - 8, x, y - 2, pal.accent, 1.5);
        txt(ctx, label, x, y - 18, { size: 10.5, color: pal.accent });
      });
    }
    if (frame.noteRow) {
      txt(ctx, frame.noteRow, w / 2, h - 24, { size: 12, color: pal.muted, mono: false, weight: 500 });
    }
  }

  function drawTree(ctx, w, h, frame, pal) {
    const nodes = frame.nodes || [];
    const edges = frame.edges || [];
    const at = (id) => nodes.find((nd) => nd.id === id) || { x: 0, y: 0 };
    edges.forEach(([a, b, state]) => {
      const p = at(a), q = at(b);
      ctx.strokeStyle = state ? stateColor(pal, state) : pal.grid;
      ctx.lineWidth = state ? 2.2 : 1.4;
      ctx.beginPath(); ctx.moveTo(p.x * w, p.y * h); ctx.lineTo(q.x * w, q.y * h); ctx.stroke();
    });
    nodes.forEach((nd) => {
      const x = nd.x * w, y = nd.y * h;
      const state = nd.state || "normal";
      ctx.beginPath();
      ctx.arc(x, y, nd.r || 15, 0, Math.PI * 2);
      ctx.fillStyle = state === "normal" ? pal.panel : stateColor(pal, state);
      ctx.fill();
      ctx.strokeStyle = state === "normal" ? pal.brand2 : "transparent";
      ctx.lineWidth = 1.6;
      ctx.stroke();
      txt(ctx, String(nd.label ?? nd.id), x, y + 1, {
        size: 11, color: state === "normal" ? pal.ink : "#06121a"
      });
    });
  }

  function drawGraph(ctx, w, h, frame, pal) {
    const nodes = frame.nodes || [];
    const edges = frame.edges || [];
    const at = (i) => nodes[i] || { x: 0, y: 0 };
    edges.forEach(([a, b, state, label]) => {
      const p = at(a), q = at(b);
      const x1 = p.x * w, y1 = p.y * h, x2 = q.x * w, y2 = q.y * h;
      ctx.strokeStyle = state ? stateColor(pal, state) : pal.grid;
      ctx.lineWidth = state ? 2.4 : 1.4;
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
      if (label != null) {
        txt(ctx, String(label), (x1 + x2) / 2, (y1 + y2) / 2 - 7, { size: 10, color: pal.muted, weight: 500 });
      }
    });
    nodes.forEach((nd) => {
      const x = nd.x * w, y = nd.y * h;
      const state = nd.state || "normal";
      ctx.beginPath();
      ctx.arc(x, y, 15, 0, Math.PI * 2);
      ctx.fillStyle = state === "normal" ? pal.panel : stateColor(pal, state);
      ctx.fill();
      ctx.strokeStyle = state === "normal" ? pal.brand2 : "transparent";
      ctx.lineWidth = 1.6;
      ctx.stroke();
      txt(ctx, String(nd.label ?? ""), x, y + 1, { size: 11, color: state === "normal" ? pal.ink : "#06121a" });
    });
  }

  const DRAW = { bars: drawBars, array: drawArray, tree: drawTree, graph: drawGraph };

  /* ---------------------------------------------------------------- player */

  function mount(container, spec) {
    if (!spec || !spec.frames || !spec.frames.length || !DRAW[spec.kind]) return;
    const frames = spec.frames;
    container.innerHTML = `
      <div class="vlab">
        <div class="vlab-head">
          <span class="vlab-title">${spec.title || "Animation"}</span>
          <div class="vlab-controls">
            <button class="lab-btn" type="button" data-act="prev" aria-label="Previous">&#8249;</button>
            <button class="lab-btn primary" type="button" data-act="play">&#9654; Play</button>
            <button class="lab-btn" type="button" data-act="next" aria-label="Next">&#8250;</button>
          </div>
        </div>
        <div class="vlab-canvas"><canvas></canvas></div>
        <div class="vlab-caption"></div>
        <div class="vlab-dots"></div>
      </div>`;

    const canvas = container.querySelector("canvas");
    const ctx = canvas.getContext("2d");
    const caption = container.querySelector(".vlab-caption");
    const dots = container.querySelector(".vlab-dots");
    const playBtn = container.querySelector('[data-act="play"]');

    let index = 0;
    let timer = null;

    frames.forEach((_, i) => {
      const dot = document.createElement("button");
      dot.type = "button";
      dot.className = "lab-dot-btn";
      dot.setAttribute("aria-label", `Step ${i + 1}`);
      dot.addEventListener("click", () => { stop(); go(i); });
      dots.appendChild(dot);
    });

    function stop() {
      if (timer) clearInterval(timer);
      timer = null;
      playBtn.innerHTML = "&#9654; Play";
    }

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      canvas.width = Math.max(280, Math.floor(rect.width * dpr));
      canvas.height = Math.max(170, Math.floor(rect.height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      return { w: canvas.width / dpr, h: canvas.height / dpr };
    }

    function render() {
      const pal = palette();
      const { w, h } = resize();
      ctx.clearRect(0, 0, w, h);
      ctx.fillStyle = pal.bg;
      ctx.fillRect(0, 0, w, h);
      const frame = frames[index];
      DRAW[spec.kind](ctx, w, h, frame, pal);
      caption.innerHTML = frame.note || "";
      Array.from(dots.children).forEach((d, i) => {
        d.classList.toggle("active", i === index);
        d.classList.toggle("done", i < index);
      });
    }

    function go(i) {
      index = Math.max(0, Math.min(frames.length - 1, i));
      render();
    }

    playBtn.addEventListener("click", () => {
      if (timer) { stop(); return; }
      if (index >= frames.length - 1) index = 0;
      playBtn.innerHTML = "&#10073;&#10073; Pause";
      timer = setInterval(() => {
        if (index >= frames.length - 1) { stop(); return; }
        go(index + 1);
      }, 1250);
    });
    container.querySelector('[data-act="prev"]').addEventListener("click", () => { stop(); go(index - 1); });
    container.querySelector('[data-act="next"]').addEventListener("click", () => { stop(); go(index + 1); });

    document.addEventListener("academy:theme", render);
    if ("ResizeObserver" in window) new ResizeObserver(render).observe(canvas.parentElement);
    render();
  }

  window.mountVariantLab = mount;
})();
