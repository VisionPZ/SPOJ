ACADEMY.register({
  id: "graph-traversal",
  stage: "graphs",
  title: "Graph Representations, DFS Classification & Topological Order",
  subtitle: "Compressed-sparse-row (CSR) flat stars, the White-Path Theorem, and Kahn's DAG ordering.",
  minutes: 22,
  level: 2,
  tags: ["bfs", "dfs", "csr", "topological-sort", "white-path-theorem"],
  objectives: [
    "Replace pointer-heavy seq[seq[int]] adjacency lists with cache-contiguous flat Forward-Star / CSR arrays",
    "Classify directed edges into Tree, Back, Forward, and Cross edges via 3-color DFS and entry/exit intervals",
    "Prove cycle-detection equivalence and compute lexicographically smallest topological orders"
  ],
  body: `
<p>Following connections until nothing new appears is the simplest useful algorithm on a graph. This chapter shows how one small choice — queue or stack — produces two different orders, and what each order is good for.</p>
<p>The last layer is about noticing that a problem is a graph at all.</p>
`,
  lab: "bfs",
  code: [{
    title: "Flat Forward-Star graph + Iterative 3-color cycle detector & Kahn's topological sort in Nim",
    lang: "nim",
    text: `type FlatGraph = object
  head, toNode, nextEdge, indeg: seq[int32]

proc initGraph(n, maxEdges: int): FlatGraph =
  result.head = newSeq[int32](n)
  for i in 0 ..< n: result.head[i] = -1
  result.toNode = newSeqOfCap[int32](maxEdges)
  result.nextEdge = newSeqOfCap[int32](maxEdges)
  result.indeg = newSeq[int32](n)

proc addEdge(g: var FlatGraph, u, v: int) =
  let e = int32(g.toNode.len)
  g.toNode.add int32(v)
  g.nextEdge.add g.head[u]
  g.head[u] = e
  g.indeg[v] += 1

proc kahnTopologicalOrder(g: FlatGraph): seq[int] =
  let n = g.head.len
  var deg = g.indeg
  var q: seq[int]
  for u in 0 ..< n:
    if deg[u] == 0: q.add u
  var headIdx = 0
  while headIdx < q.len:
    let u = q[headIdx]; headIdx += 1
    result.add u
    var e = g.head[u]
    while e != -1:
      let v = int(g.toNode[e])
      deg[v] -= 1
      if deg[v] == 0: q.add v
      e = g.nextEdge[e]

var g = initGraph(5, 6)
g.addEdge(0, 2); g.addEdge(0, 1); g.addEdge(1, 3); g.addEdge(2, 3); g.addEdge(3, 4)
let topo = kahnTopologicalOrder(g)
doAssert topo.len == 5
echo "topological order (DAG verified): ", topo`,
    note: "<strong>Dual cycle certification:</strong> If the graph contains a directed cycle, no vertex on that cycle ever reaches <code>deg[v] == 0</code>, so <code>kahnTopologicalOrder</code> returns fewer than <code>n</code> vertices!"
  }, {
    title: "From the repository: POUR1's implicit state-graph cycle shortcut (number-theory/POUR1/solution.nim)",
    lang: "nim",
    text: `const stepCeiling = 1 shl 20

proc stepsFor(firstCapacity, secondCapacity, target: int): int =
  var firstAmount = 0
  var secondAmount = 0
  var stepCount = 0
  while stepCount < stepCeiling:
    if firstAmount == target or secondAmount == target:
      return stepCount
    if firstAmount == 0:
      firstAmount = firstCapacity
    elif secondAmount == secondCapacity:
      secondAmount = 0
    else:
      var poured = firstAmount
      if secondCapacity - secondAmount < poured:
        poured = secondCapacity - secondAmount
      firstAmount = firstAmount - poured
      secondAmount = secondAmount + poured
    stepCount = stepCount + 1
  return -1`,
    note: "<strong>Why state-graph structure beats blind BFS:</strong> In <code>POUR1</code>, every boundary state <code>(a, b)</code> has degree 2, making the entire reachable state space a single cycle traversed in two opposite directions."
  }],
  caseStudy: {
    code: "POUR1",
    path: "number-theory/POUR1",
    title: "Pouring Water (Implicit State Graph vs Bezout Cycle)",
    text: "On an implicit state space of vessel amounts (x, y) ∈ [0..a] × [0..b], every valid move leaves at least one vessel full or empty, reducing the state space from O(a·b) to O(a + b) boundary states forming a single cycle. By Bézout's identity, target c is reachable iff c ≤ max(a, b) and gcd(a, b) divides c."
  },
  pitfalls: [
    "Marking vertices visited upon popping from the BFS queue instead of upon pushing, which enqueues duplicate vertices O(E) times.",
    "Using recursive DFS on graphs with N = 100,000 vertices on platforms with an 8 MB stack limit.",
    "Testing for directed cycles with a 2-state visited array instead of a 3-color (White/Gray/Black) active-stack flag; cross edges to already finished Black vertices are not cycles!"
  ],
  practice: [
    { code: "POUR1", path: "number-theory/POUR1" },
    { code: "EN", path: "graphs-trees/EN" },
    { code: "BITMAP", path: "graphs-trees/BITMAP" }
  ],
  quiz: {
    question: "Why does a 2-state `visited[v]` boolean fail to detect cycles in a directed graph during DFS?",
    options: [
      "Because an edge u -> v to a previously visited vertex v is a cycle ONLY if v is currently an ancestor on the active recursion stack (Gray); if v has already finished (Black), u -> v is a harmless cross or forward edge",
      "Because directed graphs have no back edges",
      "Because DFS visits vertices in topological order",
      "Because `visited` must store the vertex degree"
    ],
    answer: 0,
    explanation: "In an undirected graph, every non-parent visited neighbour is an ancestor (no cross edges exist). In a directed graph, cross edges to finished subtrees are common and do not form cycles."
  }
});

ACADEMY.register({
  id: "graph-connectivity",
  stage: "graphs",
  title: "SCCs, Biconnected Components, 2-SAT & Dominator Trees",
  subtitle: "Tarjan's low-link theorem, condensation DAGs, implication duality, and Lengauer-Tarjan dominators.",
  minutes: 25,
  level: 4,
  tags: ["tarjan", "scc", "bridges", "articulation-points", "2-sat", "dominator-tree"],
  objectives: [
    "Prove Tarjan's low-link invariant low[u] and extract Strongly Connected Components in one O(V + E) pass",
    "Distinguish directed SCCs (guarding cross edges with onStack) from undirected Bridges and Articulation Points",
    "Solve Boolean 2-SAT in O(V + E) via skew-symmetric implication graphs and understand Dominator Trees (BIA / EN)"
  ],
  body: `
<p>In a one-way network, some groups can reach each other in a circle. Collapsing each circle into one node makes the whole map acyclic and far easier to reason about.</p>
<p>This chapter finds those circles in a single pass, then handles the related questions about bridges and forced waypoints.</p>
`,
  lab: "tarjan",
  code: [{
    title: "Complete Tarjan SCC + O(V + E) 2-SAT solver in Nim",
    lang: "nim",
    text: `type TwoSat = object
  n: int
  adj: seq[seq[int]]

proc initTwoSat(vars: int): TwoSat =
  result.n = vars
  result.adj = newSeq[seq[int]](2 * vars)

proc lit(v: int, isTrue: bool): int =
  if isTrue: 2 * v else: 2 * v + 1

proc addOrClause(ts: var TwoSat, u: int, uVal: bool, v: int, vVal: bool) =
  let lu = lit(u, uVal)
  let lv = lit(v, vVal)
  ts.adj[lu xor 1].add lv
  ts.adj[lv xor 1].add lu

proc solve(ts: TwoSat): tuple[ok: bool, assign: seq[bool]] =
  let total = 2 * ts.n
  var dfn = newSeq[int](total)
  var low = newSeq[int](total)
  var scc = newSeq[int](total)
  var onStack = newSeq[bool](total)
  for i in 0 ..< total: dfn[i] = -1; scc[i] = -1
  var st: seq[int]
  var timer = 0
  var sccCount = 0

  proc dfs(u: int) =
    dfn[u] = timer; low[u] = timer; timer += 1
    st.add u; onStack[u] = true
    for v in ts.adj[u]:
      if dfn[v] == -1:
        dfs(v)
        low[u] = min(low[u], low[v])
      elif onStack[v]:
        low[u] = min(low[u], dfn[v])
    if low[u] == dfn[u]:
      while true:
        let w = st.pop()
        onStack[w] = false
        scc[w] = sccCount
        if w == u: break
      sccCount += 1

  for i in 0 ..< total:
    if dfn[i] == -1: dfs(i)
  result.assign = newSeq[bool](ts.n)
  for i in 0 ..< ts.n:
    if scc[2 * i] == scc[2 * i + 1]:
      return (false, @[])
    result.assign[i] = scc[2 * i] < scc[2 * i + 1]
  result.ok = true

var sat = initTwoSat(3)
sat.addOrClause(0, true, 1, true)
sat.addOrClause(0, false, 2, true)
sat.addOrClause(1, false, 2, false)
let res = sat.solve()
doAssert res.ok
echo "2-SAT assignment: ", res.assign`,
    note: "<strong>Why scc[2*i] < scc[2*i + 1] works:</strong> Tarjan seals sink SCCs first (giving them smaller <code>sccCount</code> IDs). Choosing the literal in the later topological component prevents any implication <code>True → False</code>."
  }],
  caseStudy: {
    code: "BREAK",
    path: "graphs-trees/BREAK",
    title: "Breaking In (SCC Condensation + Bitset DAG Reachability)",
    text: "Given N ≤ 9,000 servers and M ≤ 52,000 directed trust links, find which servers expose the largest number of servers when compromised. Reversing edges turns trust exposure into reachability; collapsing SCCs produces a condensation DAG where every vertex in an SCC shares the same reachability set, and propagating 141-word uint64 bitsets in reverse topological order solves all 9,000 sources in 0.04 s."
  },
  pitfalls: [
    "In directed Tarjan SCC, updating low[u] = min(low[u], dfn[v]) without checking `if onStack[v]`: a cross edge to an already sealed SCC must be ignored!",
    "In undirected bridge/articulation Tarjan, confusing `low[v] > dfn[u]` (bridge) with `low[v] >= dfn[u]` (articulation point), or forgetting the root's ≥ 2 children rule.",
    "In condensation DAGs, forgetting to deduplicate parallel edges between SCCs before running DP or bitset unions."
  ],
  practice: [
    { code: "BREAK", path: "graphs-trees/BREAK" },
    { code: "BLOCKS", path: "graphs-trees/BLOCKS" },
    { code: "BUZZ", path: "graphs-trees/BUZZ" },
    { code: "BIA", path: "graphs-trees/BIA" },
    { code: "EN", path: "graphs-trees/EN" }
  ],
  quiz: {
    question: "In Tarjan's directed SCC algorithm, why is it catastrophic to omit the `elif onStack[v]:` check when updating `low[u] = min(low[u], dfn[v])`?",
    options: [
      "Without `onStack[v]`, a cross edge to an already completed SCC with a small `dfn[v]` falsely pulls `low[u]` down below `dfn[u]`, merging disjoint components together",
      "Because `dfn[v]` is negative for unvisited vertices",
      "Because tree edges have `onStack[v] == false`",
      "Because it causes a stack overflow"
    ],
    answer: 0,
    explanation: "A visited vertex v with dfn[v] < dfn[u] can belong to a completely separate branch that has already been popped and sealed as its own SCC (a cross edge with no path back to u). Only vertices still on the active stack can reach u."
  }
});

ACADEMY.register({
  id: "shortest-paths",
  stage: "graphs",
  title: "Shortest Paths, Potentials & State-Space Expansion",
  subtitle: "Dijkstra, 0-1 BFS, Johnson's potentials, difference constraints, and layered graphs.",
  minutes: 24,
  level: 3,
  tags: ["dijkstra", "0-1-bfs", "bellman-ford", "floyd-warshall", "potentials"],
  objectives: [
    "Prove Dijkstra's greedy settlement invariant and implement 0-1 / Dial's BFS for bounded weights",
    "Solve systems of difference constraints x_v - x_u <= w_e and detect negative cycles via Bellman-Ford",
    "Construct product state graphs V × State (bitmasks, coupons, k-shortest, parity) and Johnson's reweighting"
  ],
  body: `
<p>Every shortest-path method rests on one question: can I improve my neighbour by coming through me? This chapter shows that repeating the question in the right order solves the problem, and explains exactly when the order fails.</p>
<p>It ends with the modelling trick that handles costs depending on where you have already been.</p>
`,
  lab: "dijkstra",
  code: [{
    title: "0-1 BFS (deque) + Layered Coupon Dijkstra in Nim",
    lang: "nim",
    text: `import deques, heapqueue

proc zeroOneBfs(n, src: int, adj: seq[seq[tuple[to, w: int]]]): seq[int] =
  result = newSeq[int](n)
  for i in 0 ..< n: result[i] = high(int) div 2
  result[src] = 0
  var dq = initDeque[int]()
  dq.addLast src
  while dq.len > 0:
    let u = dq.popFirst()
    for (v, w) in adj[u]:
      if result[u] + w < result[v]:
        result[v] = result[u] + w
        if w == 0: dq.addFirst v
        else: dq.addLast v

proc layeredDijkstra(n, maxK, src: int, adj: seq[seq[tuple[to, w: int]]]): seq[seq[int64]] =
  result = newSeq[seq[int64]](n)
  for u in 0 ..< n:
    result[u] = newSeq[int64](maxK + 1)
    for k in 0 .. maxK: result[u][k] = high(int64) div 4
  var pq = initHeapQueue[(int64, int, int)]()
  result[src][0] = 0
  pq.push((0'i64, src, 0))
  while pq.len > 0:
    let (d, u, k) = pq.pop()
    if d != result[u][k]: continue
    for (v, w) in adj[u]:
      if d + w < result[v][k]:
        result[v][k] = d + w
        pq.push((result[v][k], v, k))
      if k < maxK and d < result[v][k + 1]:
        result[v][k + 1] = d
        pq.push((d, v, k + 1))

let graph = @[
  @[(1, 10), (2, 1)],
  @[(3, 1)],
  @[(1, 1), (3, 100)],
  @[]
]
let d = layeredDijkstra(4, 1, 0, graph)
echo "shortest to 3 with 0 coupons=", d[3][0], " with 1 free edge=", d[3][1]`,
    note: "<strong>Why 0-1 BFS is O(V + E):</strong> At any instant, the deque holds at most two distinct distance layers <code>[d, d, ..., d+1, d+1]</code>. Pushing 0-weight edges to the front and 1-weight edges to the back preserves sorted order without a heap."
  }],
  caseStudy: {
    code: "MMINPAID",
    path: "graphs-trees/MMINPAID",
    title: "Paid Roads (Dijkstra over V × 2^V Bitmask States)",
    text: "Road i from a_i to b_i charges discounted price P_i if city c_i has already been visited, and R_i otherwise. Because N ≤ 10, lifting each city u to (u, visitedMask) produces at most 10 × 1024 = 10,240 states with non-negative transitions, solved by Dijkstra in under 5 ms."
  },
  pitfalls: [
    "Initializing distances to high(int64) and computing d + w without dividing the infinity sentinel by 4, causing signed 64-bit wrap-around to negative numbers.",
    "Running Dijkstra on a graph with negative edges using the lazy-deletion guard (which turns exponential on negative-weight gadgets).",
    "In Floyd-Warshall, putting the intermediate vertex k as the innermost loop instead of the outermost loop `for k in 0..<n`."
  ],
  practice: [
    { code: "MMINPAID", path: "graphs-trees/MMINPAID" },
    { code: "AROAD", path: "graphs-trees/AROAD" },
    { code: "SHPATH", path: "graphs-trees/SHPATH" }
  ],
  quiz: {
    question: "In Johnson's potential reweighting w_φ(u, v) = w(u, v) + φ(u) - φ(v), why does replacing w with w_φ leave the shortest path between any s and t unchanged?",
    options: [
      "Along any s -> t path P, the intermediate potentials telescope, so w_φ(P) = w(P) + φ(s) - φ(t); since φ(s) - φ(t) is a constant independent of the chosen path between s and t, path ordering is preserved",
      "Because φ(u) is always zero on shortest paths",
      "Because Dijkstra ignores φ(u)",
      "Because potentials only affect cycles"
    ],
    answer: 0,
    explanation: "Telescoping sums add the same constant offset φ(s) - φ(t) to every s-t path, while choosing φ(u) = dist(SuperSource, u) via Bellman-Ford guarantees w_φ(u, v) >= 0 for every edge."
  }
});

ACADEMY.register({
  id: "dp-foundations",
  stage: "graphs",
  title: "Dynamic Programming I: State Spaces, DAGs & Matrix Lifting",
  subtitle: "Bellman optimality equations, state-minimality proofs, and O(k³ log n) semiring exponentiation.",
  minutes: 22,
  level: 3,
  tags: ["dp", "dag", "matrix-exponentiation", "tropical-semiring", "lis"],
  objectives: [
    "Specify any DP as a DAG over a minimal Markovian state space and prove acyclicity",
    "Solve Longest Increasing Subsequence in O(n log n) via patience-sorting tails and reconstruct the sequence",
    "Accelerate linear and tropical (min, +) recurrences to O(k³ log N) via matrix exponentiation"
  ],
  body: `
<p>When the same small question keeps coming back, write the answer down. That single habit turns an exponential recursion into a linear table. This chapter builds a notebook for a familiar number sequence, then shows how to design the questions so the notebook stays small.</p>
<p>Two worked examples keep it concrete throughout.</p>
`,
  lab: "lis",
  code: [{
    title: "O(n log n) Longest Increasing Subsequence with exact reconstruction in Nim",
    lang: "nim",
    text: `proc lisReconstruct(a: seq[int]): seq[int] =
  if a.len == 0: return @[]
  var tailsVal: seq[int]
  var tailsIdx: seq[int]
  var parent = newSeq[int](a.len)
  for i, x in a:
    var lo = 0
    var hi = tailsVal.len
    while lo < hi:
      let mid = lo + (hi - lo) div 2
      if tailsVal[mid] < x: lo = mid + 1
      else: hi = mid
    if lo == tailsVal.len:
      tailsVal.add x
      tailsIdx.add i
    else:
      tailsVal[lo] = x
      tailsIdx[lo] = i
    parent[i] = if lo > 0: tailsIdx[lo - 1] else: -1

  var cur = tailsIdx[^1]
  while cur != -1:
    result.add a[cur]
    cur = parent[cur]
  for i in 0 ..< result.len div 2:
    swap(result[i], result[result.len - 1 - i])

let seqIn = @[10, 9, 2, 5, 3, 7, 101, 18]
echo "O(n log n) LIS reconstructed: ", lisReconstruct(seqIn)`,
    note: "<strong>Why tailsVal alone is not the subsequence:</strong> <code>tailsVal</code> gets overwritten in place by smaller future elements; storing <code>tailsIdx[lo]</code> and linking <code>parent[i] = tailsIdx[lo - 1]</code> preserves the true predecessor chain."
  }, {
    title: "Tropical (min, +) and Modular (+, *) Matrix Exponentiation in Nim",
    lang: "nim",
    text: `const INF = high(int64) div 4
type Matrix = seq[seq[int64]]

proc mulTropical(a, b: Matrix): Matrix =
  let n = a.len
  result = newSeq[seq[int64]](n)
  for i in 0 ..< n:
    result[i] = newSeq[int64](n)
    for j in 0 ..< n: result[i][j] = INF
    for k in 0 ..< n:
      if a[i][k] >= INF: continue
      for j in 0 ..< n:
        result[i][j] = min(result[i][j], a[i][k] + b[k][j])

proc powTropical(baseMat: Matrix, steps: int64): Matrix =
  let n = baseMat.len
  result = newSeq[seq[int64]](n)
  for i in 0 ..< n:
    result[i] = newSeq[int64](n)
    for j in 0 ..< n: result[i][j] = (if i == j: 0'i64 else: INF)
  var b = baseMat
  var e = steps
  while e > 0:
    if (e and 1) == 1: result = mulTropical(result, b)
    e = e shr 1
    if e > 0: b = mulTropical(b, b)

let adj = @[
  @[INF, 2'i64, 5'i64],
  @[3'i64, INF, 1'i64],
  @[1'i64, 4'i64, INF]
]
let walk10 = powTropical(adj, 10)
echo "min weight 10-edge walk 0 -> 2: ", walk10[0][2]`,
    note: "<strong>Cache loop order (i, k, j):</strong> Putting <code>k</code> before <code>j</code> and skipping <code>a[i][k] &gt;= INF</code> scans <code>b[k][j]</code> sequentially along row <code>k</code>, speeding up <code>k³</code> multiplication by 3–5×."
  }],
  caseStudy: {
    code: "FIBOSUM",
    path: "number-theory/FIBOSUM",
    title: "Fibonacci Sum via 2×2 Matrix Exponentiation",
    text: "Using the telescoping identity ∑_{k=0}^n F_k = F_{n+2} - 1, any range sum ∑_{k=N}^M F_k mod 10^9+7 reduces to two evaluations of the 2×2 transition matrix [[1, 1], [1, 0]]^k in O(log M) multiplications."
  },
  pitfalls: [
    "Printing the `tailsVal` array directly as the LIS answer instead of reconstructing via `parent[i] = tailsIdx[lo - 1]`.",
    "Using lower_bound (`<`) instead of upper_bound (`<=`) when the problem asks for Longest Non-Decreasing Subsequence (LNDS).",
    "In tropical matrix power, initializing the identity matrix with all zeros instead of 0 on the diagonal and +INF off the diagonal!"
  ],
  practice: [
    { code: "FIBOSUM", path: "number-theory/FIBOSUM" },
    { code: "ALTSEQ", path: "dynamic-programming/ALTSEQ" },
    { code: "BRDGHRD", path: "dynamic-programming/BRDGHRD" }
  ],
  quiz: {
    question: "What is the multiplicative identity matrix for the tropical semiring (min, +)?",
    options: [
      "0 on the main diagonal and +∞ everywhere off the diagonal",
      "1 on the main diagonal and 0 everywhere off the diagonal",
      "0 everywhere",
      "+∞ on the main diagonal and 0 off the diagonal"
    ],
    answer: 0,
    explanation: "In (min, +), the 'addition' identity is +∞ (since min(x, +∞) = x) and the 'multiplication' identity is 0 (since x + 0 = x). Thus the identity matrix has 0 on the diagonal and +∞ off-diagonal."
  }
});

ACADEMY.register({
  id: "dp-shapes",
  stage: "graphs",
  title: "Dynamic Programming II: Knapsack, Intervals, Bitmasks & Broken-Profile",
  subtitle: "Binary-grouped knapsacks, 3^n submask enumeration, digit automata, and grid profiles.",
  minutes: 25,
  level: 4,
  tags: ["knapsack", "interval-dp", "bitmask-dp", "broken-profile", "digit-dp"],
  objectives: [
    "Master the loop-direction duality between 0/1, unbounded, and binary-grouped bounded knapsacks",
    "Enumerate all submasks of all masks in O(3^n) and compress redundant coordinates in bitmask DP (ASSIGN)",
    "Formulate broken-profile / grid-component DPs for independent sets on multiplicative lattices (TFSETS)"
  ],
  body: `
<p>Most table-based problems are one of a handful of shapes. Learning the shapes tells you the dimensions of the table and the direction of the loop before you think about the problem at all.</p>
<p>This chapter walks the two most common shapes in detail and the two that are hardest to spot.</p>
`,
  lab: "knapsack",
  code: [{
    title: "From the repository: ASSIGN bitmask DP in O(2^n * n) (dynamic-programming/ASSIGN/README.md)",
    lang: "nim",
    text: `import bitops

proc countAssignments(n: int, likedMask: seq[int]): int64 =
  let totalMasks = 1 shl n
  var dp = newSeq[int64](totalMasks)
  dp[0] = 1
  for mask in 0 ..< totalMasks - 1:
    let ways = dp[mask]
    if ways == 0: continue
    let student = countSetBits(mask)
    var choices = likedMask[student] and (not mask)
    while choices != 0:
      let lowBit = choices and (-choices)
      dp[mask or lowBit] += ways
      choices = choices xor lowBit
  return dp[totalMasks - 1]

let likes = @[0b111, 0b111, 0b111]
doAssert countAssignments(3, likes) == 6
echo "ASSIGN 3x3 all-ones = ", countAssignments(3, likes)`,
    note: "<strong>Hardware bit-parallel inner loop:</strong> Instead of looping <code>topic in 0 ..&lt; n</code> and checking bits, <code>choices = likedMask[student] and (not mask)</code> isolates only valid topics and strips set bits via <code>lowBit = choices and (-choices)</code>."
  }, {
    title: "O(3^n) submask enumeration & Bounded Knapsack binary grouping in Nim",
    lang: "nim",
    text: `proc boundedKnapsack(cap: int, items: seq[tuple[w, v, count: int]]): int64 =
  var dp = newSeq[int64](cap + 1)
  for item in items:
    var rem = item.count
    var k = 1
    while rem > 0:
      let take = min(k, rem)
      let bw = item.w * take
      let bv = int64(item.v) * int64(take)
      for c in countdown(cap, bw):
        dp[c] = max(dp[c], dp[c - bw] + bv)
      rem -= take
      k = k shl 1
  return dp[cap]

echo "bounded knapsack max value = ", boundedKnapsack(15, @[(2, 3, 4), (5, 8, 2), (3, 4, 3)])`,
    note: "<strong>Why binary grouping covers [0..count]:</strong> Splitting <code>count = 4</code> into bundles of size <code>1, 2, 1</code> allows forming <code>0, 1, 2, 3, 4</code> via subset selection without ever exceeding <code>4</code>."
  }],
  caseStudy: {
    code: "ASSIGN",
    path: "dynamic-programming/ASSIGN",
    title: "Assignments (Bitmask Permanent of a 0-1 Matrix)",
    text: "Counting perfect matchings in a 20 × 20 bipartite graph is equivalent to computing the permanent of a 0-1 matrix (#P-complete in general). Compressing the state from (student, mask) to mask alone via student = popcount(mask) and stripping valid bits with lowbit = choices & -choices solves 80 test cases of N = 20 within the time limit."
  },
  pitfalls: [
    "In 0/1 or binary-grouped knapsack, iterating capacity upward instead of downward, allowing a bundle to be taken multiple times.",
    "In submask enumeration `s = (s - 1) and m`, forgetting that the loop terminates at `s == 0` and handling the empty submask `s = 0` separately if needed.",
    "Storing `dp[n][1 shl n]` instead of `dp[1 shl n]` when `i == popcount(mask)` is determined by the mask."
  ],
  practice: [
    { code: "ASSIGN", path: "dynamic-programming/ASSIGN" },
    { code: "TFSETS", path: "dynamic-programming/TFSETS" },
    { code: "AIBOHP", path: "dynamic-programming/AIBOHP" },
    { code: "BACKPACK", path: "dynamic-programming/BACKPACK" }
  ],
  quiz: {
    question: "Why does iterating over all masks m ∈ [0..2^n-1] and their submasks s ⊆ m take O(3^n) operations instead of O(4^n)?",
    options: [
      "Because each of the n bits has exactly 3 valid states across (m, s): (0 in m, 0 in s), (1 in m, 0 in s), or (1 in m, 1 in s), giving 3^n total pairs",
      "Because half of the masks are prime",
      "Because `s = (s - 1) and m` skips odd numbers",
      "Because popcount runs in O(1)"
    ],
    answer: 0,
    explanation: "A pair (m, s) is valid iff s ⊆ m, which means at each bit position independently we cannot have (m_i = 0, s_i = 1). That leaves 3 choices per bit across n bits, or 3^n total states."
  }
});

ACADEMY.register({
  id: "dp-optimizations",
  stage: "graphs",
  title: "Dynamic Programming III: Convex Hull Trick, D&C & Knuth Optimizations",
  subtitle: "Quadrangle inequality, monotone decision points, Li Chao trees, and Aliens (WQS) penalty.",
  minutes: 25,
  level: 5,
  tags: ["cht", "li-chao-tree", "divide-and-conquer-dp", "knuth-optimization", "wqs-binary-search"],
  objectives: [
    "Recognize the bilinear structure dp[i] = min_{j < i}(m_j * x_i + b_j) and solve it in O(n) via the Convex Hull Trick",
    "Verify the Quadrangle Inequality C(a, c) + C(b, d) <= C(a, d) + C(b, c) to unlock O(K n log n) D&C DP and O(n²) Knuth DP",
    "Apply WQS / Aliens Lagrangian relaxation to remove an 'at most K segments' dimension via binary search on a per-segment penalty λ"
  ],
  body: `
<p>Sometimes the table is correct and too slow, because every entry compares against every earlier one. Often those comparisons can be summarised, and the chapter shows three ways to do it.</p>
<p>Each one is introduced through a small example rather than a formula, and each comes with the condition that must hold before you may use it.</p>
`,
  lab: "cht",
  code: [{
    title: "Exact integer-cross-product Convex Hull Trick + Divide & Conquer DP in Nim",
    lang: "nim",
    text: `type Line = tuple[m, b: int64]

proc eval(ln: Line, x: int64): int64 = ln.m * x + ln.b

proc isRedundant(l1, l2, l3: Line): bool =
  (l3.b - l1.b) * (l1.m - l2.m) <= (l2.b - l1.b) * (l1.m - l3.m)

type MonotoneCHT = object
  hull: seq[Line]
  head: int

proc addLine(cht: var MonotoneCHT, m, b: int64) =
  let ln: Line = (m, b)
  while cht.hull.len - cht.head >= 2 and isRedundant(cht.hull[^2], cht.hull[^1], ln):
    discard cht.hull.pop()
  cht.hull.add ln

proc queryMin(cht: var MonotoneCHT, x: int64): int64 =
  while cht.hull.len - cht.head >= 2 and eval(cht.hull[cht.head], x) >= eval(cht.hull[cht.head + 1], x):
    cht.head += 1
  return eval(cht.hull[cht.head], x)

var hull: MonotoneCHT
hull.addLine(4, 1)
hull.addLine(2, 5)
hull.addLine(1, 9)
hull.addLine(0, 11)
echo "CHT lower envelope at x=0, 2, 4: ", hull.queryMin(0), " ", hull.queryMin(2), " ", hull.queryMin(4)`,
    note: "<strong>Cross-multiplication avoids float precision errors:</strong> Comparing intersection abscissas <code>(b₃ - b₁)/(m₁ - m₃) ≤ (b₂ - b₁)/(m₁ - m₂)</code> with <code>m₁ &gt; m₂ &gt; m₃</code> keeps both denominators positive, so cross-multiplying preserves the inequality in exact integer arithmetic."
  }, {
    title: "Divide & Conquer DP layer transition in O(n log n) in Nim",
    lang: "nim",
    text: `const INF = high(int64) div 4

proc solveLayerDC(n: int, prevDp: seq[int64], cost: proc(j, i: int): int64): seq[int64] =
  var curDp = newSeq[int64](n + 1)

  proc compute(l, r, optL, optR: int) =
    if l > r: return
    let mid = (l + r) div 2
    var bestVal = INF
    var bestK = optL
    let upper = min(mid - 1, optR)
    for k in optL .. upper:
      let cand = prevDp[k] + cost(k, mid)
      if cand < bestVal:
        bestVal = cand
        bestK = k
    curDp[mid] = bestVal
    compute(l, mid - 1, optL, bestK)
    compute(mid + 1, r, bestK, optR)

  compute(1, n, 0, n - 1)
  return curDp

let pref = @[0'i64, 2, 5, 9, 14, 20, 27]
var dp0 = newSeq[int64](7)
for i in 1 .. 6: dp0[i] = INF
let dp1 = solveLayerDC(6, dp0, proc(j, i: int): int64 =
  let d = pref[i] - pref[j]
  d * d
)
let dp2 = solveLayerDC(6, dp1, proc(j, i: int): int64 =
  let d = pref[i] - pref[j]
  d * d
)
echo "min squared sum partitioning 6 items into 2 groups = ", dp2[6]`,
    note: "<strong>Complexity proof:</strong> At each recursion depth of <code>compute(l, r, optL, optR)</code>, the search intervals <code>[optL, bestK]</code> and <code>[bestK, optR]</code> overlap only at <code>bestK</code>, summing to <code>O(n)</code> per level across <code>⌈log₂ n⌉</code> levels."
  }],
  caseStudy: {
    code: "ADAMOLD",
    path: "dynamic-programming/ADAMOLD",
    title: "Ada and Mold (Quadrangle Inequality + D&C DP)",
    text: "Partitioning N ≤ 5,000 items into K groups to minimize pairwise XOR-cost inside groups satisfies the Quadrangle Inequality because C(l, r) is built from a 2D prefix sum of non-negative weights. D&C DP reduces O(K N^2) to O(K N log N)."
  },
  pitfalls: [
    "In CHT, using integer division `(b2 - b1) div (m1 - m2)` to compute intersection x-coordinates; truncation toward zero misorders lines whose intersections differ by < 1. Use cross-multiplication or floor division.",
    "Applying D&C DP when cost(j, i) violates the Quadrangle Inequality (e.g., non-convex or periodic costs); always assert `opt[i] <= opt[i+1]` on random small inputs first!",
    "In Knuth's optimization, iterating interval lengths in the wrong order so `opt[l][r-1]` or `opt[l+1][r]` is not yet computed."
  ],
  practice: [
    { code: "ADAMOLD", path: "dynamic-programming/ADAMOLD" },
    { code: "UFAST", path: "dynamic-programming/UFAST" },
    { code: "HANOI07", path: "dynamic-programming/HANOI07" }
  ],
  quiz: {
    question: "Why does the Divide & Conquer DP recursion `compute(l, r, optL, optR)` run in O(n log n) across an entire DP row?",
    options: [
      "Because the recursion tree has depth O(log n), and at each depth the disjoint/endpoint-sharing search ranges [optL_m, optR_m] telescope to at most O(n) total loop iterations",
      "Because each call performs a binary search on k",
      "Because optL siempre equals optR",
      "Because it uses a segment tree internally"
    ],
    answer: 0,
    explanation: "At any fixed recursion depth d, the intervals [optL, optR] partition [0, n-1] with overlap only at the split points bestK, so the sum of (optR - optL + 1) across all 2^d nodes at depth d is at most n + 2^d = O(n)."
  }
});

ACADEMY.register({
  id: "greedy",
  stage: "graphs",
  title: "Greedy Algorithms, Matroids & Regret-Heap Scheduling",
  subtitle: "Rado-Edmonds matroid theorem, exchange & stays-ahead proofs, and regret priority queues.",
  minutes: 20,
  level: 3,
  tags: ["greedy", "matroid", "exchange-argument", "regret-greedy", "permutation-cycles"],
  objectives: [
    "Prove greedy optimality via the Rado-Edmonds Matroid Theorem, Stays-Ahead induction, and adjacent-swap Comparators",
    "Derive exact adjacent-transposition comparators (Smith's rule w_i / t_i) by equating the cost of (i, j) vs (j, i)",
    "Implement Regret-Greedy (Retroactive Priority Queue) to replace choices when a greedy commitment hits a deadline constraint"
  ],
  body: `
<p>Taking the best-looking option right now is a natural instinct. It is sometimes right and sometimes spectacularly wrong, so this chapter is about telling the two apart.</p>
<p>It builds a rule that works, shows one that fails on a tiny example, and gives the short proof technique that settles the question.</p>
`,
  lab: "intervals",
  code: [{
    title: "Moore-Hodgson Regret-Greedy Scheduler + XOR Linear Matroid Basis in Nim",
    lang: "nim",
    text: `import algorithm, heapqueue

proc maxJobsScheduled(jobs: seq[tuple[duration, deadline: int]]): int =
  var sortedJobs = jobs
  sortedJobs.sort(proc(a, b: tuple[duration, deadline: int]): int = cmp(a.deadline, b.deadline))
  var maxHeap = initHeapQueue[int]()
  var totalTime = 0
  for job in sortedJobs:
    totalTime += job.duration
    maxHeap.push(-job.duration)
    if totalTime > job.deadline:
      let longest = -maxHeap.pop()
      totalTime -= longest
  return maxHeap.len

proc maxXorSubset(nums: seq[uint64]): uint64 =
  var basis: array[64, uint64]
  for x in nums:
    var cur = x
    for b in countdown(62, 0):
      if ((cur shr b) and 1'u64) == 0: continue
      if basis[b] == 0:
        basis[b] = cur
        break
      cur = cur xor basis[b]
  for b in countdown(62, 0):
    result = max(result, result xor basis[b])

let schedule = @[(duration: 10, deadline: 10), (duration: 3, deadline: 11), (duration: 4, deadline: 12)]
doAssert maxJobsScheduled(schedule) == 2
echo "regret-greedy jobs kept = ", maxJobsScheduled(schedule), " max XOR = ", maxXorSubset(@[3'u64, 10, 5, 25, 2, 8])`,
    note: "<strong>Why regret-greedy works:</strong> On <code>[(10, 10), (3, 11), (4, 12)]</code>, naive greedy takes the <code>10</code>-unit job and gets stuck at 1 job; regret-greedy pops the <code>10</code>-unit job when <code>(3, 11)</code> overflows <code>10 + 3 &gt; 11</code>, keeping both <code>3</code> and <code>4</code> (2 jobs, total time 7)."
  }],
  caseStudy: {
    code: "FIRM",
    path: "math-combinatorics/FIRM",
    title: "Goods (Permutation Cycle Decomposition in ≤ 2 Days)",
    text: "N dealers hold a permutation of desired bundles; each day, disjoint pairs of dealers may swap their bundles (an involution M_t with M_t^2 = I). Any permutation decomposes into disjoint cycles, and every cycle of length ≥ 3 is the product of two involutions (reflection symmetries of a regular polygon). Thus ANY permutation can be resolved in at most 2 days!"
  },
  pitfalls: [
    "Writing an adjacent-swap comparator that is not transitive (e.g., certain two-machine Johnson's rule variants written with a flawed sign check).",
    "Applying naive earliest-deadline greedy without a regret max-heap when jobs have unequal durations.",
    "Assuming coin change or 0/1 knapsack is a matroid."
  ],
  practice: [
    { code: "FIRM", path: "math-combinatorics/FIRM" },
    { code: "AGGRCOW", path: "greedy-search-enumeration/AGGRCOW" },
    { code: "EXPEDI", path: "greedy-search-enumeration/EXPEDI" }
  ],
  quiz: {
    question: "In Moore-Hodgson's deadline scheduling (maximize number of jobs completed when jobs have arbitrary durations t_i and deadlines d_i), what does the regret step do when adding job i (sorted by d_i) pushes total time T past d_i?",
    options: [
      "It removes the single job with the largest duration among all currently accepted jobs (including job i), which leaves the count of jobs at the optimal k while minimizing their total completion time T",
      "It discards job i immediately without looking at previous jobs",
      "It removes the job with the earliest deadline",
      "It restarts the schedule from scratch"
    ],
    answer: 0,
    explanation: "Because job i has the latest deadline seen so far, any k-job subset of the prefix that finishes by their respective deadlines also fits if we replace the heaviest job with a shorter one. Dropping the max duration minimizes T."
  }
});
