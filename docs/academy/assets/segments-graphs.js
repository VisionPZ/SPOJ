ACADEMY.addSegments("graph-traversal", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Following connections until you have seen everything",
    hook: `
<p>You have a map of cities joined by roads. You start in one city and want to know which cities you can reach, and how many roads away each one is.</p>
<p>You need no cleverness at all. From the start, note the cities directly connected. From each of those, note the ones not yet noted. Keep going until nothing new appears.</p>`,
    steps: [
      { text: "Start in city A. Mark it reachable at distance 0." },
      { text: "Its neighbours are one road away.", result: "mark them distance 1" },
      { text: "Their unseen neighbours are two roads away.", result: "mark them distance 2" },
      { text: "When no unmarked neighbour remains, the reachable set is complete." }
    ],
    insight: "Take a container of frontier cities, remove one, mark its unseen neighbours, and repeat; the only real choice is whether the container is a queue or a stack.",
    body: `
<p>That is the entire idea behind breadth-first and depth-first search. The two differ only in which frontier city is chosen next, and that choice produces two very different orders.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Breadth first: one ring of distance at a time",
    hook: `
<p>If you always take the oldest city in the frontier, you finish the whole ring of distance one before touching distance two. That is what makes the first marking of each city its true shortest distance.</p>`,
    steps: [
      { text: "Frontier: A at distance 0." },
      { text: "Take A, mark its unseen neighbours at distance 1.", result: "frontier: B, C (both 1)" },
      { text: "Take B, mark what is unseen from it at distance 2.", result: "frontier: C (1), D (2)" },
      { text: "Take C, mark what is unseen from it at distance 2." },
      { text: "Take D, and so on until the frontier empties." },
      { text: "Every city's number is now its exact smallest number of roads from A." }
    ],
    insight: "Process the frontier in arrival order and distances come out correct on first touch.",
    body: `
<p>The detail that matters is <em>when</em> you mark. Mark when you add a city to the frontier, not when you take it out, or the same city queues up many times and the linear time bound is lost.</p>`,
    code: [{
      title: "Distances by rings, marking on arrival",
      lang: "nim",
      text: `import deques

let neighbours = @[
  @[1, 2],      # 0
  @[0, 3],      # 1
  @[0, 3, 4],   # 2
  @[1, 2],      # 3
  @[2]          # 4
]

proc distancesFrom(start: int): seq[int] =
  result = newSeq[int](neighbours.len)
  for i in 0 ..< result.len: result[i] = -1
  var frontier = initDeque[int]()
  result[start] = 0
  frontier.addLast start
  while frontier.len > 0:
    let city = frontier.popFirst()
    for next in neighbours[city]:
      if result[next] != -1: continue    # already marked
      result[next] = result[city] + 1
      frontier.addLast next

echo distancesFrom(0)`,
      note: "Prints <code>@[0, 1, 1, 2, 2]</code>: city 3 and city 4 are both two roads from city 0."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Two coloured states that reveal cycles",
    hook: `
<p>One more distinction turns traversal into a cycle detector. A city is either unvisited, currently being explored, or completely finished. An edge back to a city that is <em>currently being explored</em> means a cycle.</p>`,
    insight: "An edge to a finished city is harmless; an edge to a city still on the current path closes a loop.",
    math: `
<p>Run a depth-first search and give every vertex a colour:</p>
<ul>
  <li><strong>white</strong> — not yet seen,</li>
  <li><strong>grey</strong> — on the current path,</li>
  <li><strong>black</strong> — finished, including everything it can reach.</li>
</ul>
<p>An edge from a grey vertex to a grey vertex closes a cycle. The key fact is:</p>
$$G \\text{ has no cycle} \\iff \\text{the search finds no edge into a grey vertex}$$
<p>and in that case, listing vertices in the order they finish gives a valid processing order for a directed acyclic graph.</p>`,
    steps: [
      { text: "A → B → C, then an edge C → A." },
      { text: "A is grey, B is grey, C is grey when we follow C → A." },
      { text: "The target A is grey, so a cycle exists.", result: "A → B → C → A" },
      { text: "Now remove that edge; nothing points back into the path.", result: "no cycle, and finishing order lists C, B, A — a valid order" }
    ],
    body: `
<p>This distinction is what people get wrong when they use a single "visited" flag. With one flag, an edge to any already-reached vertex looks suspicious; with three states, only the genuinely cyclic case is flagged.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Storing a large graph so it stays in memory cache",
    hook: `
<p>With a hundred thousand vertices, storing each vertex's neighbour list as its own growable array means a hundred thousand separate allocations and constant jumping around memory. Flatten it.</p>`,
    steps: [
      { text: "Keep three flat arrays: where each vertex's edges start, where each edge points, and the next edge in the chain." },
      { text: "Adding an edge writes two integers and updates one head pointer." },
      { text: "Walking a vertex's edges follows the chain, all within two contiguous arrays." },
      { text: "The result uses one allocation instead of a hundred thousand." }
    ],
    insight: "One flat edge array turns a pointer chase into a memory scan, which is where the speed comes from.",
    body: `
<p>This layout is called a forward star or compressed adjacency. It is also what makes topological ordering cheap: while building the edges you can count incoming edges per vertex, and the ordering then starts from the vertices with none.</p>`,
    code: [{
      title: "Flat graph storage plus a processing order",
      lang: "nim",
      text: `type Graph = object
  head: seq[int]        # first edge of each vertex, or -1
  to: seq[int]          # where each edge points
  nextEdge: seq[int]    # next edge of the same vertex
  incoming: seq[int]    # how many edges point at each vertex

proc newGraph(vertices: int): Graph =
  result.head = newSeq[int](vertices)
  for i in 0 ..< vertices: result.head[i] = -1
  result.incoming = newSeq[int](vertices)

proc addEdge(g: var Graph, fromVertex, toVertex: int) =
  g.to.add toVertex
  g.nextEdge.add g.head[fromVertex]
  g.head[fromVertex] = g.to.len - 1
  g.incoming[toVertex] += 1

proc processingOrder(g: Graph): seq[int] =
  var remaining = g.incoming
  var queue: seq[int]
  for v in 0 ..< g.head.len:
    if remaining[v] == 0: queue.add v
  var front = 0
  while front < queue.len:
    let v = queue[front]
    front += 1
    result.add v
    var e = g.head[v]
    while e != -1:
      let next = g.to[e]
      remaining[next] -= 1
      if remaining[next] == 0: queue.add next
      e = g.nextEdge[e]

var g = newGraph(4)
g.addEdge(0, 1); g.addEdge(0, 2); g.addEdge(1, 3); g.addEdge(2, 3)
echo processingOrder(g)`,
      note: "Returns a valid order of work, for example <code>@[0, 1, 2, 3]</code>. If a cycle existed, some vertices would never reach zero incoming edges and would be missing from the result."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "The graph is often invisible",
    hook: `
<p>The most useful skill here is noticing that a problem is a graph at all, even when the word never appears.</p>`,
    steps: [
      { text: "Two jugs and pouring moves.", result: "the states are the graph; moves are the edges" },
      { text: "A grid where you step to adjacent cells.", result: "cells are vertices; a flood is a traversal" },
      { text: "Tasks that depend on other tasks.", result: "dependencies are edges; the answer is a processing order" },
      { text: "Islands of land in a sea of water.", result: "one traversal per island" }
    ],
    insight: "If a state can change by legal moves, the states form a graph and you can walk it without ever building it.",
    body: `
<p>The pouring problem in this repository is the sharpest example. A search over vessel amounts is the obvious answer, and it works. But the state graph turns out to be a single loop travelled in two directions, so simulating two fixed strategies gives the same answer far more cheaply. The lesson: build the graph mentally first, then ask whether you need to search it at all.</p>`
  }
]);

ACADEMY.addSegments("graph-connectivity", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Groups that can reach each other",
    hook: `
<p>In a one-way street network, some cities can reach each other in a circle. Once you are in such a circle, you can move freely among its members.</p>
<p>Collapsing each circle into a single node simplifies the whole map, because what remains can have no circles and is much easier to reason about.</p>`,
    steps: [
      { text: "Three cities cycling A → B → C → A.", result: "from any of them you can reach the other two, so they form one group" },
      { text: "A fourth city D reachable from the group but not returning.", result: "D is its own group, further along" },
      { text: "Replace the three cities by one node.", result: "the map becomes: group → D" },
      { text: "Repeat until no circles remain.", result: "a simple layered map" }
    ],
    insight: "Mutual reachability is an equivalence relation, so collapsing it gives an acyclic map without losing any reachability information.",
    body: `
<p>This collapse is the first step in many hard graph problems, because reachability on an acyclic map can be answered by a single ordered pass instead of a search per node.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Finding the circles in one pass",
    hook: `
<p>The trick is to notice, during a depth-first search, the earliest vertex each vertex can reach by climbing back up. If a vertex can climb back to itself or higher, it is the top of a circle.</p>`,
    steps: [
      { text: "Walk depth-first and number each vertex in the order you arrive.", result: "A=0, B=1, C=2" },
      { text: "For each vertex, record the smallest arrival number it can reach, following tree edges down and one back edge up." },
      { text: "At C we find a back edge to A, whose number is 0.", result: "C's smallest reachable is 0" },
      { text: "When unwinding, A finds its own smallest is 0, equal to its arrival number.", result: "A is the top of a circle, so pop everything down to A as one group" },
      { text: "Groups are produced in reverse order of the collapsed map, which is a useful bonus." }
    ],
    insight: "A vertex that cannot climb back above itself is the top of a group; pop the stack down to it and you have one component.",
    body: `
<p>There is one rule that must not be broken: only edges to vertices still on the current path count. An edge to a vertex already sealed into another group must be ignored, or unrelated groups merge.</p>`,
    code: [{
      title: "Grouping mutually reachable vertices",
      lang: "nim",
      text: `let edges = @[(0, 1), (1, 2), (2, 0), (1, 3), (3, 4), (4, 5), (5, 3)]

var adj = newSeq[seq[int]](6)
for (a, b) in edges: adj[a].add b

var arrival = newSeq[int](6)
var smallest = newSeq[int](6)
var group = newSeq[int](6)
var onPath = newSeq[bool](6)
for i in 0 ..< 6:
  arrival[i] = -1
  group[i] = -1

var path: seq[int]
var clock = 0
var groupCount = 0

proc walk(v: int) =
  arrival[v] = clock
  smallest[v] = clock
  clock += 1
  path.add v
  onPath[v] = true
  for next in adj[v]:
    if arrival[next] == -1:
      walk(next)
      smallest[v] = min(smallest[v], smallest[next])
    elif onPath[next]:
      smallest[v] = min(smallest[v], arrival[next])
  if smallest[v] == arrival[v]:
    while true:
      let w = path.pop()
      onPath[w] = false
      group[w] = groupCount
      if w == v: break
    groupCount += 1

for v in 0 ..< 6:
  if arrival[v] == -1: walk(v)

echo group`,
      note: "Vertices 0, 1, 2 end in one group, and 3, 4, 5 in another, printed as <code>@[1, 1, 1, 0, 0, 0]</code>."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Undirected bridges: the edge case that catches everyone",
    hook: `
<p>In an undirected map, the question changes: which single road, if closed, would cut the map in two? Those roads are called bridges, and the test is almost the same number as before, but with a strict comparison.</p>`,
    insight: "A road is a bridge exactly when the far side cannot reach back to the near side or above it.",
    math: `
<p>For a tree edge from <code>u</code> down to <code>v</code>, let <code>reach[v]</code> be the smallest arrival number reachable from <code>v</code>'s side. Then:</p>
$$(u, v) \\text{ is a bridge} \\iff \\text{reach}[v] > \\text{arrival}[u]$$
$$\text{reach}[v] \\ge \\text{arrival}[u] \\iff u \\text{ separates the map} \\quad (\\text{cut vertex})$$
<p>The strict inequality is the whole difference between "cutting this edge disconnects something" and "cutting around this vertex disconnects something".</p>`,
    steps: [
      { text: "Two towns joined by one road, nothing else.", result: "closing the road separates them — it is a bridge" },
      { text: "The far side can loop back to the near town by another route.", result: "reach equals arrival, not greater — not a bridge" },
      { text: "Note the strictness: equal means a detour exists." }
    ],
    body: `
<p>There is one implementation trap worth knowing now: if two parallel roads join the same pair of towns, neither is a bridge, because you can always take the other. Tracking edges by their parent <em>vertex</em> gets this wrong; you must skip by the incoming <em>edge</em> instead.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Turning reachability into bits, sixty-four vertices at a time",
    hook: `
<p>The collapsed map is acyclic, which means a node's answer depends only on the answers of nodes after it. That is a perfect fit for answering a whole set at once with machine words.</p>`,
    steps: [
      { text: "Give each group a set of numbers it can reach, stored as bits." },
      { text: "Process groups in reverse order of the collapsed map." },
      { text: "Start each group's set with its own members." },
      { text: "For every outgoing edge, merge the neighbour's set with a bitwise or." },
      { text: "Counting the set bits at the end gives the answer for that group." }
    ],
    insight: "One machine word merges sixty-four answers at once, so a thousand groups cost a thousand words, not a thousand searches.",
    body: `
<p>The repository problem asks which server exposes the most other servers, with nine thousand servers. Searching from each one is far too slow. Collapsing circles and merging bit sets answers all of them in a few dozen milliseconds, and this is the pattern to reuse whenever several sources share most of their reachable set.</p>`,
    code: [{
      title: "Reachability sets merged with bit operations",
      lang: "nim",
      text: `import bitops

# groups from the previous layer: 0 = {3,4,5}, 1 = {0,1,2}
let groupOf = @[1, 1, 1, 0, 0, 0]
let collapsedEdges = @[(1, 0)]   # group 1 can reach group 0

proc reachableCounts(): seq[int] =
  let groups = 2
  let members = newSeq[seq[int]](groups)
  for v in 0 ..< groupOf.len:
    discard
  result = newSeq[int](groups)
  var sets = newSeq[uint64](groups)
  for v in 0 ..< groupOf.len:
    sets[groupOf[v]] = sets[groupOf[v]] or (1'u64 shl v)
  # process in reverse order: group 0 first, then group 1
  for (fromGroup, toGroup) in collapsedEdges:
    sets[fromGroup] = sets[fromGroup] or sets[toGroup]
  for g in 0 ..< groups:
    result[g] = countSetBits(sets[g])

echo reachableCounts()`,
      note: "Group 1 can reach six vertices, group 0 only its own three. Prints <code>@[3, 6]</code>."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "The four connectivity questions",
    hook: `
<p>Almost every connectivity problem is one of four shapes, and each has a named answer. Recognising the shape is most of the work.</p>`,
    steps: [
      { text: "'Are these two in the same circle?'", result: "collapse circles, then compare group numbers" },
      { text: "'Which road matters most?'", result: "bridges and cut vertices" },
      { text: "'Which node must every path go through?'", result: "dominator tree" },
      { text: "'Can all these statements hold at once?'", result: "two-satisfiability built from implications" }
    ],
    insight: "Name the question, then the algorithm is one of four standard scans.",
    body: `
<p>Two of these appear in the repository as full problems: counting pieces of a clipped polygon reduces to the undirected bridge-and-component scan, and a satisfiability problem built from implication pairs reduces to the circle scan on a doubled graph. Both are linear, and both become easy once the shape is named.</p>`
  }
]);

ACADEMY.addSegments("shortest-paths", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Can I get there more cheaply through a detour",
    hook: `
<p>You know the cost of the road you are on. You also know the cost of getting to its start. If the second plus the road is cheaper than what you currently believe about the destination, update it.</p>
<p>That single sentence — "can I improve my neighbour through me?" — is the whole of shortest paths. Everything else is the order in which you ask the question.</p>`,
    steps: [
      { text: "Start: cost to A is 0, to everything else unknown." },
      { text: "Road A → B costs 4.", result: "so B is at most 4" },
      { text: "Road A → C costs 1.", result: "so C is at most 1" },
      { text: "Road C → B costs 2.", result: "1 + 2 = 3, better than 4, so B becomes 3" },
      { text: "The detour through C was cheaper than the direct road." }
    ],
    insight: "Repeatedly improve your neighbours; the only question is which vertex to settle next.",
    body: `
<p>The example already shows why the order matters. If you had declared B final at 4 before checking C, you would have been wrong.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Settle the closest unfinished vertex first",
    hook: `
<p>Here is the order that works when no road has a negative cost. Always settle the unfinished vertex with the smallest known cost.</p>`,
    steps: [
      { text: "A is at 0, everything else unknown. Settle A." },
      { text: "Improve its neighbours.", result: "B at 4, C at 1" },
      { text: "The smallest unfinished is C at 1. Settle C — nothing can later beat 1, because all roads cost at least zero." },
      { text: "From C, improve B to 3." },
      { text: "The smallest unfinished is B at 3. Settle B." },
      { text: "Every settled number is final." }
    ],
    insight: "Because no road is negative, the closest unfinished vertex can never be improved afterwards, so it can be finalised immediately.",
    body: `
<p>That is the correctness argument in one line. And it also tells you exactly when the method breaks: if a road could have a negative cost, a later detour could undercut a vertex you thought was finished.</p>`,
    code: [{
      title: "Settling the closest unfinished vertex",
      lang: "nim",
      text: `import heapqueue

type Road = tuple[to, cost: int]

let roads = @[
  @[(to: 1, cost: 4), (to: 2, cost: 1)],   # from 0
  @[(to: 2, cost: 2)],                     # from 1
  @[(to: 1, cost: 1), (to: 3, cost: 5)],   # from 2
  @[]                                      # from 3
]

proc cheapestFrom(start: int): seq[int] =
  let n = roads.len
  result = newSeq[int](n)
  for i in 0 ..< n: result[i] = high(int)
  var queue = initHeapQueue[(int, int)]()   # (cost, vertex)
  result[start] = 0
  queue.push((0, start))
  while queue.len > 0:
    let (cost, v) = queue.pop()
    if cost != result[v]: continue          # already improved since pushing
    for road in roads[v]:
      let candidate = cost + road.cost
      if candidate < result[road.to]:
        result[road.to] = candidate
        queue.push((candidate, road.to))

echo cheapestFrom(0)`,
      note: "Prints <code>@[0, 3, 1, 6]</code>. Vertex 1 costs 3 by going through vertex 2, not 4 by the direct road."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "The trick that makes negative roads work",
    hook: `
<p>Negative roads break the settle-first rule. But there is a way to shift all costs so that none are negative, without changing which route is cheapest.</p>`,
    insight: "Add a per-vertex offset to every road; along a route the offsets cancel, so the cheapest route is unchanged, but all costs can be made non-negative.",
    math: `
<p>Pick a number <code>\\phi(v)</code> for each vertex and change every road cost:</p>
$$w'(u \\to v) = w(u \\to v) + \\phi(u) - \\phi(v)$$
<p>Along any route the intermediate offsets cancel:</p>
$$w'(P) = w(P) + \\phi(\\text{start}) - \\phi(\\text{end})$$
<p>The offset depends only on the two endpoints, so every route between the same two vertices shifts by the same amount. Route ordering is preserved. Choosing <code>\\phi(v)</code> to be the true distance from a super-source makes every shifted cost non-negative:</p>
$$w'(u \\to v) \\ge 0$$
<p>Now the fast settle-first method is legal again. This one identity is also how the fastest network-flow algorithms stay fast.</p>`,
    steps: [
      { text: "A road costs −2 and another route costs +1." },
      { text: "Shift both by vertex offsets.", result: "for example −2 becomes 3, and 1 becomes 3 — equal, as they must be if the original route was better" },
      { text: "The cheapest route is the same; only the numbers changed." },
      { text: "With all roads non-negative, settle-first works." }
    ],
    body: `
<p>In practice you rarely implement this by hand for a single shortest-path problem. It matters because the same identity appears inside cost-minimising flow, which is a later chapter.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "When history changes the cost of a road",
    hook: `
<p>Some problems price a road differently depending on where you have already been. Then the city alone is not enough state; you must remember the history.</p>`,
    steps: [
      { text: "Read the road's price rule and find what it depends on.", result: "for example, whether a particular city was visited" },
      { text: "Add that fact to the state: (city, set of visited cities)." },
      { text: "Now every road has a fixed price for a given state." },
      { text: "Run the same settle-first method over the larger state space." },
      { text: "This works only when the remembered set is small enough, which the constraints usually guarantee." }
    ],
    insight: "If the future depends on history, put the history into the state; then the algorithm is unchanged.",
    body: `
<p>This is the single most useful modelling trick in graph problems. The state space grows, but the code does not, and the constraint on the size of the extra fact is exactly what makes the problem solvable.</p>`,
    code: [{
      title: "Costs that depend on which cities were visited",
      lang: "nim",
      text: `import heapqueue

let cityCount = 3
let needsCityVisited = @[(fromCity: 0, toCity: 1, payCity: 2, cheap: 1, full: 9)]

proc cheapest(mask: int): int =
  # state = (city, visited set); start in city 0 with only city 0 visited
  var best = newSeq[seq[int]](cityCount)
  for c in 0 ..< cityCount:
    best[c] = newSeq[int](1 shl cityCount)
    for m in 0 ..< (1 shl cityCount): best[c][m] = high(int)
  var queue = initHeapQueue[(int, int, int)]()
  best[0][1 shl 0] = 0
  queue.push((0, 0, 1 shl 0))
  while queue.len > 0:
    let (cost, city, visited) = queue.pop()
    if cost != best[city][visited]: continue
    for r in needsCityVisited:
      if r.fromCity != city: continue
      let discounted = ((visited shr r.payCity) and 1) == 1
      let price = if discounted: min(r.cheap, r.full) else: r.full
      let nextVisited = visited or (1 shl r.toCity)
      if cost + price < best[r.toCity][nextVisited]:
        best[r.toCity][nextVisited] = cost + price
        queue.push((cost + price, r.toCity, nextVisited))
  result = high(int)
  for m in 0 ..< (1 shl cityCount):
    result = min(result, best[cityCount - 1][m])

echo cheapest(0)`,
      note: "The only change from the previous layer is that the queue holds three things instead of two, and the visited set indexes the best-cost table."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Choosing the method from two facts",
    hook: `
<p>Two facts about the input decide which shortest-path method you need: are there negative costs, and how large is the graph.</p>`,
    steps: [
      { text: "All roads cost the same.", result: "rings, as in the traversal chapter — no costs needed at all" },
      { text: "Costs are 0 or 1.", result: "add 0-cost arrivals to the front of a deque, 1-cost to the back" },
      { text: "Costs are non-negative.", result: "settle the closest unfinished vertex" },
      { text: "Costs can be negative, no negative loop.", result: "relax everything repeatedly; at most V−1 rounds" },
      { text: "All pairs, small graph.", result: "one triple loop, intermediate vertex on the outside" }
    ],
    insight: "Read the weights first; they eliminate every method but one.",
    body: `
<p>The repository's paid-road problem is the expanded-state case, and its solution is the settle-first method over (city, visited set) states. The same code shape works because adding the extra fact did not change the cost rule, only the number of states.</p>
<p><strong>Carry forward:</strong> non-negative weights favour the closest-first method; history-dependent weights favour putting the history in the state.</p>`
  }
]);

ACADEMY.addSegments("dp-foundations", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Doing the same small calculation over and over",
    hook: `
<p>Ask a child for the tenth Fibonacci number and they will compute it by hand. Ask for the fortieth, with no memory, and the same small additions happen billions of times.</p>
<p>The fix is embarrassingly simple: write each answer down as you find it. Next time that exact question comes up, read the answer instead of recomputing.</p>`,
    steps: [
      { text: "The pattern: each number is the sum of the two before it.", result: "1, 1, 2, 3, 5, 8, 13, 21, ..." },
      { text: "Compute the sixth number without writing anything down.", result: "the second number is recomputed many times along the way" },
      { text: "Compute it again, writing each result in a row." },
      { text: "Now each number is computed exactly once.", result: "six additions instead of dozens" },
      { text: "Ask for the fortieth number with the row kept.", result: "forty additions instead of billions" }
    ],
    insight: "When the same sub-question keeps reappearing, remember its answer; the entire technique is that sentence made into a table.",
    body: `
<p>That is all dynamic programming is at the start: a recursion plus a notebook. The rest of this chapter is about designing the questions so that the notebook stays small.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Two ways to fill the notebook",
    hook: `
<p>You can fill the notebook as the questions arrive, or you can fill it in a fixed order from the smallest question upward. Both compute the same thing.</p>`,
    steps: [
      { text: "Top-down: write a recursive function, and before computing, check the notebook." },
      { text: "Ask for the fortieth number; it asks for the thirty-ninth and thirty-eighth, and so on down." },
      { text: "Each answer is stored the moment it is found." },
      { text: "Bottom-up: allocate a row and fill it left to right instead." },
      { text: "No recursion, no checking, and the smallest answers come first by construction." }
    ],
    insight: "Top-down reads like the definition; bottom-up is usually faster and never overflows the stack.",
    body: `
<p>Use the first when the questions are sparse or you cannot see the order. Switch to the second when the table is dense, which is almost always the case in contest problems.</p>`,
    code: [{
      title: "The same answers, computed both ways",
      lang: "nim",
      text: `# top-down: recursion plus a notebook
var notebook: seq[int64]

proc fibRemembered(n: int): int64 =
  if n < 2: return int64(n)
  if notebook[n] != -1: return notebook[n]
  notebook[n] = fibRemembered(n - 1) + fibRemembered(n - 2)
  notebook[n]

notebook = newSeq[int64](50)
for i in 0 ..< notebook.len: notebook[i] = -1
echo fibRemembered(40)

# bottom-up: fill the row from the smallest question upward
var row = newSeq[int64](50)
row[0] = 0
row[1] = 1
for i in 2 ..< row.len:
  row[i] = row[i - 1] + row[i - 2]
echo row[40]`,
      note: "Both print 102334155. The second version never recurses, which matters when the count of states is large."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "The two conditions that make this legal",
    hook: `
<p>Not every recursion deserves a notebook. Two conditions must hold, and if either fails the table either gives wrong answers or never fills.</p>`,
    insight: "A big answer must be built from small answers of the same kind, and those small questions must actually repeat.",
    math: `
<p>Let the state be a question <code>s</code>, and let <code>dp(s)</code> be its answer. Two properties are needed:</p>
$$
\\text{(1) } dp(s) \\text{ depends only on } dp(s') \\text{ for } s' \\text{ strictly smaller than } s
$$
$$
\\text{(2) the number of distinct states is small enough to store}
$$
<p>Property (1) is what lets you fill a table in a fixed order, or trust a memoised recursion to terminate. If the dependencies could form a loop, the answers would refer to each other and no order would work.</p>
<p>It is worth writing the complexity immediately, because it explains why state design matters so much:</p>
$$
\\text{time} = \\underbrace{(\\text{number of states})}_{\\text{size of the question}} \\times \\underbrace{(\\text{work per state})}_{\\text{number of predecessors}}
$$
<p>Halving the number of states halves the time. That is the entire game in the next two chapters.</p>`,
    steps: [
      { text: "A row where each answer depends on the previous one.", result: "one state per position, one transition each — linear" },
      { text: "A table where each answer depends on any earlier one.", result: "one state per position, many transitions each — quadratic" },
      { text: "A table indexed by position and by remaining capacity.", result: "the number of states multiplies by the capacity" }
    ],
    body: `
<p>So when a solution is too slow, the first place to look is not the loop. It is the state: can two of its coordinates be derived from each other, so one can be dropped entirely?</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Searching for the longest increasing run in n log n",
    hook: `
<p>A classic example of shrinking the state. The obvious question is "what is the longest increasing run ending here?", which needs a look back at every earlier position.</p>
<p>Ask a different question instead, and the look-back disappears.</p>`,
    steps: [
      { text: "Obvious question: longest run ending at position i.", result: "compare with all earlier positions — quadratic" },
      { text: "Better question: for each run length, what is the smallest possible last value?" },
      { text: "Those smallest last values are always in increasing order, so you can binary search them." },
      { text: "For each new value, find the first entry that is not smaller and replace it." },
      { text: "If it is larger than all entries, the answer length grows by one." }
    ],
    insight: "Store, for each length, the smallest tail that can end a run of that length; then one binary search per element is enough.",
    body: `
<p>For the values 10, 9, 2, 5, 3, 7 the smallest tails evolve as 10 → 9 → 2 → 2,5 → 2,3 → 2,3,7, and the final length is three. Each step is a single search, so the whole run is <code>n log n</code>.</p>`,
    code: [{
      title: "Longest increasing run in n log n",
      lang: "nim",
      text: `proc longestIncreasing(values: seq[int]): int =
  var smallestTail: seq[int]     # smallestTail[k] = smallest end of a run of length k+1
  for v in values:
    # first entry that is not smaller than v
    var low = 0
    var high = smallestTail.len
    while low < high:
      let mid = low + (high - low) div 2
      if smallestTail[mid] < v: low = mid + 1
      else: high = mid
    if low == smallestTail.len:
      smallestTail.add v          # found a longer run
    else:
      smallestTail[low] = v       # a better (smaller) tail for this length
  return smallestTail.len

doAssert longestIncreasing(@[10, 9, 2, 5, 3, 7, 101, 18]) == 4
doAssert longestIncreasing(@[3, 2, 1]) == 1
echo "increasing-run checks passed"`,
      note: "The second assertion is the boundary case: a strictly decreasing list has runs of length one."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Writing the four sentences before the code",
    hook: `
<p>Every dynamic program can be written down in four sentences before any code. If you cannot write them, you are not ready to code.</p>`,
    steps: [
      { text: "What does one table entry mean?" },
      { text: "How does an entry depend on smaller entries?" },
      { text: "Which entries are the base cases?" },
      { text: "Where in the table is the final answer?" }
    ],
    insight: "Four sentences, then the loop is mechanical, and debugging becomes checking a sentence rather than guessing.",
    body: `
<p>Two examples from the repository, both typical. Counting ways to assign students to liked topics becomes a table indexed by the set of topics already used, because the number of students placed is exactly the size of that set. Counting subsets of numbers with a forbidden-multiples rule becomes several small independent tables, because multiplying by two or three splits the numbers into separate groups.</p>
<p><strong>Carry forward:</strong> state first, loop second. When it is too slow, shrink the state before touching the loop.</p>`
  }
]);

ACADEMY.addSegments("dp-shapes", [
  {
    level: "Beginner",
    tag: "start here",
    title: "One table shape, many problems",
    hook: `
<p>Most dynamic programming problems are not new at all. They are one of a handful of table shapes wearing different words.</p>
<p>Learning the shapes is worth more than learning tricks, because a shape tells you the dimensions of the table and the direction of the loop before you think about the problem at all.</p>`,
    steps: [
      { text: "Answers depend only on the previous position.", result: "one row, filled left to right" },
      { text: "Answers depend on a budget as well as a position.", result: "two dimensions: position and budget" },
      { text: "Answers depend on a stretch between two positions.", result: "two dimensions: left and right" },
      { text: "Answers depend on a set of used items.", result: "one dimension of size two-to-the-n, plus a position" },
      { text: "Answers depend on a node and a choice at that node.", result: "one table per tree node, combined upward" }
    ],
    insight: "Read the problem, then name the shape; the shape dictates the table and the loop order.",
    body: `
<p>This chapter walks the two most common shapes in detail, then the two that are hardest to see. All four are standard tools you will reuse.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "The two-directional loop, and why the direction matters",
    hook: `
<p>The knapsack shape is the clearest place where a loop's direction silently decides the meaning of the problem.</p>`,
    steps: [
      { text: "You have a bag of capacity 6 and three items of weight 2, 3 and 4." },
      { text: "For each item, decide to take it or leave it." },
      { text: "Write the best value for every capacity, using only the current item and anything smaller." },
      { text: "Update capacities from large to small.", result: "each item is used at most once" },
      { text: "Update capacities from small to large.", result: "the same item can be used again — a different problem" }
    ],
    insight: "Sweeping capacity downward keeps the table entries belonging to the previous item; sweeping upward reuses the current one.",
    body: `
<p>That single reversal is the difference between "each item once" and "unlimited copies", and it is a favourite source of wrong answers. Write down which one the statement wants before writing the loop.</p>`,
    code: [{
      title: "Each item used at most once, capacity swept downward",
      lang: "nim",
      text: `let capacity = 6
let items = @[(weight: 2, value: 3), (weight: 3, value: 4), (weight: 4, value: 5)]

var best = newSeq[int](capacity + 1)   # best[c] = best value with capacity c
for item in items:
  for c in countdown(capacity, item.weight):
    best[c] = max(best[c], best[c - item.weight] + item.value)

echo best`,
      note: "Prints <code>@[0, 0, 3, 4, 5, 7, 8]</code>. With capacity 6 the best is 8, using the weight-2 and weight-4 items."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Sets as table indices, and the count of subsets",
    hook: `
<p>When the state is "which items have I used", the table index is a set encoded as a number. That sounds exponentially large, and it is — but for up to about twenty items it fits, and the transition is one bit mask.</p>`,
    insight: "A set of up to twenty flags fits in one integer, so each subset becomes an index and each transition becomes a bit operation.",
    math: `
<p>A set of <code>n</code> flags is stored as an integer between <code>0</code> and <code>2^n - 1</code>. The table therefore has <code>2^n</code> entries, and each entry considers up to <code>n</code> next choices:</p>
$$
\\text{time} = O(n \\cdot 2^n), \\qquad \\text{memory} = O(2^n)
$$
<p>For <code>n = 20</code> that is about a million entries, which is comfortable. For <code>n = 25</code> it is thirty-three million, which is not.</p>
<p>One refinement saves a whole factor of <code>n</code>. If the number of items used is always equal to the number of bits set in the mask, then the "how many have I used" coordinate is redundant:</p>
$$
\\text{items used} = \\text{popcount}(\\text{mask})$$
<p>Dropping that coordinate turns a table of size <code>n \\cdot 2^n</code> into one of size <code>2^n</code>.</p>`,
    steps: [
      { text: "Twenty items: how many masks?", result: "2²⁰ = 1,048,576 — fine" },
      { text: "Without the refinement, each mask also needs a dimension counting how many items were used.", result: "20 × 1,048,576 entries" },
      { text: "Notice that the number of items used equals the number of set bits in the mask." },
      { text: "Drop that dimension.", result: "1,048,576 entries — twenty times less memory" }
    ],
    body: `
<p>Compressing the redundant coordinate is the kind of change that turns a rejected solution into an accepted one without touching the algorithm.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Counting with sets, and the multiplicative structure",
    hook: `
<p>A harder counting problem shows both the power and the limits of set-shaped tables. The trick is noticing that the numbers split into independent groups.</p>`,
    steps: [
      { text: "Count subsets of 1..n with no x together with 2x and no x together with 3x." },
      { text: "A direct set table is impossible: n can be large." },
      { text: "But every number is an odd, non-multiple-of-three base times a power of two times a power of three." },
      { text: "So numbers with different bases never interact." },
      { text: "Each base forms a small grid of powers, and the grids are independent." },
      { text: "Count within each grid with a row-by-row profile, then multiply the independent answers together." }
    ],
    insight: "Split the objects into independent groups, solve a small table per group, and multiply; independence is what makes it tractable.",
    body: `
<p>This is the pattern behind the repository's triple-free-set problem. Nothing about the counting changed; the objects were decomposed so the tables stayed small. Recognising multiplicative structure is often the difference between "impossible" and "a small table per group".</p>`,
    code: [{
      title: "Subset counting within one small group, then combine",
      lang: "nim",
      text: `# A tiny illustration: within a group of size m, count subsets
# whose chosen indices never differ by 1 (a path independent-set count).
proc countWithinGroup(m: int): int64 =
  # take[i] = ways considering the first i elements with element i taken
  # skip[i] = ways with element i not taken
  var take = newSeq[int64](m)
  var skip = newSeq[int64](m)
  take[0] = 1
  skip[0] = 1
  for i in 1 ..< m:
    take[i] = skip[i - 1]        # cannot take two neighbours
    skip[i] = take[i - 1] + skip[i - 1]
  take[m - 1] + skip[m - 1]

doAssert countWithinGroup(1) == 2
doAssert countWithinGroup(3) == 5
doAssert countWithinGroup(5) == 13

# independent groups multiply
var total = 1'i64
for groupSize in [3, 5]:
  total = total * countWithinGroup(groupSize) mod 1_000_000_001
echo total`,
      note: "The counts 2, 5 and 13 are the independent-set counts for paths of length one, three and five — a table so small you can check it on paper."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Reading the shape out of the statement",
    hook: `
<p>The shape is almost always visible in the constraints and the wording. Here is the translation table.</p>`,
    steps: [
      { text: "Wording asks for the best arrangement over a sequence.", result: "one row, one pass" },
      { text: "Wording mentions a budget, weight or time limit.", result: "two dimensions, and check the loop direction" },
      { text: "Wording asks about splitting a sequence into stretches.", result: "two dimensions: left and right, fill by length" },
      { text: "Constraints say at most about twenty items.", result: "set-shaped table" },
      { text: "Wording asks about a tree.", result: "combine children into the parent" }
    ],
    insight: "Constraints narrow the shape before the wording does; both together leave one option.",
    body: `
<p>Two repository problems illustrate the ends of this table. Assigning students to liked topics is set-shaped and fits in a million entries; partitioning a sequence into K stretches is interval-shaped and becomes fast only after a special monotonicity argument, which is the next chapter.</p>
<p><strong>Carry forward:</strong> name the shape, write the four sentences, then check the loop direction matches the meaning.</p>`
  }
]);

ACADEMY.addSegments("dp-optimizations", [
  {
    level: "Beginner",
    tag: "start here",
    title: "The table is right but the answer is too slow",
    hook: `
<p>You have a table that is definitely correct, and it is definitely too slow, because every entry compares against every earlier entry.</p>
<p>Sometimes that comparison is not necessary. Sometimes all the earlier candidates can be summarised by a line, and finding the best line for a position becomes a geometric question rather than a loop.</p>`,
    steps: [
      { text: "A table where each entry looks back at all earlier entries.", result: "n² comparisons" },
      { text: "Notice that each earlier entry contributes a formula of the form: a number times the position, plus a constant." },
      { text: "Each earlier entry is therefore a line on a graph." },
      { text: "Choosing the best earlier entry means finding the lowest line at that position." },
      { text: "The lowest boundary of a set of lines can be maintained as you go." }
    ],
    insight: "When the look-back cost has the form slope times position plus constant, the minimum over all earlier entries is a lower envelope, not a loop.",
    body: `
<p>This chapter is about recognising that form, and about two other optimisations that matter just as often. All three turn a quadratic table into something almost linear.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Turning a look-back into a line",
    hook: `
<p>Take a cost that squares a difference. It looks quadratic in every direction. Expand it, and the awkward part separates.</p>`,
    steps: [
      { text: "Cost of a stretch ending at i, starting after j: the square of a difference of two running totals." },
      { text: "Expand the square.", result: "three pieces: one depends only on i, one only on j, and one is the product of the two" },
      { text: "The product piece is what makes the comparison expensive." },
      { text: "Read it as a line: the j-piece is the slope, and the position is x." },
      { text: "Minimising over all j is now finding the lowest line at x." }
    ],
    insight: "Expanding the square isolates the product term, and the product term is exactly what a line is.",
    math: `
<p>Write the look-back explicitly and group the terms:</p>
$$
dp_i = S_i^2 + \\min_{j < i} \\underbrace{\\left(-2S_j\\right)}_{\\text{slope}} \\cdot \\underbrace{S_i}_{x} + \\underbrace{\\left(dp_j + S_j^2\\right)}_{\\text{intercept}}
$$
<p>Everything after the minimum is a line evaluated at <code>S_i</code>. If the slopes arrive in order and the query points also increase, the lower envelope can be updated with a two-ended queue, giving one amortised operation per position:</p>
$$
O(n^2) \\longrightarrow O(n)
$$`,
    steps: [
      { text: "Write out the look-back and expand." },
      { text: "Group into a term in i, a term in j, and a product.", result: "the product is the line's slope times x" },
      { text: "Insert each new line as you pass it." },
      { text: "Query the lowest line at the current point." }
    ],
    body: `
<p>Two details decide whether it works. Slopes and query points must arrive in order for the simple queue version. If only one of them is ordered, a different structure is needed, which the next layer covers.</p>`
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "When the split point never moves backwards",
    hook: `
<p>The other great optimisation is not about lines at all. It is about the place where a stretch is split, and the observation that this place only ever moves forward as the stretch grows.</p>`,
    insight: "If the best split point never decreases as the endpoint increases, you can carry the search forward instead of restarting it.",
    math: `
<p>For a cost function satisfying the quadrangle condition, for all <code>a \\le b \\le c \\le d</code>:</p>
$$
C(a, c) + C(b, d) \\le C(a, d) + C(b, c)
$$
<p>the best split for a stretch ending later is never earlier than the best split for a stretch ending sooner:</p>
$$
\\text{split}(i) \\le \\text{split}(i+1)
$$
<p>This is what allows a divide-and-conquer pass: solve the middle endpoint by scanning a restricted range, then recurse left and right with the ranges that remain possible. Each level of the recursion scans at most the whole list once, and the recursion is about <code>\\log n</code> deep:</p>
$$
O(K n^2) \\longrightarrow O(K n \\log n)
$$
<p>The condition is not obvious, so verify it on small cases before trusting it. A cost function that violates it will produce quietly wrong answers.</p>`,
    steps: [
      { text: "Cost is the square of a stretch sum. Check the quadrangle condition on four small indices." },
      { text: "The difference of the two sides equals twice a product of two non-negative differences.", result: "always non-negative, so the condition holds" },
      { text: "Therefore the split point is monotone." },
      { text: "A divide-and-conquer pass then finds every split in n log n." }
    ],
    body: `
<p>Writing the difference explicitly is the standard proof technique for this condition, and it takes three lines. If the difference can be negative, stop and use the plain table.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "The line container that does not care about order",
    hook: `
<p>The simple queue version needs both slopes and queries in order. When that fails, a segment tree over the query positions holds one line per node and answers the lowest line at a point in logarithmic time.</p>`,
    steps: [
      { text: "Each node covers a range of positions and stores one line." },
      { text: "To insert a new line, compare it with the stored one at the middle of the range." },
      { text: "Keep the better one at the middle, and push the other into the half where it could still win." },
      { text: "Because two lines cross at most once, only one half needs recursion." },
      { text: "A query walks from the root to the position and takes the best line it meets." }
    ],
    insight: "Two straight lines cross at most once, so after choosing the winner at the middle only one side can change the answer.",
    body: `
<p>This structure is worth memorising, because it also handles lines that arrive in any order and query points that jump around, at the cost of one logarithm.</p>`,
    code: [{
      title: "Lowest line at a point, lines arriving in any order",
      lang: "nim",
      text: `const BIG = high(int64) div 4
type Line = tuple[slope, intercept: int64]

proc valueAt(l: Line, x: int64): int64 = l.slope * x + l.intercept

type LineTree = object
  size: int
  nodes: seq[Line]

proc initLineTree(maxX: int): LineTree =
  result.size = maxX
  result.nodes = newSeq[Line](4 * (maxX + 2))
  for i in 0 ..< result.nodes.len: result.nodes[i] = (0'i64, BIG)

proc insert(t: var LineTree, node, left, right: int, line: Line) =
  let mid = (left + right) div 2
  var kept = t.nodes[node]
  var incoming = line
  if valueAt(incoming, int64(mid)) < valueAt(kept, int64(mid)):
    swap(kept, incoming)
  t.nodes[node] = kept
  if left == right: return
  if valueAt(incoming, int64(left)) < valueAt(kept, int64(left)):
    t.insert(2 * node, left, mid, incoming)
  elif valueAt(incoming, int64(right)) < valueAt(kept, int64(right)):
    t.insert(2 * node + 1, mid + 1, right, incoming)

proc lowest(t: LineTree, node, left, right, x: int): int64 =
  result = valueAt(t.nodes[node], int64(x))
  if left == right: return
  let mid = (left + right) div 2
  if x <= mid: result = min(result, t.lowest(2 * node, left, mid, x))
  else: result = min(result, t.lowest(2 * node + 1, mid + 1, right, x))

var tree = initLineTree(100)
tree.insert(1, 0, 100, (slope: -3'i64, intercept: 200'i64))
tree.insert(1, 0, 100, (slope: 2'i64, intercept: 10'i64))
tree.insert(1, 0, 100, (slope: -1'i64, intercept: 90'i64))
echo tree.lowest(1, 0, 100, 10), " ", tree.lowest(1, 0, 100, 80)`,
      note: "Each inserted line answers at every position, and the query returns the lowest one. Try it with your own slopes to see the envelope change."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Three optimisations and how to tell them apart",
    hook: `
<p>All three optimisations answer the same complaint — the table is correct but too slow — and the shape of the look-back tells you which one to use.</p>`,
    steps: [
      { text: "Look-back contains a product of a term in j and a term in i.", result: "lines and an envelope" },
      { text: "Split point moves forward as the stretch grows.", result: "divide and conquer on the split" },
      { text: "Only the number of stretches is constrained, and the cost is convex in that number.", result: "charge a penalty per stretch and binary search the penalty" }
    ],
    insight: "Expand the look-back; its algebraic form names the optimisation.",
    body: `
<p>The repository's partitioning problem is the second kind: the cost of a stretch is built from non-negative pairwise contributions, which makes the quadrangle condition hold, which makes the split point monotone, which turns a cubic table into <code>K n log n</code>.</p>
<p><strong>Carry forward:</strong> write the look-back on paper, expand it, and let its form choose the optimisation. Never apply one of these three without checking the condition it needs.</p>`
  }
]);

ACADEMY.addSegments("greedy", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Taking the best-looking option now",
    hook: `
<p>You have a day full of meeting requests and can attend only some of them. A natural instinct: take the one that finishes earliest, then the next one that starts after it.</p>
<p>That instinct is usually right. But it is sometimes spectacularly wrong, so this chapter is about when you are allowed to trust it.</p>`,
    steps: [
      { text: "Meetings: 1–4, 2–5, 5–8." },
      { text: "Take the earliest finishing, 1–4.", result: "1 meeting so far" },
      { text: "The next one that starts after 4 is 5–8.", result: "2 meetings" },
      { text: "Alternative: take only 2–5.", result: "1 meeting — worse" },
      { text: "So earliest-finishing won here." }
    ],
    insight: "A greedy rule is a claim about the future; it must be proved, or it is just a guess.",
    body: `
<p>Contrast it with a greedy rule that fails: for the same kind of problem, choosing the <em>shortest</em> meeting first can block two longer ones that would have fitted.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "A greedy rule that fails, and how to see it",
    hook: `
<p>Imagine coins of value 1, 3 and 4, and you must pay exactly 6. The greedy instinct is to take the biggest coin that fits, then repeat.</p>`,
    steps: [
      { text: "Take 4, the biggest that fits under 6.", result: "remaining 2" },
      { text: "Take 1, then 1.", result: "three coins total" },
      { text: "Now look at the alternative: 3 + 3.", result: "two coins" },
      { text: "The greedy choice was locally sensible and globally worse." },
      { text: "So this problem is not greedy; it needs a table." }
    ],
    insight: "If a local best can block a better combination, the problem needs a table, not a rule.",
    body: `
<p>The lesson is not "greedy is bad". It is that greedy and tabulation are two different tools, and a five-minute counterexample hunt tells you which one you are holding.</p>`,
    code: [{
      title: "Greedy against the true best, on a small case",
      lang: "nim",
      text: `proc greedyCoins(target: int, coins: seq[int]): int =
  var remaining = target
  var used = 0
  for coin in coins:              # coins sorted largest first
    while remaining >= coin:
      remaining -= coin
      used += 1
  if remaining == 0: used else: -1

proc bestCoins(target: int, coins: seq[int]): int =
  var best = newSeq[int](target + 1)
  for i in 1 .. target: best[i] = high(int) div 2
  for value in 1 .. target:
    for coin in coins:
      if coin <= value:
        best[value] = min(best[value], best[value - coin] + 1)
  best[target]

echo greedyCoins(6, @[4, 3, 1])   # 3
echo bestCoins(6, @[4, 3, 1])     # 2`,
      note: "Two different numbers, same problem. The gap is the counterexample you were looking for."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "The exchange argument, in plain words",
    hook: `
<p>There is one proof technique for greedy algorithms, and it reads like a trade. Take any good solution. Show you can swap its first choice for the greedy choice without making things worse. Repeat.</p>`,
    insight: "If every swap toward the greedy choice is harmless, then the greedy solution is as good as any solution.",
    math: `
<p>Let <code>O</code> be an optimal set of choices and let <code>g</code> be the greedy first choice. The exchange argument has two steps:</p>
$$
\\text{(1) } g \\text{ is compatible with the rest of } O \\text{ after removing one choice}
$$
$$
\\text{(2) } \\text{cost}(O') \\le \\text{cost}(O) \\text{ where } O' = (O \\setminus \\{o\\}) \\cup \\{g\\}
$$
<p>Repeating the exchange replaces every choice of <code>O</code> by the greedy choice, and since the cost never grows, the greedy solution is also optimal.</p>
<p>For meeting selection, the exchange is short. Let <code>g</code> be the meeting that ends earliest and <code>o</code> the first meeting of an optimal solution. Since <code>g</code> ends no later than <code>o</code>, replacing <code>o</code> with <code>g</code> leaves at least as much room for the remaining meetings:</p>
$$
\\text{end}(g) \\le \\text{end}(o) \\implies \\text{room after } g \\ge \\text{room after } o
$$`,
    steps: [
      { text: "Take any optimal schedule." },
      { text: "Its first meeting cannot end earlier than the earliest-finishing one." },
      { text: "Swap in the earliest-finishing meeting.", result: "no later end, so no less room left" },
      { text: "The rest of the schedule still fits." },
      { text: "Repeat for every position.", result: "the greedy schedule is optimal" }
    ],
    body: `
<p>Notice how short that proof is. That is typical. When a greedy proof needs many paragraphs, the rule is usually not safe.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Regret: changing your mind cheaply",
    hook: `
<p>Some problems are greedy in spirit but need permission to change an earlier decision. A priority queue gives exactly that permission at low cost.</p>`,
    steps: [
      { text: "Jobs with durations and deadlines. You want to finish as many as possible." },
      { text: "Take jobs in deadline order and accept each one." },
      { text: "If the total duration now misses the deadline, drop the longest job accepted so far." },
      { text: "Dropping the longest leaves the most room and keeps the count intact." },
      { text: "One priority queue maintains the longest accepted job." }
    ],
    insight: "When a greedy commitment turns out to be a mistake, replace it with the option that frees the most room, and the count never gets worse.",
    body: `
<p>This pattern is called regret greedy, and it appears whenever a greedy choice can be retroactively swapped. The cost is one logarithm per element, and correctness comes from the same exchange argument applied to the swap.</p>`,
    code: [{
      title: "Accept jobs, and drop the longest when a deadline is missed",
      lang: "nim",
      text: `import algorithm, heapqueue

proc maxJobs(jobs: seq[tuple[duration, deadline: int]]): int =
  var ordered = jobs
  ordered.sort(proc(a, b: tuple[duration, deadline: int]): int = cmp(a.deadline, b.deadline))
  var accepted = initHeapQueue[int]()   # stored negated, so the top is the longest
  var totalTime = 0
  for job in ordered:
    totalTime += job.duration
    accepted.push(-job.duration)
    if totalTime > job.deadline:
      totalTime -= -accepted.pop()      # drop the longest accepted job
  return accepted.len

let sample = @[(duration: 10, deadline: 10), (duration: 3, deadline: 11), (duration: 4, deadline: 12)]
doAssert maxJobs(sample) == 2
echo maxJobs(sample)`,
      note: "The naive answer takes the ten-unit job and finishes one; with regret, the ten-unit job is dropped and two short jobs fit."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Deciding between greedy and a table",
    hook: `
<p>The decision is often made in five minutes with a brute-force comparison on tiny cases, which is exactly what the earlier chapter on proof taught you to build.</p>`,
    steps: [
      { text: "Write the greedy rule you believe in." },
      { text: "Write a brute force that tries everything, for inputs of size at most eight." },
      { text: "Generate a few hundred tiny random cases and compare." },
      { text: "If they always agree, look for the exchange argument; if one disagrees, you have your counterexample." },
      { text: "Counterexample means a table, or a regret structure." }
    ],
    insight: "A counterexample is worth more than an argument: it tells you immediately which tool to use.",
    body: `
<p>The repository problem about dealers swapping bundles is a good closing example. The rule for the minimum number of days comes from the cycle structure of the permutation, not from a local choice, and the proof is the structure itself. Greedy was not the right frame — but a five-minute brute-force comparison would have shown that too.</p>
<p><strong>Carry forward:</strong> greedy or table, decided by a counterexample hunt, proved by an exchange argument.</p>`
  }
]);

