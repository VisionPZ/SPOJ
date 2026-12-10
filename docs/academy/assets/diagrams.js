(() => {
  "use strict";

  const DIAGRAMS = (window.DIAGRAMS = window.DIAGRAMS || {});

  const svgWrap = (w, h, title, inner, caption = "") => `
    <figure class="layer-figure">
      <div class="layer-figure-head">
        <span class="layer-figure-badge">VISUAL SCHEMATIC</span>
        <span class="layer-figure-title">${title}</span>
      </div>
      <div class="layer-svg-wrap">
        <svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${title}">
          ${inner}
        </svg>
      </div>
      ${caption ? `<figcaption class="layer-figcaption">${window.renderLatex ? window.renderLatex(caption) : caption}</figcaption>` : ""}
    </figure>`;

  const rect = (x, y, w, h, fill, stroke, rx = 8) =>
    `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${stroke}" stroke-width="1.5"/>`;

  const circle = (cx, cy, r, fill, stroke, sw = 1.6) =>
    `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;

  const txt = (x, y, s, color = "var(--text)", size = 12, weight = 600, anchor = "middle", mono = true) =>
    `<text x="${x}" y="${y}" fill="${color}" font-size="${size}" font-weight="${weight}" text-anchor="${anchor}" dominant-baseline="central" font-family="${mono ? "var(--font-mono)" : "var(--font-sans)"}">${s}</text>`;

  const line = (x1, y1, x2, y2, stroke = "var(--brand-2)", width = 1.6, dash = "") =>
    `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${width}" ${dash ? `stroke-dasharray="${dash}"` : ""}/>`;

  const CHAPTER_SCHEMAS = {
    "counting-work": {
      kind: "bars",
      sampleCells: ["1", "2", "3", "4", "...", "n"],
      concept: ["Innermost Statement", "Sum Expansion", "Closed-Form Ratio"],
      formula: "T(n) = ∑_{i=0}^{n-1} (n - i) = n(n + 1)/2 = Θ(n²)",
      boxes: ["L1 Cache (4 cyc)", "L2 Cache (12 cyc)", "RAM (200 cyc)", "Bitset (w = 64)"],
      app: ["PRIME1: [m, n] ≤ 10⁹", "Base Sieve √N = 31622", "Window 10⁵ Marks"],
      mathFormula: "$$T(n) = \\sum_{i=1}^{n} \\lfloor n/i \\rfloor = n H_n = \\Theta(n \\log n), \\qquad \\hat{c}_i = c_i + \\Phi(S_i) - \\Phi(S_{i-1})$$",
      mathCaption: "Asymptotic growth $\\Theta(g(n))$, amortized potential $\\hat{c}_i = c_i + \\Phi(S_i) - \\Phi(S_{i-1})$, and harmonic sum $\\sum_{d=1}^n \\lfloor n/d \\rfloor = \\Theta(n \\log n)$.",
      synthCode: `proc sumDivisorCounts(n: int): int64 =\n  for d in 1 .. n:\n    result += int64(n div d)\ndoAssert sumDivisorCounts(10) == 27`,
      synthTrace: "n = 10 ⇒ ⌊10/1⌋ + ⌊10/2⌋ + ... + ⌊10/10⌋ = 10 + 5 + 3 + 2 + 2 + 1 + 1 + 1 + 1 + 1 = 27."
    },
    "io-at-scale": {
      kind: "array",
      sampleCells: ["'3'", "'\\n'", "'1'", "'0'", "' '", "'-'", "'4'"],
      concept: ["fd 0 (stdin)", "64 KiB readBuffer", "FSM Digit Scanner", "128 KiB outBuf"],
      formula: "value = value · 10 + (ord(c) - 48)",
      boxes: ["Skip < '0'", "Sign Branch '-'", "Accumulate ×10", "Block Flush 2¹⁷ B"],
      app: ["PRO: 10⁶ Receipts", "ETF: 10⁶ Totients", "UJ: 512 B Source Cap"],
      mathFormula: "$$K_{\\text{syscalls}} = \\left\\lceil \\frac{\\text{TotalBytes}}{2^{17}} \\right\\rceil \\ll N_{\\text{tokens}}, \\qquad v_{k+1} = 10\\,v_k + (\\text{ord}(c_k) - 48)$$",
      mathCaption: "Syscall amortization: $K = \\lceil B / 2^{17} \\rceil$ kernel crossings instead of $O(N)$ line flushes.",
      synthCode: `proc scanQuick(s: string): seq[int] =\n  var i = 0\n  while i < s.len:\n    while i < s.len and s[i] < '0': i += 1\n    if i >= s.len: break\n    var v = 0\n    while i < s.len and s[i] >= '0': v = v * 10 + (ord(s[i]) - 48); i += 1\n    result.add v\ndoAssert scanQuick("12  340\\n5") == @[12, 340, 5]`,
      synthTrace: "Input bytes \"12  340\\n5\" ⇒ single linear pass advances i from 0 to 9, emitting @[12, 340, 5] with 0 heap substrings."
    },
    "big-integers": {
      kind: "array",
      sampleCells: ["a₀ (10⁰)", "a₁ (10⁹)", "a₂ (10¹⁸)", "carry < 10⁹"],
      concept: ["A = ∑ a_i B^i", "Radix B = 10⁹", "Little-Endian seq[int64]"],
      formula: "cur = res[i+j] + a_i · b_j + carry < 10¹⁸ < 2⁶³ - 1",
      boxes: ["Add/Sub Θ(M)", "Schoolbook Θ(M²)", "Karatsuba Θ(M¹·⁵⁸⁵)", "FFT Base 10³ Θ(M log M)"],
      app: ["UJ: 1000²⁵⁰⁰ (834 limbs)", "JULKA: 10¹⁰⁰ Halving", "VFMUL: 300,000 Digits"],
      mathFormula: "$$A = \\sum_{i=0}^{M-1} a_i B^i \\quad (B = 10^9), \\qquad a_i b_j + r_{i+j} + c \\le (10^9-1)^2 + 2(10^9-1) = 10^{18}-1 < 2^{63}-1$$",
      mathCaption: "Positional polynomial $A(B) = \\sum_{i=0}^{M-1} a_i B^i$ with $B = 10^9$ so $a_i b_j + c < 2^{63}-1$.",
      synthCode: `proc mulScalar(limbs: seq[int64], k: int64): seq[int64] =\n  var c = 0'i64\n  for x in limbs:\n    let cur = x * k + c\n    result.add(cur mod 1_000_000_000'i64)\n    c = cur div 1_000_000_000'i64\n  if c > 0: result.add c\ndoAssert mulScalar(@[500_000_000'i64], 3) == @[500_000_000'i64, 1'i64]`,
      synthTrace: "500,000,000 × 3 = 1,500,000,000 ⇒ limb[0] = 500,000,000, carry = 1 ⇒ @[500000000, 1]."
    },
    "proof-before-code": {
      kind: "array",
      sampleCells: ["T (green)", "T", "T (mid)", "F (red)", "F"],
      concept: ["Precondition P", "Loop Invariant I", "Guard ¬B ⇒ Post", "Variant V ↓ 0"],
      formula: "I : P(green) = true  ∧  P(red) = false  ∧  V = red - green ≥ 1",
      boxes: ["Init: I(0) holds", "Preserve: {I∧B} S {I}", "Shrink: V_next < V", "Exit: red - green = 1"],
      app: ["AGGRCOW: Max Min Gap", "PIE: Continuous 70-iter", "Discrete Δf(x) ≤ 0"],
      mathFormula: "$$\\{I \\land B\\}\\ S\\ \\{I\\}, \\qquad V = \\text{red} - \\text{green} > 1 \\implies \\text{green} < \\left\\lfloor\\frac{\\text{green}+\\text{red}}{2}\\right\\rfloor < \\text{red}$$",
      mathCaption: "Hoare triple $\\{I \\land B\\}\\ S\\ \\{I\\}$ and two-color bisection variant $V = \\text{red} - \\text{green}$.",
      synthCode: `proc firstSquareAtLeast(target: int64): int64 =\n  var green = 0'i64\n  var red = 1_000_000_000'i64\n  while red - green > 1:\n    let mid = green + (red - green) div 2\n    if mid * mid < target: green = mid\n    else: red = mid\n  return red\ndoAssert firstSquareAtLeast(50) == 8`,
      synthTrace: "target = 50: green = 7 (7² = 49 < 50), red = 8 (8² = 64 ≥ 50) ⇒ exits at red - green == 1 with red = 8."
    },
    "prefix-sums": {
      kind: "array",
      sampleCells: ["P₀=0", "P₁=3", "P₂=4", "P₃=8", "P₄=9", "P₅=14"],
      concept: ["Abelian Group (G, ⊕)", "Prefix P[k] = ⨁_{i<k} a_i", "Inverse Cancellation"],
      formula: "range(l, r) = P[l]⁻¹ ⊕ P[r + 1],   P(D(a)) = a",
      boxes: ["1D Prefix O(1)", "1D Diff Array D[k]", "2D 4-Corner PIE", "20D SOS Hypercube"],
      app: ["CCOST: 4-Corner Sweep", "MATSUM: 2D Prefix", "KPSUM: Alternating Sums"],
      mathFormula: "$$\\sum_{i=l}^{r} a_i = P_{r+1} - P_l, \\qquad \\text{Rect}(x_1,y_1,x_2,y_2) = P_{x_2+1,y_2+1} - P_{x_1,y_2+1} - P_{x_2+1,y_1} + P_{x_1,y_1}$$",
      mathCaption: "Discrete Fundamental Theorem of Calculus: $a[k] = \\sum_{i=0}^k D[i]$ and $2^d$ inclusion-exclusion.",
      synthCode: `proc zeroSumSubarrays(a: seq[int]): int =\n  var pref = 0\n  for i in 0 ..< a.len:\n    var s = 0\n    for j in i ..< a.len:\n      s += a[j]\n      if s == 0: result += 1\n  discard pref\ndoAssert zeroSumSubarrays(@[2, -2, 3, -3]) == 3`,
      synthTrace: "Array [2, -2, 3, -3] has prefix sums P = [0, 2, 0, 3, 0]; the three 0s in P form C(3, 2) = 3 zero-sum subarrays."
    },
    "two-pointers": {
      kind: "array",
      sampleCells: ["a₀", "[ l →", "a₂", "a₃", "← r ]", "a₅"],
      concept: ["Hereditary Validity", "Monotone Frontier opt(l)", "Amortized 2n Steps"],
      formula: "l₁ < l₂ ⟹ opt(l₁) ≤ opt(l₂),   ∑ (Δl + Δr) ≤ 2n",
      boxes: ["Maximal Window", "Minimal Window", "Exact-K = AtMost(K)-AtMost(K-1)", "Two-Stack Monoid Queue"],
      app: ["WMELON: 2D Column Pair", "TRANSMIT: 2π Angle Sweep", "Subarray GCD = 1"],
      mathFormula: "$$\\text{valid}(l, r) \\implies \\text{valid}(l', r')\\; \\forall [l', r'] \\subseteq [l, r] \\implies \\text{opt}(l_1) \\le \\text{opt}(l_2)$$",
      mathCaption: "Monotone frontier theorem $\\text{opt}(l_1) \\le \\text{opt}(l_2)$ and two-stack non-invertible monoid queue.",
      synthCode: `proc countSubarraysSumAtMost(a: seq[int], limit: int): int =\n  var l = 0; var s = 0\n  for r in 0 ..< a.len:\n    s += a[r]\n    while s > limit: s -= a[l]; l += 1\n    result += r - l + 1\ndoAssert countSubarraysSumAtMost(@[2, 1, 3, 2], 4) == 7`,
      synthTrace: "a = [2, 1, 3, 2], limit = 4 ⇒ valid windows ending at r=0..3 have lengths 1, 2, 2, 2 ⇒ total 1+2+2+2 = 7."
    },
    "sorting-and-search": {
      kind: "bars",
      sampleCells: ["3", "9", "10", "27", "38", "43", "82"],
      concept: ["Decision Tree n! Leaves", "Strict Weak Ordering", "Order Isomorphism"],
      formula: "log₂(n!) = n log₂ n - n/ln 2 + O(log n) = Ω(n log n)",
      boxes: ["Merge Sort Θ(n log n)", "Base-256 Radix Θ(4n)", "Rank Compression [0..k)", "Meet-in-the-Middle 2^{n/2}"],
      app: ["TRANSMIT: Polar Sort", "CCOST: Y-Compression", "SUBSUMS: 2²⁰ Split"],
      mathFormula: "$$h \\ge \\log_2(n!) = n \\log_2 n - \\frac{n}{\\ln 2} + \\Theta(\\log n), \\qquad \\text{rank}(x) = |\\{u \\in U : u < x\\}|$$",
      mathCaption: "Information-theoretic bound $\\log_2(n!) = \\Omega(n \\log n)$ and order-isomorphic coordinate rank mapping.",
      synthCode: `import algorithm\nproc minPairDiff(a: seq[int]): int =\n  var s = a; s.sort(system.cmp[int])\n  result = high(int)\n  for i in 1 ..< s.len: result = min(result, s[i] - s[i - 1])\ndoAssert minPairDiff(@[18, 4, 11, 25, 9]) == 2`,
      synthTrace: "Unsorted [18, 4, 11, 25, 9] → sorted [4, 9, 11, 18, 25]; closest pair is adjacent (9, 11) with diff 2."
    },
    "stacks-and-queues": {
      kind: "bars",
      sampleCells: ["h=2", "h=1", "h=5", "h=6", "h=2", "h=3"],
      concept: ["Pareto Dominance", "Index & Value Monotonicity", "Amortized 1 Push + 1 Pop"],
      formula: "j₁ < j₂ < i ∧ a[j₁] ≥ a[j₂] ⟹ j₁ is dominated forever",
      boxes: ["ANSV Left/Right", "Histogram Area", "Asymmetric Tie-Break", "Cartesian Tree Spine"],
      app: ["THEATRE: Blocker Stack", "DRUIDEOI: Circular 2N", "UFAST: Window DP Deque"],
      mathFormula: "$$\\sum_{0 \\le l \\le r < n} \\min_{l \\le k \\le r} a_k = \\sum_{i=0}^{n-1} a_i \\cdot (i - L_i) \\cdot (R_i - i)$$",
      mathCaption: "Pareto dominance invariant and contribution-to-sum $\\sum_{i} a[i](i - L_i)(R_i - i)$.",
      synthCode: `proc slidingWindowMax(a: seq[int], w: int): seq[int] =\n  var dq: seq[int]; var head = 0\n  for i in 0 ..< a.len:\n    while dq.len > head and a[dq[^1]] <= a[i]: discard dq.pop()\n    dq.add i\n    if dq[head] <= i - w: head += 1\n    if i >= w - 1: result.add a[dq[head]]\ndoAssert slidingWindowMax(@[4, 2, 5, 1, 6], 3) == @[5, 5, 6]`,
      synthTrace: "a = [4, 2, 5, 1, 6], w = 3 ⇒ windows [4,2,5]→5, [2,5,1]→5, [5,1,6]→6."
    },
    "hashing": {
      kind: "array",
      sampleCells: ["H₀=0", "H₁", "H₂", "H₃", "mod 2⁶¹-1"],
      concept: ["Polynomial H_S(B) mod M", "Schwartz-Zippel Lemma", "Birthday Union Bound"],
      formula: "Pr[collision among K] ≤ K² · L / (2 M),   M = 2⁶¹ - 1",
      boxes: ["Mersenne 2⁶¹-1 Mul", "LCP via Hash + Bisect", "SplitMix64 PRNG", "Zobrist Set/Multiset"],
      app: ["SUBST1: Birthday Trap", "NHAY: Rolling Match", "EPALIN: Palindrome Suffix"],
      mathFormula: "$$H(S[l..r]) = \\left(P_{r+1} - P_l B^{r-l+1}\\right) \\bmod (2^{61}-1), \\qquad \\Pr[\\text{collision}] \\le \\frac{\\binom{K}{2} L}{2^{61}-1}$$",
      mathCaption: "Schwartz-Zippel bound $\\Pr[H(S)=H(T)] \\le L/M$ over $\\mathbb{F}_{2^{61}-1}$ and Zobrist multiset fingerprinting.",
      synthCode: `proc isAnagramXorSum(a, b: seq[uint64]): bool =\n  if a.len != b.len: return false\n  var xa = 0'u64; var xb = 0'u64; var sa = 0'u64; var sb = 0'u64\n  for x in a:\n    let h = (x + 0x9e3779b97f4a7c15'u64) * 0xbf58476d1ce4e5b9'u64\n    xa = xa xor h; sa += h\n  for x in b:\n    let h = (x + 0x9e3779b97f4a7c15'u64) * 0xbf58476d1ce4e5b9'u64\n    xb = xb xor h; sb += h\n  return xa == xb and sa == sb\ndoAssert isAnagramXorSum(@[3'u64, 1, 4, 1], @[1'u64, 4, 1, 3])`,
      synthTrace: "Multiset [3, 1, 4, 1] vs [1, 4, 1, 3] ⇒ order-invariant Zobrist modular sum and XOR both match in O(n)."
    },
    "union-find": {
      kind: "tree",
      sampleCells: ["0 (root)", "1→0", "2→0", "3 (root)", "4→3"],
      concept: ["Representative Root", "Union by Size ≤ log₂ n", "Path Compression α(n)"],
      formula: "diff[x] = diff[x] ⊕ diff[parent[x]],   T(m, n) = Θ(m · α(n))",
      boxes: ["Negative-Size Array", "Bipartite Parity Z₂", "Rollback Undo Stack", "Kruskal Cycle Guard"],
      app: ["WINDOW1: Slab Merging", "BUGLIFE: Odd-Cycle DSU", "Offline Dynamic Graph"],
      mathFormula: "$$T(m, n) = \\Theta(m\\,\\alpha(n)), \\qquad \\text{height without compression} \\le \\lfloor \\log_2 n \\rfloor$$",
      mathCaption: "Inverse-Ackermann complexity $\\Theta(m\\,\\alpha(n))$, group potentials on DSU edges, and $O(\\log n)$ rollback stack.",
      synthCode: `proc kruskalWeight(n: int, edges: seq[tuple[w, u, v: int]]): int =\n  var p = newSeq[int](n); for i in 0 ..< n: p[i] = -1\n  proc find(x: int): int =\n    var r = x\n    while p[r] >= 0: r = p[r]\n    return r\n  for e in edges:\n    let ra = find(e.u); let rb = find(e.v)\n    if ra != rb: p[rb] = ra; result += e.w\ndoAssert kruskalWeight(4, @[(1,0,1), (2,1,2), (3,0,2), (4,2,3)]) == 7`,
      synthTrace: "Sorted edges (1,0,1), (2,1,2), (3,0,2), (4,2,3) ⇒ takes weights 1 + 2 + 4 = 7, skipping cycle edge (3,0,2)."
    },
    "graph-traversal": {
      kind: "graph",
      sampleCells: ["White (0)", "Gray (1)", "Black (2)", "tin/tout"],
      concept: ["Flat CSR Forward Star", "3-Color DFS Automaton", "Parenthesis Theorem"],
      formula: "[tin[u], tout[u]] ⊇ [tin[v], tout[v]] ⟺ u is ancestor of v",
      boxes: ["Tree Edge (White)", "Back Edge (Gray = Cycle)", "Cross/Forward (Black)", "Kahn In-Degree 0 Queue"],
      app: ["POUR1: State-Graph Cycle", "TOPOSORT: Min-Heap Kahn", "BITMAP: Multi-Source BFS"],
      mathFormula: "$$G \\text{ is a DAG} \\iff \\text{DFS yields } 0 \\text{ Gray back edges} \\iff \\forall (u\\to v) \\in E,\\; \\text{tout}[u] > \\text{tout}[v]$$",
      mathCaption: "White-path theorem, 3-color cycle equivalence ($\\text{DAG} \\iff \\text{zero Gray back edges}$), and CSR layout.",
      synthCode: `proc longestDagPath(n: int, topo: seq[int], adj: seq[seq[int]]): int =\n  var dp = newSeq[int](n)\n  for u in topo:\n    for v in adj[u]:\n      dp[v] = max(dp[v], dp[u] + 1)\n      result = max(result, dp[v])\ndoAssert longestDagPath(4, @[0, 1, 2, 3], @[@[1, 2], @[2, 3], @[3], @[]]) == 3`,
      synthTrace: "DAG 0→1→2→3 in topological order @[0,1,2,3] relaxes dp=[0, 1, 2, 3] in one linear pass."
    },
    "graph-connectivity": {
      kind: "graph",
      sampleCells: ["SCC₀", "SCC₁", "Bridge", "2-SAT"],
      concept: ["Mutual Reachability ~", "Discovery dfn[u]", "Low-Link low[u]"],
      formula: "u is SCC root ⟺ low[u] == dfn[u];   bridge ⟺ low[v] > dfn[u]",
      boxes: ["Tarjan SCC + onStack", "Condensation DAG", "2-SAT (¬x⇒y)∧(¬y⇒x)", "Lengauer-Tarjan sdom"],
      app: ["BREAK: SCC Bitset DAG", "BLOCKS: 2-SAT Clauses", "BIA / EN: Dominator Tree"],
      mathFormula: "$$\\text{low}[u] = \\min\\left(\\{\\text{dfn}[u]\\} \\cup \\{\\text{low}[v] : u\\to v \\in T\\} \\cup \\{\\text{dfn}[v] : u\\to v,\\, v \\in S\\}\\right)$$",
      mathCaption: "Tarjan low-link invariant $\\text{low}[u] = \\text{dfn}[u]$, 2-SAT skew-symmetry, and dominator tree $s \\leadsto v$.",
      synthCode: `proc is2SatClauseSetValid(assign: seq[bool], clauses: seq[tuple[u: int, uVal: bool, v: int, vVal: bool]]): bool =\n  for c in clauses:\n    let lit1 = (assign[c.u] == c.uVal)\n    let lit2 = (assign[c.v] == c.vVal)\n    if not (lit1 or lit2): return false\n  return true\ndoAssert is2SatClauseSetValid(@[true, false, true], @[(0,true,1,true), (1,false,2,true)])`,
      synthTrace: "Assignment [true, false, true] satisfies (x₀ ∨ x₁) and (¬x₁ ∨ x₂)."
    },
    "shortest-paths": {
      kind: "graph",
      sampleCells: ["d[0]=0", "d[2]=1", "d[1]=3", "d[3]=8"],
      concept: ["Edge Relaxation", "Triangle Inequality", "Johnson Potentials φ(u)"],
      formula: "w_φ(u, v) = w(u, v) + φ(u) - φ(v) ≥ 0",
      boxes: ["0-1 BFS Deque O(V+E)", "Dijkstra Min-Heap", "Bellman-Ford x_v-x_u≤w", "Layered V × Σ Product"],
      app: ["MMINPAID: V × 2^V Mask", "AROAD: Coupon Layers", "SHPATH: Point-to-Point"],
      mathFormula: "$$w_\\phi(u, v) = w(u, v) + \\phi(u) - \\phi(v) \\ge 0 \\implies w_\\phi(P_{s\\leadsto t}) = w(P_{s\\leadsto t}) + \\phi(s) - \\phi(t)$$",
      mathCaption: "Telescoping potential identity $w_\\phi(P) = w(P) + \\phi(s) - \\phi(t)$ and product state graphs $V \\times \\Sigma$.",
      synthCode: `proc floydWarshall(dist: var seq[seq[int]]) =\n  let n = dist.len\n  for k in 0 ..< n:\n    for i in 0 ..< n:\n      for j in 0 ..< n:\n        dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])\nvar m = @[@[0, 5, 100], @[100, 0, 2], @[100, 100, 0]]\nfloydWarshall(m)\ndoAssert m[0][2] == 7`,
      synthTrace: "Direct edge 0→2 costs 100; intermediate k=1 relaxes dist[0][2] = min(100, 5 + 2) = 7."
    },
    "dp-foundations": {
      kind: "array",
      sampleCells: ["dp₀", "dp₁", "dp₂", "dp₃", "M^N"],
      concept: ["Markovian State Space", "DAG Acyclicity", "Semiring (R, ⊕, ⊗)"],
      formula: "dp[u] = ⨁_{(u,v)∈E} (dp[v] ⊗ w(u, v)),   T^N in O(k³ log N)",
      boxes: ["Minimal Coordinates", "Patience Tails O(n log n)", "Ring (+, ×) Matrix Pow", "Tropical (min, +) Pow"],
      app: ["FIBOSUM: 2×2 Matrix Pow", "ALTSEQ / BRDGHRD: LIS", "KPSUM: Digit Automaton"],
      mathFormula: "$$\\begin{bmatrix} F_{n+1} & F_n \\\\ F_n & F_{n-1} \\end{bmatrix} = \\begin{bmatrix} 1 & 1 \\\\ 1 & 0 \\end{bmatrix}^n, \\qquad \\sum_{k=0}^{n} F_k = F_{n+2} - 1$$",
      mathCaption: "Bellman optimality on a state DAG and semiring matrix lifting $M^N$ over $(\\min, +)$ and $(+, \\times)$.",
      synthCode: `proc fibMatrix(n: int64, m: int64): int64 =\n  var r00 = 1'i64; var r01 = 0'i64; var r10 = 0'i64; var r11 = 1'i64\n  var b00 = 1'i64; var b01 = 1'i64; var b10 = 1'i64; var b11 = 0'i64\n  var e = n\n  while e > 0:\n    if (e and 1) == 1:\n      let n00 = (r00*b00 + r01*b10) mod m; let n01 = (r00*b01 + r01*b11) mod m\n      let n10 = (r10*b00 + r11*b10) mod m; let n11 = (r10*b01 + r11*b11) mod m\n      r00 = n00; r01 = n01; r10 = n10; r11 = n11\n    let s00 = (b00*b00 + b01*b10) mod m; let s01 = (b00*b01 + b01*b11) mod m\n    let s10 = (b10*b00 + b11*b10) mod m; let s11 = (b10*b01 + b11*b11) mod m\n    b00 = s00; b01 = s01; b10 = s10; b11 = s11; e = e shr 1\n  return r01\ndoAssert fibMatrix(10, 1000000007'i64) == 55`,
      synthTrace: "[[1,1],[1,0]]¹⁰ = [[89, 55], [55, 34]] ⇒ F₁₀ = 55 in 4 matrix multiplications."
    },
    "dp-shapes": {
      kind: "array",
      sampleCells: ["000", "001", "010", "011", "111"],
      concept: ["Stage Decomposition", "Submask Lattice 3^n", "Profile Frontier"],
      formula: "∑_{k=0}^n C(n, k) 2^k = (2 + 1)^n = 3^n",
      boxes: ["Binary-Grouped Knapsack", "Interval DP by Length", "Bitmask Popcount Compress", "Broken-Profile Grid"],
      app: ["ASSIGN: 2²⁰ Permanent", "TFSETS: ×2/×3 Grid Profile", "AIBOHP: Interval Palindrome"],
      mathFormula: "$$\\sum_{m=0}^{2^n-1} 2^{\\text{popcount}(m)} = \\sum_{k=0}^{n} \\binom{n}{k} 2^k = 3^n, \\qquad dp[l][r] = \\min_{l \\le k < r}(dp[l][k] + dp[k+1][r]) + C(l,r)$$",
      mathCaption: "Binomial submask identity $\\sum_{m} 2^{|m|} = 3^n$, binary-grouped capacities, and broken-profile frontiers.",
      synthCode: `proc countSubmaskPairs(n: int): int =\n  for m in 0 ..< (1 shl n):\n    var s = m\n    while true:\n      result += 1\n      if s == 0: break\n      s = (s - 1) and m\ndoAssert countSubmaskPairs(4) == 81`,
      synthTrace: "n = 4 ⇒ ∑_{m=0..15} 2^popcount(m) = 3⁴ = 81 exact (mask, submask) pairs."
    },
    "dp-optimizations": {
      kind: "bars",
      sampleCells: ["L₀(x)", "L₁(x)", "L₂(x)", "opt[i]≤opt[i+1]"],
      concept: ["Bilinear Cross-Term", "Lower Envelope Hull", "Monge Quadrangle Inequality"],
      formula: "C(a, c) + C(b, d) ≤ C(a, d) + C(b, c) ⟹ opt[i] ≤ opt[i+1]",
      boxes: ["Monotone Deque CHT", "Li Chao Segment Tree", "D&C DP O(K n log n)", "WQS Penalty +λ·K"],
      app: ["ADAMOLD: Monge D&C DP", "UFAST: Deque DP", "HANOI07: Counting DP"],
      mathFormula: "$$C(a, c) + C(b, d) \\le C(a, d) + C(b, c) \\quad (a \\le b \\le c \\le d) \\implies \\text{opt}(k, i) \\le \\text{opt}(k, i+1)$$",
      mathCaption: "Quadrangle inequality $C(a,c)+C(b,d) \\le C(a,d)+C(b,c) \\implies \\text{opt}(i) \\le \\text{opt}(i+1)$ and CHT/Li Chao envelopes.",
      synthCode: `proc verifyMongeSquaredPrefix(p: seq[int64]): bool =\n  for a in 0 ..< p.len:\n    for b in a ..< p.len:\n      for c in b ..< p.len:\n        for d in c ..< p.len:\n          let costAC = (p[c] - p[a]) * (p[c] - p[a])\n          let costBD = (p[d] - p[b]) * (p[d] - p[b])\n          let costAD = (p[d] - p[a]) * (p[d] - p[a])\n          let costBC = (p[c] - p[b]) * (p[c] - p[b])\n          if costAC + costBD > costAD + costBC: return false\n  return true\ndoAssert verifyMongeSquaredPrefix(@[0'i64, 2, 5, 9, 15])`,
      synthTrace: "For C(l, r) = (P_r - P_l)², C(a,d)+C(b,c) - C(a,c)-C(b,d) = 2(P_b - P_a)(P_d - P_c) ≥ 0, confirming the Monge property."
    },
    "greedy": {
      kind: "array",
      sampleCells: ["[1,4] ✓", "[2,5] ✗", "[5,8] ✓", "[8,10] ✓"],
      concept: ["Independence System (E, I)", "Augmentation Axiom", "Exchange & Stays-Ahead"],
      formula: "∀ A, B ∈ I, |A| < |B| ⟹ ∃ x ∈ B \\ A : A ∪ {x} ∈ I",
      boxes: ["Rado-Edmonds Matroid", "F₂ XOR Gaussian Basis", "Smith's Rule w_i/t_i", "Regret Max-Heap Swap"],
      app: ["FIRM: 2-Involution Cycles", "EXPEDI: Fuel Regret Heap", "BAISED: Rank Exchange"],
      mathFormula: "$$w_i t_j > w_j t_i \\iff \\frac{w_i}{t_i} > \\frac{w_j}{t_j} \\implies \\text{place job } i \\text{ before job } j$$",
      mathCaption: "Rado-Edmonds matroid theorem, adjacent-transposition comparators, and Moore-Hodgson regret heaps.",
      synthCode: `import algorithm\nproc minWeightedCompletion(jobs: seq[tuple[t, w: int64]]): int64 =\n  var s = jobs\n  s.sort(proc(a, b: tuple[t, w: int64]): int = cmp(b.w * a.t, a.w * b.t))\n  var curT = 0'i64\n  for j in s: curT += j.t; result += j.w * curT\ndoAssert minWeightedCompletion(@[(t: 3'i64, w: 6'i64), (t: 2'i64, w: 10'i64)]) == 2*10 + 5*6`,
      synthTrace: "Job (t=2, w=10) has ratio 5 > job (t=3, w=6) ratio 2 ⇒ order (2,10) then (3,6) gives cost 20 + 30 = 50 < 18 + 50 = 68."
    },
    "range-queries": {
      kind: "tree",
      sampleCells: ["[1..8]", "[1..4]", "[5..8]", "lowbit(i)"],
      concept: ["Data Monoid (M, ⊕)", "Endomorphism (F, ∘)", "Distributivity f(a⊕b)=f(a)⊕f(b)"],
      formula: "lowbit(i) = i & -i,   Φ_beats = ∑ ⌈log₂ log₂ max(a_i, 2)⌉",
      boxes: ["Fenwick O(log n) Lift", "Iterative 2N SegTree", "Affine Lazy (a·x + b)", "SegTree Beats maxVal≤1"],
      app: ["GSS4: Floor-Sqrt Beats", "MATSUM: 2D BIT", "HORRIBLE / GSS1: Lazy & Subsegment"],
      mathFormula: "$$f(x_1 \\oplus x_2) = f(x_1) \\oplus f(x_2), \\qquad (a_2, b_2) \\circ (a_1, b_1) = (a_2 a_1,\\; a_2 b_1 + b_2)$$",
      mathCaption: "Monoid endomorphism action $F \\times M \\to M$ and amortized potential decay in Segment Tree Beats.",
      synthCode: `type SegNode = tuple[sum, pref, suff, best: int64]\nproc mergeGSS1(l, r: SegNode): SegNode =\n  result.sum = l.sum + r.sum\n  result.pref = max(l.pref, l.sum + r.pref)\n  result.suff = max(r.suff, r.sum + l.suff)\n  result.best = max(max(l.best, r.best), l.suff + r.pref)\nlet n1: SegNode = (2'i64, 5'i64, 4'i64, 5'i64)\nlet n2: SegNode = (-1'i64, 3'i64, 2'i64, 3'i64)\ndoAssert mergeGSS1(n1, n2).best == 7`,
      synthTrace: "GSS1 monoid merge: left suffix 4 + right prefix 3 crosses the midpoint to form a subsegment of sum 7."
    },
    "trees": {
      kind: "tree",
      sampleCells: ["root 0", "heavy 1", "light 2", "pos[0..n)"],
      concept: ["Euler Subtree Interval", "Heavy Child sz[h] Max", "Light-Edge Halving ≤ log₂ n"],
      formula: "u → light child v ⟹ sz[v] ≤ sz[u] / 2",
      boxes: ["Euler [tin, tout)", "Binary Lifting 2^k", "Prefix/Suffix Rerooting", "HLD Chain Intervals"],
      app: ["EAGLE1: O(n) Rerooting", "ADATOMEL: HLD + Bitset", "QTREE / LCA: Path Queries"],
      mathFormula: "$$\\text{sz}(\\text{lightChild}) \\le \\frac{1}{2}\\text{sz}(u) \\implies \\#\\text{heavy chains on } (u \\leftrightarrow v) \\le 2\\lfloor \\log_2 N \\rfloor + 1$$",
      mathCaption: "Heavy-Light Decomposition light-edge halving ($\\le \\lfloor \\log_2 n \\rfloor$ chain jumps) and division-free rerooting.",
      synthCode: `proc treeDiameter2BFS(adj: seq[seq[int]]): int =\n  proc farthest(start: int): tuple[node, dist: int] =\n    var d = newSeq[int](adj.len); for i in 0 ..< d.len: d[i] = -1\n    var q = @[start]; d[start] = 0; var h = 0\n    result = (start, 0)\n    while h < q.len:\n      let u = q[h]; h += 1\n      if d[u] > result.dist: result = (u, d[u])\n      for v in adj[u]:\n        if d[v] == -1: d[v] = d[u] + 1; q.add v\n  let endA = farthest(0)\n  return farthest(endA.node).dist\ndoAssert treeDiameter2BFS(@[@[1, 2], @[0, 3], @[0], @[1, 4], @[3]]) == 4`,
      synthTrace: "Two-BFS tree diameter on path 2-0-1-3-4: BFS(0) finds endpoint 4; BFS(4) finds endpoint 2 at distance 4."
    },
    "strings": {
      kind: "array",
      sampleCells: ["π[0]=0", "π[1]=0", "π[2]=1", "π[3]=2", "SAM 2n-1"],
      concept: ["Border Prefix π[i]", "Rightmost Z-Box [L, R]", "Endpos Equivalence"],
      formula: "∑_{u ≠ root} (len(u) - len(link(u))) = # distinct substrings",
      boxes: ["KMP / Z-Box Θ(n)", "Manacher Palindrome", "Aho-Corasick BFS DFA", "Suffix Automaton (2n-1)"],
      app: ["SUBST1: SAM Link Tree", "ADAJOBS: Aho-Corasick", "DNA / EPALIN: String Automata"],
      mathFormula: "$$|\\text{Substrings}(S)| = \\sum_{u \\ne \\text{root}} \\left(\\text{len}(u) - \\text{len}(\\text{link}(u))\\right) = \\sum_{i=0}^{n-1} (n - SA[i] - LCP[i])$$",
      mathCaption: "Amortized potential $\\Phi = k$ or $R$, Aho-Corasick DFA completion, and SAM endpos partition.",
      synthCode: `proc shortestPeriodKMP(s: string): int =\n  var pi = newSeq[int](s.len)\n  var k = 0\n  for i in 1 ..< s.len:\n    while k > 0 and s[i] != s[k]: k = pi[k - 1]\n    if s[i] == s[k]: k += 1\n    pi[i] = k\n  let p = s.len - pi[^1]\n  return (if s.len mod p == 0: p else: s.len)\ndoAssert shortestPeriodKMP("abcabcabc") == 3`,
      synthTrace: "s = \"abcabcabc\" (len 9) has longest border pi[8] = 6 (\"abcabc\"); period p = 9 - 6 = 3 divides 9."
    },
    "number-theory": {
      kind: "array",
      sampleCells: ["spf[2]=2", "spf[4]=2", "spf[6]=2", "φ(n)", "μ(n)"],
      concept: ["Unique SPF m = p_min · i", "Multiplicative f(ab)=f(a)f(b)", "Dirichlet Ring (f * g)"],
      formula: "μ * 1 = ε ⟺ ∑_{d | n} μ(d) = [n == 1]",
      boxes: ["Euler O(n) Linear Sieve", "64-Bit Miller-Rabin (12 bases)", "Extended Euclid & CRT", "Möbius Floor-Block √n"],
      app: ["PON: 64-Bit Primality", "ETF / DIVSUM: Sieve Tables", "NUMTHEO01: Factorial Mod"],
      mathFormula: "$$(f * g)(n) = \\sum_{d \\mid n} f(d)\\,g(n/d), \\qquad \\sum_{i=1}^{N}\\sum_{j=1}^{N}[\\gcd(i,j)=1] = \\sum_{d=1}^{N} \\mu(d) \\lfloor N/d \\rfloor^2$$",
      mathCaption: "Euler linear sieve ($p = \\text{spf}(m)$ break), deterministic 64-bit Miller-Rabin, and Dirichlet convolution $\\mu * \\mathbf{1} = \\varepsilon$.",
      synthCode: `proc sumFloorQuotients(n: int64): int64 =\n  var l = 1'i64\n  while l <= n:\n    let q = n div l\n    let r = n div q\n    result += (r - l + 1) * q\n    l = r + 1\ndoAssert sumFloorQuotients(10) == 27`,
      synthTrace: "Hyperbola blocking groups identical quotients q = ⌊n/l⌋ up to r = ⌊n/q⌋ in O(√n) steps (4 blocks for n = 10)."
    },
    "geometry": {
      kind: "graph",
      sampleCells: ["p₀(0,0)", "p₁(10,0)", "p₂(10,5)", "cross > 0"],
      concept: ["Signed Area Cross Product", "CCW Orientation > 0", "Shoelace 2·Area ∈ ℤ"],
      formula: "cross(A, B, C) = (B_x - A_x)(C_y - A_y) - (B_y - A_y)(C_x - A_x)",
      boxes: ["64-Bit Integer Predicates", "Andrew Monotone Chain", "Rotating Calipers O(n)", "Sweep-Line Event Queue"],
      app: ["BSHEEP: Degenerate Hull", "KPPOLY: Orthogonal Projections", "CH3D / ROLLBALL: 3D Geometry"],
      mathFormula: "$$\\vec{AB} \\times \\vec{AC} = \\det\\begin{bmatrix} B_x - A_x & C_x - A_x \\\\ B_y - A_y & C_y - A_y \\end{bmatrix}, \\qquad 2\\,\\text{Area}(P) = \\left|\\sum_{i=0}^{n-1} (x_i y_{i+1} - x_{i+1} y_i)\\right|$$",
      mathCaption: "Exact 64-bit orientation determinant $\\det[B-A, C-A]$ and Andrew's monotone chain lower/upper envelopes.",
      synthCode: `proc twicePolygonArea(pts: seq[tuple[x, y: int64]]): int64 =\n  for i in 0 ..< pts.len:\n    let a = pts[i]\n    let b = pts[(i + 1) mod pts.len]\n    result += a.x * b.y - b.x * a.y\n  if result < 0: result = -result\ndoAssert twicePolygonArea(@[(0'i64, 0'i64), (4'i64, 0'i64), (4'i64, 3'i64)]) == 12`,
      synthTrace: "Right triangle (0,0)-(4,0)-(4,3) has exact integer 2·Area = |0 + 12 + 0| = 12 (Area = 6)."
    },
    "flows": {
      kind: "graph",
      sampleCells: ["s → u (3/3)", "u → v (2/2)", "rev (-c)", "Min-Cut"],
      concept: ["Residual Network G_f", "BFS Level Graph", "Blocking Flow + ptr[u]"],
      formula: "Max Flow = Min s-t Cut;   Unit Network Dinic = O(E √V)",
      boxes: ["Dinic Current-Arc ptr[u]", "König Min Cover = Matching", "Project Selection Cut", "Primal-Dual MCMF φ(u)"],
      app: ["ANGELS: Row/Col Segments", "ASSIGN4: Transportation MCMF", "RESOURCE: Min-Cost Walk Cover"],
      mathFormula: "$$|f_{\\max}| = \\min_{(S, T)} c(S, T), \\qquad \\text{MaxIndependentSet}_{\\text{bipartite}} = |V| - \\text{MaxMatching}$$",
      mathCaption: "Max-flow min-cut theorem, Hopcroft-Karp/Dinic $O(E\\sqrt{V})$ unit bound, and reduced-cost potentials.",
      synthCode: `proc maxClosureProfit(profits: seq[int], deps: seq[tuple[u, v: int]]): int =\n  let n = profits.len\n  for mask in 0 ..< (1 shl n):\n    var valid = true\n    for (u, v) in deps:\n      if ((mask shr u) and 1) == 1 and ((mask shr v) and 1) == 0: valid = false\n    if valid:\n      var s = 0\n      for i in 0 ..< n:\n        if ((mask shr i) and 1) == 1: s += profits[i]\n      result = max(result, s)\ndoAssert maxClosureProfit(@[10, -4, 6, -9], @[(0, 1), (2, 3)]) == 6`,
      synthTrace: "Project 0 (+10) requires 1 (-4) ⇒ net +6; project 2 (+6) requires 3 (-9) ⇒ net -3. Optimal closed subset {0, 1} yields +6."
    },
    "divide-and-conquer": {
      kind: "tree",
      sampleCells: ["Centroid c", "Sub ≤ N/2", "CDQ [l,mid]", "ω_N^k FFT"],
      concept: ["Balanced Split ≤ N/2", "Cross-Boundary Combine", "Roots of Unity ω_N^k"],
      formula: "T(N) = 2 T(N/2) + O(N log N) = Θ(N log² N)",
      boxes: ["Centroid Tree (h ≤ log₂ N)", "CDQ 3D Partial Order", "Cooley-Tukey FFT/NTT", "Walsh-Hadamard XOR/OR"],
      app: ["QTREE5 / QTREE4: Centroid Heaps", "VFMUL: 300,000-Digit FFT", "FTOUR: Graph Cycles"],
      mathFormula: "$$(P * Q)_k = \\sum_{i+j=k} P_i Q_j = \\text{IDFT}_N\\!\\left(\\text{DFT}_N(P) \\odot \\text{DFT}_N(Q)\\right)_k$$",
      mathCaption: "Centroid LCA path separation, 3D CDQ time-splitting, and $O(N \\log N)$ Fourier/Hadamard transforms.",
      synthCode: `proc fwhtXor(a: var seq[int64], invert: bool) =\n  let n = a.len\n  var len = 1\n  while len < n:\n    var i = 0\n    while i < n:\n      for j in 0 ..< len:\n        let u = a[i + j]; let v = a[i + j + len]\n        a[i + j] = u + v; a[i + j + len] = u - v\n      i += len shl 1\n    len = len shl 1\n  if invert:\n    for i in 0 ..< n: a[i] = a[i] div int64(n)\nvar p = @[1'i64, 2, 3, 4]; var q = @[1'i64, 0, 1, 0]\nfwhtXor(p, false); fwhtXor(q, false)\nfor i in 0 ..< 4: p[i] *= q[i]\nfwhtXor(p, true)\ndoAssert p == @[4'i64, 6, 4, 6]`,
      synthTrace: "Fast Walsh-Hadamard XOR convolution of [1,2,3,4] and [1,0,1,0] computes c_k = ∑_{i xor j = k} a_i b_j = @[4, 6, 4, 6]."
    },
    "contest-craft": {
      kind: "bars",
      sampleCells: ["TLE 150", "Matrix 87", "WA 59", "RE 13", "Cap 12"],
      concept: ["939-Submission Taxonomy", "Independent Brute Oracle", "20-Class Level-2 Gate"],
      formula: "slowest_ms ≤ 0.60 × limit_ms  ∧  unique_cases ≥ 60  ∧  seeds ≥ 32",
      boxes: ["Pre-Flight Matrix & Cap", "Prüfer / Chain / Star Gen", "Delta-Debug Shrinker", "SHA-256 Gate Artifact"],
      app: ["UJ: 512 B Cap Discovery", "PRIME1: 60% Safety Margin", "11_state: Dirty Global Trap"],
      mathFormula: "$$\\text{GatePass} \\iff (\\text{exit} = 0) \\land \\left(\\frac{T_{\\max}}{T_{\\text{judge}}} \\le 0.60\\right) \\land (|\\text{Classes}| = 20) \\land (|\\text{Cases}| \\ge 60)$$",
      mathCaption: "Empirical failure taxonomy ($44.5\\%$ TLE, $25.8\\%$ language matrix, $17.5\\%$ WA) and 20-class gate invariant.",
      synthCode: `proc stressVerify(trials: int): int =\n  var seed = 20261210'u64\n  for _ in 0 ..< trials:\n    seed = seed * 6364136223846793005'u64 + 1'u64\n    let n = int((seed shr 32) mod 50'u64) + 1\n    let fastAns = n * (n + 1) div 2\n    var bruteAns = 0\n    for i in 1 .. n: bruteAns += i\n    doAssert fastAns == bruteAns\n    result += 1\ndoAssert stressVerify(100) == 100`,
      synthTrace: "Deterministic 64-bit LCG stress harness cross-checks 100 generated instances against an independent brute-force oracle."
    }
  };

  function buildSchemaSvg(lessonId, stageIndex, lessonTitle) {
    const sc = CHAPTER_SCHEMAS[lessonId] || CHAPTER_SCHEMAS["counting-work"];
    const stageTitles = [
      "First pass — the situation, in plain words",
      "Second pass — how it works, step by step",
      "Third pass — the precise rule and why it holds",
      "Fourth pass — making it fast and correct",
      "Fifth pass — where it appears in real problems"
    ];

    if (stageIndex === 0) {
      let s = "";
      const items = sc.concept;
      const wBox = Math.floor((640 - (items.length - 1) * 24) / items.length);
      items.forEach((lbl, i) => {
        const x = 20 + i * (wBox + 24);
        s += rect(x, 16, wBox, 44, i === items.length - 1 ? "var(--brand)" : "var(--surface-2)", "var(--accent)", 9);
        s += txt(x + wBox / 2, 30, `CONCEPT 0${i + 1}`, i === items.length - 1 ? "var(--accent-2)" : "var(--muted)", 9, 700);
        s += txt(x + wBox / 2, 47, lbl, i === items.length - 1 ? "#fff" : "var(--text)", 11, 700, "middle", false);
        if (i < items.length - 1) {
          s += line(x + wBox + 2, 38, x + wBox + 22, 38, "var(--accent)", 2);
        }
      });
      const cells = sc.sampleCells || [];
      const cw = Math.floor(620 / Math.max(1, cells.length));
      cells.forEach((c, idx) => {
        const cx = 30 + idx * cw;
        s += rect(cx, 74, cw - 8, 30, idx === cells.length - 1 ? "var(--surface-3)" : "var(--bg)", "var(--border-strong)", 6);
        s += txt(cx + (cw - 8) / 2, 89, c, "var(--accent)", 10.5, 650, "middle", true);
      });
      return svgWrap(680, 118, `${lessonTitle}: ${stageTitles[0]}`, s, sc.mathCaption);
    }

    if (stageIndex === 1) {
      let s = "";
      s += rect(20, 14, 640, 82, "var(--surface-2)", "var(--brand-2)", 12);
      s += txt(340, 32, "FUNDAMENTAL INVARIANT & STRUCTURAL IDENTITY", "var(--accent)", 10, 800);
      s += txt(340, 56, sc.formula, "var(--text)", 12.5, 700, "middle", true);
      s += txt(340, 80, "Precondition ⟹ Invariant Preservation ⟹ Exact Postcondition Certificate", "var(--muted)", 10.5, 500, "middle", false);
      return svgWrap(680, 110, `${lessonTitle}: ${stageTitles[1]}`, s, sc.mathCaption);
    }

    if (stageIndex === 2) {
      let s = "";
      sc.boxes.forEach((lbl, i) => {
        const x = 20 + i * 162;
        s += rect(x, 18, 148, 68, i === 3 ? "var(--brand)" : "var(--surface-2)", i === 3 ? "var(--accent)" : "var(--border-strong)", 9);
        s += txt(x + 74, 36, `ARCH 0${i + 1}`, i === 3 ? "var(--accent-2)" : "var(--brand-2)", 9.5, 700);
        s += txt(x + 74, 58, lbl, i === 3 ? "#fff" : "var(--text)", 11, 650, "middle", false);
      });
      return svgWrap(680, 104, `${lessonTitle}: ${stageTitles[2]}`, s, sc.mathCaption);
    }

    if (stageIndex === 3) {
      let s = "";
      sc.app.forEach((lbl, i) => {
        const x = 24 + i * 216;
        s += circle(x + 22, 52, 16, "var(--brand)", "var(--accent)", 2);
        s += txt(x + 22, 52, `S${i + 1}`, "#fff", 10.5, 700);
        s += rect(x + 46, 22, 154, 60, "var(--surface-2)", "var(--border-strong)", 8);
        s += txt(x + 123, 41, "SPOJ REDUCTION", "var(--accent)", 9, 700);
        s += txt(x + 123, 60, lbl, "var(--text)", 10.5, 650, "middle", true);
      });
      return svgWrap(680, 104, `${lessonTitle}: ${stageTitles[3]}`, s, sc.mathCaption);
    }

    let s = "";
    const gates = ["1. Proof Invariant", "2. Brute Oracle", "3. 20-Class Suite", "4. ≤ 60% Time Gate", "5. Judge AC"];
    gates.forEach((g, i) => {
      const x = 18 + i * 131;
      s += rect(x, 22, 118, 58, i === 4 ? "var(--ok)" : "var(--surface-2)", i === 4 ? "var(--ok)" : "var(--accent)", 9);
      s += txt(x + 59, 41, `GATE 0${i + 1}`, i === 4 ? "#04120c" : "var(--accent)", 9, 800);
      s += txt(x + 59, 59, g, i === 4 ? "#04120c" : "var(--text)", 10.5, 700, "middle", false);
      if (i < 4) s += line(x + 118, 51, x + 131, 51, "var(--accent)", 1.8);
    });
    return svgWrap(680, 104, `${lessonTitle}: ${stageTitles[4]}`, s, sc.mathCaption);
  }

  window.getLayerDiagram = function (lessonId, index, lessonTitle) {
    return buildSchemaSvg(lessonId, index, lessonTitle || lessonId);
  };

  window.getChapterSchema = function (lessonId) {
    return CHAPTER_SCHEMAS[lessonId] || CHAPTER_SCHEMAS["counting-work"];
  };
})();
