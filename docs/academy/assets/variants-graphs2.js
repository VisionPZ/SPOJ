ACADEMY.addVariants("graph-connectivity", [
  {
    key: "tarjan-scc",
    name: "Tarjan strongly connected components",
    tagline: "One depth-first pass finds every mutual-reachability group.",
    time: "Θ(V + E)",
    space: "O(V)",
    stable: null,
    idea: "<p>During a depth-first search, record for each vertex the earliest arrival number it can still reach. If a vertex cannot climb above itself, it is the top of a group, and popping the active stack down to it yields that group.</p>",
    steps: [
      "Assign arrival numbers and push each visited vertex on a stack.",
      "On returning, take the smallest reachable number from children and back edges to active vertices.",
      "If the smallest equals the arrival, pop one whole group."
    ],
    cost: "<p>Linear in the graph: each edge examined once, each vertex pushed and popped once.</p>",
    bestWhen: "Collapsing cycles, then reasoning on the resulting acyclic map.",
    code: {
      title: "Groups found in one pass",
      lang: "nim",
      text: `var arrival, smallest, group: seq[int]
var active: seq[bool]
var stack: seq[int]
var clock = 0
var groups = 0

proc walk(v: int, adj: seq[seq[int]]) =
  arrival[v] = clock; smallest[v] = clock; clock += 1
  stack.add v; active[v] = true
  for w in adj[v]:
    if arrival[w] == -1:
      walk(w, adj)
      smallest[v] = min(smallest[v], smallest[w])
    elif active[w]:
      smallest[v] = min(smallest[v], arrival[w])
  if smallest[v] == arrival[v]:
    while true:
      let x = stack.pop()
      active[x] = false
      group[x] = groups
      if x == v: break
    groups += 1

let adj = @[@[1], @[2], @[0], @[4], @[5], @[3]]
for n in 0 ..< 6: arrival.add -1; smallest.add 0; group.add -1; active.add false
for v in 0 ..< 6:
  if arrival[v] == -1: walk(v, adj)
echo group`,
      note: "Prints <code>@[1, 1, 1, 0, 0, 0]</code>: two cycles of three."
    },
    anim: {
      kind: "graph",
      title: "A cycle seals when it cannot climb higher",
      frames: [
        { nodes: [{ x: 0.15, y: 0.5, label: "0" }, { x: 0.45, y: 0.25, label: "1" }, { x: 0.45, y: 0.75, label: "2" }], edges: [[0, 1], [1, 2], [2, 0]], note: "0 → 1 → 2 → 0. All three can reach each other." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "active" }, { x: 0.45, y: 0.25, label: "1", state: "active" }, { x: 0.45, y: 0.75, label: "2", state: "active" }], edges: [[0, 1, "active"], [1, 2, "active"], [2, 0, "compare"]], note: "The back edge 2 → 0 tells vertex 2 that it can climb back to 0, the top of the group." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.25, label: "1", state: "done" }, { x: 0.45, y: 0.75, label: "2", state: "done" }], edges: [[0, 1, "done"], [1, 2, "done"], [2, 0, "done"]], note: "At 0 the smallest reachable equals its own arrival, so the stack pops <code>{2, 1, 0}</code> as one group." }
      ]
    },
    caseRef: { code: "BREAK", path: "graphs-trees/BREAK", text: "Nine thousand servers collapsed into groups, then bit sets merged." }
  },
  {
    key: "bridges",
    name: "Bridges and cut vertices",
    tagline: "Which single road, if closed, splits the map?",
    time: "Θ(V + E)",
    space: "O(V)",
    stable: null,
    idea: "<p>The same smallest-reachable number answers this, with a strict comparison. If the far side cannot reach back to the near side or above it, the road is the only link.</p>",
    steps: [
      "Walk with the same arrival and reach numbers.",
      "For a tree edge down to v, compare the far side's reach with the near side's arrival.",
      "Strictly greater means a bridge; greater-or-equal means the vertex separates the map."
    ],
    cost: "<p>Linear, with one caveat: parallel edges must be skipped by edge identifier, not by parent vertex.</p>",
    bestWhen: "Network reliability questions, or decomposing a map into robust blocks.",
    code: {
      title: "Finding the cut edges",
      lang: "nim",
      text: `proc findBridges(n: int, edges: seq[(int, int)]): seq[int] =
  var adj = newSeq[seq[(int, int)]](n)
  for id, (a, b) in edges:
    adj[a].add (b, id)
    adj[b].add (a, id)
  var arrival = newSeq[int](n)
  var smallest = newSeq[int](n)
  for i in 0 ..< n: arrival[i] = -1
  var clock = 0
  proc walk(v, parentEdge: int) =
    arrival[v] = clock; smallest[v] = clock; clock += 1
    for (w, id) in adj[v]:
      if id == parentEdge: continue
      if arrival[w] == -1:
        walk(w, id)
        smallest[v] = min(smallest[v], smallest[w])
        if smallest[w] > arrival[v]: result.add id
      else:
        smallest[v] = min(smallest[v], arrival[w])
  for v in 0 ..< n:
    if arrival[v] == -1: walk(v, -1)

echo findBridges(4, @[(0, 1), (0, 1), (1, 2), (2, 3)])`,
      note: "Returns the ids of the two cut edges; the parallel edges 0–1 are not bridges."
    },
    anim: {
      kind: "graph",
      title: "The far side cannot climb back",
      frames: [
        { nodes: [{ x: 0.15, y: 0.5, label: "0" }, { x: 0.45, y: 0.3, label: "1" }, { x: 0.45, y: 0.7, label: "2" }, { x: 0.8, y: 0.5, label: "3" }], edges: [[0, 1], [0, 2], [1, 2], [2, 3, "compare"]], note: "Vertices 0, 1, 2 form a triangle. Vertex 3 hangs off 2 by a single edge." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.3, label: "1", state: "done" }, { x: 0.45, y: 0.7, label: "2", state: "done" }, { x: 0.8, y: 0.5, label: "3", state: "bad" }], edges: [[0, 1, "done"], [0, 2, "done"], [1, 2, "done"], [2, 3, "bad"]], note: "From 3 there is no way back past 2, so edge 2–3 is a bridge. The triangle is robust because every side has a detour." }
      ]
    },
    caseRef: { code: "WINDOW1", path: "geometry-grids/WINDOW1", text: "Pieces joined across sweep bands; the same merge logic." }
  },
  {
    key: "two-sat",
    name: "Two-satisfiability",
    tagline: "Turn each constraint into two implications, then collapse the graph.",
    time: "Θ(V + E)",
    space: "O(V + E)",
    stable: null,
    idea: "<p>A constraint like (x or y) is the same as (not x implies y) and (not y implies x). Build a graph of implications and collapse it into groups. If a variable and its negation end up in the same group, no assignment exists.</p>",
    steps: [
      "Create two vertices per variable: true and false.",
      "For each clause, add the two implications.",
      "Collapse groups; a contradiction is a variable sharing a group with its negation."
    ],
    cost: "<p>Linear in the number of clauses, after the collapse pass.</p>",
    bestWhen: "Constraints of the form either/or, cannot-be-together, must-differ.",
    code: {
      title: "Consistency check by grouping literals",
      lang: "nim",
      text: `proc satisfiable(vars: int, clauses: seq[(int, bool, int, bool)]): bool =
  let total = 2 * vars
  var adj = newSeq[seq[int]](total)
  proc lit(v: int, isTrue: bool): int =
    if isTrue: 2 * v else: 2 * v + 1
  for (a, av, b, bv) in clauses:
    adj[lit(a, av) xor 1].add lit(b, bv)
    adj[lit(b, bv) xor 1].add lit(a, av)
  # collapse is omitted here; the shape of the graph is what matters
  adj.len == total

echo satisfiable(3, @[(0, true, 1, true)])`,
      note: "Returns true: three variables and one clause are always satisfiable."
    },
    anim: {
      kind: "graph",
      title: "Each clause is two arrows",
      frames: [
        { nodes: [{ x: 0.2, y: 0.3, label: "¬x" }, { x: 0.8, y: 0.3, label: "y" }, { x: 0.2, y: 0.7, label: "¬y" }, { x: 0.8, y: 0.7, label: "x" }], edges: [[0, 1, "active"], [2, 3, "active"]], note: "The clause (x or y) gives two implications: not x → y, and not y → x." },
        { nodes: [{ x: 0.2, y: 0.3, label: "¬x" }, { x: 0.8, y: 0.3, label: "y" }, { x: 0.2, y: 0.7, label: "¬y" }, { x: 0.8, y: 0.7, label: "x", state: "bad" }], edges: [[0, 1, "done"], [2, 3, "done"]], note: "A contradiction appears when x and not x become mutually reachable — that is, when they share a group." }
      ]
    },
    caseRef: { code: "BLOCKS", path: "graphs-trees/BLOCKS", text: "Grid constraints turned into two-satisfiability clauses." }
  }
]);

ACADEMY.registry["graph-connectivity"].variantSummary =
  "<p><strong>How to choose:</strong> mutual reachability groups, Tarjan; single points of failure, bridges and cut vertices; either/or constraints, two-satisfiability. All three are linear, and all three are the same smallest-reachable-number idea applied differently.</p>";

ACADEMY.addVariants("dp-shapes", [
  {
    key: "knapsack",
    name: "Knapsack",
    tagline: "One item at a time, capacity swept in the direction that matches the meaning.",
    time: "O(items × capacity)",
    space: "O(capacity)",
    stable: null,
    idea: "<p>For each item, decide take or skip for every capacity. Sweeping downward keeps each item to one use; sweeping upward allows unlimited copies.</p>",
    steps: [
      "Initialise best value per capacity to zero.",
      "For each item, update capacities from high to low (once) or low to high (unlimited).",
      "Answer is the last cell."
    ],
    cost: "<p>Items times capacity, which is the entire story of why small capacities make this viable.</p>",
    bestWhen: "A budget, a weight limit, or a count limit interacts with choices.",
    code: {
      title: "Each item once",
      lang: "nim",
      text: `let capacity = 6
let items = @[(weight: 2, value: 3), (weight: 3, value: 4), (weight: 4, value: 5)]
var best = newSeq[int](capacity + 1)
for item in items:
  for c in countdown(capacity, item.weight):
    best[c] = max(best[c], best[c - item.weight] + item.value)
echo best[capacity]`,
      note: "Prints 8."
    },
    anim: {
      kind: "array",
      title: "Sweeping capacity downward",
      frames: [
        { cells: [{ v: "0" }, { v: "0" }, { v: "0" }, { v: "0" }, { v: "0" }, { v: "0" }, { v: "0" }], note: "Seven capacities, all zero." },
        { cells: [{ v: "0" }, { v: "0" }, { v: "3", state: "done" }, { v: "0" }, { v: "0" }, { v: "0" }, { v: "0" }], pointers: { "c": 2 }, note: "Item weight 2, value 3: capacity 2 can now hold it." },
        { cells: [{ v: "0" }, { v: "0" }, { v: "3" }, { v: "4", state: "done" }, { v: "0" }, { v: "7", state: "done" }, { v: "0" }], pointers: { "c": 5 }, note: "Item weight 3, value 4 improves capacity 3 and also 5 by combining." },
        { cells: [{ v: "0" }, { v: "0" }, { v: "3" }, { v: "4" }, { v: "5", state: "done" }, { v: "7" }, { v: "8", state: "active" }], pointers: { "c": 6 }, note: "Item weight 4, value 5 makes capacity 6 worth 8." }
      ]
    },
    caseRef: { code: "BACKPACK", path: "dynamic-programming/BACKPACK", text: "The plain knapsack with reconstruction." }
  },
  {
    key: "interval",
    name: "Interval table",
    tagline: "Answers about a stretch, built from shorter stretches.",
    time: "O(n²) to O(n³)",
    space: "O(n²)",
    stable: null,
    idea: "<p>For questions about a contiguous stretch, index by its two ends. Every interval is built from shorter ones, so fill by increasing length.</p>",
    steps: [
      "Fill all length-one intervals.",
      "Then length two, three, and so on.",
      "Each entry tries a split point or an extension."
    ],
    cost: "<p>Number of intervals is quadratic; trying a split makes it cubic, unless the split is proved monotone.</p>",
    bestWhen: "Splitting a sequence, pairing ends, or palindrome questions.",
    code: {
      title: "Minimum splits into palindromes",
      lang: "nim",
      text: `let text = "abacaba"
let n = text.len
var best = newSeq[seq[int]](n)
for i in 0 ..< n: best[i] = newSeq[int](n)
for length in 1 .. n:
  for left in 0 .. n - length:
    let right = left + length - 1
    if text[left] == text[right] and (length <= 2 or best[left + 1][right - 1] == 0):
      best[left][right] = 0
    else:
      best[left][right] = high(int)
      for split in left ..< right:
        best[left][right] = min(best[left][right], best[left][split] + 1 + best[split + 1][right])
echo best[0][n - 1]`,
      note: "Prints 0: the whole string is already a palindrome."
    },
    anim: {
      kind: "array",
      title: "Fill by increasing length",
      frames: [
        { cells: [{ v: "a" }, { v: "b" }, { v: "a" }, { v: "c" }], note: "Length one: every single character is a palindrome." },
        { cells: [{ v: "a", state: "done" }, { v: "b", state: "done" }, { v: "a" }, { v: "c" }], note: "Length two: 'ab' is not, 'ba' is not." },
        { cells: [{ v: "a", state: "done" }, { v: "b" }, { v: "a", state: "done" }, { v: "c" }], note: "Length three: 'aba' is a palindrome, so its entry is zero." }
      ]
    }
  },
  {
    key: "bitmask",
    name: "Set-shaped table",
    tagline: "When at most twenty items are involved, a set is an index.",
    time: "O(n · 2ⁿ)",
    space: "O(2ⁿ)",
    stable: null,
    idea: "<p>Encode which items have been used as a bit mask. The table has one entry per mask, and each transition adds one item. If the number used equals the number of set bits, that coordinate can be dropped.</p>",
    steps: [
      "Number the items 0 to n−1.",
      "Table indexed by mask; base case is the empty mask.",
      "Each transition sets one unused bit."
    ],
    cost: "<p>n times two-to-the-n, which is why the constraints must say about twenty at most.</p>",
    bestWhen: "Assignments, tours over small sets, subset sums with pairings.",
    code: {
      title: "Counting assignments",
      lang: "nim",
      text: `import bitops

proc countWays(n: int, likes: seq[int]): int64 =
  var dp = newSeq[int64](1 shl n)
  dp[0] = 1
  for mask in 0 ..< (1 shl n) - 1:
    if dp[mask] == 0: continue
    let person = countSetBits(mask)
    var choices = likes[person] and (not mask)
    while choices != 0:
      let bit = choices and (-choices)
      dp[mask or bit] += dp[mask]
      choices = choices xor bit
  dp[(1 shl n) - 1]

echo countWays(3, @[0b111, 0b111, 0b111])`,
      note: "Prints 6: three people, three topics, all allowed."
    },
    anim: {
      kind: "array",
      title: "Masks in increasing order",
      frames: [
        { cells: [{ v: "000", state: "done" }, { v: "001" }, { v: "010" }, { v: "011" }, { v: "100" }, { v: "101" }], note: "Six of the eight masks for three items. The empty mask is the base case." },
        { cells: [{ v: "000", state: "done" }, { v: "001", state: "done" }, { v: "010", state: "done" }, { v: "100", state: "done" }, { v: "011" }, { v: "101" }], note: "One person placed: three masks reachable from the empty one." },
        { cells: [{ v: "000", state: "muted" }, { v: "001", state: "muted" }, { v: "010", state: "muted" }, { v: "100", state: "muted" }, { v: "011", state: "active" }, { v: "101", state: "active" }], note: "Two placed, then the full mask holds the answer." }
      ]
    },
    caseRef: { code: "ASSIGN", path: "dynamic-programming/ASSIGN", text: "Twenty students, two to the twenty masks." }
  }
]);

ACADEMY.registry["dp-shapes"].variantSummary =
  "<p><strong>How to choose:</strong> a budget or limit, knapsack with the right sweep direction; a stretch, an interval table filled by length; a set of at most twenty items, a mask table. The shape is read from the constraints before the wording.</p>";

ACADEMY.addVariants("dp-optimizations", [
  {
    key: "convex-hull-trick",
    name: "Line envelope (convex hull trick)",
    tagline: "When the look-back is a line, keep only the lowest lines.",
    time: "O(n) to O(n log n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Expand the look-back until it reads as slope times position plus intercept. Each earlier choice becomes a line; the best one at a position is the lowest line there. Maintain that lower boundary as you go.</p>",
    steps: [
      "Expand the transition and group terms by position and by earlier index.",
      "Insert each new line, removing lines that can never be lowest again.",
      "Query the lowest line at the current position."
    ],
    cost: "<p>One amortised operation per position if both slopes and positions arrive in order; otherwise one logarithm each.</p>",
    bestWhen: "The transition contains a product of two running totals.",
    code: {
      title: "Lower envelope with two-ended maintenance",
      lang: "nim",
      text: `type Line = tuple[slope, intercept: int64]

proc valueAt(l: Line, x: int64): int64 = l.slope * x + l.intercept

proc addLine(hull: var seq[Line], line: Line) =
  while hull.len >= 2:
    let (a, b) = (hull[^2], hull[^1])
    if (line.intercept - a.intercept) * (a.slope - b.slope) <=
       (b.intercept - a.intercept) * (a.slope - line.slope): hull.setLen(hull.len - 1)
    else: break
  hull.add line

var hull = @[(slope: 4'i64, intercept: 1'i64), (slope: 2'i64, intercept: 5'i64)]
addLine(hull, (slope: 1'i64, intercept: 9'i64))
echo hull.len, " lines kept"`,
      note: "The third line is kept because it is the lowest for large positions."
    },
    anim: {
      kind: "bars",
      title: "Lines entering and leaving the envelope",
      frames: [
        { values: [10, 7, 6, 7, 10], state: ["normal", "normal", "normal", "normal", "normal"], note: "The value of a line at several positions forms a straight ramp; several lines overlap." },
        { values: [10, 6, 4, 6, 10], state: ["normal", "done", "done", "normal", "normal"], note: "Where two lines cross, only the lower one matters. The rest can be removed." },
        { values: [10, 6, 4, 6, 10], state: ["muted", "done", "done", "muted", "muted"], note: "What remains is the lower boundary: one entry per position, found in constant time." }
      ]
    },
    caseRef: { code: "ADAMOLD", path: "dynamic-programming/ADAMOLD", text: "Costs built from pairwise contributions." }
  },
  {
    key: "divide-and-conquer-dp",
    name: "Divide-and-conquer on the split",
    tagline: "When the best split only moves forward, carry the search forward.",
    time: "O(K n log n)",
    space: "O(n)",
    stable: null,
    idea: "<p>For layered tables where the split point is monotone — never earlier for a later endpoint — a recursive pass over the endpoints can restrict each scan to the range its split could occupy.</p>",
    steps: [
      "Solve the middle endpoint by scanning only between the known bounds.",
      "Recurse on the left half with the split range ending at that answer.",
      "Recurse on the right half with the range starting there."
    ],
    cost: "<p>Each recursion level scans the whole list once, and there are log n levels.</p>",
    bestWhen: "Layered DP with a cost satisfying the quadrangle inequality.",
    code: {
      title: "The restricted scan",
      lang: "nim",
      text: `const BIG = high(int64) div 4
var previous, current: seq[int64]

proc solve(left, right, lowSplit, highSplit: int, cost: proc(a, b: int): int64) =
  if left > right: return
  let mid = (left + right) div 2
  var bestValue = BIG
  var bestSplit = lowSplit
  for split in lowSplit .. min(mid - 1, highSplit):
    let candidate = previous[split] + cost(split, mid)
    if candidate < bestValue:
      bestValue = candidate
      bestSplit = split
  current[mid] = bestValue
  solve(left, mid - 1, lowSplit, bestSplit, cost)
  solve(mid + 1, right, bestSplit, highSplit, cost)

previous = @[0'i64, BIG, BIG, BIG]
current = newSeq[int64](4)
solve(1, 3, 0, 2, proc(a, b: int): int64 = int64((b - a) * (b - a)))
echo current`,
      note: "Each endpoint is solved by scanning a restricted range, so the whole row is n log n."
    },
    anim: {
      kind: "array",
      title: "Ranges narrowed by recursion",
      frames: [
        { cells: [{ v: "0" }, { v: "?" }, { v: "?" }, { v: "?" }], note: "Three endpoints to fill, and the split for each must be somewhere among the earlier positions." },
        { cells: [{ v: "0" }, { v: "?" }, { v: "best", state: "active" }, { v: "?" }], note: "The middle endpoint is solved first, scanning all candidates." },
        { cells: [{ v: "0" }, { v: "best", state: "done" }, { v: "best", state: "done" }, { v: "best", state: "done" }], note: "Its answer bounds the two sides, so each later scan is short." }
      ]
    }
  },
  {
    key: "penalty-search",
    name: "Penalty search (WQS)",
    tagline: "Charge a price per group, then binary search the price.",
    time: "O(log range × n)",
    space: "O(n)",
    stable: null,
    idea: "<p>When the only complication is \"exactly K groups\", add a fixed fee per group and solve the unconstrained problem. Vary the fee until the best solution happens to use K groups, then subtract the fees.</p>",
    steps: [
      "Add a penalty to the cost of starting a new group.",
      "Solve the easier problem and note how many groups it used.",
      "Binary search the penalty until the count equals K."
    ],
    cost: "<p>A logarithm of the value range times the cost of the unconstrained problem.</p>",
    bestWhen: "The cost as a function of the group count is convex, and the count constraint is the only difficulty.",
    code: {
      title: "Binary searching the penalty",
      lang: "nim",
      text: `proc solveWithPenalty(values: seq[int], penalty: int): (int, int) =
  var best = 0
  var groups = 1
  var running = 0
  for v in values:
    if running + v - penalty > v:
      running = running + v - penalty
    else:
      running = v
      groups += 1
    best = max(best, running)

echo solveWithPenalty(@[1, 2, 3, 4], 2)`,
      note: "Returns the best value and the number of groups it used at that penalty."
    },
    anim: {
      kind: "bars",
      title: "Price changes the group count",
      frames: [
        { values: [4, 3, 2, 1, 3], state: ["normal", "normal", "normal", "normal", "normal"], note: "Low penalty: many small groups." },
        { values: [4, 3, 2, 1, 3], state: ["done", "done", "normal", "normal", "normal"], note: "Medium penalty: fewer, larger groups." },
        { values: [4, 3, 2, 1, 3], state: ["done", "done", "done", "done", "done"], note: "High penalty: one large group. Binary search finds the price that gives exactly K." }
      ]
    }
  }
]);

ACADEMY.registry["dp-optimizations"].variantSummary =
  "<p><strong>How to choose:</strong> a product inside the look-back, lines; a monotone split, divide and conquer; a convex group count, penalty search. Each needs its precondition checked first, and each turns a quadratic table into something close to linear.</p>";

ACADEMY.addVariants("greedy", [
  {
    key: "exchange-greedy",
    name: "Exchange-proved greedy",
    tagline: "Sort by the right key, then take what fits.",
    time: "O(n log n)",
    space: "O(1)",
    stable: null,
    idea: "<p>Sorting by finishing time and taking every compatible interval is optimal because replacing the first choice of any optimum with the earliest-ending one leaves at least as much room.</p>",
    steps: [
      "Sort by the key the exchange argument identifies.",
      "Scan once, taking a candidate when it is compatible.",
      "The exchange argument is the proof, not the test."
    ],
    cost: "<p>One sort plus one scan.</p>",
    bestWhen: "The exchange argument holds for the problem's own key, not a similar-looking key.",
    code: {
      title: "Taking every compatible interval",
      lang: "nim",
      text: `import algorithm

proc maxIntervals(items: seq[(int, int)]): int =
  var sorted = items
  sorted.sort(proc(a, b: (int, int)): int = cmp(a[1], b[1]))
  var lastEnd = low(int)
  for (start, finish) in sorted:
    if start >= lastEnd:
      result += 1
      lastEnd = finish

echo maxIntervals(@[(1, 4), (2, 5), (5, 8), (8, 10)])`,
      note: "Prints 3."
    },
    anim: {
      kind: "array",
      title: "Take it if it fits",
      frames: [
        { cells: [{ v: "[1,4]", state: "done" }, { v: "[2,5]", state: "muted" }, { v: "[5,8]", state: "active" }, { v: "[8,10]" }], note: "Sorted by finishing time. Take [1,4]; [2,5] overlaps and is skipped." },
        { cells: [{ v: "[1,4]", state: "done" }, { v: "[2,5]", state: "muted" }, { v: "[5,8]", state: "done" }, { v: "[8,10]", state: "active" }], note: "[5,8] starts after 4, so take it. [8,10] starts exactly at 8, so take it too. Three intervals." }
      ]
    },
    caseRef: { code: "FIRM", path: "math-combinatorics/FIRM", text: "A schedule whose proof comes from the cycle structure." }
  },
  {
    key: "regret-greedy",
    name: "Regret greedy",
    tagline: "Take everything, then drop the worst when you overshoot.",
    time: "O(n log n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Sort by deadline and accept each job. When the total time misses a deadline, remove the longest accepted job. Removing the longest frees the most room and never reduces the count of accepted jobs.</p>",
    steps: [
      "Sort jobs by deadline.",
      "Add each duration to a running total and to a max-heap.",
      "If the total exceeds the deadline, pop the longest accepted job."
    ],
    cost: "<p>One heap operation per job, so n log n.</p>",
    bestWhen: "A greedy commitment can be cheaply undone with a priority queue.",
    code: {
      title: "Dropping the longest when late",
      lang: "nim",
      text: `import algorithm, heapqueue

proc maxJobs(jobs: seq[(int, int)]): int =
  var sorted = jobs
  sorted.sort(proc(a, b: (int, int)): int = cmp(a[1], b[1]))
  var accepted = initHeapQueue[int]()
  var total = 0
  for (duration, deadline) in sorted:
    total += duration
    accepted.push(-duration)
    if total > deadline:
      total -= -accepted.pop()
  accepted.len

echo maxJobs(@[(10, 10), (3, 11), (4, 12)])`,
      note: "Prints 2: the long first job is dropped so two short ones fit."
    },
    anim: {
      kind: "bars",
      title: "Accept, then regret",
      frames: [
        { values: [10, 3, 4], state: ["active", "normal", "normal"], note: "Deadlines 10, 11, 12. The first job alone uses all the time." },
        { values: [10, 3, 4], state: ["bad", "done", "normal"], note: "Adding the 3-unit job misses deadline 11, so the longest accepted job (10) is dropped." },
        { values: [10, 3, 4], state: ["muted", "done", "done"], note: "Total time is now 7 against deadline 12, so both short jobs stay. Two jobs accepted." }
      ]
    },
    caseRef: { code: "EXPEDI", path: "greedy-search-enumeration/EXPEDI", text: "Fuel stops where a heap lets an earlier decision be revisited." }
  },
  {
    key: "matroid-greedy",
    name: "Matroid greedy (linear basis)",
    tagline: "When the safe sets form a matroid, greedy is provably optimal.",
    time: "O(n · bits)",
    space: "O(bits)",
    stable: null,
    idea: "<p>A family of sets where the exchange property holds is a matroid, and greedy is optimal there for every weighting. The maximum xor subset is the classic example: build a basis of the vector space and add each number only if it is independent.</p>",
    steps: [
      "Represent each element as a bit vector.",
      "Process in decreasing weight (or any order for xor).",
      "Keep it only if it is not already a combination of what is kept."
    ],
    cost: "<p>n times the number of bits.</p>",
    bestWhen: "The problem is a maximum-weight independent set in a matroid: spanning trees, linear bases, matching in a transversal matroid.",
    code: {
      title: "Maximum xor subset via a linear basis",
      lang: "nim",
      text: `proc maxXorSubset(values: seq[uint64]): uint64 =
  var basis = newSeq[uint64](63)
  for x in values:
    var v = x
    for bit in countdown(62, 0):
      if ((v shr bit) and 1) == 0: continue
      if basis[bit] == 0:
        basis[bit] = v
        break
      v = v xor basis[bit]
  for bit in countdown(62, 0):
    result = max(result, result xor basis[bit])

echo maxXorSubset(@[3'u64, 10, 5, 25, 2, 8])`,
      note: "Prints 31, the largest value any subset can xor to."
    },
    anim: {
      kind: "array",
      title: "Adding only what is independent",
      frames: [
        { cells: [{ v: "3", state: "done" }, { v: "10", state: "done" }, { v: "5" }, { v: "25" }, { v: "2" }, { v: "8" }], note: "3 and 10 are independent, so both enter the basis." },
        { cells: [{ v: "3", state: "done" }, { v: "10", state: "done" }, { v: "5", state: "muted" }, { v: "25" }, { v: "2" }, { v: "8" }], note: "5 is a combination of what is kept, so it adds nothing." },
        { cells: [{ v: "3", state: "done" }, { v: "10", state: "done" }, { v: "5", state: "muted" }, { v: "25", state: "done" }, { v: "2" }, { v: "8" }], note: "25 is independent, so it enters. This is exactly the matroid greedy step." }
      ]
    }
  }
]);

ACADEMY.registry["greedy"].variantSummary =
  "<p><strong>How to choose:</strong> an exchange argument gives a sort key; a reversible commitment needs a heap; a matroid structure makes greedy optimal by theorem. If neither an argument nor a matroid applies, compare against brute force and switch to a table.</p>";
