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

  const arrow = (ctx, x1, y1, x2, y2, color, width = 1.5) => {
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
  };

  /* ========================================================================
     Prefix sums
     ===================================================================== */

  (() => {
    const values = [3, 1, 4, 1, 5, 9, 2, 6];
    const prefix = [0];
    values.forEach((value) => prefix.push(prefix[prefix.length - 1] + value));
    const steps = [];
    for (let k = 0; k <= values.length; k++) {
      steps.push({
        kind: "build", k,
        note: k === 0
          ? "<strong>P[0] = 0.</strong> The empty prefix is the identity: it lets every range be a difference."
          : `<strong>P[${k}] = P[${k - 1}] + a[${k - 1}] = ${prefix[k]}.</strong> One addition per element builds the whole table.`
      });
    }
    steps.push({
      kind: "query", left: 2, right: 5,
      note: `<strong>Range sum a[2..5]:</strong> add up the prefix up to the right end, then subtract the prefix before the left end: P[6] - P[2] = ${prefix[6]} - ${prefix[2]} = ${prefix[6] - prefix[2]}.`
    });
    steps.push({
      kind: "answer", left: 2, right: 5,
      note: `<strong>${prefix[6] - prefix[2]}</strong> in O(1) after an O(n) build. A thousand queries cost one build plus a constant each.`
    });

    LABS.prefix = {
      title: "Prefix sums: pay once, query forever",
      subtitle: "Build P[k] = a[0] + ... + a[k-1], then answer any range in constant time.",
      steps,
      draw(ctx, w, h, step, pal) {
        const n = values.length;
        const cellW = Math.min(58, (w - 60) / n);
        const startX = (w - cellW * n) / 2;
        const y = 86;
        const cellH = 48;
        text(ctx, "array a", startX, y - 16, { size: 11, weight: 700, color: pal.muted });
        values.forEach((value, i) => {
          const inRange = step.kind !== "build" && i >= step.left && i <= step.right;
          const consumed = step.kind === "build" && i < step.k;
          box(ctx, startX + i * cellW + 2, y, cellW - 4, cellH, {
            fill: inRange ? pal.brand : consumed ? pal.panel : "transparent",
            stroke: inRange ? pal.accent : pal.grid,
            radius: 8,
            lineWidth: inRange ? 2 : 1.2
          });
          text(ctx, String(value), startX + i * cellW + cellW / 2, y + cellH / 2, {
            size: 16, weight: 700, align: "center", mono: true,
            color: inRange ? "#fff" : consumed ? pal.ink : pal.muted
          });
          text(ctx, String(i), startX + i * cellW + cellW / 2, y + cellH + 14, { size: 10, color: pal.muted, align: "center", mono: true });
        });

        const py = y + cellH + 52;
        text(ctx, "prefix P", startX - cellW / 2, py - 18, { size: 11, weight: 700, color: pal.muted });
        prefix.forEach((value, k) => {
          const x = startX + k * cellW - cellW / 2 + 2;
          const built = step.kind === "build" ? k <= step.k : true;
          const highlight = (step.kind === "build" && k === step.k) ||
            (step.kind !== "build" && (k === step.right + 1 || k === step.left));
          box(ctx, x, py, cellW - 4, 40, {
            fill: highlight ? (step.kind === "answer" ? pal.ok : pal.accent) : built ? pal.panel : "transparent",
            stroke: highlight ? "transparent" : pal.grid,
            radius: 7,
            lineWidth: 1.2
          });
          text(ctx, built ? String(value) : "?", x + (cellW - 4) / 2, py + 20, {
            size: 13, weight: 700, align: "center", mono: true,
            color: highlight ? "#04121a" : built ? pal.ink : pal.muted
          });
          text(ctx, String(k), x + (cellW - 4) / 2, py + 53, { size: 9.5, color: pal.muted, align: "center", mono: true });
        });

        if (step.kind !== "build") {
          const formulaY = py + 86;
          box(ctx, 30, formulaY - 20, w - 60, 40, { fill: pal.panel, stroke: pal.grid, radius: 10 });
          text(ctx, `sum a[${step.left}..${step.right}] = P[${step.right + 1}] - P[${step.left}] = ${prefix[step.right + 1]} - ${prefix[step.left]} = ${prefix[step.right + 1] - prefix[step.left]}`,
            w / 2, formulaY, { size: 13, color: pal.ink, align: "center", mono: true });
        }
      }
    };
  })();

  /* ========================================================================
     Sliding window
     ===================================================================== */

  (() => {
    const values = [5, 1, 3, 8, 2, 4, 6, 1];
    const limit = 10;
    const steps = [];
    let left = 0;
    let sum = 0;
    let best = 0;
    let bestLeft = 0;
    let bestRight = -1;
    steps.push({ left, right: -1, sum, best, bestLeft, bestRight, note: `Longest window with sum ≤ ${limit}. Start with an empty window at the left.` });
    for (let right = 0; right < values.length; right++) {
      sum += values[right];
      steps.push({ left, right, sum, best, bestLeft, bestRight, action: "add", note: `Extend right to ${right}: sum = ${sum}.` });
      while (sum > limit) {
        const dropped = values[left];
        sum -= dropped;
        left += 1;
        steps.push({ left, right, sum, best, bestLeft, bestRight, action: "shrink", dropped, note: `Sum exceeds ${limit}: drop a[${left - 1}] = ${dropped}. Now sum = ${sum}.` });
      }
      if (right - left + 1 > best) {
        best = right - left + 1;
        bestLeft = left;
        bestRight = right;
        steps.push({ left, right, sum, best, bestLeft, bestRight, action: "best", note: `New best window: [${left}, ${right}], length ${best}.` });
      }
    }
    steps.push({ left, right: values.length - 1, sum, best, bestLeft, bestRight, action: "end", note: `Done. The longest valid window has length ${best}: [${bestLeft}, ${bestRight}]. Each index entered and left the window once, so the total work is O(n).` });

    LABS.window = {
      title: "Two pointers: a window that breathes",
      subtitle: `Longest subarray with sum ≤ ${limit}.`,
      steps,
      draw(ctx, w, h, step, pal) {
        const n = values.length;
        const cellW = Math.min(56, (w - 60) / n);
        const startX = (w - cellW * n) / 2;
        const y = 100;
        const cellH = 52;
        values.forEach((value, i) => {
          const inside = i >= step.left && i <= step.right;
          const isBest = i >= step.bestLeft && i <= step.bestRight;
          box(ctx, startX + i * cellW + 2, y, cellW - 4, cellH, {
            fill: inside ? pal.brand : "transparent",
            stroke: inside ? pal.accent : isBest ? pal.ok : pal.grid,
            radius: 8,
            lineWidth: inside ? 2 : 1.2
          });
          text(ctx, String(value), startX + i * cellW + cellW / 2, y + cellH / 2, {
            size: 16, weight: 700, align: "center", mono: true,
            color: inside ? "#fff" : pal.muted
          });
          text(ctx, String(i), startX + i * cellW + cellW / 2, y + cellH + 14, { size: 10, color: pal.muted, align: "center", mono: true });
        });

        if (step.right >= 0) {
          const x1 = startX + step.left * cellW;
          const x2 = startX + (step.right + 1) * cellW;
          ctx.strokeStyle = pal.accent;
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.moveTo(x1, y - 12);
          ctx.lineTo(x1, y - 2);
          ctx.moveTo(x2, y - 12);
          ctx.lineTo(x2, y - 2);
          ctx.moveTo(x1, y - 12);
          ctx.lineTo(x2, y - 12);
          ctx.stroke();
          text(ctx, "window", (x1 + x2) / 2, y - 20, { size: 11, color: pal.accent, align: "center", mono: true });
        }

        if (step.bestRight >= 0) {
          const x1 = startX + step.bestLeft * cellW;
          const x2 = startX + (step.bestRight + 1) * cellW;
          ctx.strokeStyle = pal.ok;
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(x1, y + cellH + 30);
          ctx.lineTo(x2, y + cellH + 30);
          ctx.stroke();
          text(ctx, `best ${step.best}`, (x1 + x2) / 2, y + cellH + 46, { size: 11, color: pal.ok, align: "center", mono: true });
        }

        const statY = y + cellH + 82;
        box(ctx, 30, statY - 22, w - 60, 46, { fill: pal.panel, stroke: pal.grid, radius: 10 });
        text(ctx, `sum = ${step.sum}`, 52, statY, { size: 14, weight: 700, color: pal.ink, mono: true });
        text(ctx, `left = ${step.left}   right = ${step.right}`, w / 2, statY, { size: 13, color: pal.muted, align: "center", mono: true });
        text(ctx, `best = ${step.best}`, w - 52, statY, { size: 14, weight: 700, color: pal.ok, align: "right", mono: true });
      }
    };
  })();

  /* ========================================================================
     Merge sort
     ===================================================================== */

  (() => {
    const values = [38, 27, 43, 3, 9, 82, 10, 55];
    const sorted = (start, end) => values.slice(start, end).sort((a, b) => a - b);
    const run = (start, end, level, state) => ({ start, end, level, state, values: sorted(start, end) });
    const steps = [];
    const split = (depth) => {
      const runs = [];
      for (let level = 0; level <= depth; level++) {
        const size = values.length / Math.pow(2, level);
        for (let start = 0; start < values.length; start += size) {
          runs.push(run(start, start + size, level, level === depth ? "active" : "idle"));
        }
      }
      steps.push({ runs, note: depth === 0 ? "One unsorted block." : `Split into ${Math.pow(2, depth)} blocks of ${values.length / Math.pow(2, depth)}. Each half is solved independently - that is the divide step.` });
    };
    split(0);
    split(1);
    split(2);
    split(3);
    const merges = [
      [0, 2, 2], [2, 4, 2], [0, 4, 1], [4, 6, 2], [6, 8, 2], [4, 8, 1], [0, 8, 0]
    ];
    merges.forEach(([start, end, level]) => {
      const runs = [];
      for (let lv = level; lv <= 3; lv++) {
        const size = values.length / Math.pow(2, lv);
        for (let block = start; block < end; block += size) {
          runs.push(run(block, block + size, lv, lv === level ? "active" : lv === level + 1 ? "merged" : "idle"));
        }
      }
      steps.push({ runs, note: `Merge [${start}, ${start + (end - start) / 2}) with [${start + (end - start) / 2}, ${end}) into one sorted block of ${end - start}. Merging is linear in the combined size.` });
    });

    LABS.mergesort = {
      title: "Merge sort: split, solve, combine",
      subtitle: "Eight values, a recursion tree, and one linear merge per level.",
      steps,
      draw(ctx, w, h, step, pal) {
        const left = 26;
        const right = w - 26;
        const top = 34;
        const rowGap = (h - top - 28) / 3;
        for (let level = 0; level <= 3; level++) {
          const y = top + level * rowGap;
          text(ctx, `level ${level}`, left, y - 13, { size: 9.5, color: pal.muted, mono: true });
          const count = Math.pow(2, level);
          const cellW = (right - left) / values.length;
          step.runs.filter((item) => item.level === level).forEach((item) => {
            const x = left + item.start * cellW;
            const width = (item.end - item.start) * cellW;
            const active = item.state === "active";
            const merged = item.state === "merged";
            box(ctx, x + 3, y, width - 6, 26, {
              fill: active ? pal.brand : merged ? pal.panel : "transparent",
              stroke: active ? pal.accent : merged ? pal.brand2 : pal.grid,
              radius: 6,
              lineWidth: active ? 2 : 1
            });
            const joined = item.values.join(" ");
            text(ctx, joined, x + width / 2, y + 13, {
              size: Math.min(11, Math.max(8, (width - 16) / Math.max(1, joined.length) * 1.55)),
              mono: true, align: "center", weight: 600,
              color: active ? "#fff" : merged ? pal.ink : pal.muted
            });
          });
        }
      }
    };
  })();

  /* ========================================================================
     Monotonic stack - next greater element
     ===================================================================== */

  (() => {
    const values = [2, 5, 3, 7, 4, 6];
    const steps = [];
    const stack = [];
    const answers = new Array(values.length).fill(null);
    steps.push({ index: -1, stack: [], answers: [...answers], note: "Goal: for every element, the next element to its right that is greater. Keep a stack of indices whose answer is still unknown." });
    values.forEach((value, index) => {
      const popped = [];
      while (stack.length && values[stack[stack.length - 1]] < value) {
        const top = stack.pop();
        answers[top] = value;
        popped.push(top);
      }
      stack.push(index);
      steps.push({
        index, stack: [...stack], answers: [...answers], popped,
        note: popped.length
          ? `a[${index}] = ${value} resolves ${popped.map((i) => `a[${i}]`).join(", ")}: pop them, then push ${index}.`
          : `a[${index}] = ${value} is not greater than the stack top, so just push ${index}.`
      });
    });
    steps.push({ index: values.length, stack: [...stack], answers: [...answers], note: "Survivors have no greater element to their right. Each index was pushed and popped once: O(n) total." });

    LABS.stack = {
      title: "The monotonic stack",
      subtitle: "Next greater element in one left-to-right pass.",
      steps,
      draw(ctx, w, h, step, pal) {
        const n = values.length;
        const cellW = Math.min(58, (w - 260) / n);
        const startX = 30;
        const y = 78;
        const cellH = 50;
        text(ctx, "array", startX, y - 16, { size: 11, weight: 700, color: pal.muted });
        values.forEach((value, i) => {
          const current = i === step.index;
          box(ctx, startX + i * cellW + 2, y, cellW - 4, cellH, {
            fill: current ? pal.brand : "transparent",
            stroke: current ? pal.accent : pal.grid,
            radius: 8, lineWidth: current ? 2 : 1.2
          });
          text(ctx, String(value), startX + i * cellW + cellW / 2, y + cellH / 2, { size: 16, weight: 700, align: "center", mono: true, color: current ? "#fff" : pal.ink });
          text(ctx, String(i), startX + i * cellW + cellW / 2, y + cellH + 14, { size: 10, color: pal.muted, align: "center", mono: true });
          const answer = step.answers[i];
          text(ctx, answer === null ? "·" : String(answer), startX + i * cellW + cellW / 2, y + cellH + 40, {
            size: 13, weight: 700, align: "center", mono: true, color: answer === null ? pal.muted : pal.ok
          });
        });
        text(ctx, "answer", startX, y + cellH + 40, { size: 10, color: pal.muted, align: "right" });

        const stackX = w - 150;
        text(ctx, "stack (indices, decreasing values)", stackX, y - 16, { size: 11, weight: 700, color: pal.muted });
        step.stack.forEach((item, position) => {
          const boxY = y + 56 + (step.stack.length - 1 - position) * 34;
          box(ctx, stackX, boxY, 108, 28, { fill: pal.panel, stroke: pal.brand2, radius: 6, lineWidth: 1.2 });
          text(ctx, `a[${item}] = ${values[item]}`, stackX + 54, boxY + 14, { size: 12, align: "center", mono: true, color: pal.ink });
        });
        if (!step.stack.length) text(ctx, "empty", stackX + 54, y + 70, { size: 11, align: "center", color: pal.muted, mono: true });
      }
    };
  })();

  /* ========================================================================
     Hashing
     ===================================================================== */

  (() => {
    const keys = ["ada", "bob", "cy", "dee", "eve", "fay"];
    const buckets = Array.from({ length: 5 }, () => []);
    const charSum = (word) => Array.from(word).reduce((total, letter) => total + letter.charCodeAt(0), 0);
    const steps = [];
    steps.push({ key: null, buckets: buckets.map((bucket) => [...bucket]), note: "Five buckets. The hash of a key is the sum of its character codes, modulo 5." });
    keys.forEach((key) => {
      const sum = charSum(key);
      const bucket = sum % 5;
      buckets[bucket].push(key);
      steps.push({
        key, sum, bucket, buckets: buckets.map((item) => [...item]),
        note: `<strong>${key}</strong>: ${Array.from(key).map((letter) => letter.charCodeAt(0)).join(" + ")} = ${sum}, and ${sum} mod 5 = ${bucket}. ${buckets[bucket].length > 1 ? "Collision: the chain in that bucket grows." : "Empty bucket, so the chain is length one."}`
      });
    });
    steps.push({
      key: "dee", lookup: true, bucket: 2, buckets: buckets.map((item) => [...item]),
      note: "Lookup <strong>dee</strong>: hash to bucket 2, then compare along the chain. Average cost is O(1 + load factor); a worst-case chain is O(n)."
    });

    LABS.hash = {
      title: "Hashing: one arithmetic step to a bucket",
      subtitle: "Insert six keys; watch collisions chain.",
      steps,
      draw(ctx, w, h, step, pal) {
        const bucketCount = 5;
        const gap = 16;
        const columnW = Math.min(112, (w - 60 - gap * (bucketCount - 1)) / bucketCount);
        const totalW = columnW * bucketCount + gap * (bucketCount - 1);
        const startX = (w - totalW) / 2;
        const top = 74;
        text(ctx, "buckets (hash mod 5)", startX, top - 18, { size: 11, weight: 700, color: pal.muted });
        for (let bucket = 0; bucket < bucketCount; bucket++) {
          const x = startX + bucket * (columnW + gap);
          const active = step.bucket === bucket;
          box(ctx, x, top, columnW, 40, {
            fill: active ? pal.brand : pal.panel,
            stroke: active ? pal.accent : pal.grid,
            radius: 8, lineWidth: active ? 2 : 1.2
          });
          text(ctx, String(bucket), x + columnW / 2, top + 20, { size: 14, weight: 700, align: "center", mono: true, color: active ? "#fff" : pal.ink });
          step.buckets[bucket].forEach((key, depth) => {
            const y = top + 54 + depth * 34;
            const isTarget = step.key === key && (step.lookup ? active : depth === step.buckets[bucket].length - 1);
            box(ctx, x + 8, y, columnW - 16, 28, {
              fill: isTarget ? (step.lookup ? pal.ok : pal.brand2) : pal.panel,
              stroke: isTarget ? "transparent" : pal.grid,
              radius: 6, lineWidth: 1
            });
            text(ctx, key, x + columnW / 2, y + 14, { size: 12, align: "center", mono: true, weight: 600, color: isTarget && step.lookup ? "#04120c" : pal.ink });
            if (depth > 0) {
              ctx.strokeStyle = pal.grid;
              ctx.beginPath();
              ctx.moveTo(x + columnW / 2, y - 6);
              ctx.lineTo(x + columnW / 2, y);
              ctx.stroke();
            }
          });
        }
        if (step.key) {
          const formulaY = h - 34;
          box(ctx, 30, formulaY - 20, w - 60, 40, { fill: pal.panel, stroke: pal.grid, radius: 10 });
          text(ctx, `h("${step.key}") = char sum ${step.sum === undefined ? "" : ""}${step.sum === undefined ? "mod 5" : `${step.sum} mod 5`} = ${step.bucket}`,
            w / 2, formulaY, { size: 13, color: pal.ink, align: "center", mono: true });
        }
      }
    };
  })();

  /* ========================================================================
     Union-Find
     ===================================================================== */

  (() => {
    const count = 8;
    let parent = Array.from({ length: count }, (_, i) => i);
    let size = new Array(count).fill(1);
    const steps = [];
    const snapshot = (note, highlight = []) => steps.push({ parent: [...parent], size: [...size], note, highlight });

    snapshot("Each node is its own tree. find(x) walks parent pointers to a root; union joins two roots.");

    const find = (x) => {
      while (parent[x] !== x) x = parent[x];
      return x;
    };
    const union = (a, b) => {
      const rootA = find(a);
      const rootB = find(b);
      if (rootA === rootB) return;
      if (size[rootA] < size[rootB]) { parent[rootA] = rootB; size[rootB] += size[rootA]; }
      else { parent[rootB] = rootA; size[rootA] += size[rootB]; }
    };

    union(0, 1);
    snapshot("<strong>union(0, 1):</strong> both are roots of size 1, so 1 attaches to 0. The tree is shallow on purpose.", [0, 1]);
    union(2, 3);
    snapshot("<strong>union(2, 3):</strong> a second independent component forms.", [2, 3]);
    union(1, 3);
    snapshot("<strong>union(1, 3):</strong> find walks 1 to 0 and 3 to 2, then the smaller tree hangs under the larger. Four nodes, one root.", [0, 2]);
    union(4, 5);
    snapshot("<strong>union(4, 5):</strong> another pair.", [4, 5]);

    const before = [...parent];
    let node = 3;
    const path = [];
    while (parent[node] !== node) { path.push(node); node = parent[node]; }
    path.forEach((item) => { parent[item] = node; });
    snapshot(`<strong>find(3):</strong> the path ${path.concat(node).join(" → ")} is flattened, so later finds jump straight to the root. ${before.length ? "" : ""}`, path);

    union(5, 6);
    snapshot("<strong>union(5, 6):</strong> 6 joins the component rooted at 4.", [5, 6]);
    union(4, 7);
    snapshot("<strong>union(4, 7):</strong> final forest. Two components: {0..3} and {4..7}. Nearly O(1) amortised per operation.", [4, 7]);

    LABS.dsu = {
      title: "Union-Find: near-constant connectivity",
      subtitle: "Union by size plus path compression.",
      steps,
      draw(ctx, w, h, step, pal) {
        const nodeY = 150;
        const gap = Math.min(96, (w - 80) / (count - 1));
        const startX = (w - gap * (count - 1)) / 2;
        const xOf = (i) => startX + i * gap;
        const rootOf = (i) => { let x = i; while (step.parent[x] !== x) x = step.parent[x]; return x; };
        const rootColors = {};
        const colorKeys = [pal.brand, pal.accent, pal.ok, pal.warn, pal.bad, pal.brand2];
        let colorIndex = 0;

        for (let i = 0; i < count; i++) {
          const root = rootOf(i);
          if (rootColors[root] === undefined) { rootColors[root] = colorKeys[colorIndex % colorKeys.length]; colorIndex++; }
          if (step.parent[i] !== i) {
            const x1 = xOf(i);
            const x2 = xOf(step.parent[i]);
            const midX = (x1 + x2) / 2;
            const lift = 34 + Math.abs(step.parent[i] - i) * 5;
            ctx.strokeStyle = rootColors[root];
            ctx.lineWidth = 1.6;
            ctx.beginPath();
            ctx.moveTo(x1, nodeY - 18);
            ctx.quadraticCurveTo(midX, nodeY - 18 - lift, x2, nodeY - 18);
            ctx.stroke();
            arrow(ctx, x2, nodeY - 18, x2 + (x2 > x1 ? 2 : -2), nodeY - 21, rootColors[root], 1.6);
          }
        }
        for (let i = 0; i < count; i++) {
          const isRoot = step.parent[i] === i;
          const highlight = step.highlight.includes(i);
          ctx.beginPath();
          ctx.arc(xOf(i), nodeY, 17, 0, Math.PI * 2);
          ctx.fillStyle = isRoot ? rootColors[i] : pal.panel;
          ctx.fill();
          ctx.lineWidth = highlight ? 3 : 1.5;
          ctx.strokeStyle = highlight ? pal.accent : rootColors[rootOf(i)];
          ctx.stroke();
          text(ctx, String(i), xOf(i), nodeY + 1, { size: 14, weight: 700, align: "center", mono: true, color: isRoot ? "#fff" : pal.ink });
          if (isRoot) text(ctx, `size ${step.size[i]}`, xOf(i), nodeY + 32, { size: 10, align: "center", color: pal.muted, mono: true });
        }
      }
    };
  })();
})();
