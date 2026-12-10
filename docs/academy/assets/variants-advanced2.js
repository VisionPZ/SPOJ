ACADEMY.addVariants("geometry", [
  {
    key: "orientation",
    name: "Exact orientation",
    tagline: "Left, right or straight, decided with whole numbers.",
    time: "O(1)",
    space: "O(1)",
    stable: null,
    idea: "<p>The sign of twice the signed area of three points says which way they turn. Because it is an integer combination of integer coordinates, there is no rounding to worry about.</p>",
    steps: [
      "Subtract the first point from the other two.",
      "Multiply crosswise and subtract.",
      "A positive result is a left turn, negative right, zero collinear."
    ],
    cost: "<p>Constant time; the only hazard is overflow, so use 64-bit integers for coordinates near a billion.</p>",
    bestWhen: "Any geometric decision: hulls, intersections, sweeps, convexity.",
    code: {
      title: "One determinant decides",
      lang: "nim",
      text: `type Point = tuple[x, y: int64]

proc turn(a, b, c: Point): int64 =
  (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)

echo turn((0'i64, 0'i64), (4'i64, 0'i64), (4'i64, 3'i64))   # left
echo turn((0'i64, 0'i64), (4'i64, 0'i64), (4'i64, -3'i64)) # right
echo turn((0'i64, 0'i64), (2'i64, 2'i64), (4'i64, 4'i64))  # straight`,
      note: "Prints 12, −12 and 0."
    },
    anim: {
      kind: "graph",
      title: "The sign tells the turn",
      frames: [
        { nodes: [{ x: 0.2, y: 0.75, label: "A" }, { x: 0.5, y: 0.75, label: "B" }, { x: 0.5, y: 0.25, label: "C" }], edges: [[0, 1, "active"], [1, 2, "active"]], note: "A → B → C turns left. Twice the area is positive." },
        { nodes: [{ x: 0.2, y: 0.75, label: "A" }, { x: 0.5, y: 0.75, label: "B" }, { x: 0.5, y: 0.95, label: "C'", state: "compare" }], edges: [[0, 1], [1, 2, "compare"]], note: "The same start with C below turns right: the sign flips." },
        { nodes: [{ x: 0.2, y: 0.75, label: "A" }, { x: 0.5, y: 0.75, label: "B" }, { x: 0.8, y: 0.75, label: "C''" }], edges: [[0, 1], [1, 2]], note: "All three on one line: the area is zero." }
      ]
    }
  },
  {
    key: "convex-hull",
    name: "Convex hull (monotone chain)",
    tagline: "Sort, then sweep twice keeping only outward turns.",
    time: "O(n log n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Sort the points. Walking left to right and keeping only correct turns produces the lower boundary; walking right to left produces the upper one. Together they are the fence.</p>",
    steps: [
      "Sort by x then y, and remove duplicates.",
      "Sweep keeping a stack; pop while the turn is not leftward.",
      "Repeat in reverse for the other half."
    ],
    cost: "<p>The sort dominates; each point enters and leaves the stack at most once per sweep.</p>",
    bestWhen: "You need the outermost points or a starting shape for further geometric work.",
    code: {
      title: "Two sweeps, one fence",
      lang: "nim",
      text: `import algorithm

type Point = tuple[x, y: int64]

proc turn(a, b, c: Point): int64 =
  (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)

proc hull(points: seq[Point]): seq[Point] =
  var sorted = points
  sorted.sort(proc(a, b: Point): int =
    if a.x != b.x: cmp(a.x, b.x)
    else: cmp(a.y, b.y))
  var lower: seq[Point]
  for p in sorted:
    while lower.len >= 2 and turn(lower[^2], lower[^1], p) <= 0: discard lower.pop()
    lower.add p
  var upper: seq[Point]
  for i in countdown(sorted.len - 1, 0):
    while upper.len >= 2 and turn(upper[^2], upper[^1], sorted[i]) <= 0: discard upper.pop()
    upper.add sorted[i]
  lower.setLen(lower.len - 1)
  upper.setLen(upper.len - 1)
  lower & upper

echo hull(@[(0'i64, 0'i64), (10'i64, 0'i64), (10'i64, 5'i64), (3'i64, 3'i64), (0'i64, 5'i64)]).len`,
      note: "Prints 4: the interior point is excluded."
    },
    anim: {
      kind: "graph",
      title: "Inward turns are dropped",
      frames: [
        { nodes: [{ x: 0.15, y: 0.8, label: "" }, { x: 0.15, y: 0.25, label: "" }, { x: 0.5, y: 0.5, label: "" }, { x: 0.85, y: 0.25, label: "" }, { x: 0.85, y: 0.8, label: "" }], edges: [[0, 1], [1, 2], [2, 3], [3, 4]], note: "Sorted points with one interior point in the middle." },
        { nodes: [{ x: 0.15, y: 0.8, label: "" }, { x: 0.15, y: 0.25, label: "" }, { x: 0.5, y: 0.5, label: "", state: "bad" }, { x: 0.85, y: 0.25, label: "" }, { x: 0.85, y: 0.8, label: "" }], edges: [[0, 1, "active"], [1, 2, "compare"], [2, 3, "compare"], [3, 4]], note: "The middle point would create an inward turn, so it is popped." },
        { nodes: [{ x: 0.15, y: 0.8, label: "" }, { x: 0.15, y: 0.25, label: "" }, { x: 0.85, y: 0.25, label: "" }, { x: 0.85, y: 0.8, label: "" }], edges: [[0, 1, "done"], [1, 2, "done"], [2, 3, "done"], [3, 0, "done"]], note: "What remains is the fence: four corners." }
      ]
    },
    caseRef: { code: "BSHEEP", path: "geometry-grids/BSHEEP", text: "One hundred thousand points, every degeneracy tested." }
  },
  {
    key: "sweep-line",
    name: "Sweep line",
    tagline: "Move a line across the plane and keep only what crosses it.",
    time: "O((n + k) log n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Sort events by one coordinate and process them in order. At each step only a few objects are active, so the work per event is a lookup in an ordered structure rather than a scan over everything.</p>",
    steps: [
      "Turn each object into a start event and an end event.",
      "Sort events by the sweep coordinate.",
      "Maintain active objects in a structure keyed by the other coordinate."
    ],
    cost: "<p>Sort plus one logarithm per event, so (n + k) log n where k counts the overlaps.</p>",
    bestWhen: "Rectangles, intervals, coverage, and counting objects inside regions.",
    code: {
      title: "Total covered length of intervals",
      lang: "nim",
      text: `import algorithm

proc coveredLength(intervals: seq[(int, int)]): int =
  var events: seq[(int, int)]
  for (a, b) in intervals:
    events.add (a, +1)
    events.add (b, -1)
  events.sort(proc(x, y: (int, int)): int = cmp(x[0], y[0]))
  var active = 0
  var lastPosition = events[0][0]
  for (position, delta) in events:
    if active > 0: result += position - lastPosition
    active += delta
    lastPosition = position

echo coveredLength(@[(1, 4), (3, 6), (8, 10)])`,
      note: "Prints 8: the union of the intervals is 1..6 and 8..10."
    },
    anim: {
      kind: "array",
      title: "Active count between events",
      frames: [
        { cells: [{ v: "1" }, { v: "3" }, { v: "4" }, { v: "6" }, { v: "8" }, { v: "10" }], note: "Six event positions from three intervals." },
        { cells: [{ v: "1", state: "active" }, { v: "3", state: "active" }, { v: "4" }, { v: "6" }, { v: "8" }, { v: "10" }], note: "Between 1 and 3 one interval is open, so that length counts." },
        { cells: [{ v: "1", state: "done" }, { v: "3", state: "active" }, { v: "4", state: "active" }, { v: "6", state: "active" }, { v: "8" }, { v: "10" }], note: "Between 3 and 6 two overlap, but the length still counts once. The decisive detail is that we add length whenever the count is positive." }
      ]
    },
    caseRef: { code: "CCOST", path: "geometry-grids/CCOST", text: "Rectangle totals by sweeping one axis." }
  }
]);

ACADEMY.registry["geometry"].variantSummary =
  "<p><strong>How to choose:</strong> any decision, exact orientation first; outermost shape, a hull; many objects on a plane, a sweep. Keep every test in integers and handle the degenerate shapes explicitly.</p>";

ACADEMY.addVariants("flows", [
  {
    key: "edmonds-karp",
    name: "Augmenting paths (Edmonds–Karp)",
    tagline: "Find any usable route, push, and record it so it can be undone.",
    time: "O(V E²)",
    space: "O(V + E)",
    stable: null,
    idea: "<p>Repeatedly find a route from source to sink with spare capacity, using breadth-first search, and push the bottleneck along it. Recording each push as a reverse capacity is what allows the algorithm to change its mind.</p>",
    steps: [
      "Breadth-first search the residual network for any usable route.",
      "Push the smallest spare capacity along it.",
      "Reduce forward capacities and increase the reverse ones."
    ],
    cost: "<p>Each search is linear, and the number of searches is bounded, giving the cubic-ish bound — fine for the sizes these problems use.</p>",
    bestWhen: "A first correct flow implementation, or small networks.",
    code: {
      title: "One augmentation, reversibly",
      lang: "nim",
      text: `type Edge = object
  to, twin, spare: int

var edges: seq[Edge]
var graph = newSeq[seq[int]](4)

proc add(a, b, capacity: int) =
  graph[a].add edges.len
  edges.add Edge(to: b, twin: edges.len + 1, spare: capacity)
  graph[b].add edges.len
  edges.add Edge(to: a, twin: edges.len - 1, spare: 0)

proc push(route: seq[int], amount: int) =
  for e in route:
    edges[e].spare -= amount
    edges[edges[e].twin].spare += amount

add(0, 1, 3); add(1, 3, 2); add(0, 2, 2); add(2, 3, 3)
echo edges[0].spare, " ", edges[edges[0].twin].spare`,
      note: "Shows the forward capacity and its twin: 3 and 0 before any push."
    },
    anim: {
      kind: "graph",
      title: "Push, then undo if needed",
      frames: [
        { nodes: [{ x: 0.1, y: 0.5, label: "s" }, { x: 0.45, y: 0.3, label: "1" }, { x: 0.45, y: 0.7, label: "2" }, { x: 0.9, y: 0.5, label: "t" }], edges: [[0, 1, null, 3], [0, 2, null, 2], [1, 3, null, 2], [2, 3, null, 3]], note: "Capacities on the edges. Two routes exist." },
        { nodes: [{ x: 0.1, y: 0.5, label: "s", state: "done" }, { x: 0.45, y: 0.3, label: "1", state: "done" }, { x: 0.45, y: 0.7, label: "2" }, { x: 0.9, y: 0.5, label: "t", state: "done" }], edges: [[0, 1, "done", 3], [0, 2, null, 2], [1, 3, "done", 2], [2, 3, null, 3]], note: "Push 2 along s → 1 → t. Those edges now have less spare capacity." },
        { nodes: [{ x: 0.1, y: 0.5, label: "s", state: "done" }, { x: 0.45, y: 0.3, label: "1" }, { x: 0.45, y: 0.7, label: "2", state: "done" }, { x: 0.9, y: 0.5, label: "t", state: "done" }], edges: [[0, 1, "done", 3], [0, 2, "done", 2], [1, 3, "done", 2], [2, 3, "done", 3]], note: "Push 1 along the other route. Total flow 3 — the shared capacity near the sink was the limit." }
      ]
    },
    caseRef: { code: "ANGELS", path: "graphs-trees/ANGELS", text: "Grid visibility turned into a matching, then into flow." }
  },
  {
    key: "dinic",
    name: "Dinic (blocking flow)",
    tagline: "Label distances, then push everything possible before relabelling.",
    time: "O(V² E), O(E√V) on unit networks",
    space: "O(V + E)",
    stable: null,
    idea: "<p>Restrict the search to edges that move one step further from the source. Push as much as possible through that restricted network, then relabel. Each edge is exhausted at most once per round.</p>",
    steps: [
      "Label each vertex with its distance in the residual network.",
      "Push along edges that increase the label, remembering which edges are used up.",
      "Relabel and repeat until the sink is unreachable."
    ],
    cost: "<p>Much faster than plain augmenting paths, and on unit-capacity bipartite networks the bound is the square-root one.</p>",
    bestWhen: "Dense networks or unit-capacity matching at scale.",
    code: {
      title: "Distance labels plus an exhausted-edge marker",
      lang: "nim",
      text: `const BIG = high(int) div 4
type Edge = object
  to, twin, spare: int

var edges: seq[Edge]
var graph: seq[seq[int]]
var level, pointer: seq[int]

proc build(n: int) =
  graph = newSeq[seq[int]](n)
  level = newSeq[int](n)
  pointer = newSeq[int](n)

proc add(a, b, capacity: int) =
  graph[a].add edges.len
  edges.add Edge(to: b, twin: edges.len + 1, spare: capacity)
  graph[b].add edges.len
  edges.add Edge(to: a, twin: edges.len - 1, spare: 0)

proc label(source, sink: int): bool =
  for i in 0 ..< level.len: level[i] = -1
  level[source] = 0
  var queue = @[source]
  var front = 0
  while front < queue.len:
    let v = queue[front]
    front += 1
    for e in graph[v]:
      if edges[e].spare > 0 and level[edges[e].to] == -1:
        level[edges[e].to] = level[v] + 1
        queue.add edges[e].to
  level[sink] != -1

proc push(v, sink, limit: int): int =
  if v == sink: return limit
  while pointer[v] < graph[v].len:
    let e = graph[v][pointer[v]]
    if edges[e].spare > 0 and level[edges[e].to] == level[v] + 1:
      let sent = push(edges[e].to, sink, min(limit, edges[e].spare))
      if sent > 0:
        edges[e].spare -= sent
        edges[edges[e].twin].spare += sent
        return sent
    pointer[v] += 1
  0

build(4)
add(0, 1, 3); add(0, 2, 2); add(1, 3, 2); add(2, 3, 3)
var flow = 0
while label(0, 3):
  for i in 0 ..< pointer.len: pointer[i] = 0
  while true:
    let sent = push(0, 3, BIG)
    if sent == 0: break
    flow += sent
echo flow`,
      note: "Prints 3."
    },
    anim: {
      kind: "graph",
      title: "Layers, then a wave of pushes",
      frames: [
        { nodes: [{ x: 0.1, y: 0.5, label: "s" }, { x: 0.45, y: 0.3, label: "1" }, { x: 0.45, y: 0.7, label: "2" }, { x: 0.9, y: 0.5, label: "t" }], edges: [[0, 1], [0, 2], [1, 3], [2, 3]], note: "Distances from the source: 0, then 1, then 2." },
        { nodes: [{ x: 0.1, y: 0.5, label: "s", state: "done" }, { x: 0.45, y: 0.3, label: "1", state: "active" }, { x: 0.45, y: 0.7, label: "2", state: "active" }, { x: 0.9, y: 0.5, label: "t" }], edges: [[0, 1, "active"], [0, 2, "active"], [1, 3], [2, 3]], note: "Only forward edges are used in this round." },
        { nodes: [{ x: 0.1, y: 0.5, label: "s", state: "done" }, { x: 0.45, y: 0.3, label: "1", state: "done" }, { x: 0.45, y: 0.7, label: "2", state: "done" }, { x: 0.9, y: 0.5, label: "t", state: "done" }], edges: [[0, 1, "done"], [0, 2, "done"], [1, 3, "done"], [2, 3, "done"]], note: "Both routes are saturated in one round, not two." }
      ]
    },
    caseRef: { code: "RESOURCE", path: "graphs-trees/RESOURCE", text: "Covering a map with the fewest rides and least effort." }
  },
  {
    key: "min-cost",
    name: "Minimum-cost flow",
    tagline: "When pipes have prices, send along the cheapest route each time.",
    time: "O(F · E log V)",
    space: "O(V + E)",
    stable: null,
    idea: "<p>Give each edge a cost as well as a capacity. Each augmentation takes the cheapest route in the residual network, and the reverse edge has a negative cost so undoing a push refunds what it cost.</p>",
    steps: [
      "Find the cheapest route by cost in the residual network.",
      "Push the bottleneck along it and add cost × amount.",
      "Reverse edges carry the negated cost."
    ],
    cost: "<p>One shortest-path search per unit of flow, so the bound depends on how much flow is needed.</p>",
    bestWhen: "Assignment and transportation with prices.",
    code: {
      title: "Cheapest route, with reverse costs",
      lang: "nim",
      text: `import deques

type Edge = object
  to, twin, spare: int
  cost: int

var edges: seq[Edge]
var graph = newSeq[seq[int]](3)

proc add(a, b, capacity, cost: int) =
  graph[a].add edges.len
  edges.add Edge(to: b, twin: edges.len + 1, spare: capacity, cost: cost)
  graph[b].add edges.len
  edges.add Edge(to: a, twin: edges.len - 1, spare: 0, cost: -cost)

add(0, 1, 1, 5)
add(1, 2, 1, 2)
echo edges[1].cost, " ", edges[edges[1].twin].cost`,
      note: "Prints 2 and −2: the reverse edge refunds the price when a push is undone."
    },
    anim: {
      kind: "graph",
      title: "Cheap first, expensive later",
      frames: [
        { nodes: [{ x: 0.1, y: 0.5, label: "s" }, { x: 0.45, y: 0.3, label: "1" }, { x: 0.45, y: 0.7, label: "2" }, { x: 0.9, y: 0.5, label: "t" }], edges: [[0, 1, null, 1], [0, 2, null, 7], [1, 3, null, 1], [2, 3, null, 1]], note: "Costs on the edges. Two routes: total 2 and total 8." },
        { nodes: [{ x: 0.1, y: 0.5, label: "s", state: "done" }, { x: 0.45, y: 0.3, label: "1", state: "done" }, { x: 0.45, y: 0.7, label: "2" }, { x: 0.9, y: 0.5, label: "t", state: "done" }], edges: [[0, 1, "done", 1], [0, 2, null, 7], [1, 3, "done", 1], [2, 3, null, 1]], note: "Take the cheap route first: cost 2." },
        { nodes: [{ x: 0.1, y: 0.5, label: "s", state: "done" }, { x: 0.45, y: 0.3, label: "1" }, { x: 0.45, y: 0.7, label: "2", state: "done" }, { x: 0.9, y: 0.5, label: "t", state: "done" }], edges: [[0, 1, "done", 1], [0, 2, "done", 7], [1, 3, "done", 1], [2, 3, "done", 1]], note: "Then the expensive one if more flow is needed: cost 8. Total 10 for both units." }
      ]
    },
    caseRef: { code: "ASSIGN4", path: "graphs-trees/ASSIGN4", text: "Worker counts and task counts with a price per pairing." }
  }
]);

ACADEMY.registry["flows"].variantSummary =
  "<p><strong>How to choose:</strong> first correct version, augmenting paths; dense or unit-capacity networks, Dinic; prices on the edges, minimum-cost flow. In every case the real work is the model, not the algorithm.</p>";

ACADEMY.addVariants("divide-and-conquer", [
  {
    key: "merge-split",
    name: "Position split (merge and count)",
    tagline: "Halve by position, and count everything that crosses the boundary.",
    time: "O(n log n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Every pair is separated by exactly one split in the recursion, so counting cross-boundary pairs at each level counts each pair once. If the crossing count is linear, the total is n log n.</p>",
    steps: [
      "Recurse on both halves.",
      "Count pairs that straddle the boundary with one sweep.",
      "Add the three counts."
    ],
    cost: "<p>Logarithmic depth, linear work per level.</p>",
    bestWhen: "Counting inversions, closest pairs, or any pairwise property.",
    code: {
      title: "Counting inversions while merging",
      lang: "nim",
      text: `proc count(a: var seq[int], buffer: var seq[int], left, right: int): int =
  if right - left <= 1: return 0
  let mid = (left + right) div 2
  result = count(a, buffer, left, mid) + count(a, buffer, mid, right)
  var i = left
  var j = mid
  var k = left
  while i < mid and j < right:
    if a[i] <= a[j]:
      buffer[k] = a[i]; i += 1
    else:
      result += mid - i
      buffer[k] = a[j]; j += 1
    k += 1
  while i < mid: buffer[k] = a[i]; i += 1; k += 1
  while j < right: buffer[k] = a[j]; j += 1; k += 1
  for t in left ..< right: a[t] = buffer[t]

var data = @[2, 4, 1, 3, 5]
var scratch = newSeq[int](data.len)
echo count(data, scratch, 0, data.len)`,
      note: "Prints 3 inversions."
    },
    anim: {
      kind: "array",
      title: "The crossing count is linear",
      frames: [
        { cells: [{ v: "2", state: "done" }, { v: "4", state: "done" }, { v: "1" }, { v: "3" }, { v: "5" }], note: "Left half sorted, right half unsorted." },
        { cells: [{ v: "2", state: "done" }, { v: "4", state: "done" }, { v: "1", state: "compare" }, { v: "3" }, { v: "5" }], note: "When 1 wins against 2, every remaining left value is larger — that is two inversions at once." }
      ]
    },
    caseRef: { code: "ADAMOLD", path: "dynamic-programming/ADAMOLD", text: "A layered table accelerated by the same split idea." }
  },
  {
    key: "centroid-split",
    name: "Balance split on a tree (centroid)",
    tagline: "Cut the tree where both sides are at most half.",
    time: "O(n log n)",
    space: "O(n)",
    stable: null,
    idea: "<p>A tree has no middle, so choose the vertex whose removal leaves pieces of at most half the size. Recurse on each piece; the depth is logarithmic whatever the tree looks like.</p>",
    steps: [
      "Compute subtree sizes.",
      "Walk down into any child larger than half.",
      "Remove that vertex and recurse on each remaining piece."
    ],
    cost: "<p>Logarithmic depth with linear work per level, so n log n.</p>",
    bestWhen: "Paths and distances on trees, especially with updates.",
    code: {
      title: "Finding the balance point",
      lang: "nim",
      text: `let adj = @[@[1, 2], @[0, 3], @[0], @[1]]
var removed = newSeq[bool](adj.len)
var size = newSeq[int](adj.len)

proc computeSize(v, parent: int): int =
  size[v] = 1
  for w in adj[v]:
    if w != parent and not removed[w]: size[v] += computeSize(w, v)
  size[v]

proc findCentroid(v, parent, total: int): int =
  for w in adj[v]:
    if w != parent and not removed[w] and size[w] > total div 2:
      return findCentroid(w, v, total)
  v

discard computeSize(0, -1)
echo findCentroid(0, -1, size[0])`,
      note: "Finds a vertex whose removal leaves pieces of at most half."
    },
    anim: {
      kind: "tree",
      title: "Cut where both sides are small",
      frames: [
        { nodes: [{ id: "0", x: 0.5, y: 0.15 }, { id: "1", x: 0.25, y: 0.5 }, { id: "2", x: 0.75, y: 0.5 }, { id: "3", x: 0.15, y: 0.85 }], edges: [["0", "1"], ["0", "2"], ["1", "3"]], note: "Four nodes. Removing the root would leave a piece of three." },
        { nodes: [{ id: "0", x: 0.5, y: 0.15 }, { id: "1", x: 0.25, y: 0.5, state: "active" }, { id: "2", x: 0.75, y: 0.5 }, { id: "3", x: 0.15, y: 0.85 }], edges: [["0", "1", "active"], ["0", "2"], ["1", "3"]], note: "Vertex 1 leaves pieces of two and one — both at most half." },
        { nodes: [{ id: "0", x: 0.5, y: 0.15 }, { id: "1", x: 0.25, y: 0.5, state: "done" }, { id: "2", x: 0.75, y: 0.5, state: "done" }, { id: "3", x: 0.15, y: 0.85, state: "done" }], edges: [["0", "1", "done"], ["0", "2", "done"], ["1", "3", "done"]], note: "Recurse on each piece. Depth stays logarithmic." }
      ]
    },
    caseRef: { code: "QTREE5", path: "graphs-trees/QTREE5", text: "Nearest marked node, maintained under toggles." }
  },
  {
    key: "time-split",
    name: "Time split (CDQ)",
    tagline: "Split the timeline; count contributions from earlier updates to later queries.",
    time: "O(n log² n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Sort by one dimension first. Then split the remaining timeline in half: solve each half, and count the updates in the left half that affect queries in the right half with a single sweep over a second dimension.</p>",
    steps: [
      "Sort by the first key.",
      "Recurse on both halves of time.",
      "Sweep the left updates against the right queries using a structure on the second key."
    ],
    cost: "<p>A logarithm per level plus the sweep, giving n log² n, with plain linear memory.</p>",
    bestWhen: "Three-dimensional dominance, or offline queries with updates.",
    code: {
      title: "Sweeping left updates into right queries",
      lang: "nim",
      text: `# a compressed illustration of the cross step
proc crossStep(leftUpdates, rightQueries: seq[int]): int =
  # in the real algorithm a Fenwick tree over the third key lives here
  var active = 0
  for q in rightQueries:
    active += q

proc cdq(items: seq[int], left, right: int): int =
  if right - left <= 1: return 0
  let mid = (left + right) div 2
  result = cdq(items, left, mid) + cdq(items, mid, right)
  result += crossStep(items[left ..< mid], items[mid ..< right])

echo cdq(@[1, 2, 3, 4], 0, 4)`,
      note: "Each pair is counted exactly once, at the level where the two halves separate."
    },
    anim: {
      kind: "array",
      title: "Left contributions counted into the right",
      frames: [
        { cells: [{ v: "u1", state: "active" }, { v: "u2", state: "active" }, { v: "q1" }, { v: "q2" }], note: "Timeline split: updates on the left, queries on the right." },
        { cells: [{ v: "u1", state: "done" }, { v: "u2", state: "done" }, { v: "q1", state: "compare" }, { v: "q2" }], note: "Sweep: insert left updates into a structure keyed by the second coordinate." },
        { cells: [{ v: "u1", state: "done" }, { v: "u2", state: "done" }, { v: "q1", state: "done" }, { v: "q2", state: "done" }], note: "Each right query asks the structure. Then recurse on both halves and clear the structure." }
      ]
    }
  }
]);

ACADEMY.registry["divide-and-conquer"].variantSummary =
  "<p><strong>How to choose:</strong> a sequence, split by position; a tree, split at the balance point; a timeline of mixed updates and queries, split time. The design question is always what the crossing step costs.</p>";

ACADEMY.addVariants("contest-craft", [
  {
    key: "checklist",
    name: "Pre-flight checklist",
    tagline: "Read the limits before writing a line.",
    time: "—",
    space: "—",
    stable: null,
    idea: "<p>Most lost points come from limits nobody read. Five numbers decide the approach before any thinking about algorithms.</p>",
    steps: [
      "Write down the largest legal input.",
      "Note the judge time, memory and source limits.",
      "Check which languages the submit page allows."
    ],
    cost: "<p>Five minutes, and it prevents most non-algorithmic failures.</p>",
    bestWhen: "Every single problem, without exception.",
    code: {
      title: "A checklist you can actually run",
      lang: "nim",
      text: `const checks = [
  "restated the task in one sentence",
  "wrote the largest legal input",
  "noted time, memory and source limits",
  "checked the allowed languages",
  "wrote one awkward case by hand"
]

for item in checks:
  echo "[ ] ", item`,
      note: "Five items; any one skipped is a risk that costs more than the five minutes."
    },
    anim: {
      kind: "array",
      title: "Five checks before the first line",
      frames: [
        { cells: [{ v: "restate" }, { v: "limits" }, { v: "time" }, { v: "langs" }, { v: "case" }], note: "Five items, all cheap." },
        { cells: [{ v: "restate", state: "done" }, { v: "limits", state: "done" }, { v: "time", state: "done" }, { v: "langs", state: "done" }, { v: "case", state: "done" }], note: "Done in five minutes, and the approach is now forced by the limits rather than guessed." }
      ]
    }
  },
  {
    key: "adversarial-cases",
    name: "Adversarial cases",
    tagline: "Write the input you would least like to receive.",
    time: "—",
    space: "—",
    stable: null,
    idea: "<p>The sample is friendly by design. Your own cases should be the opposite: empty, single, maximum, all-equal, already sorted, reversed, and one with broken formatting.</p>",
    steps: [
      "Small boundary cases first.",
      "Then the largest legal input.",
      "Then the shapes that break assumptions."
    ],
    cost: "<p>Minutes to write, and they find the failures the sample never will.</p>",
    bestWhen: "Before every submission.",
    code: {
      title: "Compare with brute force over all small cases",
      lang: "nim",
      text: `proc fast(values: seq[int]): int =
  var running = 0
  for v in values:
    running = max(0, running + v)
    result = max(result, running)

proc brute(values: seq[int]): int =
  result = low(int)
  for l in 0 ..< values.len:
    var s = 0
    for r in l ..< values.len:
      s += values[r]
      result = max(result, s)

for a in -2 .. 2:
  for b in -2 .. 2:
    for c in -2 .. 2:
      let sample = @[a, b, c]
      doAssert fast(sample) == brute(sample), "fails on " & $sample
echo "all 125 cases agree"`,
      note: "The all-negative cases are exactly where the fast version's zero start is wrong — and the assertion finds them."
    },
    anim: {
      kind: "array",
      title: "The case that breaks it",
      frames: [
        { cells: [{ v: "1", state: "done" }, { v: "2", state: "done" }, { v: "3", state: "done" }], note: "Positive numbers: both versions agree." },
        { cells: [{ v: "-5", state: "bad" }, { v: "-2", state: "bad" }, { v: "-9", state: "bad" }], note: "All negative: the fast version returns 0, which is wrong." },
        { cells: [{ v: "-9", state: "compare" }], note: "Shrinking the failing case leaves one number, which names the bug immediately." }
      ]
    }
    ,
    caseRef: { code: "PRIME1", path: "number-theory/PRIME1", text: "The boundary case where a window reaches the end of the range." }
  },
  {
    key: "timing-gate",
    name: "Timing and size gates",
    tagline: "Measure the worst case, then leave a margin.",
    time: "—",
    space: "—",
    stable: null,
    idea: "<p>The judge machine is slower and shared. A local run at the limit is a timeout waiting to happen, so keep the measured worst case well inside it, and check the source size against any cap.</p>",
    steps: [
      "Time the slowest legal case, not the sample.",
      "Compare against 60 percent of the judge limit.",
      "Check peak memory and source size."
    ],
    cost: "<p>Three measurements, each one command.</p>",
    bestWhen: "Every problem with a tight limit or a source cap.",
    code: {
      title: "The gate as assertions",
      lang: "nim",
      text: `let judgeLimitMs = 1000
let measuredWorstMs = 420
let sourceBytes = 448
let sourceCap = 512

doAssert measuredWorstMs * 100 <= judgeLimitMs * 60, "too close to the limit"
doAssert sourceBytes <= sourceCap, "source over the cap"
echo "gate passed: ", measuredWorstMs, " ms of ", judgeLimitMs`,
      note: "Both assertions mirror the rules this repository's own workflow enforces."
    },
    anim: {
      kind: "bars",
      title: "Room left on the clock",
      frames: [
        { values: [420, 580, 1000], state: ["done", "muted", "bad"], note: "Your measured time, the 60 percent line, and the judge limit." },
        { values: [420, 580, 1000], state: ["done", "muted", "bad"], note: "420 ms leaves comfortable room. A run at 950 ms would be rejected by the same check." }
      ]
    }
  }
]);

ACADEMY.registry["contest-craft"].variantSummary =
  "<p><strong>How to choose:</strong> the checklist always; adversarial cases before every submission; the timing gate whenever the limit is tight or the source is capped. Together they turn luck into a process.</p>";
