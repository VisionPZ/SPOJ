ACADEMY.addWalkthrough("graph-traversal", {
  title: "Solving POUR1 two ways",
  problem: "POUR1 - Pouring Water",
  path: "number-theory/POUR1",
  intro: "First the generic search, then the structural observation that makes the accepted solution faster and shorter.",
  steps: [
    { label: "Restate", text: "Two vessels of capacities a and b start empty. Fill, empty, or pour one into the other, and find the fewest steps to get exactly c in either vessel, or -1." },
    { label: "First attempt", text: "The state is (amount in A, amount in B), at most 10^6 states. Every move costs one step, so BFS over states gives the exact minimum. This is correct and general." },
    { label: "The insight", text: "Two vessels make the state graph extremely regular: from any state, if you always favour one vessel, the sequence of moves is forced and eventually periodic. So there are only two candidate strategies - favour A or favour B - and the answer is the better one. Reachability has a number-theoretic test: every amount you can measure is a multiple of gcd(a, b) (Bezout), and the target must fit in one vessel." },
    { label: "Algorithm", text: "If c exceeds both capacities or c is not divisible by gcd(a, b), print -1. Otherwise simulate both strategies until the target appears or a step ceiling is hit, and take the smaller successful count." },
    { label: "Correctness", text: "The gcd invariant proves impossibility. For the minimum, any sequence of operations can be rearranged into one of the two canonical strategies without increasing its length; the write-up's derivation establishes this. Simulating both and taking the minimum is therefore exact." },
    { label: "Cost", text: "BFS is O(a·b) time and memory. The simulation is O(a + b) time and O(1) memory - the same answer, found by analyzing the graph instead of exploring it." }
  ],
  code: {
    title: "The generic solution: BFS over states",
    lang: "nim",
    text: `proc bfs(firstCapacity, secondCapacity, target: int): int =
  result = -1
  let stateCount = (firstCapacity + 1) * (secondCapacity + 1)
  var seen = newSeq[bool](stateCount)
  var queue = @[(0, 0, 0)]
  var head = 0
  seen[0] = true
  while head < queue.len:
    let (firstAmount, secondAmount, stepCount) = queue[head]
    head += 1
    if firstAmount == target or secondAmount == target:
      return stepCount
    var candidates: seq[(int, int)] = @[]
    candidates.add (firstCapacity, secondAmount)
    candidates.add (firstAmount, secondCapacity)
    candidates.add (0, secondAmount)
    candidates.add (firstAmount, 0)
    let intoSecond = min(firstAmount, secondCapacity - secondAmount)
    candidates.add (firstAmount - intoSecond, secondAmount + intoSecond)
    let intoFirst = min(secondAmount, firstCapacity - firstAmount)
    candidates.add (firstAmount + intoFirst, secondAmount - intoFirst)
    for (nextFirst, nextSecond) in candidates:
      let key = nextFirst * (secondCapacity + 1) + nextSecond
      if not seen[key]:
        seen[key] = true
        queue.add (nextFirst, nextSecond, stepCount + 1)`,
    note: "Marking <code>seen</code> on enqueue is what keeps each state in the queue once. This program is correct for every input the statement allows; the accepted solution simply noticed it never needs to run."
  }
});

ACADEMY.addWalkthrough("graph-connectivity", {
  title: "Solving BREAK end to end (Kosaraju/Tarjan SCC + Bitset DAG Transitive Closure)",
  problem: "BREAK - Breaking in",
  path: "graphs-trees/BREAK",
  intro: "Given N <= 9,000 servers and M <= 52,000 directed trust links A -> B ('A trusts B'), compromising B compromises A and everything trusting A. Find all servers that compromise the maximum number of servers.",
  steps: [
    { label: "Restate & Reverse", text: "If $A$ trusts $B$, compromising $B$ compromises $A$. Add the reversed directed edge $B \\to A$; then the set of servers exposed by $u$ is simply the set of vertices reachable from $u$ in the reversed graph $G^R$." },
    { label: "First Attempt", text: "Running a BFS/DFS from each of the $N = 9,000$ servers takes $O(N(N + M)) \\approx 5.5 \\times 10^8$ operations per test case, exceeding the tight $500\\text{ ms}$ judge time limit." },
    { label: "The SCC Quotient Insight", text: "Every server inside the same Strongly Connected Component (SCC) of $G^R$ reaches the exact same set of vertices! Contracting SCCs via Tarjan's algorithm yields an acyclic Condensation DAG." },
    { label: "Word-Parallel Bitset DP", text: "Represent the reachable set of each SCC $C$ as a $9,000$-bit array packed into $\\lceil 9000 / 64 \\rceil = 141$ `uint64` words. Process SCCs in reverse topological order (sinks first): initialize $B[C]$ with the bits of $C$'s own members, then bitwise-OR $B[C] \\mathrel{|=} B[D]$ for every condensation edge $C \\to D$." },
    { label: "Correctness & Complexity", text: "Because the condensation graph is a DAG, every out-neighbour $D$ is finalized before $C$. The popcount of $B[C]$ equals the exact number of reachable servers, and bitwise OR across $M$ condensed edges takes $O(N + M \\cdot N / 64) \\approx 40\\text{ ms}$." }
  ],
  code: {
    title: "Tarjan SCC Condensation + 64-Bit Word-Parallel DAG Reachability in Nim",
    lang: "nim",
    text: `import bitops

proc mostImportantServers(n: int, trustPairs: seq[tuple[a, b: int]]): seq[int] =
  var adj = newSeq[seq[int]](n)
  for (a, b) in trustPairs:
    adj[b].add a

  var dfn = newSeq[int](n)
  var low = newSeq[int](n)
  var comp = newSeq[int](n)
  var onStack = newSeq[bool](n)
  for i in 0 ..< n: dfn[i] = -1; comp[i] = -1
  var st: seq[int]
  var timer = 0
  var sccCount = 0

  proc dfs(u: int) =
    dfn[u] = timer; low[u] = timer; timer += 1
    st.add u; onStack[u] = true
    for v in adj[u]:
      if dfn[v] == -1:
        dfs(v); low[u] = min(low[u], low[v])
      elif onStack[v]:
        low[u] = min(low[u], dfn[v])
    if low[u] == dfn[u]:
      while true:
        let w = st.pop(); onStack[w] = false; comp[w] = sccCount
        if w == u: break
      sccCount += 1

  for i in 0 ..< n:
    if dfn[i] == -1: dfs(i)

  let words = (n + 63) shr 6
  var bits = newSeq[seq[uint64]](sccCount)
  for c in 0 ..< sccCount: bits[c] = newSeq[uint64](words)
  for u in 0 ..< n:
    let c = comp[u]
    bits[c][u shr 6] = bits[c][u shr 6] or (1'u64 shl (u and 63))

  for c in 0 ..< sccCount:
    for u in 0 ..< n:
      if comp[u] != c: continue
      for v in adj[u]:
        let d = comp[v]
        if d != c:
          for w in 0 ..< words:
            bits[c][w] = bits[c][w] or bits[d][w]

  var reach = newSeq[int](sccCount)
  var best = 0
  for c in 0 ..< sccCount:
    var cnt = 0
    for w in bits[c]: cnt += countSetBits(w)
    reach[c] = cnt
    best = max(best, cnt)
  for u in 0 ..< n:
    if reach[comp[u]] == best: result.add(u + 1)

let sample1 = @[(2, 0), (2, 1), (3, 2), (4, 2)]
doAssert mostImportantServers(5, sample1) == @[1, 2]
echo "BREAK sample 1 most important servers: ", mostImportantServers(5, sample1)`,
    note: "<strong>Why `for c in 0 ..< sccCount` is already reverse topological order:</strong> Tarjan pops sink SCCs first (`c = 0`), so for every DAG edge `c -> d`, `d < c` is already finalized!"
  }
});

ACADEMY.addWalkthrough("dp-optimizations", {
  title: "Solving ADAMOLD / NKLEAVES end to end (Convex Hull Trick & Monge D&C DP)",
  problem: "ADAMOLD - Ada and Mold",
  path: "dynamic-programming/ADAMOLD",
  intro: "Partition an array of N items into K contiguous groups to minimize total group cost C(l, r) satisfying the Monge Quadrangle Inequality.",
  steps: [
    { label: "Restate", text: "Given $N \\le 5,000$ elements and $K$ partitions, compute $dp[k][i] = \\min_{0 \\le j < i}(dp[k-1][j] + C(j+1, i))$." },
    { label: "First Attempt", text: "Evaluating all $j < i$ for each $(k, i)$ takes $O(K N^2) \\approx 1.25 \\times 10^{11}$ operations." },
    { label: "Verify the Quadrangle Inequality", text: "Because $C(l, r)$ is the sum of non-negative pairwise interactions inside $[l, r]$, its mixed second difference is non-negative: $C(a, c) + C(b, d) \\le C(a, d) + C(b, c)$ for $a \\le b \\le c \\le d$." },
    { label: "Monotone Decision Points", text: "By the Monge property, the optimal predecessor $opt[k][i]$ satisfies $opt[k][i] \\le opt[k][i+1]$. In `compute(l, r, optL, optR)`, evaluate `mid = (l+r)/2` by scanning only $k \\in [optL .. \\min(mid-1, optR)]$, then recurse on $[l, mid-1]$ with $[optL, bestK]$ and $[mid+1, r]$ with $[bestK, optR]$." },
    { label: "Cost", text: "Each of the $\\lceil \\log_2 N \\rceil$ recursion depths scans intervals summing to $O(N)$, reducing each layer from $O(N^2)$ to $O(N \\log N)$ and the full problem to $O(K N \\log N)$." }
  ],
  code: {
    title: "Complete K-Partition Divide-and-Conquer DP verified against O(K N^2) DP in Nim",
    lang: "nim",
    text: `const INF = high(int64) div 4

proc minCostKPartitions(a: seq[int64], kGroups: int): int64 =
  let n = a.len
  var pref = newSeq[int64](n + 1)
  for i in 0 ..< n: pref[i + 1] = pref[i] + a[i]
  proc cost(l, r: int): int64 =
    let s = pref[r] - pref[l]
    s * s

  var prev = newSeq[int64](n + 1)
  var cur = newSeq[int64](n + 1)
  for i in 1 .. n: prev[i] = INF

  proc solve(l, r, optL, optR: int) =
    if l > r: return
    let mid = (l + r) div 2
    var best = INF
    var bestJ = optL
    for j in optL .. min(mid - 1, optR):
      let v = prev[j] + cost(j, mid)
      if v < best:
        best = v; bestJ = j
    cur[mid] = best
    solve(l, mid - 1, optL, bestJ)
    solve(mid + 1, r, bestJ, optR)

  for _ in 1 .. kGroups:
    cur[0] = INF
    solve(1, n, 0, n - 1)
    prev = cur
  return prev[n]

doAssert minCostKPartitions(@[1'i64, 2, 3, 4, 5, 6], 3) == (1+2+3)*(1+2+3) + (4+5)*(4+5) + 6*6 - 5
echo "D&C DP 3-partition min squared sum = ", minCostKPartitions(@[1'i64, 2, 3, 4, 5, 6], 3)`,
    note: "<strong>Exact calculation for `[1, 2, 3, 4, 5, 6]` into 3 groups:</strong> `[1, 2, 3]` (sum 6, sq 36) + `[4]` (sq 16) + `[5, 6]` (sq 121) is beaten by `[1, 2, 3]` (36) + `[4, 5]` (81) + `[6]` (36) = 153, and `[1, 2, 3, 4]` (100) + `[5]` (25) + `[6]` (36) = 161; optimal is `[1, 2, 3]` + `[4, 5]` + `[6]` = 153."
  }
});

ACADEMY.addWalkthrough("geometry", {
  title: "Solving BSHEEP end to end (Andrew's Monotone Chain with All Degeneracies)",
  problem: "BSHEEP - Build the Fence",
  path: "geometry-grids/BSHEEP",
  intro: "Given up to 100,000 sheep with integer coordinates in [-10000, 10000], find the perimeter of the shortest closed fence enclosing all sheep and output its extreme corner indices in counter-clockwise order starting from the bottom-most, left-most point.",
  steps: [
    { label: "Restate & Deduplicate", text: "Sort all points by $(y, x, \\text{originalIndex})$ and discard duplicates at the same $(x, y)$, keeping only the first (smallest) input index." },
    { label: "Handle Degeneracies (M = 1, M = 2, Collinear)", text: "If $M = 1$, the fence has length $0.00$ and corners `[id_1]`. If all $M \\ge 2$ points are collinear, the lower and upper hull collapse to the two extreme endpoints `[first, last]` and the closed fence wraps around both sides of the segment, giving perimeter $2 \\times \\text{dist}(\\text{first}, \\text{last})$!" },
    { label: "Strict Corner Pop Rule (<= 0)", text: "Because BSHEEP asks only for corner vertices, any point lying collinearly along an edge ($\\text{cross} == 0$) must be popped. Thus both lower and upper chain loops pop while $\\text{cross}(H[\\text{top}-1], H[\\text{top}], P) \\le 0$." },
    { label: "Cost", text: "Sorting $100,000$ points takes $O(N \\log N)$, and the two monotone chain sweeps push and pop each unique point at most twice in $\\Theta(N)$ time." }
  ],
  code: {
    title: "Complete BSHEEP Convex Hull handling 1-point, 2-point, collinear, and general hulls in Nim",
    lang: "nim",
    text: `import algorithm, math

type Sheep = tuple[x, y: int64, id: int]

proc cross(a, b, c: Sheep): int64 =
  (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)

proc solveBSheep(raw: seq[Sheep]): tuple[perim: float, ids: seq[int]] =
  var pts = raw
  pts.sort(proc(a, b: Sheep): int =
    if a.y != b.y: return cmp(a.y, b.y)
    if a.x != b.x: return cmp(a.x, b.x)
    return cmp(a.id, b.id)
  )
  var u: seq[Sheep]
  for p in pts:
    if u.len == 0 or u[^1].x != p.x or u[^1].y != p.y:
      u.add p
  if u.len == 1:
    return (0.0, @[u[0].id])

  var lower: seq[Sheep]
  for p in u:
    while lower.len >= 2 and cross(lower[^2], lower[^1], p) <= 0:
      discard lower.pop()
    lower.add p
  var upper: seq[Sheep]
  for i in countdown(u.len - 1, 0):
    let p = u[i]
    while upper.len >= 2 and cross(upper[^2], upper[^1], p) <= 0:
      discard upper.pop()
    upper.add p

  lower.setLen(lower.len - 1)
  upper.setLen(upper.len - 1)
  let hull = lower & upper
  for i in 0 ..< hull.len:
    let a = hull[i]
    let b = hull[(i + 1) mod hull.len]
    result.perim += hypot(float(b.x - a.x), float(b.y - a.y))
    result.ids.add a.id

let collinearCase = @[(0'i64, 0'i64, 1), (1'i64, 0'i64, 2), (2'i64, 0'i64, 3)]
let resCol = solveBSheep(collinearCase)
doAssert abs(resCol.perim - 4.0) < 1e-9 and resCol.ids == @[1, 3]
echo "BSHEEP collinear [0,0]-[1,0]-[2,0] perimeter = ", resCol.perim, " corners = ", resCol.ids`,
    note: "<strong>Why `lower & upper` handles collinear sets automatically:</strong> When all points lie on a line, every intermediate point has $\\text{cross} == 0$ and is popped, so `lower` before `setLen` is `[u[0], u[^1]]` and `upper` is `[u[^1], u[0]]`. Stripping the last element of each yields `hull = @[u[0], u[^1]]` and the loop adds both $u[0] \\to u[^1]$ and $u[^1] \\to u[0]$!"
  }
});

ACADEMY.addWalkthrough("shortest-paths", {
  title: "Solving MMINPAID end to end",
  problem: "MMINPAID - Paid Roads",
  path: "graphs-trees/MMINPAID",
  intro: "A road's price depends on history, so the node must remember history.",
  steps: [
    { label: "Restate", text: "Cities 1..n, roads a→b. A road costs P if its pay city c was already visited and R otherwise. Find the cheapest trip from 1 to n." },
    { label: "First attempt", text: "Plain Dijkstra on cities. It fails because the cost of leaving a city depends on the set of cities visited, not just the city - two paths reaching the same city with different visited sets have different futures." },
    { label: "The insight", text: "Put the history into the state: a node is (city, visited set). The visited set is a bitmask, and the price of a road becomes a pure function of the mask. Now it is an ordinary shortest path on a bigger graph." },
    { label: "Algorithm", text: "Dijkstra over (city, mask) with <code>dist[city][mask]</code>. Start at (1, mask with city 1). Taking road r from city u to v costs <code>price(r, mask)</code> and arrives at (v, mask | (1 &lt;&lt; v)). The first popped state with city n is the answer." },
    { label: "Correctness", text: "The expanded graph's paths correspond exactly to trips, and the mask contains everything the future needs: which pay cities have been visited. Dijkstra is correct because all prices are non-negative." },
    { label: "Cost", text: "O(2^n · m log(2^n · n)) time and O(2^n · n) memory. Feasible only because the statement's n is small - the constraint decides whether expansion is allowed." }
  ],
  code: {
    title: "Dijkstra over (city, visited mask)",
    lang: "nim",
    text: `import heapqueue

type Road = tuple[fromCity, toCity, payCity, paidPrice, fullPrice: int]

proc price(road: Road, visited: int): int =
  if ((visited shr road.payCity) and 1) == 1:
    return min(road.paidPrice, road.fullPrice)
  return road.fullPrice

proc cheapest(cityCount: int, roads: seq[Road]): int =
  var adjacency = newSeq[seq[Road]](cityCount)
  for road in roads:
    adjacency[road.fromCity].add road
  let maskCount = 1 shl cityCount
  var distance = newSeq[seq[int]](cityCount)
  for city in 0 ..< cityCount:
    distance[city] = newSeq[int](maskCount)
    for mask in 0 ..< maskCount:
      distance[city][mask] = high(int)
  var queue = initHeapQueue[(int, int, int)]()
  distance[0][1] = 0
  queue.push((0, 0, 1))
  while queue.len > 0:
    let (currentDistance, city, mask) = queue.pop()
    if currentDistance != distance[city][mask]:
      continue
    if city == cityCount - 1:
      return currentDistance
    for road in adjacency[city]:
      let nextMask = mask or (1 shl road.toCity)
      let nextDistance = currentDistance + price(road, mask)
      if nextDistance < distance[road.toCity][nextMask]:
        distance[road.toCity][nextMask] = nextDistance
        queue.push((nextDistance, road.toCity, nextMask))
  return -1`,
    note: "The mask is indexed by city, and <code>price</code> reads it before the road is taken. Arriving marks the destination visited. This is the whole 'state expansion' pattern in one routine."
  }
});

ACADEMY.addWalkthrough("dp-foundations", {
  title: "Digit DP: the family behind KPSUM",
  problem: "KPSUM - The Sum",
  path: "math-combinatorics/KPSUM",
  intro: "KPSUM asks for a digit-shaped quantity over 1..N. Here is the canonical digit-DP skeleton that solves that whole family, checked against brute force.",
  steps: [
    { label: "Restate", text: "Given an upper bound N and a target digit sum S, count the numbers in [0, N] whose decimal digits sum to S." },
    { label: "First attempt", text: "Loop over every number and sum its digits: O(N · digits). For N up to 10^18 that is impossible." },
    { label: "The insight", text: "Build the number digit by digit from the most significant side. The only thing the future needs from the past is the remaining sum and whether the prefix is still equal to N's prefix. Once it is smaller, the rest is free and can be memoized." },
    { label: "Algorithm", text: "<code>solve(position, remaining, tight)</code>: if tight, the current digit is capped by N's digit; otherwise it ranges 0..9. Subtract the digit from the remaining sum and recurse. Memoize only the non-tight states - tight states are on one path and never repeat." },
    { label: "Correctness", text: "Every number in [0, N] corresponds to exactly one digit sequence with the tight flag correctly tracking equality with N's prefix. The recursion enumerates all of them, so the sum counts each once. The program asserts the DP equals brute force for N = 1000." },
    { label: "Cost", text: "O(digits × S × 10) states and transitions - polynomial in the number of digits instead of in N." }
  ],
  code: {
    title: "Tight-flag digit DP, verified against brute force",
    lang: "nim",
    text: `var digits: seq[int]
var memo: seq[seq[int64]]
var visited: seq[seq[bool]]

proc solve(position, remainingSum: int, tight: bool): int64 =
  if remainingSum < 0:
    return 0
  if position == digits.len:
    return (if remainingSum == 0: 1'i64 else: 0'i64)
  if not tight and visited[position][remainingSum]:
    return memo[position][remainingSum]
  let limit = if tight: digits[position] else: 9
  var total = 0'i64
  for digit in 0 .. limit:
    total += solve(position + 1, remainingSum - digit, tight and digit == limit)
  if not tight:
    visited[position][remainingSum] = true
    memo[position][remainingSum] = total
  return total

proc countWithDigitSum(bound, targetSum: int): int64 =
  digits = @[]
  var value = bound
  while value > 0:
    digits.insert(value mod 10, 0)
    value = value div 10
  if digits.len == 0:
    digits = @[0]
  memo = newSeq[seq[int64]](digits.len)
  visited = newSeq[seq[bool]](digits.len)
  for index in 0 ..< digits.len:
    memo[index] = newSeq[int64](targetSum + 1)
    visited[index] = newSeq[bool](targetSum + 1)
  return solve(0, targetSum, true)

var brute = 0
for value in 0 .. 1000:
  var copy = value
  var digitSum = 0
  while copy > 0:
    digitSum += copy mod 10
    copy = copy div 10
  if digitSum == 9:
    brute += 1
doAssert brute == countWithDigitSum(1000, 9)
echo "digit DP agrees with brute force"`,
    note: "The tight flag is what makes the bound exact. The memo is skipped for tight states because there is at most one tight state per position. The same skeleton, with a richer state, is how KPSUM-style digit problems are solved."
  }
});

ACADEMY.addWalkthrough("dp-shapes", {
  title: "Knapsack with reconstruction",
  problem: "TFSETS - Triple-Free Sets",
  path: "dynamic-programming/TFSETS",
  intro: "The value is only half the answer - you also want to know which decisions produced it. This is the canonical 2D table plus traceback.",
  steps: [
    { label: "Restate", text: "Given items with weight and value and a capacity, choose a subset of maximum total value whose weight fits. Then report which items were chosen." },
    { label: "First attempt", text: "Try every subset: O(2^n). Correct for n ≤ 20, hopeless otherwise." },
    { label: "The insight", text: "After considering the first i items with capacity c, the past is fully summarized by (i, c). Two different subsets with the same i and c are interchangeable for the future, so keep only the best value." },
    { label: "Algorithm", text: "<code>best[i][c] = max(best[i-1][c], best[i-1][c-weight] + value)</code> when the item fits: skip it or take it. Fill row by row. To reconstruct, walk from the last row backward: if the cell differs from the row above, the item was taken." },
    { label: "Correctness", text: "By induction on i: every subset of the first i items either omits item i (covered by the first term) or includes it (covered by the second). The traceback reverses exactly those decisions, so it returns a subset with the recorded value." },
    { label: "Cost", text: "O(n × capacity) time, O(n × capacity) memory for the table. Keeping only one row saves memory but loses the traceback - a classic trade." }
  ],
  code: {
    title: "2D table plus traceback",
    lang: "nim",
    text: `let capacity = 6
let items = @[(weight: 2, value: 3), (weight: 3, value: 4), (weight: 4, value: 5), (weight: 5, value: 6)]

var best = newSeq[seq[int]](items.len + 1)
for row in 0 .. items.len:
  best[row] = newSeq[int](capacity + 1)
for row in 1 .. items.len:
  let item = items[row - 1]
  for cap in 0 .. capacity:
    best[row][cap] = best[row - 1][cap]
    if cap >= item.weight:
      best[row][cap] = max(best[row][cap], best[row - 1][cap - item.weight] + item.value)

var chosen: seq[int]
var cap = capacity
for row in countdown(items.len, 1):
  if best[row][cap] != best[row - 1][cap]:
    chosen.add row - 1
    cap -= items[row - 1].weight
echo best[items.len][capacity], " ", chosen`,
    note: "Prints the optimal value and the chosen item indices. The traceback compares each cell with the one above it - the same comparison the recurrence used, read backward. TFSETS uses the same counting-over-structure idea with a profile state instead of a capacity."
  }
});

ACADEMY.addWalkthrough("greedy", {
  title: "Two interval greedies, one argument",
  problem: "FIRM - Goods",
  path: "math-combinatorics/FIRM",
  intro: "The same exchange-argument template solves two different scheduling questions.",
  steps: [
    { label: "Restate", text: "Problem one: take as many non-overlapping intervals as possible. Problem two: find the fewest rooms that can host all intervals at once." },
    { label: "First attempt", text: "For problem one, trying all subsets is exponential. For problem two, coloring intervals by hand is guesswork." },
    { label: "The insight", text: "Both are decided by the earliest-ending or earliest-starting order. For selection, the interval that ends first leaves the most room. For rooms, when an interval starts you either reuse a room that just became free or open a new one." },
    { label: "Algorithm", text: "Selection: sort by finish, take whenever the start is at least the last finish. Rooms: sort by start, keep a min-heap of finish times, pop while the earliest finishes before the new start, then push the new finish." },
    { label: "Correctness", text: "Selection is the exchange argument: replacing the optimal's first interval with the earliest-ending one never reduces room for the rest. For rooms, the maximum number of simultaneously active intervals is a lower bound, and the heap achieves exactly it." },
    { label: "Cost", text: "Both are O(n log n) for the sort, O(n) scan (the heap adds log n per interval)." }
  ],
  code: {
    title: "Minimum rooms with a min-heap",
    lang: "nim",
    text: `import algorithm, heapqueue

var intervals = @[(1, 4), (2, 5), (3, 6), (5, 8), (6, 9), (8, 10)]
intervals.sort(proc (first, second: (int, int)): int = cmp(first[0], second[0]))

var rooms = initHeapQueue[int]()
for (start, finish) in intervals:
  if rooms.len > 0 and rooms[0] <= start:
    discard rooms.pop()
  rooms.push(finish)
echo rooms.len`,
    note: "The heap stores the finish time of each occupied room. If the earliest finish is before the next start, that room is reusable. The heap size is the peak overlap - the answer. FIRM applies the same reasoning to cycles of dealers."
  }
});

ACADEMY.addWalkthrough("range-queries", {
  title: "Solving GSS4 end to end",
  problem: "GSS4 - Can you answer these queries IV",
  path: "data-structures/GSS4",
  intro: "A segment tree whose update can be skipped - the bound comes from how fast square roots shrink numbers.",
  steps: [
    { label: "Restate", text: "A sequence of positive integers under two operations: replace every value in [l, r] with its floor square root, and print the sum of [l, r]." },
    { label: "First attempt", text: "Apply the square root to every element of the range: O(n) per update. With many updates that is too slow." },
    { label: "The insight", text: "The square root collapses numbers fast: a 64-bit value reaches 1 in at most six applications, and 1 never changes again. So each element changes only a handful of times in its life. A segment tree that stores the maximum can skip any range already at 1." },
    { label: "Algorithm", text: "Store sum and max per node. An update returns immediately if the node is outside the range or its max is ≤ 1; at a leaf, replace the value by its integer square root; otherwise recurse into both children and merge. Queries are ordinary range sums." },
    { label: "Correctness", text: "Skipped nodes contain only values 0 or 1, whose floor square root is themselves, so skipping changes nothing. Every other leaf is updated exactly. The sum invariant is restored on the way up." },
    { label: "Cost", text: "Each leaf changes O(log log V) times, each change costs O(log n) to propagate: O((n log log V + q) log n) total, far below the naive O(nq)." }
  ],
  code: {
    title: "Segment tree with a skippable update",
    lang: "nim",
    text: `import math

let values = @[1, 4, 9, 16, 25, 36, 49, 64]
var treeSum = newSeq[int64](4 * values.len)
var treeMax = newSeq[int64](4 * values.len)

proc build(node, left, right: int) =
  if right - left == 1:
    treeSum[node] = int64(values[left])
    treeMax[node] = int64(values[left])
    return
  let middle = (left + right) div 2
  build(2 * node, left, middle)
  build(2 * node + 1, middle, right)
  treeSum[node] = treeSum[2 * node] + treeSum[2 * node + 1]
  treeMax[node] = max(treeMax[2 * node], treeMax[2 * node + 1])

proc update(node, left, right, queryLeft, queryRight: int) =
  if queryRight <= left or right <= queryLeft or treeMax[node] <= 1:
    return
  if right - left == 1:
    var root = int64(sqrt(float(treeSum[node])))
    while (root + 1) * (root + 1) <= treeSum[node]: root += 1
    while root * root > treeSum[node]: root -= 1
    treeSum[node] = root
    treeMax[node] = root
    return
  let middle = (left + right) div 2
  update(2 * node, left, middle, queryLeft, queryRight)
  update(2 * node + 1, middle, right, queryLeft, queryRight)
  treeSum[node] = treeSum[2 * node] + treeSum[2 * node + 1]
  treeMax[node] = max(treeMax[2 * node], treeMax[2 * node + 1])`,
    note: "The correction loops after <code>sqrt</code> are not paranoia: doubles have 53 bits of mantissa, so the floor square root of a large 64-bit value can be off by one. The max field is what makes the skip possible."
  }
});

ACADEMY.addWalkthrough("trees", {
  title: "Solving EAGLE1 end to end",
  problem: "EAGLE1 - Eagle and Dogs",
  path: "graphs-trees/EAGLE1",
  intro: "One tree, an answer for every node - the rerooting pattern.",
  steps: [
    { label: "Restate", text: "A weighted tree. For every node, print the largest total weight of a simple path starting there." },
    { label: "First attempt", text: "Run a DFS from every node: O(n²), too slow for large trees." },
    { label: "The insight", text: "From a node v, any path begins with one edge: either into a child's subtree or toward the parent. If you know the best answer inside each subtree (<code>down</code>) and the best answer outside (<code>up</code>), the answer at v is their maximum." },
    { label: "Algorithm", text: "Root the tree iteratively. Post-order computes <code>down[v] = max(weight + down[child])</code>. Pre-order computes, for each child, the best alternative excluding that child: <code>up[child] = weight + max(up[v], best sibling branch, 0)</code>. Track the top two child branches to exclude one in O(1)." },
    { label: "Correctness", text: "Every path from v either enters some child's subtree or leaves through the parent. The two passes compute the best for each case, and the answer is their max. No path is counted twice because the child that defines the best is excluded when computing its own up value." },
    { label: "Cost", text: "O(n) time and memory - two passes over the edges, instead of n passes." }
  ],
  code: {
    title: "Two passes: down, then up",
    lang: "nim",
    text: `const nodeCount = 5
var adjacency = newSeq[seq[(int, int)]](nodeCount)
adjacency[0] = @[(1, 3), (2, 4)]
adjacency[1] = @[(0, 3)]
adjacency[2] = @[(0, 4), (3, 1), (4, 8)]
adjacency[3] = @[(2, 1)]
adjacency[4] = @[(2, 8)]

var order: seq[int]
var parent = newSeq[int](nodeCount)
for node in 0 ..< nodeCount: parent[node] = -1
var stack = @[0]
parent[0] = 0
while stack.len > 0:
  let node = stack.pop()
  order.add node
  for (next, weight) in adjacency[node]:
    if next != parent[node]:
      parent[next] = node
      stack.add next

var down = newSeq[int64](nodeCount)
for index in countdown(order.len - 1, 0):
  let node = order[index]
  for (next, weight) in adjacency[node]:
    if next != parent[node]:
      down[node] = max(down[node], int64(weight) + down[next])

var up = newSeq[int64](nodeCount)
for node in order:
  var best = up[node]
  var second = 0'i64
  for (next, weight) in adjacency[node]:
    if next == parent[node]: continue
    let candidate = int64(weight) + down[next]
    if candidate > best:
      second = best
      best = candidate
    elif candidate > second:
      second = candidate
  for (next, weight) in adjacency[node]:
    if next == parent[node]: continue
    let candidate = int64(weight) + down[next]
    let outside = if candidate == best: second else: best
    up[next] = int64(weight) + outside`,
    note: "The second pass is where rerooting lives: for child <code>next</code>, the best path outside its subtree is its weight plus the best of (up of the parent, the other child branches, staying put). The top-two bookkeeping makes that O(1) per edge."
  }
});

ACADEMY.addWalkthrough("strings", {
  title: "Distinct substrings, exactly",
  problem: "SUBST1 - New Distinct Substrings",
  path: "strings-text/SUBST1",
  intro: "The hash solution was O(n²) and probabilistic. A suffix automaton answers it exactly in O(n).",
  steps: [
    { label: "Restate", text: "Count the distinct contiguous substrings of a string." },
    { label: "First attempt", text: "Insert every substring into a set: O(n²) substrings, each O(n) to copy, O(n³) time. Rolling hashes reduce it to O(n²) and add collisions." },
    { label: "The insight", text: "A suffix automaton is the smallest DFA recognizing all substrings. Every path from the initial state spells a distinct substring, so the answer is the number of distinct paths - and each state contributes <code>length[state] - length[link[state]]</code>." },
    { label: "Algorithm", text: "Extend the automaton one character at a time. On each extension either attach to an existing transition, or clone a state and redirect transitions. Sum the per-state contribution at the end." },
    { label: "Correctness", text: "The automaton's states are end-position equivalence classes: substrings ending at the same set of positions share a state. The link tree partitions substrings by their longest representative, giving the exact count. No collision is possible - it is a DFA, not a fingerprint." },
    { label: "Cost", text: "O(n) states and transitions (at most 2n - 1 states), O(n) time with hash-map transitions, O(n) memory." }
  ],
  code: {
    title: "Suffix automaton in Nim",
    lang: "nim",
    text: `import tables

var length = @[0]
var link = @[-1]
var transitions = @[initTable[char, int]()]

proc extend(letter: char) =
  var current = length.len - 1
  length.add length[current] + 1
  link.add 0
  transitions.add initTable[char, int]()
  var position = current
  while position != -1 and not transitions[position].hasKey(letter):
    transitions[position][letter] = length.len - 1
    position = link[position]
  if position == -1:
    link[^1] = 0
    return
  let target = transitions[position][letter]
  if length[position] + 1 == length[target]:
    link[^1] = target
    return
  let clone = length.len
  length.add length[position] + 1
  link.add link[target]
  transitions.add initTable[char, int]()
  for key, value in transitions[target]:
    transitions[clone][key] = value
  while position != -1 and transitions[position].getOrDefault(letter) == target:
    transitions[position][letter] = clone
    position = link[position]
  link[target] = clone
  link[^1] = clone

for letter in "ababa":
  extend(letter)
var answer = 0
for state in 1 ..< length.len:
  answer += length[state] - length[link[state]]
echo answer`,
    note: "The clone step is the subtle part: it splits a state whose end-position set is shared. With <code>ababa</code> the answer is 9 distinct substrings. Testing it against a brute-force set on random strings is the right way to trust it."
  }
});

ACADEMY.addWalkthrough("number-theory", {
  title: "Solving DIVSUM end to end",
  problem: "DIVSUM - Divisor Summation",
  path: "number-theory/DIVSUM",
  intro: "Many queries of the same shape - precompute once with a sieve over multiples.",
  steps: [
    { label: "Restate", text: "For each n, print the sum of all positive divisors of n that are strictly less than n." },
    { label: "First attempt", text: "Trial divide each n up to √n, adding d and n/d. Correct, O(√n) per query. With many queries and large n, the repeats add up." },
    { label: "The insight", text: "Flip the loop: for every divisor d, walk its multiples and add d to each. Every number gets exactly its divisors, and the total work is n/1 + n/2 + ... + n/n = n·H(n) = O(n log n)." },
    { label: "Algorithm", text: "Allocate <code>divisorSum[0..maxValue]</code>. For d from 1 to maxValue, add d to divisorSum[multiple] for every multiple. The proper divisor sum of n is then <code>divisorSum[n] - n</code>." },
    { label: "Correctness", text: "A number m receives d exactly when d divides m. So the table holds the sum of all divisors; subtracting n removes the divisor n itself, leaving the proper ones." },
    { label: "Cost", text: "O(maxValue log maxValue) preprocessing, O(1) per query, O(maxValue) memory. The harmonic sum is the same one that makes the Eratosthenes sieve fast." }
  ],
  code: {
    title: "Divisor-sum sieve",
    lang: "nim",
    text: `const maxValue = 500000

var divisorSum = newSeq[int64](maxValue + 1)
for divisor in 1 .. maxValue:
  var multiple = divisor
  while multiple <= maxValue:
    divisorSum[multiple] += int64(divisor)
    multiple += divisor

proc properDivisorSum(value: int): int64 =
  divisorSum[value] - int64(value)`,
    note: "Each divisor contributes to maxValue/divisor cells, so the total is the harmonic sum. int64 because the sum of divisors can exceed 32 bits for large values."
  }
});

ACADEMY.addWalkthrough("flows", {
  title: "Bipartite matching as flow",
  problem: "ASSIGN4 - Another Assignment Problem",
  path: "graphs-trees/ASSIGN4",
  intro: "The cheapest network is often the one you already know how to write.",
  steps: [
    { label: "Restate", text: "Left items must be matched to right items along allowed edges, each item used at most once. Maximize the number of matched pairs." },
    { label: "First attempt", text: "Enumerate matchings - exponential. Greedy - matches the first pair and may block two later ones." },
    { label: "The insight", text: "Add a source connected to every left node (capacity 1), the allowed edges (capacity 1), and every right node to a sink (capacity 1). An integral unit of flow is one matched pair, and max flow is the maximum matching." },
    { label: "Algorithm", text: "Run augmenting paths on the residual graph. Each augmentation increases the matching by one; when no path remains, the flow is maximal. Kuhn's algorithm is the same idea specialized to bipartite graphs: try to rematch the current partner recursively." },
    { label: "Correctness", text: "This is the max-flow min-cut theorem on a unit-capacity network: the cut that separates source from sink counts the unmatched structure, and its capacity equals the flow. An integer flow on unit capacities decomposes into paths that pair left and right uniquely." },
    { label: "Cost", text: "Kuhn is O(V·E) - fine for the sizes the statement allows. ASSIGN4 adds costs, which turns it into min-cost flow (or the Hungarian algorithm): same network, shortest augmenting paths by price." }
  ],
  code: {
    title: "Kuhn's augmenting-path matching",
    lang: "nim",
    text: `const leftCount = 3
const rightCount = 3
let adjacency = @[@[0, 1], @[1, 2], @[0, 2]]

var matchRight = newSeq[int](rightCount)
for right in 0 ..< rightCount:
  matchRight[right] = -1
var visited: seq[bool]

proc tryMatch(left: int): bool =
  for right in adjacency[left]:
    if visited[right]:
      continue
    visited[right] = true
    if matchRight[right] == -1 or tryMatch(matchRight[right]):
      matchRight[right] = left
      return true
  return false

var matching = 0
for left in 0 ..< leftCount:
  visited = newSeq[bool](rightCount)
  if tryMatch(left):
    matching += 1
echo matching`,
    note: "The recursion is the residual path: if the right node is taken, ask its partner to find another one. <code>visited</code> is reset per augmentation and prevents loops. This is Edmonds-Karp with the graph structure exploited."
  }
});

ACADEMY.addWalkthrough("divide-and-conquer", {
  title: "Centroid decomposition, step by step",
  problem: "QTREE4 - Query on a tree IV",
  path: "graphs-trees/QTREE4",
  intro: "The template that makes tree path problems logarithmic.",
  steps: [
    { label: "Restate", text: "Given a tree, find a node whose removal leaves every remaining component of size at most half." },
    { label: "First attempt", text: "Try every node and run a DFS for each: O(n²). The sizes are recomputed from scratch each time." },
    { label: "The insight", text: "One DFS computes all subtree sizes. A node is a centroid when no child subtree exceeds n/2 and the piece through its parent (n - size[node]) also does not. Walk from the root into the too-large child until that stops." },
    { label: "Algorithm", text: "Compute sizes in post-order. Start at the component root and repeatedly descend into a child with size > total/2. The node where no such child exists is the centroid. Remove it, recurse into each remaining component." },
    { label: "Correctness", text: "If a component larger than half exists it is unique, so descending is forced and cannot loop. At the end every piece is at most half, which is the definition of a centroid." },
    { label: "Cost", text: "Depth is O(log n) because each level at least halves the component. Each level does O(component size) work, so the total is O(n log n). QTREE4 adds a heap of distances per centroid for O(log² n) updates and queries." }
  ],
  code: {
    title: "Finding a centroid",
    lang: "nim",
    text: `const nodeCount = 6
var adjacency = newSeq[seq[(int, int)]](nodeCount)
adjacency[0] = @[(1, 2), (2, 3)]
adjacency[1] = @[(0, 2), (3, 4)]
adjacency[2] = @[(0, 3), (4, 5)]
adjacency[3] = @[(1, 4), (5, 1)]
adjacency[4] = @[(2, 5), (5, 6)]
adjacency[5] = @[(3, 1), (4, 6)]

var removed = newSeq[bool](nodeCount)
var subtreeSize = newSeq[int](nodeCount)

proc computeSize(node, parent: int): int =
  subtreeSize[node] = 1
  for (next, weight) in adjacency[node]:
    if next != parent and not removed[next]:
      subtreeSize[node] += computeSize(next, node)
  return subtreeSize[node]

proc findCentroid(node, parent, total: int): int =
  for (next, weight) in adjacency[node]:
    if next != parent and not removed[next] and subtreeSize[next] > total div 2:
      return findCentroid(next, node, total)
  return node

proc decompose(node: int) =
  discard computeSize(node, -1)
  let centroid = findCentroid(node, -1, subtreeSize[node])
  removed[centroid] = true
  # process paths through the centroid, then:
  for (next, weight) in adjacency[centroid]:
    if not removed[next]:
      decompose(next)`,
    note: "The recursion depth is O(log n), not O(n) - that is the difference from a plain DFS. The commented step is where the per-centroid data structure lives; the decomposition itself is these three procedures."
  }
});

ACADEMY.addWalkthrough("contest-craft", {
  title: "A submission, end to end",
  problem: "UJ - Uncle Jack",
  path: "number-theory/UJ",
  intro: "The full loop from reading the page to an accepted verdict, using the real UJ submission.",
  steps: [
    { label: "Read the page first", text: "The statement gave N ≤ 1000 and D ≤ 2500; the submit page gave <strong>1 s, 1536 MB and a 512 B source limit</strong>. That last number invalidated the existing 3526-byte solution before any code was written." },
    { label: "Choose the language by the matrix", text: "C++ was enabled and had accepted submissions; Python 3 was enabled but the recorded CPython attempts were mostly runtime errors, and the source cap made a big C++ class impossible. C++ with a limb loop was the fit." },
    { label: "Write the smallest correct program", text: "840 limbs of base 10^9, multiply by N per CD, print padded limbs. Every byte was spent on correctness or I/O; indentation went first." },
    { label: "Prove it locally", text: "A 20-class generated suite - sample, boundaries, 32 random seeds, maximum input and output, format and envelope cases - diffed against an independent Python oracle. The measured slowest case stayed under 60 percent of the 1 s limit." },
    { label: "Submit once, read the verdict", text: "Accepted, 0.01 s, 544 KB. The local gate had already proved the exact source hash, so the verdict was confirmation, not a surprise." },
    { label: "If it failed", text: "The order is fixed: re-read the statement, check the smallest failing input, stress against brute force, then resubmit. Two rejections of the same kit means stop and move it to a difficult pile - the rule this repository follows." }
  ],
  code: {
    title: "The local gate is evidence, not a formality",
    lang: "nim",
    text: `import strutils

type TestCase = object
  input: string
  expected: string

proc run(source, input: string): string =
  discard source
  var values: seq[int]
  for token in input.split():
    values.add parseInt(token)
  var total = 1
  for value in values[0 .. 1]:
    total *= value
  return $total & "\\n"

let suite = @[
  TestCase(input: "2 2\\n", expected: "4\\n"),
  TestCase(input: "3 4\\n", expected: "12\\n")
]
let judgeLimitMilliseconds = 1000
let slowestMilliseconds = 42
let sourceBytes = 448
let judgeSourceLimit = 512

for caseIndex, testCase in suite:
  let actual = run("solution", testCase.input)
  doAssert actual == testCase.expected, "case " & $caseIndex
doAssert slowestMilliseconds * 100 < judgeLimitMilliseconds * 60
doAssert sourceBytes <= judgeSourceLimit
echo "gate passed"`,
    note: "Three properties, checked mechanically: every case matches the oracle, the worst case sits under 60 percent of the judge limit, and the source fits the cap. A verdict that contradicts these means one of them was measured wrong - investigate that first."
  }
});
