ACADEMY.addVariants("graph-traversal", [
  {
    key: "bfs",
    name: "Breadth-first search",
    tagline: "Process the frontier in arrival order; distances come out right on first touch.",
    time: "Θ(V + E)",
    space: "O(V)",
    stable: null,
    idea: "<p>A queue serves the oldest frontier vertex first, so the whole ring at distance one is finished before distance two begins. The first time a vertex is seen, its distance is final.</p>",
    steps: [
      "Seed the queue with the source at distance zero.",
      "Take the front, look at its neighbours, and enqueue unseen ones at distance plus one.",
      "Mark on enqueue, not on dequeue."
    ],
    cost: "<p>Each vertex enters once and each edge is examined twice, so linear in the graph size.</p>",
    bestWhen: "Fewest moves, unweighted graphs, nearest source, connected components.",
    code: {
      title: "Rings of distance",
      lang: "nim",
      text: `import deques

proc bfs(neighbours: seq[seq[int]], start: int): seq[int] =
  result = newSeq[int](neighbours.len)
  for i in 0 ..< result.len: result[i] = -1
  var frontier = initDeque[int]()
  result[start] = 0
  frontier.addLast start
  while frontier.len > 0:
    let v = frontier.popFirst()
    for next in neighbours[v]:
      if result[next] != -1: continue
      result[next] = result[v] + 1
      frontier.addLast next

echo bfs(@[@[1, 2], @[0, 3], @[0, 3, 4], @[1, 2], @[2]], 0)`,
      note: "Prints <code>@[0, 1, 1, 2, 2]</code>."
    },
    anim: {
      kind: "graph",
      title: "One ring at a time",
      frames: [
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "active" }, { x: 0.45, y: 0.25, label: "1" }, { x: 0.45, y: 0.75, label: "2" }, { x: 0.8, y: 0.5, label: "3" }], edges: [[0, 1], [0, 2], [1, 3], [2, 3]], note: "Start at 0. Distance 0 is just the source." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.25, label: "1", state: "done" }, { x: 0.45, y: 0.75, label: "2", state: "done" }, { x: 0.8, y: 0.5, label: "3" }], edges: [[0, 1, "done"], [0, 2, "done"], [1, 3], [2, 3]], note: "<strong>Ring 1:</strong> both neighbours are one edge away." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.25, label: "1", state: "done" }, { x: 0.45, y: 0.75, label: "2", state: "done" }, { x: 0.8, y: 0.5, label: "3", state: "done" }], edges: [[0, 1, "done"], [0, 2, "done"], [1, 3, "done"], [2, 3]], note: "<strong>Ring 2:</strong> vertex 3 is two edges away, reached the first time it is seen." }
      ]
    },
    caseRef: { code: "BITMAP", path: "graphs-trees/BITMAP", text: "Nearest source for every cell, by seeding many starts at once." }
  },
  {
    key: "dfs",
    name: "Depth-first search",
    tagline: "Follow one path to the end, then back up and take the next branch.",
    time: "Θ(V + E)",
    space: "O(V) stack",
    stable: null,
    idea: "<p>A stack serves the most recent frontier vertex, so the search dives instead of spreading. Finishing times and subtree intervals come from this order, which is why DFS is the base for components, cycles and ordering.</p>",
    steps: [
      "Push the start and mark it.",
      "Take the top, push one unseen neighbour, and repeat until stuck.",
      "Back up: that is where finishing order comes from."
    ],
    cost: "<p>Linear like BFS, but with a depth-first order that gives extra structure.</p>",
    bestWhen: "Cycle detection, topological order, subtree intervals, strongly connected components.",
    code: {
      title: "Iterative depth-first, numbering each visit",
      lang: "nim",
      text: `proc dfsOrder(neighbours: seq[seq[int]], start: int): seq[int] =
  var seen = newSeq[bool](neighbours.len)
  var stack = @[start]
  while stack.len > 0:
    let v = stack.pop()
    if seen[v]: continue
    seen[v] = true
    result.add v
    for next in neighbours[v]:
      if not seen[next]: stack.add next

echo dfsOrder(@[@[1, 2], @[3], @[4], @[], @[]], 0)`,
      note: "Prints one valid depth-first order, for example <code>@[0, 2, 1, 3, 4]</code>."
    },
    anim: {
      kind: "graph",
      title: "Down one branch, then back",
      frames: [
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "active" }, { x: 0.45, y: 0.25, label: "1" }, { x: 0.45, y: 0.75, label: "2" }, { x: 0.8, y: 0.25, label: "3" }], edges: [[0, 1], [0, 2], [1, 3]], note: "Start at 0. Depth-first goes into 1 before finishing 2." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.25, label: "1", state: "done" }, { x: 0.45, y: 0.75, label: "2" }, { x: 0.8, y: 0.25, label: "3", state: "active" }], edges: [[0, 1, "done"], [0, 2], [1, 3, "done"]], note: "Dive to 3 along the first branch." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.25, label: "1", state: "done" }, { x: 0.45, y: 0.75, label: "2", state: "done" }, { x: 0.8, y: 0.25, label: "3", state: "done" }], edges: [[0, 1, "done"], [0, 2, "done"], [1, 3, "done"]], note: "Back up and take the remaining branch. Finishing order is 3, 1, 2, 0." }
      ]
    },
    caseRef: { code: "POUR1", path: "number-theory/POUR1", text: "A search whose state graph has structure that replaces the search." }
  },
  {
    key: "topological",
    name: "Topological order",
    tagline: "Repeatedly take any task with nothing left depending on it.",
    time: "Θ(V + E)",
    space: "O(V)",
    stable: null,
    idea: "<p>Count how many prerequisites each vertex has. Start from the ones with none. Each time a vertex is finished, decrement its dependants; those that reach zero become available.</p>",
    steps: [
      "Count incoming edges per vertex.",
      "Queue every vertex with count zero.",
      "Remove them one by one, decrementing dependants."
    ],
    cost: "<p>Linear, and if fewer than V vertices come out, the graph contains a cycle.</p>",
    bestWhen: "Dependencies, build orders, DP over a directed acyclic graph.",
    code: {
      title: "Order derived from in-degrees",
      lang: "nim",
      text: `proc topological(everyVertices: int, edges: seq[(int, int)]): seq[int] =
  var incoming = newSeq[int](everyVertices)
  var next = newSeq[seq[int]](everyVertices)
  for (a, b) in edges:
    next[a].add b
    incoming[b] += 1
  var queue: seq[int]
  for v in 0 ..< everyVertices:
    if incoming[v] == 0: queue.add v
  var front = 0
  while front < queue.len:
    let v = queue[front]
    front += 1
    result.add v
    for w in next[v]:
      incoming[w] -= 1
      if incoming[w] == 0: queue.add w

echo topological(4, @[(0, 1), (0, 2), (1, 3), (2, 3)])`,
      note: "Returns a valid order, for example <code>@[0, 1, 2, 3]</code>."
    },
    anim: {
      kind: "graph",
      title: "Tasks become available",
      frames: [
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "active" }, { x: 0.45, y: 0.3, label: "1" }, { x: 0.45, y: 0.7, label: "2" }, { x: 0.8, y: 0.5, label: "3" }], edges: [[0, 1], [0, 2], [1, 3], [2, 3]], note: "Only 0 has no prerequisites, so it goes first." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.3, label: "1", state: "active" }, { x: 0.45, y: 0.7, label: "2", state: "active" }, { x: 0.8, y: 0.5, label: "3" }], edges: [[0, 1, "done"], [0, 2, "done"], [1, 3], [2, 3]], note: "After 0 both 1 and 2 become available." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.3, label: "1", state: "done" }, { x: 0.45, y: 0.7, label: "2", state: "done" }, { x: 0.8, y: 0.5, label: "3", state: "done" }], edges: [[0, 1, "done"], [0, 2, "done"], [1, 3, "done"], [2, 3, "done"]], note: "Only when both are done does 3 become available. A cycle would leave some vertices stuck forever." }
      ]
    },
    caseRef: { code: "ADATOMEL", path: "graphs-trees/ADATOMEL", text: "Ordering work so every dependency is ready first." }
  }
]);

ACADEMY.registry["graph-traversal"].variantSummary =
  "<p><strong>How to choose:</strong> fewest edges, BFS; structure and finishing order, DFS; dependencies, a topological order. All three are linear, and the only real choice is which container the frontier uses.</p>";

ACADEMY.addVariants("shortest-paths", [
  {
    key: "zero-one-bfs",
    name: "0-1 BFS",
    tagline: "Weights of zero or one: push cheap arrivals to the front.",
    time: "Θ(V + E)",
    space: "O(V)",
    stable: null,
    idea: "<p>When every edge costs zero or one, a deque replaces the heap. A zero-cost arrival goes to the front because it belongs to the current distance layer; a one-cost arrival goes to the back.</p>",
    steps: [
      "Start with the source at the front.",
      "Take from the front, and push zero-cost neighbours to the front.",
      "Push one-cost neighbours to the back."
    ],
    cost: "<p>Linear, with no logarithm at all — the cheapest of all shortest-path methods.</p>",
    bestWhen: "Costs are only zero and one, such as free and paid moves.",
    code: {
      title: "Deque instead of heap",
      lang: "nim",
      text: `import deques

proc zeroOne(edges: seq[seq[(int, int)]], start: int): seq[int] =
  result = newSeq[int](edges.len)
  for i in 0 ..< result.len: result[i] = high(int)
  var dq = initDeque[int]()
  result[start] = 0
  dq.addLast start
  while dq.len > 0:
    let v = dq.popFirst()
    for (to, cost) in edges[v]:
      if result[v] + cost < result[to]:
        result[to] = result[v] + cost
        if cost == 0: dq.addFirst to else: dq.addLast to

echo zeroOne(@[@[(1, 0), (2, 1)], @[(3, 1)], @[(3, 0)], @[]], 0)`,
      note: "Prints <code>@[0, 0, 1, 1]</code>."
    },
    anim: {
      kind: "graph",
      title: "Free moves jump the queue",
      frames: [
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "active" }, { x: 0.45, y: 0.3, label: "1" }, { x: 0.45, y: 0.7, label: "2" }, { x: 0.8, y: 0.5, label: "3" }], edges: [[0, 1, null, 0], [0, 2, null, 1], [1, 3, null, 1], [2, 3, null, 0]], note: "Edge labels are costs. Start at 0." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.3, label: "1", state: "active" }, { x: 0.45, y: 0.7, label: "2" }, { x: 0.8, y: 0.5, label: "3" }], edges: [[0, 1, "done", 0], [0, 2, null, 1], [1, 3, null, 1], [2, 3, null, 0]], note: "The zero-cost move to 1 goes to the front, so 1 is processed before 2." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.3, label: "1", state: "done" }, { x: 0.45, y: 0.7, label: "2", state: "done" }, { x: 0.8, y: 0.5, label: "3", state: "done" }], edges: [[0, 1, "done", 0], [0, 2, "done", 1], [1, 3, "done", 1], [2, 3, "done", 0]], note: "Both lead to distance 1, and the deque kept the ordering without sorting." }
      ]
    }
  },
  {
    key: "dijkstra",
    name: "Dijkstra (closest first)",
    tagline: "Settle the closest unfinished vertex, then improve its neighbours.",
    time: "O((V + E) log V)",
    space: "O(V)",
    stable: null,
    idea: "<p>Because no edge is negative, the closest unfinished vertex can never be improved later. Settle it, relax its edges, and continue. A heap makes finding the closest vertex cheap.</p>",
    steps: [
      "Push the source with distance zero.",
      "Pop the closest vertex and skip stale entries.",
      "Relax its edges, pushing improved distances."
    ],
    cost: "<p>Each edge may cause one heap insertion, giving (V + E) log V.</p>",
    bestWhen: "Non-negative weights of any size.",
    code: {
      title: "Heap plus stale-entry check",
      lang: "nim",
      text: `import heapqueue

proc dijkstra(edges: seq[seq[(int, int)]], start: int): seq[int] =
  result = newSeq[int](edges.len)
  for i in 0 ..< result.len: result[i] = high(int)
  var pq = initHeapQueue[(int, int)]()
  result[start] = 0
  pq.push((0, start))
  while pq.len > 0:
    let (d, v) = pq.pop()
    if d != result[v]: continue
    for (to, w) in edges[v]:
      if d + w < result[to]:
        result[to] = d + w
        pq.push((d + w, to))

echo dijkstra(@[@[(1, 4), (2, 1)], @[(2, 2)], @[(1, 1), (3, 5)], @[]], 0)`,
      note: "Prints <code>@[0, 3, 1, 6]</code>."
    },
    anim: {
      kind: "graph",
      title: "Settling in order of distance",
      frames: [
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "active" }, { x: 0.45, y: 0.3, label: "1" }, { x: 0.45, y: 0.7, label: "2" }, { x: 0.8, y: 0.5, label: "3" }], edges: [[0, 1, null, 4], [0, 2, null, 1], [2, 1, null, 1], [2, 3, null, 5]], note: "Start at 0. Edge labels are costs." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.3, label: "1" }, { x: 0.45, y: 0.7, label: "2", state: "active" }, { x: 0.8, y: 0.5, label: "3" }], edges: [[0, 1, "done", 4], [0, 2, "done", 1], [2, 1, null, 1], [2, 3, null, 5]], note: "0 is settled. Its neighbours get 4 and 1; the closest is 2 at 1." },
        { nodes: [{ x: 0.15, y: 0.5, label: "0", state: "done" }, { x: 0.45, y: 0.3, label: "1", state: "active" }, { x: 0.45, y: 0.7, label: "2", state: "done" }, { x: 0.8, y: 0.5, label: "3", state: "done" }], edges: [[0, 1, "done", 4], [0, 2, "done", 1], [2, 1, "done", 1], [2, 3, "done", 5]], note: "Vertex 2 settles, improving 1 from 4 to 2 and reaching 3 at 6. The detour was cheaper than the direct road." }
      ]
    },
    caseRef: { code: "MMINPAID", path: "graphs-trees/MMINPAID", text: "The same method over states that remember visited cities." }
  },
  {
    key: "floyd",
    name: "All pairs (Floyd–Warshall)",
    tagline: "Three loops, every pair, one intermediate vertex at a time.",
    time: "Θ(V³)",
    space: "Θ(V²)",
    stable: null,
    idea: "<p>For each possible intermediate vertex k, ask whether going through k improves any pair. After k has been considered, every shortest path using no vertex after k in the order is known.</p>",
    steps: [
      "Fill a matrix with direct edge costs and infinity elsewhere.",
      "Loop over k, then i, then j, relaxing through k.",
      "Keep k outermost, or the recurrence is wrong."
    ],
    cost: "<p>Cubic in the vertex count, which restricts it to a few hundred vertices.</p>",
    bestWhen: "Small graph, all pairs, or a DP whose state is a pair of vertices.",
    code: {
      title: "Three loops in the right order",
      lang: "nim",
      text: `proc allPairs(w: var seq[seq[int]]) =
  let n = w.len
  for k in 0 ..< n:
    for i in 0 ..< n:
      for j in 0 ..< n:
        w[i][j] = min(w[i][j], w[i][k] + w[k][j])

var dist = @[@[0, 5, 100], @[100, 0, 2], @[100, 100, 0]]
allPairs(dist)
echo dist[0][2]`,
      note: "Prints 7: 0 → 1 → 2 beats the direct cost 100."
    },
    anim: {
      kind: "array",
      title: "Diagonal improvement",
      frames: [
        { cells: [{ v: "0" }, { v: "5" }, { v: "100" }, { v: "∞" }, { v: "0" }, { v: "2" }], note: "Six of the nine matrix cells; the direct 0 → 2 entry is 100." },
        { cells: [{ v: "0" }, { v: "5" }, { v: "7", state: "active" }, { v: "∞" }, { v: "0" }, { v: "2" }], note: "<strong>Through vertex 1:</strong> 5 + 2 = 7, much better than 100." }
      ]
    }
  }
]);

ACADEMY.registry["shortest-paths"].variantSummary =
  "<p><strong>How to choose:</strong> all costs equal, BFS; costs 0 or 1, a deque; non-negative, closest-first with a heap; negative but no negative cycle, repeated relaxation; all pairs on a small graph, three loops. History-dependent costs mean expanding the state instead of changing the method.</p>";

ACADEMY.addVariants("dp-foundations", [
  {
    key: "memoised",
    name: "Top-down with a notebook",
    tagline: "Write the recursion, then check the notebook first.",
    time: "number of distinct states",
    space: "number of states + depth",
    stable: null,
    idea: "<p>Keep the natural recursive definition. Before computing, look in the notebook; after computing, store the answer. It visits only the states that are actually reached.</p>",
    steps: [
      "Write the recurrence directly.",
      "Check the notebook at the top of the function.",
      "Store the answer before returning."
    ],
    cost: "<p>One computation per reachable state, plus recursion depth; the disadvantage is stack use.</p>",
    bestWhen: "The reachable state space is sparse, or the order is not obvious.",
    code: {
      title: "Recursion plus memory",
      lang: "nim",
      text: `var notebook: seq[int64]

proc fib(n: int): int64 =
  if n < 2: return int64(n)
  if notebook[n] != -1: return notebook[n]
  notebook[n] = fib(n - 1) + fib(n - 2)
  notebook[n]

notebook = newSeq[int64](50)
for i in 0 ..< notebook.len: notebook[i] = -1
echo fib(40)`,
      note: "Prints 102334155 immediately; the naive version would take seconds."
    },
    anim: {
      kind: "tree",
      title: "The notebook cuts repeated branches",
      frames: [
        { nodes: [{ id: "f5", x: 0.5, y: 0.1 }, { id: "f4", x: 0.3, y: 0.45 }, { id: "f3", x: 0.7, y: 0.45 }, { id: "f3b", x: 0.2, y: 0.8, state: "muted" }], edges: [["f5", "f4"], ["f5", "f3"], ["f4", "f3b"]], note: "Without memory, f3 is computed twice — once under f5 and once under f4." },
        { nodes: [{ id: "f5", x: 0.5, y: 0.1 }, { id: "f4", x: 0.3, y: 0.45 }, { id: "f3", x: 0.7, y: 0.45, state: "done" }, { id: "f3b", x: 0.2, y: 0.8, state: "done" }], edges: [["f5", "f4"], ["f5", "f3"], ["f4", "f3b"]], note: "With a notebook, the second visit is a read, so each state is computed once." }
      ]
    }
  },
  {
    key: "tabulated",
    name: "Bottom-up table",
    tagline: "Fill the table from the smallest question upward.",
    time: "states × transitions",
    space: "states",
    stable: null,
    idea: "<p>If you know an order where every answer depends only on earlier ones, loop in that order and never recurse. It removes the stack cost and is usually faster.</p>",
    steps: [
      "Write the base cases into the table.",
      "Loop in dependency order.",
      "Read the final answer from its cell."
    ],
    cost: "<p>The same number of states, with no recursion overhead and better memory locality.</p>",
    bestWhen: "The table is dense and the order is clear.",
    code: {
      title: "The same sequence, filled left to right",
      lang: "nim",
      text: `proc fibTable(n: int): int64 =
  var row = newSeq[int64](n + 1)
  row[0] = 0
  if n >= 1: row[1] = 1
  for i in 2 .. n:
    row[i] = row[i - 1] + row[i - 2]
  row[n]

echo fibTable(40)`,
      note: "Same answer, no recursion, and only n cells."
    },
    anim: {
      kind: "array",
      title: "Each cell uses the two before it",
      frames: [
        { cells: [{ v: "0", state: "done" }, { v: "1", state: "done" }, { v: "?" }, { v: "?" }, { v: "?" }], note: "Base cases filled: 0 and 1." },
        { cells: [{ v: "0", state: "done" }, { v: "1", state: "done" }, { v: "1", state: "done" }, { v: "?" }, { v: "?" }], pointers: { "i": 2 }, note: "Cell 2 = 0 + 1." },
        { cells: [{ v: "0", state: "muted" }, { v: "1", state: "done" }, { v: "1", state: "done" }, { v: "2", state: "done" }, { v: "?" }], pointers: { "i": 3 }, note: "Cell 3 = 1 + 1. Each step reads two finished cells." }
      ]
    }
  },
  {
    key: "rolling",
    name: "Rolling array",
    tagline: "Keep only the cells the next step actually reads.",
    time: "states × transitions",
    space: "O(window)",
    stable: null,
    idea: "<p>If each row depends only on the previous one, the whole table is unnecessary. Keep two rows and swap them, or even a few variables.</p>",
    steps: [
      "Notice how far back the recurrence looks.",
      "Keep only that many rows.",
      "Swap instead of copying."
    ],
    cost: "<p>The time is unchanged; the memory drops from the full table to one row or a window.</p>",
    bestWhen: "Long tables with short dependencies, especially when memory is tight.",
    code: {
      title: "Two variables instead of a table",
      lang: "nim",
      text: `proc fibRolling(n: int): int64 =
  var previous = 0'i64
  var current = 1'i64
  for _ in 0 ..< n:
    let next = previous + current
    previous = current
    current = next
  previous

echo fibRolling(40)
echo fibRolling(90)`,
      note: "Prints the fortieth and ninetieth values; the second still fits in 64 bits."
    },
    anim: {
      kind: "array",
      title: "Only two cells are alive",
      frames: [
        { cells: [{ v: "0", state: "active" }, { v: "1", state: "active" }, { v: "—" }, { v: "—" }], note: "Two variables hold everything needed." },
        { cells: [{ v: "—" }, { v: "1", state: "active" }, { v: "1", state: "active" }, { v: "—" }], note: "Shift: the old second becomes first, the sum becomes second." },
        { cells: [{ v: "—" }, { v: "—" }, { v: "1", state: "active" }, { v: "2", state: "active" }], note: "Repeat. This is the same table, seen through a one-cell window." }
      ]
    }
  }
]);

ACADEMY.registry["dp-foundations"].variantSummary =
  "<p><strong>How to choose:</strong> sparse or unclear order, memoise; dense and clear order, tabulate; short dependencies, roll the array. All three compute the same values, and the differences are recursion depth and memory.</p>";
