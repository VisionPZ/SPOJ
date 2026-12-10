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
     BFS wavefront on a grid
     ===================================================================== */

  (() => {
    const grid = [
      "S........",
      ".#.#.###.",
      ".#.#.....",
      ".#.###.#.",
      ".#.....#.",
      ".####..#.",
      "........E"
    ];
    const rows = grid.length;
    const cols = grid[0].length;
    const distance = Array.from({ length: rows }, () => new Array(cols).fill(-1));
    const queue = [[0, 0]];
    distance[0][0] = 0;
    for (let head = 0; head < queue.length; head++) {
      const [r, c] = queue[head];
      [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(([dr, dc]) => {
        const nr = r + dr;
        const nc = c + dc;
        if (nr < 0 || nc < 0 || nr >= rows || nc >= cols) return;
        if (grid[nr][nc] === "#" || distance[nr][nc] !== -1) return;
        distance[nr][nc] = distance[r][c] + 1;
        queue.push([nr, nc]);
      });
    }
    const maxDistance = Math.max(...distance.flat());
    const layers = [];
    for (let d = 0; d <= maxDistance; d++) layers.push(queue.filter(([r, c]) => distance[r][c] === d));

    const steps = [{ layer: -1, note: "BFS from S. A queue holds the frontier; every neighbour is one step farther than its parent." }];
    layers.forEach((cells, layer) => {
      steps.push({
        layer,
        note: `<strong>Layer ${layer}.</strong> ${cells.length} cell${cells.length === 1 ? "" : "s"} at distance ${layer}. Every edge from the frontier reaches only unvisited neighbours, so the first time a cell is seen is the shortest path.`
      });
    });
    steps.push({ layer: maxDistance, done: true, note: `The wavefront reached every open cell; the far corner E sits at distance ${distance[rows - 1][cols - 1]}. Each cell is processed once: O(rows × cols).` });

    LABS.bfs = {
      title: "BFS: the shortest-path wavefront",
      subtitle: "Unweighted grid, one layer at a time.",
      steps,
      draw(ctx, w, h, step, pal) {
        const cell = Math.min((w - 80) / cols, (h - 120) / rows);
        const startX = (w - cell * cols) / 2;
        const startY = 42;
        for (let r = 0; r < rows; r++) {
          for (let c = 0; c < cols; c++) {
            const x = startX + c * cell;
            const y = startY + r * cell;
            const wall = grid[r][c] === "#";
            const d = distance[r][c];
            const visible = d !== -1 && (step.layer < 0 || d <= step.layer);
            const current = d === step.layer;
            if (wall) {
              box(ctx, x + 1.5, y + 1.5, cell - 3, cell - 3, { fill: pal.panel, stroke: pal.grid, radius: 5, lineWidth: 1 });
            } else if (visible) {
              ctx.globalAlpha = current ? 0.95 : 0.34 + 0.4 * (d / Math.max(1, maxDistance));
              box(ctx, x + 1.5, y + 1.5, cell - 3, cell - 3, {
                fill: current ? pal.accent : pal.brand,
                stroke: current ? pal.accent2 : "transparent",
                radius: 5, lineWidth: 2
              });
              ctx.globalAlpha = 1;
              text(ctx, String(d), x + cell / 2, y + cell / 2, { size: Math.min(12, cell * 0.36), weight: 700, align: "center", mono: true, color: current ? "#04121a" : pal.ink });
            } else {
              box(ctx, x + 1.5, y + 1.5, cell - 3, cell - 3, { stroke: pal.grid, radius: 5, lineWidth: 1 });
            }
          }
        }
        text(ctx, "S", startX + cell / 2, startY + cell / 2, { size: 12, weight: 800, align: "center", color: pal.ok });
        text(ctx, "E", startX + cell * (cols - 0.5), startY + cell * (rows - 0.5), { size: 12, weight: 800, align: "center", color: pal.warn });

        const queueY = startY + cell * rows + 26;
        text(ctx, "queue (frontier):", 30, queueY, { size: 11, weight: 700, color: pal.muted });
        const frontier = step.layer >= 0 ? layers[Math.min(step.layer, layers.length - 1)] : [];
        frontier.slice(0, Math.floor((w - 220) / 34)).forEach(([r, c], i) => {
          box(ctx, 130 + i * 34, queueY - 11, 30, 22, { fill: pal.brand, radius: 5 });
          text(ctx, `${r},${c}`, 145 + i * 34, queueY, { size: 9.5, align: "center", mono: true, weight: 600, color: "#fff" });
        });
        if (frontier.length > Math.floor((w - 220) / 34)) text(ctx, "…", 130 + Math.floor((w - 220) / 34) * 34 + 14, queueY, { size: 12, color: pal.muted });
      }
    };
  })();

  /* ========================================================================
     Dijkstra
     ===================================================================== */

  (() => {
    const nodeCount = 6;
    const positions = [[0.08, 0.52], [0.3, 0.18], [0.3, 0.84], [0.55, 0.52], [0.78, 0.16], [0.78, 0.8]];
    const edges = [[0, 1, 4], [0, 2, 1], [2, 1, 2], [1, 3, 5], [2, 3, 8], [3, 4, 2], [4, 5, 3], [1, 5, 11], [2, 5, 12]];
    const adjacency = Array.from({ length: nodeCount }, () => []);
    edges.forEach(([a, b, weight], id) => {
      adjacency[a].push([b, weight, id]);
      adjacency[b].push([a, weight, id]);
    });

    const steps = [];
    const dist = new Array(nodeCount).fill(Infinity);
    const done = new Set();
    const treeEdges = new Set();
    dist[0] = 0;
    const snapshot = (current, relaxed, note) => steps.push({
      dist: [...dist], done: [...done], treeEdges: [...treeEdges], current, relaxed, note
    });
    snapshot(null, [], "Source 0 has distance 0; every other node starts at infinity. The priority queue always gives back the closest unfinished node.");

    while (done.size < nodeCount) {
      let current = -1;
      for (let i = 0; i < nodeCount; i++) if (!done.has(i) && (current === -1 || dist[i] < dist[current])) current = i;
      if (current === -1 || dist[current] === Infinity) break;
      done.add(current);
      const relaxed = [];
      adjacency[current].forEach(([next, weight, id]) => {
        if (dist[current] + weight < dist[next]) {
          dist[next] = dist[current] + weight;
          treeEdges.add(id);
          relaxed.push(next);
        }
      });
      snapshot(current, relaxed,
        `<strong>Take ${current} (distance ${dist[current]}).</strong> ${relaxed.length
          ? `Relax its edges and improve ${relaxed.map((item) => `node ${item}`).join(", ")}.`
          : "No neighbour improves, so the distances stay."} Once a node is taken, its distance is final.`);
    }
    steps.push({ dist: [...dist], done: [...done], treeEdges: [...treeEdges], current: null, relaxed: [], note: "All reachable nodes settled. Distances: " + dist.map((d, i) => `${i}:${d}`).join("  ") + "." });

    LABS.dijkstra = {
      title: "Dijkstra: settle the closest, then relax",
      subtitle: "Weighted graph, non-negative edges, source 0.",
      steps,
      draw(ctx, w, h, step, pal) {
        const scale = (point) => [40 + point[0] * (w - 80), 40 + point[1] * (h - 120)];
        const points = positions.map(scale);
        edges.forEach(([a, b, weight], id) => {
          const [x1, y1] = points[a];
          const [x2, y2] = points[b];
          const relaxed = step.relaxed.some((node) => node === a || node === b);
          const inTree = step.treeEdges.includes(id);
          ctx.strokeStyle = inTree ? pal.accent : relaxed ? pal.brand2 : pal.grid;
          ctx.lineWidth = inTree ? 2.5 : relaxed ? 2 : 1.3;
          ctx.beginPath();
          ctx.moveTo(x1, y1);
          ctx.lineTo(x2, y2);
          ctx.stroke();
          text(ctx, String(weight), (x1 + x2) / 2, (y1 + y2) / 2 - 6, {
            size: 10, color: inTree ? pal.accent : pal.muted, align: "center", mono: true, weight: 700
          });
        });
        for (let i = 0; i < nodeCount; i++) {
          const [x, y] = points[i];
          const settled = step.done.includes(i);
          const current = step.current === i;
          ctx.beginPath();
          ctx.arc(x, y, 18, 0, Math.PI * 2);
          ctx.fillStyle = current ? pal.accent : settled ? pal.brand : pal.panel;
          ctx.fill();
          ctx.strokeStyle = current ? pal.accent2 : settled ? pal.brand2 : pal.grid;
          ctx.lineWidth = current ? 3 : 1.5;
          ctx.stroke();
          text(ctx, String(i), x, y + 1, { size: 13, weight: 700, align: "center", mono: true, color: current ? "#04121a" : settled ? "#fff" : pal.ink });
          const d = step.dist[i];
          text(ctx, d === Infinity ? "∞" : String(d), x, y + 33, { size: 12, weight: 700, align: "center", mono: true, color: settled ? pal.ok : pal.muted });
        }

        const pqY = h - 26;
        text(ctx, "priority queue:", 30, pqY, { size: 11, weight: 700, color: pal.muted });
        const pending = Array.from({ length: nodeCount }, (_, i) => i)
          .filter((i) => !step.done.includes(i) && step.dist[i] !== Infinity)
          .sort((a, b) => step.dist[a] - step.dist[b]);
        pending.forEach((node, i) => {
          box(ctx, 140 + i * 62, pqY - 12, 54, 24, { fill: pal.panel, stroke: pal.grid, radius: 6 });
          text(ctx, `${node}: ${step.dist[node]}`, 167 + i * 62, pqY, { size: 11, align: "center", mono: true, color: pal.ink });
        });
      }
    };
  })();

  /* ========================================================================
     Longest increasing subsequence (O(n^2) DP)
     ===================================================================== */

  (() => {
    const values = [10, 9, 2, 5, 3, 7, 101, 18];
    const dp = new Array(values.length).fill(1);
    const steps = [];
    const snapshot = (index, bestFrom, note) => steps.push({ index, bestFrom, dp: [...dp], note });
    snapshot(-1, -1, "dp[i] is the length of the longest increasing subsequence that ends exactly at i. Every index starts at 1: the element alone.");
    for (let i = 0; i < values.length; i++) {
      let best = 0;
      let bestFrom = -1;
      for (let j = 0; j < i; j++) {
        if (values[j] < values[i] && dp[j] > best) { best = dp[j]; bestFrom = j; }
      }
      dp[i] = best + 1;
      snapshot(i, bestFrom,
        `<strong>i = ${i} (value ${values[i]}).</strong> ${bestFrom === -1
          ? "No smaller element to the left, so the best subsequence ending here is just this element."
          : `The best predecessor is j = ${bestFrom} (value ${values[bestFrom]}, dp ${best}), so dp[${i}] = ${dp[i]}.`}`);
    }
    const bestLength = Math.max(...dp);
    snapshot(-1, -1, `Answer: ${bestLength}. The table has one entry per index and each entry scans the ones before it: O(n²). A patience/piles variant does the same in O(n log n).`);

    LABS.lis = {
      title: "LIS: a state per ending index",
      subtitle: "dp[i] = best increasing subsequence ending at i.",
      steps,
      draw(ctx, w, h, step, pal) {
        const n = values.length;
        const cellW = Math.min(58, (w - 60) / n);
        const startX = (w - cellW * n) / 2;
        const y = 96;
        const cellH = 50;
        text(ctx, "array", startX, y - 16, { size: 11, weight: 700, color: pal.muted });
        values.forEach((value, i) => {
          const current = i === step.index;
          const predecessor = i === step.bestFrom;
          box(ctx, startX + i * cellW + 2, y, cellW - 4, cellH, {
            fill: current ? pal.brand : predecessor ? pal.panel : "transparent",
            stroke: current ? pal.accent : predecessor ? pal.brand2 : pal.grid,
            radius: 8, lineWidth: current || predecessor ? 2 : 1.2
          });
          text(ctx, String(value), startX + i * cellW + cellW / 2, y + cellH / 2, { size: 15, weight: 700, align: "center", mono: true, color: current ? "#fff" : pal.ink });
          text(ctx, String(i), startX + i * cellW + cellW / 2, y + cellH + 14, { size: 10, color: pal.muted, align: "center", mono: true });
          const known = i <= step.index || step.index === -1;
          box(ctx, startX + i * cellW + 8, y + cellH + 28, cellW - 16, 30, {
            fill: known ? (current ? pal.accent : pal.panel) : "transparent",
            stroke: pal.grid, radius: 6, lineWidth: 1
          });
          text(ctx, known ? String(step.dp[i]) : "?", startX + i * cellW + cellW / 2, y + cellH + 43, {
            size: 13, weight: 700, align: "center", mono: true, color: current ? "#04121a" : known ? pal.ink : pal.muted
          });
        });
        text(ctx, "dp", startX, y + cellH + 43, { size: 10, color: pal.muted, align: "right" });
        if (step.bestFrom >= 0) {
          const x1 = startX + step.bestFrom * cellW + cellW / 2;
          const x2 = startX + step.index * cellW + cellW / 2;
          ctx.strokeStyle = pal.brand2;
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.moveTo(x1, y + cellH + 8);
          ctx.quadraticCurveTo((x1 + x2) / 2, y + cellH + 20, x2, y + cellH + 8);
          ctx.stroke();
        }
      }
    };
  })();

  /* ========================================================================
     0/1 knapsack table
     ===================================================================== */

  (() => {
    const items = [{ name: "A", weight: 2, value: 3 }, { name: "B", weight: 3, value: 4 }, { name: "C", weight: 4, value: 5 }, { name: "D", weight: 5, value: 6 }];
    const capacity = 6;
    const table = Array.from({ length: items.length + 1 }, () => new Array(capacity + 1).fill(0));
    const steps = [];
    steps.push({ row: 0, chosen: [], note: "dp[i][c] = best value using the first i items with capacity c. With no items every cell is 0." });
    for (let i = 1; i <= items.length; i++) {
      const item = items[i - 1];
      for (let c = 0; c <= capacity; c++) {
        table[i][c] = table[i - 1][c];
        if (c >= item.weight) table[i][c] = Math.max(table[i][c], table[i - 1][c - item.weight] + item.value);
      }
      steps.push({
        row: i, chosen: [],
        note: `<strong>Item ${item.name} (weight ${item.weight}, value ${item.value}).</strong> Each cell either skips it, dp[i-1][c], or takes it, dp[i-1][c-${item.weight}] + ${item.value}. Best of both.`
      });
    }
    const chosen = [];
    let c = capacity;
    for (let i = items.length; i >= 1; i--) {
      if (table[i][c] !== table[i - 1][c]) { chosen.push(items[i - 1].name); c -= items[i - 1].weight; }
    }
    steps.push({ row: items.length, chosen, traceback: true, note: `Best value ${table[items.length][capacity]}. Walk back: a cell that differs from the row above took its item, so the answer uses ${chosen.join(", ")}.` });

    LABS.knapsack = {
      title: "0/1 knapsack: a table of decisions",
      subtitle: "Four items, capacity 6, one row per item.",
      steps,
      draw(ctx, w, h, step, pal) {
        const cellW = Math.min(58, (w - 150) / (capacity + 1));
        const cellH = 42;
        const startX = 110;
        const startY = 44;
        for (let c = 0; c <= capacity; c++) {
          text(ctx, String(c), startX + c * cellW + cellW / 2, startY - 14, { size: 11, color: pal.muted, align: "center", mono: true });
        }
        text(ctx, "capacity →", startX, startY - 32, { size: 10.5, color: pal.muted });
        for (let i = 0; i <= items.length; i++) {
          const y = startY + i * cellH;
          text(ctx, i === 0 ? "∅" : items[i - 1].name, startX - 22, y + cellH / 2, { size: 13, weight: 700, color: pal.muted, align: "center", mono: true });
          if (i > 0) text(ctx, `${items[i - 1].weight}w / ${items[i - 1].value}v`, startX - 46, y + cellH / 2, { size: 9.5, color: pal.muted, align: "right", mono: true });
          for (let c = 0; c <= capacity; c++) {
            const known = i < step.row || (i === step.row && step.traceback) || i === 0;
            const currentRow = i === step.row && !step.traceback;
            box(ctx, startX + c * cellW + 2, y + 2, cellW - 4, cellH - 4, {
              fill: currentRow ? pal.brand : known ? pal.panel : "transparent",
              stroke: currentRow ? pal.accent : pal.grid,
              radius: 6, lineWidth: currentRow ? 1.6 : 1
            });
            text(ctx, known ? String(table[i][c]) : "·", startX + c * cellW + cellW / 2, y + cellH / 2, {
              size: 13, weight: 600, align: "center", mono: true, color: currentRow ? "#fff" : known ? pal.ink : pal.muted
            });
          }
        }
        if (step.traceback) {
          let c = capacity;
          for (let i = items.length; i >= 1; i--) {
            if (table[i][c] !== table[i - 1][c]) {
              const y = startY + i * cellH;
              box(ctx, startX + c * cellW + 2, y + 2, cellW - 4, cellH - 4, { fill: pal.ok, radius: 6 });
              text(ctx, String(table[i][c]), startX + c * cellW + cellW / 2, y + cellH / 2, { size: 13, weight: 700, align: "center", mono: true, color: "#04120c" });
              c -= items[i - 1].weight;
            }
          }
        }
      }
    };
  })();

  /* ========================================================================
     Interval scheduling (greedy)
     ===================================================================== */

  (() => {
    const intervals = [[1, 4], [2, 5], [3, 6], [5, 8], [6, 9], [8, 10]];
    const steps = [];
    let lastEnd = -Infinity;
    const accepted = [];
    steps.push({ current: -1, accepted: [], rejected: [], note: "Pick the most non-overlapping intervals. Sort by end time first - the interval that ends earliest leaves the most room for the rest." });
    intervals.forEach((interval, index) => {
      const fits = interval[0] >= lastEnd;
      if (fits) { accepted.push(index); lastEnd = interval[1]; }
      steps.push({
        current: index,
        accepted: [...accepted],
        rejected: intervals.map((_, i) => i).filter((i) => !accepted.includes(i) && i <= index),
        note: fits
          ? `<strong>[${interval[0]}, ${interval[1]}] fits</strong> (starts at or after ${accepted.length > 1 ? "the last end" : "the previous end"}). Accept it and move the frontier to ${interval[1]}.`
          : `<strong>[${interval[0]}, ${interval[1]}] overlaps.</strong> It ends later than the accepted one, so it can never be a better choice. Skip it.`
      });
    });
    steps.push({ current: -1, accepted: [...accepted], rejected: [], note: `Greedy result: ${accepted.length} intervals. An exchange argument proves no schedule can beat the earliest-ending choice.` });

    LABS.intervals = {
      title: "Greedy: always finish earliest",
      subtitle: "Maximum non-overlapping intervals.",
      steps,
      draw(ctx, w, h, step, pal) {
        const scale = (value) => 40 + (value / 10) * (w - 80);
        const rowH = Math.min(38, (h - 90) / intervals.length);
        const top = 46;
        for (let tick = 0; tick <= 10; tick += 2) {
          text(ctx, String(tick), scale(tick), top - 14, { size: 10, color: pal.muted, align: "center", mono: true });
        }
        intervals.forEach(([start, end], i) => {
          const y = top + i * rowH;
          const current = i === step.current;
          const accepted = step.accepted.includes(i);
          const rejected = step.rejected.includes(i);
          box(ctx, scale(start), y, scale(end) - scale(start), rowH - 10, {
            fill: current ? pal.accent : accepted ? pal.brand : rejected ? pal.panel : "transparent",
            stroke: current ? pal.accent2 : accepted ? pal.brand2 : pal.grid,
            radius: 5, lineWidth: current ? 2.2 : 1.1
          });
          text(ctx, `[${start}, ${end}]`, scale(start) + 6, y + (rowH - 10) / 2, {
            size: 10.5, weight: 600, mono: true,
            color: current ? "#04121a" : accepted ? "#fff" : pal.muted
          });
        });
        const frontierY = top + intervals.length * rowH + 18;
        ctx.strokeStyle = pal.ok;
        ctx.lineWidth = 2;
        const acceptedEnds = step.accepted.map((i) => intervals[i][1]);
        if (acceptedEnds.length) {
          const end = Math.max(...acceptedEnds);
          ctx.beginPath();
          ctx.moveTo(scale(end), top - 6);
          ctx.lineTo(scale(end), frontierY);
          ctx.stroke();
          text(ctx, `frontier ${end}`, scale(end), frontierY + 12, { size: 10, color: pal.ok, align: "center", mono: true });
        }
      }
    };
  })();
})();
