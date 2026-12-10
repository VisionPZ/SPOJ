(() => {
  "use strict";

  const LABS = (window.LABS = window.LABS || {});
  const FONT_SANS = 'ui-sans-serif, "Segoe UI", Roboto, Helvetica, Arial, sans-serif';
  const FONT_MONO = 'ui-monospace, "Cascadia Code", Menlo, Consolas, monospace';

  const text = (ctx, value, x, y, opts = {}) => {
    const { size = 13, weight = 500, color = "#fff", align = "left", baseline = "middle", mono = false } = opts;
    ctx.font = `${weight} ${size}px ${mono ? FONT_MONO : FONT_SANS}`;
    ctx.fillStyle = color;
    ctx.textAlign = align;
    ctx.textBaseline = baseline;
    ctx.fillText(value, x, y);
  };

  const roundRect = (ctx, x, y, w, h, r) => {
    const radius = Math.max(0, Math.min(r, w / 2, h / 2));
    ctx.beginPath();
    ctx.moveTo(x + radius, y);
    ctx.arcTo(x + w, y, x + w, y + h, radius);
    ctx.arcTo(x + w, y + h, x, y + h, radius);
    ctx.arcTo(x, y + h, x, y, radius);
    ctx.arcTo(x, y, x + w, y, radius);
    ctx.closePath();
  };

  const box = (ctx, x, y, w, h, opts = {}) => {
    const { fill = "transparent", stroke = "transparent", radius = 8, lineWidth = 1.5 } = opts;
    roundRect(ctx, x, y, w, h, radius);
    if (fill !== "transparent") { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke !== "transparent") { ctx.strokeStyle = stroke; ctx.lineWidth = lineWidth; ctx.stroke(); }
  };

  /* ========================================================================
     Fenwick tree
     ===================================================================== */

  (() => {
    const values = [3, 2, 5, 1, 4, 6, 2, 7];
    const size = values.length;
    const lowbit = (i) => i & -i;
    const bit = new Array(size + 1).fill(0);
    const steps = [];
    steps.push({ bit: [...bit], note: "A Fenwick tree stores at index i the sum of the last lowbit(i) values. The array is 1-indexed here." });
    for (let i = 1; i <= size; i++) {
      let sum = 0;
      for (let j = i - lowbit(i) + 1; j <= i; j++) sum += values[j - 1];
      bit[i] = sum;
      steps.push({
        bit: [...bit], index: i, range: [i - lowbit(i) + 1, i], phase: "build",
        note: `bit[${i}] covers ${i - lowbit(i) + 1}..${i} (lowbit ${lowbit(i)}), so it holds ${sum}.`
      });
    }
    let update = [...values];
    update[2] += 6;
    let i = 3;
    while (i <= size) {
      bit[i] += 6;
      steps.push({
        bit: [...bit], index: i, phase: "update", values: [...update],
        note: `Update a[3] += 6: add 6 to bit[${i}], then jump to ${i} + lowbit(${i}) = ${i + lowbit(i)}.`
      });
      i += lowbit(i);
    }
    let total = 0;
    i = 6;
    while (i > 0) {
      total += bit[i];
      steps.push({
        bit: [...bit], index: i, phase: "query", total, values: [...update],
        note: `Prefix 6: add bit[${i}] = ${bit[i]}, then jump to ${i} - lowbit(${i}) = ${i - lowbit(i)}.`
      });
      i -= lowbit(i);
    }
    steps.push({ bit: [...bit], phase: "result", total, values: [...update], note: `Prefix sum of the first 6 values is ${total}. Build O(n), each update and query O(log n).` });

    LABS.fenwick = {
      title: "Fenwick tree: ranges that tile the array",
      subtitle: "Each node owns a power-of-two suffix ending at it.",
      steps,
      draw(ctx, w, h, step, pal) {
        const cellW = Math.min(60, (w - 60) / size);
        const startX = (w - cellW * size) / 2;
        const arrayY = 76;
        const bitY = 168;
        const cellH = 42;
        const currentValues = step.values || values;
        text(ctx, "array a (1-indexed)", startX, arrayY - 16, { size: 11, weight: 700, color: pal.muted });
        for (let index = 1; index <= size; index++) {
          const x = startX + (index - 1) * cellW;
          box(ctx, x + 2, arrayY, cellW - 4, cellH, { fill: pal.panel, stroke: pal.grid, radius: 7, lineWidth: 1.1 });
          text(ctx, String(currentValues[index - 1]), x + cellW / 2, arrayY + cellH / 2, { size: 14, weight: 600, align: "center", mono: true, color: pal.ink });
          text(ctx, String(index), x + cellW / 2, arrayY + cellH + 13, { size: 9.5, color: pal.muted, align: "center", mono: true });
        }
        if (step.range) {
          const x1 = startX + (step.range[0] - 1) * cellW;
          const x2 = startX + step.range[1] * cellW;
          ctx.strokeStyle = pal.accent;
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(x1, arrayY + cellH + 26);
          ctx.lineTo(x2, arrayY + cellH + 26);
          ctx.moveTo(x1, arrayY + cellH + 20);
          ctx.lineTo(x1, arrayY + cellH + 32);
          ctx.moveTo(x2, arrayY + cellH + 20);
          ctx.lineTo(x2, arrayY + cellH + 32);
          ctx.stroke();
        }
        text(ctx, "bit", startX, bitY - 16, { size: 11, weight: 700, color: pal.muted });
        for (let index = 1; index <= size; index++) {
          const x = startX + (index - 1) * cellW;
          const active = index === step.index;
          box(ctx, x + 2, bitY, cellW - 4, cellH, {
            fill: active ? (step.phase === "query" ? pal.accent : pal.brand) : pal.panel,
            stroke: active ? pal.accent2 : pal.grid,
            radius: 7, lineWidth: active ? 2 : 1.1
          });
          text(ctx, String(step.bit[index]), x + cellW / 2, bitY + cellH / 2, { size: 14, weight: 700, align: "center", mono: true, color: active ? "#fff" : pal.ink });
          text(ctx, String(index), x + cellW / 2, bitY + cellH + 13, { size: 9.5, color: pal.muted, align: "center", mono: true });
          text(ctx, `[${index - lowbit(index) + 1},${index}]`, x + cellW / 2, bitY + cellH + 27, { size: 8.5, color: pal.muted, align: "center", mono: true });
        }
      }
    };
  })();

  /* ========================================================================
     LCA by binary lifting
     ===================================================================== */

  (() => {
    const edges = [[0, 1], [0, 2], [0, 3], [1, 4], [1, 5], [2, 6], [6, 7], [6, 8]];
    const nodeCount = 9;
    const levels = 3;
    const parent = [0, 0, 0, 0, 1, 1, 2, 6, 6];
    const depth = new Array(nodeCount).fill(0);
    for (let i = 1; i < nodeCount; i++) depth[i] = depth[parent[i]] + 1;
    const up = [parent];
    for (let k = 1; k < levels; k++) up.push(up[k - 1].map((p) => up[k - 1][p]));

    const positions = [[50, 10], [25, 34], [50, 34], [75, 34], [14, 62], [36, 62], [50, 62], [41, 88], [59, 88]];
    const steps = [];
    let u = 7;
    let v = 5;
    const table = [];
    steps.push({ u, v, k: null, jump: false, note: "LCA(7, 5): the lowest node that is an ancestor of both. First bring the deeper node up to the same depth." });
    u = parent[u];
    table.push({ k: 0, u, v, jump: false });
    steps.push({ u, v, k: null, jump: false, note: "Equalize depths: 7 is one level deeper, so lift it to its parent 6. Now both are at depth 2." });
    for (let k = levels - 1; k >= 0; k--) {
      const au = up[k][u];
      const av = up[k][v];
      const jump = au !== av;
      table.push({ k, u, v, jump });
      steps.push({
        u, v, k, jump,
        note: jump
          ? `k = ${k}: the 2^${k} ancestors differ (${au} vs ${av}), so both nodes jump up 2^${k}: to ${au} and ${av}.`
          : `k = ${k}: both 2^${k} ancestors are ${au}, so a jump would overshoot the LCA. Skip it.`
      });
      if (jump) { u = au; v = av; }
    }
    steps.push({ u, v, k: null, jump: false, done: true, note: `They are not equal yet, so the LCA is their common parent: ${parent[u]}.` });

    LABS.lca = {
      title: "Binary lifting: LCA in O(log n)",
      subtitle: "up[k][x] is the 2^k-th ancestor of x.",
      steps,
      draw(ctx, w, h, step, pal) {
        const scale = (point) => [30 + point[0] * (w - 60) / 100, 30 + point[1] * (h - 170) / 100];
        const points = positions.map(scale);
        edges.forEach(([a, b]) => {
          const [x1, y1] = points[a];
          const [x2, y2] = points[b];
          ctx.strokeStyle = pal.grid;
          ctx.lineWidth = 1.4;
          ctx.beginPath();
          ctx.moveTo(x1, y1);
          ctx.lineTo(x2, y2);
          ctx.stroke();
        });
        const onPath = (node) => {
          const path = [];
          let x = node;
          while (true) { path.push(x); if (parent[x] === x) break; x = parent[x]; }
          return path;
        };
        const pathU = new Set(onPath(step.u));
        const pathV = new Set(onPath(step.v));
        for (let i = 0; i < nodeCount; i++) {
          const [x, y] = points[i];
          const isU = i === step.u;
          const isV = i === step.v;
          const common = pathU.has(i) && pathV.has(i);
          ctx.beginPath();
          ctx.arc(x, y, 14, 0, Math.PI * 2);
          ctx.fillStyle = isU ? pal.brand : isV ? pal.accent : common ? pal.panel : "transparent";
          ctx.fill();
          ctx.strokeStyle = isU ? pal.brand2 : isV ? pal.accent2 : common ? pal.brand2 : pal.grid;
          ctx.lineWidth = isU || isV ? 2.6 : common ? 1.8 : 1.1;
          ctx.stroke();
          text(ctx, String(i), x, y + 1, { size: 11, weight: 700, align: "center", mono: true, color: (isU || isV) ? "#fff" : pal.ink });
          text(ctx, `h${depth[i]}`, x, y + 24, { size: 8, color: pal.muted, align: "center", mono: true });
        }

        const tableY = h - 96;
        text(ctx, "lifting table: k, up[k][u], up[k][v], jump?", 30, tableY - 14, { size: 10.5, weight: 700, color: pal.muted });
        const rows = ["k=2", "k=1", "k=0"];
        rows.forEach((label, index) => {
          const k = 2 - index;
          const record = table.filter((item) => item.k === k).slice(-1)[0];
          const active = step.k === k;
          box(ctx, 30 + index * 170, tableY, 160, 28, {
            fill: active ? pal.brand : pal.panel,
            stroke: active ? pal.accent : pal.grid,
            radius: 6, lineWidth: active ? 1.8 : 1
          });
          const au = record ? up[k][record.u] : up[k][step.u];
          const av = record ? up[k][record.v] : up[k][step.v];
          text(ctx, `${label}: ${au} vs ${av}${record && record.jump ? "  jump" : ""}`, 110 + index * 170, tableY + 14, {
            size: 11, align: "center", mono: true, color: active ? "#fff" : pal.muted
          });
        });
      }
    };
  })();

  /* ========================================================================
     KMP
     ===================================================================== */

  (() => {
    const pattern = "abcab";
    const source = "ababcabcabc";
    const failure = new Array(pattern.length).fill(0);
    for (let i = 1, k = 0; i < pattern.length; i++) {
      while (k > 0 && pattern[i] !== pattern[k]) k = failure[k - 1];
      if (pattern[i] === pattern[k]) k++;
      failure[i] = k;
    }

    const steps = [];
    steps.push({ phase: "table", position: 0, matched: 0, note: "Failure table: pi[i] is the longest proper prefix of pattern[0..i] that is also its suffix. It says where to fall back without moving the text pointer." });
    for (let i = 1; i < pattern.length; i++) {
      steps.push({
        phase: "table", position: i, matched: failure[i], failure: [...failure],
        note: `pi[${i}] = ${failure[i]}: after matching ${failure[i]} characters, a mismatch can resume at pattern index ${failure[i]}.`
      });
    }

    let matched = 0;
    const matches = [];
    for (let position = 0; position < source.length; position++) {
      const before = matched;
      while (matched > 0 && source[position] !== pattern[matched]) matched = failure[matched - 1];
      if (source[position] === pattern[matched]) matched++;
      const isMatch = matched === pattern.length;
      if (isMatch || matched !== before + 1 || matched < before) {
        if (isMatch) matches.push(position - pattern.length + 1);
        steps.push({
          phase: "match", position, matched, before, shift: Math.max(0, position - before), failure: [...failure], matches: [...matches],
          note: isMatch
            ? `Full match ending at ${position}: record start ${position - pattern.length + 1}, then fall back to pi[${pattern.length - 1}] = ${failure[pattern.length - 1]}.`
            : `Mismatch at text ${position}: fall back from ${before} matched characters to ${matched} with the failure table. The text pointer never moves backward.`
        });
      }
      if (isMatch) matched = failure[pattern.length - 1];
      if (position === source.length - 1) {
        steps.push({ phase: "match", position, matched, before: 0, shift: 0, failure: [...failure], matches: [...matches], note: `Done. Matches start at ${matches.join(", ")}. Total work is O(text + pattern).` });
      }
    }

    LABS.kmp = {
      title: "KMP: fall back without re-reading",
      subtitle: "Failure table first, then one forward scan.",
      steps,
      draw(ctx, w, h, step, pal) {
        const cellW = Math.min(36, (w - 80) / Math.max(source.length, pattern.length) - 2);
        const startX = (w - cellW * source.length) / 2;
        const textY = 88;
        const patternY = 146;
        const cellH = 34;
        text(ctx, "text", startX, textY - 16, { size: 10.5, weight: 700, color: pal.muted });
        Array.from(source).forEach((letter, i) => {
          const active = step.phase === "match" && i === step.position;
          box(ctx, startX + i * cellW + 1, textY, cellW - 2, cellH, {
            fill: active ? pal.brand : pal.panel,
            stroke: active ? pal.accent : pal.grid,
            radius: 5, lineWidth: active ? 2 : 1
          });
          text(ctx, letter, startX + i * cellW + cellW / 2, textY + cellH / 2, { size: 13, align: "center", mono: true, weight: 600, color: active ? "#fff" : pal.ink });
          text(ctx, String(i), startX + i * cellW + cellW / 2, textY + cellH + 11, { size: 8.5, align: "center", mono: true, color: pal.muted });
        });

        const shift = step.phase === "match" ? (step.shift || 0) : 0;
        text(ctx, "pattern", startX + shift * cellW, patternY - 16, { size: 10.5, weight: 700, color: pal.muted });
        Array.from(pattern).forEach((letter, i) => {
          const matched = step.phase === "match" && i < step.matched;
          const active = step.phase === "table" && i === step.position;
          box(ctx, startX + (shift + i) * cellW + 1, patternY, cellW - 2, cellH, {
            fill: active ? pal.accent : matched ? pal.brand2 : pal.panel,
            stroke: active ? pal.accent2 : matched ? "transparent" : pal.grid,
            radius: 5, lineWidth: active ? 2 : 1
          });
          text(ctx, letter, startX + (shift + i) * cellW + cellW / 2, patternY + cellH / 2, { size: 13, align: "center", mono: true, weight: 600, color: active ? "#04121a" : "#fff" });
        });

        const tableY = patternY + 74;
        text(ctx, "failure table pi", startX, tableY - 14, { size: 10.5, weight: 700, color: pal.muted });
        const currentFailure = step.failure || failure;
        Array.from(pattern).forEach((_, i) => {
          const shown = step.phase === "table" ? i <= step.position : true;
          const active = step.phase === "table" && i === step.position;
          box(ctx, startX + i * cellW + 1, tableY, cellW - 2, 30, {
            fill: active ? pal.accent : shown ? pal.panel : "transparent",
            stroke: pal.grid, radius: 5, lineWidth: 1
          });
          text(ctx, shown ? String(currentFailure[i]) : "·", startX + i * cellW + cellW / 2, tableY + 15, { size: 12, align: "center", mono: true, weight: 700, color: active ? "#04121a" : shown ? pal.ink : pal.muted });
        });
        if (step.phase === "match" && step.matched < pattern.length) {
          const fromX = startX + (shift + step.matched) * cellW + cellW / 2;
          const toX = startX + shift * cellW + cellW / 2;
          ctx.strokeStyle = pal.warn;
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.moveTo(fromX, patternY - 8);
          ctx.quadraticCurveTo((fromX + toX) / 2, patternY - 34, toX, patternY - 8);
          ctx.stroke();
        }
        if (step.matches && step.matches.length) {
          text(ctx, `matches at ${step.matches.join(", ")}`, w - 30, h - 22, { size: 11.5, color: pal.ok, align: "right", mono: true });
        }
      }
    };
  })();

  /* ========================================================================
     Sieve of Eratosthenes
     ===================================================================== */

  (() => {
    const limit = 50;
    const crossed = new Set();
    const steps = [];
    steps.push({ prime: null, crossed: [], note: "Start with every number 2..50 flagged as possibly prime. The first unflagged number is prime, and every multiple of it is composite." });
    for (let prime = 2; prime * prime <= limit; prime++) {
      if (crossed.has(prime)) continue;
      const multiples = [];
      for (let multiple = prime * prime; multiple <= limit; multiple += prime) {
        if (!crossed.has(multiple)) { crossed.add(multiple); multiples.push(multiple); }
      }
      steps.push({
        prime, crossed: [...crossed], multiples,
        note: `<strong>${prime} is prime.</strong> Cross out ${multiples.slice(0, 8).join(", ")}${multiples.length > 8 ? "…" : ""}. Start at ${prime}² because smaller multiples were crossed by smaller primes.`
      });
    }
    steps.push({ prime: null, crossed: [...crossed], note: "Whatever is left is prime. Each composite is crossed once per prime factor, so the work is O(n log log n)." });

    LABS.sieve = {
      title: "Sieve of Eratosthenes",
      subtitle: "Mark multiples, keep the survivors.",
      steps,
      draw(ctx, w, h, step, pal) {
        const columns = 10;
        const rows = Math.ceil(limit / columns);
        const cell = Math.min((w - 80) / columns, (h - 90) / rows, 52);
        const startX = (w - cell * columns) / 2;
        const startY = 48;
        for (let value = 1; value <= limit; value++) {
          const index = value - 1;
          const column = index % columns;
          const row = Math.floor(index / columns);
          const x = startX + column * cell;
          const y = startY + row * cell;
          const isCrossed = step.crossed.includes(value);
          const isPrime = step.prime === value;
          const isMultiple = step.multiples && step.multiples.includes(value);
          box(ctx, x + 2, y + 2, cell - 4, cell - 4, {
            fill: isPrime ? pal.accent : isMultiple ? pal.warn : isCrossed ? pal.panel : "transparent",
            stroke: isPrime ? pal.accent2 : isMultiple ? pal.warn : isCrossed ? pal.grid : pal.brand2,
            radius: 6, lineWidth: isPrime || isMultiple ? 2 : 1
          });
          text(ctx, String(value), x + cell / 2, y + cell / 2, {
            size: Math.min(14, cell * 0.34), weight: 600, align: "center", mono: true,
            color: isPrime ? "#04121a" : isMultiple ? "#1a1204" : isCrossed ? pal.muted : pal.ink
          });
          if (isCrossed) {
            ctx.strokeStyle = pal.bad;
            ctx.lineWidth = 1.2;
            ctx.beginPath();
            ctx.moveTo(x + cell * 0.28, y + cell * 0.28);
            ctx.lineTo(x + cell * 0.72, y + cell * 0.72);
            ctx.stroke();
          }
        }
      }
    };
  })();
})();
