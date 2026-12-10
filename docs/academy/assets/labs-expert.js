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
    ctx.lineTo(x2 - 8 * Math.cos(angle - 0.42), y2 - 8 * Math.sin(angle - 0.42));
    ctx.lineTo(x2 - 8 * Math.cos(angle + 0.42), y2 - 8 * Math.sin(angle + 0.42));
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  };

  /* ========================================================================
     Max flow - augmenting paths
     ===================================================================== */

  (() => {
    const edges = [
      [0, 1, 3], [0, 2, 2], [1, 2, 1], [1, 3, 2], [2, 3, 3], [3, 4, 3]
    ];
    const flow = new Array(edges.length).fill(0);
    const steps = [];
    const snapshot = (path, pushed, note) => steps.push({
      flows: [...flow], path: path ? [...path] : [], pushed: pushed || 0, note
    });
    snapshot(null, 0, "Each edge has a capacity. Push flow along any path from s to t that still has spare capacity; repeat until none exists.");

    const push = (edgeIds, amount) => {
      edgeIds.forEach((id) => { flow[id] += amount; });
    };
    const findPath = () => {
      const parent = new Array(5).fill(-1);
      const parentEdge = new Array(5).fill(-1);
      const queue = [0];
      const seen = new Set([0]);
      for (let head = 0; head < queue.length; head++) {
        const node = queue[head];
        edges.forEach(([a, b, cap], id) => {
          if (a === node && !seen.has(b) && cap - flow[id] > 0) { seen.add(b); parent[b] = node; parentEdge[b] = id; queue.push(b); }
          if (b === node && !seen.has(a) && flow[id] > 0) { seen.add(a); parent[a] = node; parentEdge[a] = id; queue.push(a); }
        });
      }
      if (!seen.has(4)) return null;
      const path = [];
      let node = 4;
      while (node !== 0) { path.unshift(parentEdge[node]); node = parent[node]; }
      return path;
    };

    const first = findPath();
    snapshot(first, 0, "An augmenting path exists: s → 1 → 3 → t. Its bottleneck is the smallest spare capacity, 2.");
    push(first, 2);
    snapshot(first, 2, "Push 2 units. Residual capacity on those edges drops; the reverse edges now carry 2 units, so the flow can be undone later.");

    const second = findPath();
    snapshot(second, 0, "Another augmenting path: s → 2 → 3 → t, with bottleneck 1.");
    push(second, 1);
    snapshot(second, 1, "Push 1 unit. Total flow is 3, and the t-side cut has capacity 2 + 1 = 3.");

    const third = findPath();
    snapshot(third, 0, third === null
      ? "No augmenting path remains. By the max-flow min-cut theorem, the flow of 3 is optimal, and the cut proves it."
      : "A residual path still exists.");

    const positions = [[0.07, 0.5], [0.33, 0.18], [0.33, 0.82], [0.65, 0.5], [0.92, 0.5]];

    LABS.augment = {
      title: "Max flow: push until the residual graph is dry",
      subtitle: "Four augmenting paths, one cut certificate.",
      steps,
      draw(ctx, w, h, step, pal) {
        const points = positions.map(([x, y]) => [40 + x * (w - 80), 36 + y * (h - 110)]);
        edges.forEach(([a, b, cap], id) => {
          const [x1, y1] = points[a];
          const [x2, y2] = points[b];
          const onPath = step.path.includes(id);
          const used = step.flows[id] > 0;
          const dx = x2 - x1;
          const dy = y2 - y1;
          const length = Math.hypot(dx, dy) || 1;
          const ux = dx / length;
          const uy = dy / length;
          ctx.strokeStyle = onPath ? pal.accent : used ? pal.brand2 : pal.grid;
          ctx.lineWidth = onPath ? 3 : used ? 2.2 : 1.3;
          ctx.beginPath();
          ctx.moveTo(x1 + ux * 20, y1 + uy * 20);
          ctx.lineTo(x2 - ux * 20, y2 - uy * 20);
          ctx.stroke();
          arrow(ctx, x2 - ux * 34, y2 - uy * 34, x2 - ux * 22, y2 - uy * 22, onPath ? pal.accent : used ? pal.brand2 : pal.grid, onPath ? 2.5 : 1.6);
          const mx = (x1 + x2) / 2;
          const my = (y1 + y2) / 2;
          text(ctx, `${step.flows[id]}/${cap}`, mx + (a === 0 ? 8 : 0), my - 10, {
            size: 11, weight: 700, align: "center", mono: true,
            color: onPath ? pal.accent : used ? pal.brand2 : pal.muted
          });
        });
        ["s", "1", "2", "3", "t"].forEach((label, i) => {
          const [x, y] = points[i];
          ctx.beginPath();
          ctx.arc(x, y, 18, 0, Math.PI * 2);
          ctx.fillStyle = i === 0 ? pal.brand : i === 4 ? pal.accent : pal.panel;
          ctx.fill();
          ctx.strokeStyle = pal.brand2;
          ctx.lineWidth = 1.8;
          ctx.stroke();
          text(ctx, label, x, y + 1, { size: 13, weight: 700, align: "center", mono: true, color: i === 0 || i === 4 ? "#fff" : pal.ink });
        });
        const totalFlow = step.flows.reduce((total, value, id) => edges[id][1] === 4 ? total + value : total, 0);
        box(ctx, w - 180, h - 44, 150, 30, { fill: pal.panel, stroke: pal.grid, radius: 8 });
        text(ctx, `flow = ${totalFlow}`, w - 105, h - 29, { size: 13, weight: 700, align: "center", mono: true, color: pal.ok });
      }
    };
  })();

  /* ========================================================================
     Centroid decomposition
     ===================================================================== */

  (() => {
    const edges = [[0, 1], [1, 2], [1, 3], [2, 4], [2, 5], [3, 6], [6, 7], [6, 8], [8, 9]];
    const nodeCount = 10;
    const adjacency = Array.from({ length: nodeCount }, () => []);
    edges.forEach(([a, b]) => { adjacency[a].push(b); adjacency[b].push(a); });
    const positions = [[10, 50], [28, 50], [44, 26], [44, 74], [60, 12], [60, 38], [62, 74], [78, 60], [80, 88], [94, 96]];

    const components = (removed) => {
      const seen = new Set(removed);
      const groups = [];
      for (let node = 0; node < nodeCount; node++) {
        if (seen.has(node)) continue;
        const group = [];
        const queue = [node];
        seen.add(node);
        while (queue.length) {
          const current = queue.pop();
          group.push(current);
          adjacency[current].forEach((next) => { if (!seen.has(next)) { seen.add(next); queue.push(next); } });
        }
        groups.push(group);
      }
      return groups;
    };

    const steps = [];
    const removed = [];
    const push = (centroid, note) => steps.push({
      removed: [...removed],
      centroid,
      groups: components(centroid === null ? removed : [...removed, centroid]).map((group) => [...group]),
      note
    });

    push(null, "A centroid is a node whose removal leaves components of size at most n/2. It always exists, and recursing on each component gives O(log n) levels.");

    const firstGroups = components([]);
    const firstCentroid = 1;
    push(firstCentroid, `For the whole tree (n = 10), node 1 leaves components of size 1, 3 and 5. The largest is 5 = n/2, so 1 is a centroid.`);

    removed.push(firstCentroid);
    push(null, "Remove the centroid. Each remaining component is independent, so solve each one separately - the same problem, at most half the size.");

    removed.push(6);
    push(6, "In the component {3, 6, 7, 8, 9} (size 5), node 6 leaves pieces of size 1, 1 and 2: another centroid.");

    removed.push(8);
    push(8, "In {8, 9}, node 8 is the centroid. The decomposition tree is complete.");

    push(null, "Every node is removed exactly once and each level at most halves the component: O(n log n) total work, the backbone of centroid-based tree algorithms.");

    LABS.centroid = {
      title: "Centroid decomposition: split a tree in half",
      subtitle: "Find the balance point, remove it, recurse.",
      steps,
      draw(ctx, w, h, step, pal) {
        const points = positions.map(([x, y]) => [30 + x * (w - 60) / 100, 30 + y * (h - 120) / 100]);
        const groupColors = [pal.brand, pal.accent, pal.ok, pal.warn, pal.bad, pal.brand2];
        const groupOf = {};
        step.groups.forEach((group, index) => group.forEach((node) => { groupOf[node] = index; }));
        edges.forEach(([a, b]) => {
          const [x1, y1] = points[a];
          const [x2, y2] = points[b];
          const dead = step.removed.includes(a) || step.removed.includes(b);
          ctx.strokeStyle = dead ? pal.grid : pal.brand2;
          ctx.globalAlpha = dead ? 0.5 : 1;
          ctx.lineWidth = dead ? 1 : 1.6;
          ctx.beginPath();
          ctx.moveTo(x1, y1);
          ctx.lineTo(x2, y2);
          ctx.stroke();
          ctx.globalAlpha = 1;
        });
        for (let node = 0; node < nodeCount; node++) {
          const [x, y] = points[node];
          const isRemoved = step.removed.includes(node);
          const isCentroid = step.centroid === node;
          const color = groupOf[node] !== undefined ? groupColors[groupOf[node] % groupColors.length] : pal.grid;
          ctx.beginPath();
          ctx.arc(x, y, 15, 0, Math.PI * 2);
          ctx.fillStyle = isRemoved ? pal.panel : isCentroid ? pal.accent : pal.panel;
          ctx.fill();
          ctx.strokeStyle = isCentroid ? pal.accent2 : color;
          ctx.lineWidth = isCentroid ? 3 : 1.6;
          ctx.stroke();
          text(ctx, String(node), x, y + 1, { size: 11, weight: 700, align: "center", mono: true, color: isCentroid ? "#04121a" : isRemoved ? pal.muted : pal.ink });
          if (isRemoved) {
            ctx.strokeStyle = pal.bad;
            ctx.lineWidth = 1.4;
            ctx.beginPath();
            ctx.moveTo(x - 9, y - 9);
            ctx.lineTo(x + 9, y + 9);
            ctx.moveTo(x + 9, y - 9);
            ctx.lineTo(x - 9, y + 9);
            ctx.stroke();
          }
        }
        const legendY = h - 22;
        step.groups.forEach((group, index) => {
          const x = 24 + index * 92;
          ctx.fillStyle = groupColors[index % groupColors.length];
          ctx.beginPath();
          ctx.arc(x, legendY, 4, 0, Math.PI * 2);
          ctx.fill();
          text(ctx, `size ${group.length}`, x + 10, legendY, { size: 10.5, color: pal.muted, mono: true });
        });
      }
    };
  })();

  /* ========================================================================
     Tarjan Strongly Connected Components (dfn, lowlink, stack)
     ===================================================================== */

  (() => {
    const positions = [
      [0.10, 0.30], [0.28, 0.14], [0.28, 0.62],
      [0.52, 0.30], [0.76, 0.14], [0.76, 0.62]
    ];
    const edges = [
      [0, 1], [1, 2], [2, 0],
      [1, 3], [3, 4], [4, 5], [5, 3]
    ];
    const steps = [
      {
        dfn: [-1, -1, -1, -1, -1, -1],
        low: [-1, -1, -1, -1, -1, -1],
        stack: [],
        scc: [-1, -1, -1, -1, -1, -1],
        active: null,
        note: "<strong>Two cycles connected by a bridge edge 1 → 3.</strong> Tarjan's DFS assigns each vertex a discovery time <code>dfn[u]</code> and computes <code>low[u]</code>: the smallest <code>dfn</code> reachable via tree edges plus at most one back/cross edge to a vertex still on the active stack."
      },
      {
        dfn: [0, 1, 2, -1, -1, -1],
        low: [0, 1, 0, -1, -1, -1],
        stack: [0, 1, 2],
        scc: [-1, -1, -1, -1, -1, -1],
        active: 2,
        note: "<strong>Back edge 2 → 0 closes the first cycle:</strong> <code>dfn = [0, 1, 2]</code>, and vertex 2 sees on-stack ancestor 0, so <code>low[2] = min(2, dfn[0]) = 0</code>."
      },
      {
        dfn: [0, 1, 2, 3, 4, 5],
        low: [0, 1, 0, 3, 4, 3],
        stack: [0, 1, 2, 3, 4, 5],
        scc: [-1, -1, -1, -1, -1, -1],
        active: 5,
        note: "<strong>Traverse 1 → 3 → 4 → 5 and back edge 5 → 3:</strong> vertex 5 updates <code>low[5] = min(5, dfn[3]) = 3</code>. During unwind, <code>low[4]</code> and <code>low[3]</code> pull down to 3."
      },
      {
        dfn: [0, 1, 2, 3, 4, 5],
        low: [0, 1, 0, 3, 3, 3],
        stack: [0, 1, 2],
        scc: [-1, -1, -1, 0, 0, 0],
        active: 3,
        note: "<strong>SCC root at vertex 3 (<code>low[3] == dfn[3] == 3</code>):</strong> pop stack down to 3 → component <code>{3, 4, 5}</code> is sealed and removed from the stack so cross edges cannot leak into it."
      },
      {
        dfn: [0, 1, 2, 3, 4, 5],
        low: [0, 0, 0, 3, 3, 3],
        stack: [],
        scc: [1, 1, 1, 0, 0, 0],
        active: 0,
        note: "<strong>Unwind to 1 and 0:</strong> <code>low[1]</code> pulls down to 0 via child 2; at vertex 0, <code>low[0] == dfn[0] == 0</code> pops <code>{2, 1, 0}</code> as the second SCC. Condensation DAG is <code>SCC₁ → SCC₀</code>."
      }
    ];

    LABS.tarjan = {
      title: "Tarjan SCC: discovery times, low-links, and stack invariants",
      subtitle: "u is the root of an SCC iff low[u] == dfn[u] on DFS exit.",
      steps,
      draw(ctx, w, h, step, pal) {
        const pts = positions.map(([x, y]) => [44 + x * (w - 220), 42 + y * (h - 110)]);
        edges.forEach(([a, b]) => {
          const [x1, y1] = pts[a];
          const [x2, y2] = pts[b];
          const dx = x2 - x1;
          const dy = y2 - y1;
          const len = Math.hypot(dx, dy) || 1;
          const ux = dx / len;
          const uy = dy / len;
          const isBack = (a === 2 && b === 0) || (a === 5 && b === 3);
          const color = isBack ? pal.warn : pal.brand2;
          arrow(ctx, x1 + ux * 20, y1 + uy * 20, x2 - ux * 20, y2 - uy * 20, color, isBack ? 2 : 1.5);
        });
        pts.forEach(([x, y], i) => {
          const inScc = step.scc[i] !== -1;
          const sccColor = step.scc[i] === 0 ? pal.ok : pal.accent;
          const isActive = step.active === i;
          ctx.beginPath();
          ctx.arc(x, y, 18, 0, Math.PI * 2);
          ctx.fillStyle = isActive ? pal.accent : inScc ? sccColor : pal.panel;
          ctx.fill();
          ctx.strokeStyle = isActive ? pal.accent2 : inScc ? sccColor : pal.brand2;
          ctx.lineWidth = isActive ? 3 : 1.8;
          ctx.stroke();
          text(ctx, String(i), x, y + 1, { size: 12, weight: 700, align: "center", mono: true, color: (isActive || inScc) ? "#04121a" : pal.ink });
          const label = step.dfn[i] === -1 ? "unvisited" : `${step.dfn[i]}/${step.low[i]}`;
          text(ctx, label, x, y + 30, { size: 10.5, weight: 600, align: "center", mono: true, color: pal.muted });
        });
        const stackX = w - 150;
        box(ctx, stackX, 28, 126, h - 56, { fill: pal.panel, stroke: pal.grid, radius: 10 });
        text(ctx, "active stack", stackX + 63, 46, { size: 11, weight: 700, align: "center", color: pal.muted });
        step.stack.forEach((node, idx) => {
          const by = 66 + idx * 30;
          box(ctx, stackX + 16, by, 94, 24, { fill: pal.brand, radius: 6 });
          text(ctx, `v${node} (${step.dfn[node]}/${step.low[node]})`, stackX + 63, by + 12, { size: 11, weight: 700, align: "center", mono: true, color: "#fff" });
        });
      }
    };
  })();

  /* ========================================================================
     Convex Hull Trick (lower envelope of lines y = m*x + b)
     ===================================================================== */

  (() => {
    const lines = [
      { m: 4, b: 1, label: "L₀: 4x + 1", color: "brand2" },
      { m: 2, b: 5, label: "L₁: 2x + 5", color: "accent" },
      { m: 1, b: 9, label: "L₂: x + 9", color: "warn" },
      { m: 0.4, b: 9.4, label: "L₃: 0.4x + 9.4", color: "ok" }
    ];
    const steps = [
      {
        hull: [0],
        tested: 0,
        queryX: null,
        note: "<strong>Start with L₀(x) = 4x + 1.</strong> Lines arrive sorted by decreasing slope <code>m</code>. We maintain the lower envelope (minimum y for every x ≥ 0)."
      },
      {
        hull: [0, 1],
        tested: 1,
        queryX: null,
        note: "<strong>Insert L₁(x) = 2x + 5:</strong> intersection with L₀ is at <code>x = (5 - 1)/(4 - 2) = 2.0</code>. L₀ wins on <code>[0, 2]</code>, L₁ wins for <code>x > 2</code>."
      },
      {
        hull: [0, 1, 2],
        tested: 2,
        queryX: null,
        note: "<strong>Tentatively push L₂(x) = x + 9:</strong> L₁ and L₂ intersect at <code>x = (9 - 5)/(2 - 1) = 4.0 > 2.0</code>, so L₁ stays active on <code>[2, 4]</code>."
      },
      {
        hull: [0, 1, 3],
        tested: 3,
        queryX: null,
        note: "<strong>Insert L₃(x) = 0.4x + 9.4:</strong> L₁ and L₃ intersect at <code>x = (9.4 - 5)/(2 - 0.4) = 2.75 ≤ 4.0</code>! L₂ is completely dominated above the envelope and is popped before L₃ is pushed."
      },
      {
        hull: [0, 1, 3],
        tested: 3,
        queryX: 3.5,
        note: "<strong>Query at x = 3.5:</strong> binary-search or advance pointer across active intervals <code>[0, 2.0]</code>, <code>[2.0, 2.75]</code>, <code>[2.75, ∞)</code> → L₃ gives the minimum <code>0.4(3.5) + 9.4 = 10.8</code> in O(1) amortized."
      }
    ];

    LABS.cht = {
      title: "Convex Hull Trick: lower envelope of linear transitions",
      subtitle: "Pop dominated lines when intersect(L_{k-1}, L_new) <= intersect(L_{k-2}, L_{k-1}).",
      steps,
      draw(ctx, w, h, step, pal) {
        const left = 54;
        const right = w - 210;
        const top = 26;
        const bottom = h - 36;
        const pw = right - left;
        const ph = bottom - top;
        const xMax = 8;
        const yMax = 24;
        const sx = (x) => left + (x / xMax) * pw;
        const sy = (y) => bottom - (y / yMax) * ph;

        box(ctx, left, top, pw, ph, { fill: pal.panel, stroke: pal.grid, radius: 10 });
        for (let gx = 0; gx <= xMax; gx += 2) {
          text(ctx, String(gx), sx(gx), bottom + 14, { size: 10, align: "center", mono: true, color: pal.muted });
        }

        lines.forEach((ln, idx) => {
          if (idx > step.tested) return;
          const active = step.hull.includes(idx);
          ctx.save();
          ctx.strokeStyle = pal[ln.color];
          ctx.globalAlpha = active ? 0.95 : 0.25;
          ctx.lineWidth = active ? 2.2 : 1.2;
          if (!active) ctx.setLineDash([4, 4]);
          ctx.beginPath();
          ctx.moveTo(sx(0), sy(ln.b));
          const xEnd = Math.min(xMax, (yMax - ln.b) / Math.max(0.01, ln.m));
          ctx.lineTo(sx(xEnd), sy(ln.m * xEnd + ln.b));
          ctx.stroke();
          ctx.restore();
        });

        ctx.save();
        ctx.strokeStyle = pal.ink;
        ctx.lineWidth = 3.2;
        ctx.beginPath();
        for (let px = 0; px <= 160; px++) {
          const x = (px / 160) * xMax;
          let bestY = Infinity;
          step.hull.forEach((idx) => {
            const ln = lines[idx];
            bestY = Math.min(bestY, ln.m * x + ln.b);
          });
          if (px === 0) ctx.moveTo(sx(x), sy(bestY));
          else ctx.lineTo(sx(x), sy(bestY));
        }
        ctx.stroke();
        ctx.restore();

        if (step.queryX !== null) {
          const qx = step.queryX;
          let bestY = Infinity;
          step.hull.forEach((idx) => {
            const ln = lines[idx];
            bestY = Math.min(bestY, ln.m * qx + ln.b);
          });
          ctx.strokeStyle = pal.accent;
          ctx.lineWidth = 1.6;
          ctx.beginPath();
          ctx.moveTo(sx(qx), top);
          ctx.lineTo(sx(qx), bottom);
          ctx.stroke();
          ctx.fillStyle = pal.accent;
          ctx.beginPath();
          ctx.arc(sx(qx), sy(bestY), 6, 0, Math.PI * 2);
          ctx.fill();
        }

        const legX = right + 18;
        box(ctx, legX, top, 174, ph, { fill: pal.panel, stroke: pal.grid, radius: 10 });
        text(ctx, "envelope deque", legX + 87, top + 18, { size: 11, weight: 700, align: "center", color: pal.muted });
        lines.forEach((ln, idx) => {
          const by = top + 36 + idx * 34;
          const active = step.hull.includes(idx);
          box(ctx, legX + 12, by, 150, 26, {
            fill: active ? pal.brand : "transparent",
            stroke: pal[ln.color],
            radius: 6
          });
          text(ctx, ln.label, legX + 87, by + 13, {
            size: 11, weight: 600, align: "center", mono: true,
            color: active ? "#fff" : pal.muted
          });
        });
      }
    };
  })();

  /* ========================================================================
     Monotone Chain Convex Hull (2D orientation & stack)
     ===================================================================== */

  (() => {
    const pts = [
      [1, 2], [2, 5], [3, 3], [4, 1], [5, 4], [6, 6], [7, 2], [8, 4]
    ];
    const steps = [
      {
        lower: [0, 1],
        upper: [],
        probe: [0, 1, 2],
        turn: "right (CW)",
        note: "<strong>Sort points by (x, y).</strong> Build the lower hull left-to-right: start with <code>p₀(1,2) → p₁(2,5)</code>, then test <code>p₂(3,3)</code>. Cross product <code>cross(p₀, p₁, p₂) < 0</code> is a clockwise turn, so <code>p₁</code> is interior and gets popped."
      },
      {
        lower: [0, 3],
        upper: [],
        probe: [0, 2, 3],
        turn: "right (CW)",
        note: "<strong>Test p₃(4,1):</strong> <code>p₀(1,2) → p₂(3,3) → p₃(4,1)</code> also turns clockwise, popping <code>p₂</code>. Now the lower chain sits at the true bottom edge <code>p₀ → p₃</code>."
      },
      {
        lower: [0, 3, 6, 7],
        upper: [],
        probe: [3, 6, 7],
        turn: "left (CCW)",
        note: "<strong>Finish lower hull:</strong> <code>p₄(5,4)</code> and <code>p₅(6,6)</code> are popped when <code>p₆(7,2)</code> arrives; then <code>p₇(8,4)</code> makes a strict counter-clockwise turn (<code>cross > 0</code>), locking in lower hull <code>[p₀, p₃, p₆, p₇]</code>."
      },
      {
        lower: [0, 3, 6, 7],
        upper: [7, 5, 1, 0],
        probe: null,
        turn: "CCW hull closed",
        note: "<strong>Upper hull right-to-left:</strong> sweeping <code>p₇ → p₀</code> pops <code>p₄, p₂</code> and retains <code>[p₇, p₅, p₁, p₀]</code>. Concatenating gives the exact counter-clockwise boundary in O(n log n)."
      }
    ];

    LABS.hull = {
      title: "Andrew's Monotone Chain: 2D Convex Hull via Cross Products",
      subtitle: "Maintain counter-clockwise turns (cross(H[k-2], H[k-1], P) > 0) on lower and upper chains.",
      steps,
      draw(ctx, w, h, step, pal) {
        const left = 48;
        const right = w - 48;
        const top = 28;
        const bottom = h - 36;
        const sx = (x) => left + ((x - 0.5) / 8.5) * (right - left);
        const sy = (y) => bottom - ((y - 0.3) / 6.5) * (bottom - top);

        box(ctx, left, top, right - left, bottom - top, { fill: pal.panel, stroke: pal.grid, radius: 10 });

        if (step.lower.length > 1) {
          ctx.strokeStyle = pal.accent;
          ctx.lineWidth = 2.6;
          ctx.beginPath();
          step.lower.forEach((idx, i) => {
            const [x, y] = pts[idx];
            if (i === 0) ctx.moveTo(sx(x), sy(y));
            else ctx.lineTo(sx(x), sy(y));
          });
          ctx.stroke();
        }

        if (step.upper.length > 1) {
          ctx.strokeStyle = pal.ok;
          ctx.lineWidth = 2.6;
          ctx.beginPath();
          step.upper.forEach((idx, i) => {
            const [x, y] = pts[idx];
            if (i === 0) ctx.moveTo(sx(x), sy(y));
            else ctx.lineTo(sx(x), sy(y));
          });
          ctx.stroke();
        }

        if (step.probe) {
          ctx.save();
          ctx.strokeStyle = pal.warn;
          ctx.setLineDash([5, 4]);
          ctx.lineWidth = 2;
          ctx.beginPath();
          step.probe.forEach((idx, i) => {
            const [x, y] = pts[idx];
            if (i === 0) ctx.moveTo(sx(x), sy(y));
            else ctx.lineTo(sx(x), sy(y));
          });
          ctx.stroke();
          ctx.restore();
        }

        pts.forEach(([x, y], idx) => {
          const onHull = step.lower.includes(idx) || step.upper.includes(idx);
          ctx.beginPath();
          ctx.arc(sx(x), sy(y), onHull ? 7 : 5, 0, Math.PI * 2);
          ctx.fillStyle = onHull ? pal.accent : pal.brand2;
          ctx.fill();
          text(ctx, `p${idx}(${x},${y})`, sx(x), sy(y) - 13, { size: 10.5, weight: 600, align: "center", mono: true, color: onHull ? pal.ink : pal.muted });
        });

        box(ctx, w - 210, top + 10, 150, 28, { fill: pal.bg, stroke: pal.grid, radius: 6 });
        text(ctx, step.turn, w - 135, top + 24, { size: 11.5, weight: 700, align: "center", mono: true, color: pal.warn });
      }
    };
  })();
})();
