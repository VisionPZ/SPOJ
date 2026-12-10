window.ACADEMY = {
  brand: { name: "Nidvue", product: "Algorithmist" },
  stages: [
    {
      id: "foundations",
      index: "01",
      title: "Foundations",
      tagline: "Asymptotics, amortized potentials, machine-level I/O, arbitrary-precision limbs, and formal invariant proofs.",
      lessons: ["counting-work", "io-at-scale", "big-integers", "proof-before-code"]
    },
    {
      id: "core",
      index: "02",
      title: "Core Toolkit",
      tagline: "Invertible monoids, monotone frontiers, strict weak orderings, monotonic envelopes, polynomial hashes, and inverse-Ackermann forests.",
      lessons: ["prefix-sums", "two-pointers", "sorting-and-search", "stacks-and-queues", "hashing", "union-find"]
    },
    {
      id: "graphs",
      index: "03",
      title: "Graphs & Dynamic Programming",
      tagline: "DFS tree theorems, Tarjan SCC/2-SAT, potential-shifted shortest paths, DP state spaces, and matroid/convex optimizations.",
      lessons: ["graph-traversal", "graph-connectivity", "shortest-paths", "dp-foundations", "dp-shapes", "dp-optimizations", "greedy"]
    },
    {
      id: "advanced",
      index: "04",
      title: "Advanced Ground",
      tagline: "Semigroup trees with lazy endomorphisms, Heavy-Light Decomposition, Suffix Automata, multiplicative functions, and plane sweeps.",
      lessons: ["range-queries", "trees", "strings", "number-theory", "geometry"]
    },
    {
      id: "expert",
      index: "05",
      title: "Expert Terrain",
      tagline: "Blocking flows, min-cost potentials, centroid/CDQ/NTT convolutions, and empirical failure-taxonomy engineering.",
      lessons: ["flows", "divide-and-conquer", "contest-craft"]
    }
  ],
  registry: {},
  walkthroughs: {},
  segments: {},
  variants: {},
  register: function (lesson) {
    this.registry[lesson.id] = lesson;
  },
  addWalkthrough: function (id, data) {
    this.walkthroughs[id] = data;
  },
  addSegments: function (id, data) {
    this.segments[id] = data;
  },
  addVariants: function (id, list) {
    this.variants[id] = list;
  },
  lessonList: function () {
    const list = [];
    this.stages.forEach((stage) => {
      stage.lessons.forEach((id) => {
        if (this.registry[id]) list.push(this.registry[id]);
      });
    });
    return list;
  }
};

window.callout = function (kind, html) {
  const icons = {
    why: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2h5c0-.8.4-1.5 1-2A6 6 0 0 0 12 3Z"/></svg>',
    warn: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 2 21h20L12 3Z"/><path d="M12 9v5M12 17.5v.5"/></svg>',
    ok: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/></svg>'
  };
  return `<div class="callout ${kind}"><span class="callout-icon">${icons[kind] || icons.why}</span><div>${html}</div></div>`;
};
