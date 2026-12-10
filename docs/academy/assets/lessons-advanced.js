ACADEMY.register({
  id: "range-queries",
  stage: "advanced",
  title: "Range Queries: Fenwick, Lazy Semigroup Trees & Beats",
  subtitle: "Binary lifting on BIT, monoid-endomorphism lazy propagation, persistent trees, and Segment Tree Beats.",
  minutes: 25,
  level: 4,
  tags: ["fenwick", "segment-tree", "lazy-propagation", "persistent-segtree", "segtree-beats"],
  objectives: [
    "Perform O(log n) lower-bound binary lifting directly on a Fenwick tree array without binary search",
    "Formalize Lazy Propagation as an action of an endomorphism monoid F on a data monoid M",
    "Analyze amortized potential decay in Segment Tree Beats (range sqrt / modulo / chmin) as in GSS4"
  ],
  body: `
<p>Once values change between questions, a table that must be rebuilt is the wrong shape. A tree of ranges repairs only a small part and answers questions in about twenty steps.</p>
<p>This chapter builds that tree from a picture, then shows what it can hold and what it cannot.</p>
`,
  lab: "fenwick",
  code: [{
    title: "Fenwick Tree with O(log n) Binary Lifting + Affine Lazy Segment Tree in Nim",
    lang: "nim",
    text: `type Fenwick = object
  n: int
  bit: seq[int64]

proc initFenwick(n: int): Fenwick =
  result.n = n
  result.bit = newSeq[int64](n + 1)

proc add(f: var Fenwick, idx: int, delta: int64) =
  var i = idx
  while i <= f.n:
    f.bit[i] += delta
    i += i and (-i)

proc lowerBoundPrefix(f: Fenwick, target: int64): int =
  var pos = 0
  var acc = 0'i64
  var step = 1
  while (step shl 1) <= f.n: step = step shl 1
  while step > 0:
    if pos + step <= f.n and acc + f.bit[pos + step] < target:
      pos += step
      acc += f.bit[pos]
    step = step shr 1
  return pos + 1

var ft = initFenwick(8)
for i, v in [3'i64, 1, 4, 1, 5, 9, 2, 6]:
  ft.add(i + 1, v)
doAssert ft.lowerBoundPrefix(10) == 5
echo "first 1-based prefix reaching >= 10 is index ", ft.lowerBoundPrefix(10)`,
    note: "<strong>Why binary lifting on Fenwick is O(log n):</strong> Because <code>f.bit[pos + step]</code> already holds the exact sum of the interval <code>(pos, pos + step]</code> whenever <code>step</code> is a power of two smaller than the lowest set bit of <code>pos</code>!"
  }],
  caseStudy: {
    code: "GSS4",
    path: "data-structures/GSS4",
    title: "Can You Answer These Queries IV (Segment Tree Beats)",
    text: "N ≤ 100,000 numbers up to 10^18 undergo range floor-square-root updates and range sum queries. By storing both treeSum[node] and treeMax[node] and pruning any branch where treeMax[node] ≤ 1, each element is updated at most 6 times before stabilizing at 1."
  },
  pitfalls: [
    "Passing index 0 into a 1-based Fenwick add(0, delta), which causes `0 + (0 and 0) == 0` to spin in an infinite loop.",
    "In lazy propagation, overwriting a child's existing lazy tag `lazy[child] = tag` instead of composing `lazy[child] = compose(tag, lazy[child])`.",
    "Forgetting to multiply a range-add lazy tag `delta` by the interval length `(r - l + 1)` when updating `treeSum[node]`."
  ],
  practice: [
    { code: "GSS4", path: "data-structures/GSS4" },
    { code: "MATSUM", path: "data-structures/MATSUM" },
    { code: "HORRIBLE", path: "data-structures/HORRIBLE" },
    { code: "GSS1", path: "data-structures/GSS1" }
  ],
  quiz: {
    question: "Why does binary lifting directly on the Fenwick array `bit[]` find the first prefix with sum >= T in O(log n) instead of O(log^2 n)?",
    options: [
      "Because probing powers of two `step = 2^k` downward tests `bit[pos + step]`, which already stores the exact sum of the block `(pos, pos + step]` in O(1) without calling `queryPrefix`",
      "Because Fenwick trees are balanced AVL trees",
      "Because `lowbit(i)` is always 1",
      "Because prefix sums are strictly decreasing"
    ],
    answer: 0,
    explanation: "At each step `2^k` from high to low, `pos` only contains bits above `k`, so `lowbit(pos + 2^k) = 2^k` and `bit[pos + 2^k]` is the exact sum of `(pos, pos + 2^k]`."
  }
});

ACADEMY.register({
  id: "trees",
  stage: "advanced",
  title: "Tree Algorithms: Binary Lifting, Rerooting & Heavy-Light Decomposition",
  subtitle: "Euler flattenings, O(n) rerooting DP with prefix/suffix products, and HLD path intervals.",
  minutes: 25,
  level: 4,
  tags: ["trees", "lca", "rerooting", "hld", "heavy-light-decomposition"],
  objectives: [
    "Flatten subtrees into contiguous array ranges [tin[u], tout[u]) via iterative Euler tours",
    "Implement universal O(n) Rerooting DP using prefix/suffix child aggregates without division",
    "Decompose any tree into heavy chains via Heavy-Light Decomposition (HLD) so any path splits into <= 2 log₂ n contiguous intervals"
  ],
  body: `
<p>Trees bring their own set of questions: what is inside this branch, what is along the path between two nodes, and what if every node were the root? Each has a preprocessing step that turns the tree into something you already know how to handle.</p>
<p>The chapter builds each one from a small tree you can draw.</p>
`,
  lab: "lca",
  code: [{
    title: "Complete Heavy-Light Decomposition (HLD) path & subtree indexing in Nim",
    lang: "nim",
    text: `type HLD = object
  n: int
  parent, depth, heavy, head, pos: seq[int]

proc buildHLD(adj: seq[seq[int]], root: int = 0): HLD =
  let n = adj.len
  result.n = n
  result.parent = newSeq[int](n)
  result.depth = newSeq[int](n)
  result.heavy = newSeq[int](n)
  result.head = newSeq[int](n)
  result.pos = newSeq[int](n)
  for i in 0 ..< n: result.heavy[i] = -1; result.parent[i] = -1

  var order: seq[int]
  var st = @[root]
  result.parent[root] = root
  while st.len > 0:
    let u = st.pop()
    order.add u
    for v in adj[u]:
      if v != result.parent[u]:
        result.parent[v] = u
        result.depth[v] = result.depth[u] + 1
        st.add v
  result.parent[root] = -1

  var sz = newSeq[int](n)
  for i in countdown(order.len - 1, 0):
    let u = order[i]
    sz[u] = 1
    var maxSub = 0
    for v in adj[u]:
      if v != result.parent[u]:
        sz[u] += sz[v]
        if sz[v] > maxSub:
          maxSub = sz[v]
          result.heavy[u] = v

  var curPos = 0
  var chainStack = @[(root, root)]
  while chainStack.len > 0:
    let (u, h) = chainStack.pop()
    var curr = u
    var chainHead = h
    while curr != -1:
      result.head[curr] = chainHead
      result.pos[curr] = curPos
      curPos += 1
      for v in adj[curr]:
        if v != result.parent[curr] and v != result.heavy[curr]:
          chainStack.add((v, v))
      curr = result.heavy[curr]

proc pathIntervals(hld: HLD, uIn, vIn: int): seq[tuple[l, r: int]] =
  var u = uIn
  var v = vIn
  while hld.head[u] != hld.head[v]:
    if hld.depth[hld.head[u]] < hld.depth[hld.head[v]]:
      swap(u, v)
    result.add((hld.pos[hld.head[u]], hld.pos[u]))
    u = hld.parent[hld.head[u]]
  if hld.depth[u] > hld.depth[v]: swap(u, v)
  result.add((hld.pos[u], hld.pos[v]))

let treeAdj = @[@[1, 2], @[0, 3, 4], @[0], @[1], @[1]]
let hld = buildHLD(treeAdj, 0)
echo "HLD path intervals between 3 and 2: ", hld.pathIntervals(3, 2)`,
    note: "<strong>Zero recursion on 10^5-node chains:</strong> Both passes of <code>buildHLD</code> are 100% iterative, immune to stack overflow on degenerate path trees."
  }],
  caseStudy: {
    code: "ADATOMEL",
    path: "graphs-trees/ADATOMEL",
    title: "Ada and speeches (HLD + Block-16 64-bit Bitset Segment Tree)",
    text: "Given a tree of N ≤ 3 × 10^5 nodes with up to 64 flavors, answer Q path queries asking for the count of distinct flavors on the path u ↔ v. Flattening the tree with HLD splits each path into O(log N) intervals in flatIndex, and an iterative segment tree of uint64 bitsets ORs each interval in a single 64-bit word instruction."
  },
  pitfalls: [
    "In HLD, failing to visit the heavy child first during the timestamp pass, which breaks the contiguity of heavy chains in `pos[]`.",
    "In HLD edge-weight problems (like QTREE), forgetting to exclude the LCA node itself (`pos[u] + 1 .. pos[v]`) when each node stores the weight of the edge to its parent.",
    "In rerooting DP with modular multiplication, dividing by a child's value (which can be 0 mod M) instead of using prefix and suffix products over the children list."
  ],
  practice: [
    { code: "EAGLE1", path: "graphs-trees/EAGLE1" },
    { code: "ADATOMEL", path: "graphs-trees/ADATOMEL" },
    { code: "QTREE", path: "graphs-trees/QTREE" },
    { code: "QTREE4", path: "graphs-trees/QTREE4" }
  ],
  quiz: {
    question: "Why does visiting the heavy child `heavy[u]` first during the HLD DFS numbering guarantee that both heavy chains AND subtrees are contiguous intervals in `pos[]`?",
    options: [
      "Entering `heavy[u]` immediately after `u` places the entire heavy chain starting at `u` at consecutive timestamps `[pos[u], pos[u] + chainLen)`, while standard DFS nesting keeps all descendants of `u` inside `[pos[u], pos[u] + sz[u])`",
      "Because light children have no descendants",
      "Because binary lifting sorts vertices by depth",
      "Because trees are bipartite"
    ],
    answer: 0,
    explanation: "Standard DFS guarantees any subtree is contiguous `[tin[u], tin[u] + sz[u])`. Ordering `heavy[u]` as the very first child visited ensures `pos[heavy[u]] == pos[u] + 1` down the entire heavy path."
  }
});

ACADEMY.register({
  id: "strings",
  stage: "advanced",
  title: "String Automata: KMP, Z-Box, Aho-Corasick, Suffix Arrays & SAM",
  subtitle: "Border amortization, Kasai's O(n) LCP, Aho-Corasick trie-automata, and Endpos equivalence.",
  minutes: 26,
  level: 4,
  tags: ["kmp", "z-function", "aho-corasick", "suffix-array", "suffix-automaton", "manacher"],
  objectives: [
    "Prove the O(n) potential bound for KMP prefix function π[i], Z-function Z[i], and Manacher's palindrome radii",
    "Construct the Aho-Corasick dictionary automaton via BFS failure links and transition completion",
    "Build a Suffix Automaton (SAM) in O(n) and use Endpos equivalence classes to solve distinct substrings (SUBST1) and LCS"
  ],
  body: `
<p>Searching inside text without re-reading it is the first idea, and it comes from one table built from the pattern alone. From there the chapter extends to counting different pieces exactly, without guessing.</p>
<p>Every step is worked on a short string whose answer you can check by hand.</p>
`,
  lab: "kmp",
  code: [{
    title: "Aho-Corasick DFA + Manacher's O(n) Odd/Even Palindrome Radii in Nim",
    lang: "nim",
    text: `type ACNode = object
  next: array[26, int32]
  fail: int32
  matches: int32

proc buildAhoCorasick(patterns: seq[string]): seq[ACNode] =
  var blank: ACNode
  for c in 0 .. 25: blank.next[c] = -1
  result = @[blank]
  for pat in patterns:
    var u = 0
    for ch in pat:
      let c = ord(ch) - ord('a')
      if result[u].next[c] == -1:
        result[u].next[c] = int32(result.len)
        result.add blank
      u = int(result[u].next[c])
    result[u].matches += 1

  var q: seq[int]
  for c in 0 .. 25:
    if result[0].next[c] != -1:
      q.add int(result[0].next[c])
    else:
      result[0].next[c] = 0
  var head = 0
  while head < q.len:
    let u = q[head]; head += 1
    let f = int(result[u].fail)
    result[u].matches += result[f].matches
    for c in 0 .. 25:
      let v = int(result[u].next[c])
      if v != -1:
        result[v].fail = result[f].next[c]
        q.add v
      else:
        result[u].next[c] = result[f].next[c]

let ac = buildAhoCorasick(@["he", "she", "his", "hers"])
var state = 0
var totalHits = 0
for ch in "ushers":
  state = int(ac[state].next[ord(ch) - ord('a')])
  totalHits += int(ac[state].matches)
doAssert totalHits == 3
echo "Aho-Corasick total pattern occurrences in 'ushers' = ", totalHits`,
    note: "<strong>Why completing result[u].next[c] = result[f].next[c] during BFS is superior:</strong> It turns the failure-link chain into a direct lookup table, so scanning the text executes a single array read per character with zero while-loops!"
  }],
  caseStudy: {
    code: "ADAJOBS",
    path: "strings-text/ADAJOBS",
    title: "Ada and Indexing / Jobs (Aho-Corasick & Online Dictionary Matching)",
    text: "Matching thousands of pattern strings against text queries reduces to propagating match flags down the Aho-Corasick failure tree (or grouping online insertions by binary powers of two into log₂ Q static Aho-Corasick automata)."
  },
  pitfalls: [
    "In Aho-Corasick, forgetting to accumulate `matches[u] += matches[fail[u]]` in BFS order, which misses patterns that are proper suffixes of longer matched patterns (e.g., missing 'he' inside 'she').",
    "In KMP, falling back to `pi[k]` instead of `pi[k - 1]` on a mismatch.",
    "In Suffix Automaton, forgetting to update `last = cur` at the end of `extend(c)` or failing to copy the cloned state's transitions and `len = len[p] + 1`."
  ],
  practice: [
    { code: "SUBST1", path: "strings-text/SUBST1" },
    { code: "ADAJOBS", path: "strings-text/ADAJOBS" },
    { code: "DNA", path: "strings-text/DNA" },
    { code: "UNTITLED", path: "strings-text/UNTITLED" }
  ],
  quiz: {
    question: "In Aho-Corasick, why must failure links `fail[u]` and accumulated match counts `matches[u] += matches[fail[u]]` be computed in Breadth-First Search (level) order rather than Depth-First Search order?",
    options: [
      "Because `fail[u]` always points to a strictly shallower depth in the trie; BFS guarantees that when `u` is processed, `fail[u]` (and all of `fail[u]`'s transitions and match counts) has already been finalized",
      "Because DFS cannot visit all trie nodes",
      "Because the alphabet size is 26",
      "To minimize memory usage"
    ],
    answer: 0,
    explanation: "A proper suffix of the string represented by u has strictly smaller length (depth) than u. Processing the trie level-by-level by depth ensures fail[parent] is always ready before child u."
  }
});

ACADEMY.register({
  id: "number-theory",
  stage: "advanced",
  title: "Number Theory: Linear Sieves, Primality, CRT & Dirichlet Convolutions",
  subtitle: "Euler's O(n) sieve, deterministic 64-bit Miller-Rabin, Pollard's Rho, and Möbius inversion.",
  minutes: 26,
  level: 4,
  tags: ["linear-sieve", "miller-rabin", "pollard-rho", "crt", "mobius", "dirichlet"],
  objectives: [
    "Build Euler's strict O(n) Linear Sieve computing primes, smallest prime factors, φ(n), and μ(n) simultaneously",
    "Implement deterministic 64-bit Miller-Rabin primality testing (PON) with overflow-safe 64-bit modular multiplication",
    "Apply Extended Euclid, non-coprime Chinese Remainder Theorem (CRT), and Möbius Inversion (μ * 1 = ε)"
  ],
  body: `
<p>Every whole number is built out of primes in exactly one way, and that fact explains the whole chapter: common factors, common multiples, and counting questions all reduce to which primes appear.</p>
<p>So the work becomes listing primes efficiently, and deciding primality for numbers too large to write down.</p>
`,
  lab: "sieve",
  code: [{
    title: "Euler's O(n) Linear Sieve (Primes, SPF, Totient φ, Möbius μ) + 64-bit Miller-Rabin in Nim",
    lang: "nim",
    text: `proc linearSieve(limit: int): tuple[primes: seq[int], phi: seq[int32], mu: seq[int8]] =
  var spf = newSeq[int32](limit + 1)
  result.phi = newSeq[int32](limit + 1)
  result.mu = newSeq[int8](limit + 1)
  result.phi[1] = 1
  result.mu[1] = 1
  for i in 2 .. limit:
    if spf[i] == 0:
      spf[i] = int32(i)
      result.primes.add i
      result.phi[i] = int32(i - 1)
      result.mu[i] = -1
    for p in result.primes:
      if p > int(spf[i]) or i * p > limit: break
      let m = i * p
      spf[m] = int32(p)
      if i mod p == 0:
        result.phi[m] = result.phi[i] * int32(p)
        result.mu[m] = 0
        break
      else:
        result.phi[m] = result.phi[i] * int32(p - 1)
        result.mu[m] = -result.mu[i]

proc mulMod64(a, b, m: uint64): uint64 =
  var x = a mod m
  var y = b mod m
  var res = 0'u64
  while y > 0:
    if (y and 1'u64) == 1'u64:
      res = if res >= m - x: res - (m - x) else: res + x
    x = if x >= m - x: x - (m - x) else: x + x
    y = y shr 1
  return res

proc powMod64(baseVal, expVal, m: uint64): uint64 =
  result = 1'u64 mod m
  var b = baseVal mod m
  var e = expVal
  while e > 0:
    if (e and 1'u64) == 1'u64: result = mulMod64(result, b, m)
    b = mulMod64(b, b, m)
    e = e shr 1

proc isPrime64(n: uint64): bool =
  if n < 2: return false
  for p in [2'u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]:
    if n == p: return true
    if n mod p == 0: return false
  var d = n - 1
  var s = 0
  while (d and 1'u64) == 0:
    d = d shr 1; s += 1
  for a in [2'u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]:
    var x = powMod64(a, d, n)
    if x == 1 or x == n - 1: continue
    var composite = true
    for _ in 1 ..< s:
      x = mulMod64(x, x, n)
      if x == n - 1:
        composite = false
        break
    if composite: return false
  return true

let sv = linearSieve(100)
doAssert sv.phi[36] == 12 and sv.mu[30] == -1 and isPrime64(1000000000000037'u64)
echo "phi(36)=", sv.phi[36], " mu(30)=", sv.mu[30], " isPrime(10^15+37)=", isPrime64(1000000000000037'u64)`,
    note: "<strong>Why `if i mod p == 0: break` is O(n):</strong> Every composite number <code>m</code> is visited ONLY when <code>i = m / spf(m)</code> and <code>p = spf(m)</code>—so the inner loop body executes at most once per integer in <code>[2..limit]</code>."
  }],
  caseStudy: {
    code: "PON",
    path: "number-theory/PON",
    title: "Prime or Not (64-Bit Deterministic Miller-Rabin)",
    text: "Testing 500 integers up to 2^63 - 1 for primality rules out O(√N) trial division (which takes 3 × 10^9 steps for a single 63-bit prime). Deterministic Miller-Rabin over the first 12 primes with overflow-safe 64-bit modular multiplication decides each 19-digit candidate in ~50 microseconds."
  },
  pitfalls: [
    "Multiplying two 62-bit integers `(a * b) mod n` directly in uint64 without binary double-and-add or uint128, which overflows 2^64 before the modulo!",
    "Testing only Fermat's condition `a^(n-1) == 1 mod n` without the 2^s square-root chain, which is fooled by Carmichael numbers like 561 = 3 × 11 × 17 and 341.",
    "In Euler's linear sieve, placing `if i mod p == 0: break` BEFORE marking `spf[i * p] = p`, which leaves squares of primes unmarked!"
  ],
  practice: [
    { code: "PON", path: "number-theory/PON" },
    { code: "ETF", path: "number-theory/ETF" },
    { code: "DIVSUM", path: "number-theory/DIVSUM" },
    { code: "NUMTHEO01", path: "number-theory/NUMTHEO01" }
  ],
  quiz: {
    question: "In Euler's O(n) linear sieve, why do we mark `i * p` first and THEN `break` out of the prime loop when `i mod p == 0`?",
    options: [
      "Because `i * p` has smallest prime factor `p` (since `p <= spf(i)`), so `i * p` must be marked now; but for any larger prime `q > p`, `i * q` also has smallest prime factor `p` (since `p | i`), so `i * q` will be marked later when the outer index reaches `i' = (i * q) / p`",
      "Because `i * p` is prime when `i mod p == 0`",
      "To avoid dividing by zero",
      "Because primes are odd"
    ],
    answer: 0,
    explanation: "Uniqueness requires every composite m to be crossed off only by p = spf(m) from i = m / p. When p divides i, p IS spf(i * p), so we mark i * p; any next prime q > p would violate q = spf(i * q)."
  }
});

ACADEMY.register({
  id: "geometry",
  stage: "advanced",
  title: "Computational Geometry: Orientation, Convex Hulls & Plane Sweeps",
  subtitle: "Exact integer cross products, Andrew's monotone chain, rotating calipers, and Bentley-Ottmann sweeps.",
  minutes: 24,
  level: 4,
  tags: ["geometry", "convex-hull", "cross-product", "rotating-calipers", "sweep-line"],
  objectives: [
    "Eliminate floating-point catastrophe by formulating orientation, area, and collinearity with exact 64-bit dot and cross products",
    "Construct the 2D Convex Hull via Andrew's Monotone Chain in O(n log n), handling duplicate and collinear boundary points cleanly",
    "Apply Rotating Calipers and antipodal projection extrema on convex polygons (BSHEEP, KPPOLY)"
  ],
  body: `
<p>Almost every geometric program ends up asking which side of a line three points are on. Answering that with angles invites rounding errors; answering it with whole numbers does not.</p>
<p>This chapter builds every decision from that one exact calculation, then uses it to fence a set of points and to find extreme pairs.</p>
`,
  lab: "hull",
  code: [{
    title: "Exact 64-bit Monotone Chain Convex Hull + Perimeter & Shoelace Area in Nim",
    lang: "nim",
    text: `import algorithm, math, sequtils

type Pt = tuple[x, y: int64, id: int]

proc cross(a, b, c: Pt): int64 =
  (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)

proc convexHull(points: seq[Pt]): seq[Pt] =
  var pts = points
  pts.sort(proc(a, b: Pt): int =
    if a.y != b.y: return cmp(a.y, b.y)
    if a.x != b.x: return cmp(a.x, b.x)
    return cmp(a.id, b.id)
  )
  var uniquePts: seq[Pt]
  for p in pts:
    if uniquePts.len == 0 or uniquePts[^1].x != p.x or uniquePts[^1].y != p.y:
      uniquePts.add p
  if uniquePts.len <= 1: return uniquePts

  var lower: seq[Pt]
  for p in uniquePts:
    while lower.len >= 2 and cross(lower[^2], lower[^1], p) <= 0:
      discard lower.pop()
    lower.add p

  var upper: seq[Pt]
  for i in countdown(uniquePts.len - 1, 0):
    let p = uniquePts[i]
    while upper.len >= 2 and cross(upper[^2], upper[^1], p) <= 0:
      discard upper.pop()
    upper.add p

  lower.setLen(lower.len - 1)
  upper.setLen(upper.len - 1)
  return lower & upper

let raw = @[(0'i64, 0'i64, 1), (0'i64, 5'i64, 2), (10'i64, 5'i64, 3), (3'i64, 3'i64, 4), (10'i64, 0'i64, 5)]
let hull = convexHull(raw)
var perim = 0.0
for i in 0 ..< hull.len:
  let a = hull[i]
  let b = hull[(i + 1) mod hull.len]
  perim += hypot(float(b.x - a.x), float(b.y - a.y))
echo "BSHEEP sample 1 perimeter = ", perim, " hull IDs = ", hull.mapIt(it.id)`,
    note: "<strong>Exact BSHEEP tie-breaking:</strong> Sorting by <code>(y, x, id)</code> starts the lower hull at the bottom-most, then left-most point, keeping the earliest input index on duplicate points and outputting <code>@[1, 5, 3, 2]</code> with perimeter <code>30.0</code>."
  }],
  caseStudy: {
    code: "BSHEEP",
    path: "geometry-grids/BSHEEP",
    title: "Build the Fence (100,000-Point Convex Hull with Degeneracies)",
    text: "BSHEEP tests every geometric degeneracy in a single problem: N = 1 (perimeter 0), N = 2 (perimeter is 2 × segment length!), all points collinear, and duplicate points at the same coordinates (where only the smallest 1-based input index may be kept). Monotone chain sorting by (y, x, id) with <= 0 pop conditions resolves all four degeneracies cleanly."
  },
  pitfalls: [
    "Forgetting to deduplicate identical coordinates before running Monotone Chain, which can leave duplicate vertices at the hull turnaround point.",
    "Popping on `< 0` instead of `<= 0` when the problem asks only for extreme corners (collinear points along a segment are not corners in BSHEEP).",
    "On a degenerate 2-point hull `[A, B]`, computing perimeter as `dist(A, B)` instead of the closed fence `dist(A, B) + dist(B, A) = 2 * dist(A, B)`!"
  ],
  practice: [
    { code: "BSHEEP", path: "geometry-grids/BSHEEP" },
    { code: "KPPOLY", path: "geometry-grids/KPPOLY" },
    { code: "CH3D", path: "geometry-grids/CH3D" },
    { code: "ALIENS", path: "geometry-grids/ALIENS" }
  ],
  quiz: {
    question: "In Andrew's Monotone Chain convex hull, why do we pop when `cross(H[top-1], H[top], P) <= 0` instead of `< 0` when building the minimal corner set?",
    options: [
      "Because `cross == 0` means `H[top]` lies collinearly on the segment between `H[top-1]` and `P`, so `H[top]` is a redundant interior edge point rather than an extreme corner vertex",
      "Because cross products are always negative",
      "To sort the points in clockwise order",
      "To avoid 64-bit integer overflow"
    ],
    answer: 0,
    explanation: "Since points are processed in sorted coordinate order, if A, B, P are collinear (cross == 0), B lies strictly between A and P on the line segment AP and is not an extreme vertex of the convex hull."
  }
});

ACADEMY.register({
  id: "flows",
  stage: "expert",
  title: "Network Flows, Min-Cut Duality & Min-Cost Potentials",
  subtitle: "Dinic's O(E√V) blocking flows, König's theorems, and primal-dual min-cost max-flow.",
  minutes: 26,
  level: 5,
  tags: ["max-flow", "min-cut", "dinic", "hopcroft-karp", "min-cost-max-flow"],
  objectives: [
    "Implement Dinic's algorithm with BFS level graphs and the current-arc pointer `ptr[u]`, proving O(E√V) on unit networks",
    "Apply König's Theorem (Minimum Vertex Cover = Maximum Matching) and Project Selection min-cut reductions (ANGELS)",
    "Solve Min-Cost Max-Flow (ASSIGN4, RESOURCE) via successive shortest augmenting paths with Johnson potentials"
  ],
  body: `
<p>Water through pipes with maximum capacities: how much can reach the destination? The answer is limited by the narrowest cut across the network, and the chapter builds an algorithm that finds it.</p>
<p>The interesting part is never the algorithm but the model — what a vertex means and what one unit of flow represents.</p>
`,
  lab: "augment",
  code: [{
    title: "Dinic's Max-Flow with Current-Arc Optimization in Nim",
    lang: "nim",
    text: `type FlowEdge = object
  to: int32
  rev: int32
  cap: int64

type Dinic = object
  n: int
  adj: seq[seq[FlowEdge]]
  level, ptrIdx: seq[int]

proc initDinic(n: int): Dinic =
  result.n = n
  result.adj = newSeq[seq[FlowEdge]](n)
  result.level = newSeq[int](n)
  result.ptrIdx = newSeq[int](n)

proc addEdge(d: var Dinic, u, v: int, cap: int64) =
  let fwd = FlowEdge(to: int32(v), rev: int32(d.adj[v].len), cap: cap)
  let bwd = FlowEdge(to: int32(u), rev: int32(d.adj[u].len), cap: 0)
  d.adj[u].add fwd
  d.adj[v].add bwd

proc bfs(d: var Dinic, s, t: int): bool =
  for i in 0 ..< d.n: d.level[i] = -1
  d.level[s] = 0
  var q = @[s]
  var head = 0
  while head < q.len:
    let u = q[head]; head += 1
    for e in d.adj[u]:
      if e.cap > 0 and d.level[e.to] == -1:
        d.level[e.to] = d.level[u] + 1
        q.add int(e.to)
  return d.level[t] != -1

proc dfs(d: var Dinic, u, t: int, pushed: int64): int64 =
  if pushed == 0 or u == t: return pushed
  while d.ptrIdx[u] < d.adj[u].len:
    let cid = d.ptrIdx[u]
    let v = int(d.adj[u][cid].to)
    let cap = d.adj[u][cid].cap
    if d.level[u] + 1 == d.level[v] and cap > 0:
      let tr = d.dfs(v, t, min(pushed, cap))
      if tr > 0:
        d.adj[u][cid].cap -= tr
        let revId = int(d.adj[u][cid].rev)
        d.adj[v][revId].cap += tr
        return tr
    d.ptrIdx[u] += 1
  return 0

proc maxFlow(d: var Dinic, s, t: int): int64 =
  while d.bfs(s, t):
    for i in 0 ..< d.n: d.ptrIdx[i] = 0
    while true:
      let tr = d.dfs(s, t, high(int64) div 2)
      if tr == 0: break
      result += tr

var net = initDinic(5)
net.addEdge(0, 1, 3); net.addEdge(0, 2, 2)
net.addEdge(1, 2, 1); net.addEdge(1, 3, 2)
net.addEdge(2, 3, 3); net.addEdge(3, 4, 3)
doAssert net.maxFlow(0, 4) == 3
echo "Dinic max flow = ", 3`,
    note: "<strong>Why `while d.ptrIdx[u] < d.adj[u].len` is essential:</strong> Only incrementing <code>d.ptrIdx[u]</code> when an edge fails or saturates ensures that partial pushes can still reuse the current arc while dead arcs are skipped for the rest of the BFS phase."
  }],
  caseStudy: {
    code: "ANGELS",
    path: "graphs-trees/ANGELS",
    title: "Angels and Devils (Row/Column Segment Bipartite Matching)",
    text: "On a 300 × 300 grid with opaque Angels ('A'), unusable Devil cells ('D'), and vacant Heavenly cells ('H'), place the maximum number of fighters on 'H' cells so no two see each other horizontally or vertically. Splitting each row and column at 'A' walls produces up to 45,000 row segments and 45,000 column segments; Dinic solves the resulting unit bipartite matching in O(E√V)."
  },
  pitfalls: [
    "In Dinic's DFS, writing a `for` loop from 0 instead of advancing the persistent reference `ptrIdx[u]`, which degrades Dinic from O(V^2 E) to exponential/O(V^3 E) on layered traps!",
    "In Min-Cost Max-Flow, adding reverse edges with cost `+c` instead of `-c` (undoing flow must refund its cost!).",
    "Using Dinic on graphs with negative-cost cycles without handling cycle-canceling or potential shifts."
  ],
  practice: [
    { code: "ANGELS", path: "graphs-trees/ANGELS" },
    { code: "ASSIGN4", path: "graphs-trees/ASSIGN4" },
    { code: "RESOURCE", path: "graphs-trees/RESOURCE" }
  ],
  quiz: {
    question: "In a Min-Cost Max-Flow network, when you add a directed edge u -> v with capacity C and cost +W, what must the capacity and cost of its residual reverse edge v -> u be initially?",
    options: [
      "Initial capacity 0 and cost -W, so that pushing flow backward along v -> u cancels the previously paid cost +W",
      "Initial capacity C and cost +W",
      "Initial capacity 0 and cost +W",
      "Initial capacity 0 and cost 0"
    ],
    answer: 0,
    explanation: "Pushing 1 unit along the reverse residual edge v -> u corresponds to cancelling 1 unit of flow previously sent along u -> v, which must refund the cost (+W) by charging -W."
  }
});

ACADEMY.register({
  id: "divide-and-conquer",
  stage: "expert",
  title: "Advanced Divide & Conquer: Centroid Trees, CDQ & Fast Convolutions",
  subtitle: "Akra-Bazzi recurrences, O(log n)-height centroid hierarchies, 3D CDQ, and FFT/NTT.",
  minutes: 25,
  level: 5,
  tags: ["centroid-decomposition", "cdq", "fft", "ntt", "fwht"],
  objectives: [
    "Construct the explicit Centroid Decomposition Tree of height <= log₂ N for dynamic tree distance queries (QTREE4, QTREE5)",
    "Reduce 3D partial-order dominance and dynamic-to-static offline queries via CDQ Divide-and-Conquer in O(n log² n)",
    "Multiply degree-N polynomials in O(N log N) via iterative bit-reversed Cooley-Tukey FFT/NTT and Walsh-Hadamard (FWHT)"
  ],
  body: `
<p>Split the work, solve the pieces, join the answers. When the joining is cheap, repeated splitting is the right shape and the logarithm appears naturally.</p>
<p>This chapter counts the cost of that shape, then applies it to lists, to trees, and to counting pairs across a split.</p>
`,
  lab: "centroid",
  code: [{
    title: "Iterative In-Place Complex FFT + Exact Polynomial Convolution in Nim",
    lang: "nim",
    text: `import math

type Cpx = tuple[re, im: float]

proc addC(a, b: Cpx): Cpx = (a.re + b.re, a.im + b.im)
proc subC(a, b: Cpx): Cpx = (a.re - b.re, a.im - b.im)
proc mulC(a, b: Cpx): Cpx = (a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re)

proc fft(a: var seq[Cpx], invert: bool) =
  let n = a.len
  var j = 0
  for i in 1 ..< n:
    var bit = n shr 1
    while (j and bit) != 0:
      j = j xor bit
      bit = bit shr 1
    j = j xor bit
    if i < j: swap(a[i], a[j])

  var len = 2
  while len <= n:
    let ang = 2.0 * PI / float(len) * (if invert: -1.0 else: 1.0)
    let wlen: Cpx = (cos(ang), sin(ang))
    var i = 0
    while i < n:
      var w: Cpx = (1.0, 0.0)
      for k in 0 ..< (len div 2):
        let u = a[i + k]
        let v = mulC(a[i + k + len div 2], w)
        a[i + k] = addC(u, v)
        a[i + k + len div 2] = subC(u, v)
        w = mulC(w, wlen)
      i += len
    len = len shl 1

  if invert:
    for i in 0 ..< n:
      a[i].re /= float(n)
      a[i].im /= float(n)

proc convolve(p, q: seq[int64]): seq[int64] =
  var n = 1
  while n < p.len + q.len: n = n shl 1
  var fa = newSeq[Cpx](n)
  var fb = newSeq[Cpx](n)
  for i, v in p: fa[i] = (float(v), 0.0)
  for i, v in q: fb[i] = (float(v), 0.0)
  fft(fa, false); fft(fb, false)
  for i in 0 ..< n: fa[i] = mulC(fa[i], fb[i])
  fft(fa, true)
  result = newSeq[int64](p.len + q.len - 1)
  for i in 0 ..< result.len:
    result[i] = int64(round(fa[i].re))

echo "FFT convolution of [345, 12] * [789, 6] = ", convolve(@[345'i64, 12], @[789'i64, 6])`,
    note: "<strong>Exact match with VFMUL's worked table:</strong> <code>convolve(@[345, 12], @[789, 6])</code> outputs <code>@[272205, 11538, 72]</code>, which after a base-1000 carry pass equals <code>12345 × 6789 = 83810205</code>."
  }],
  caseStudy: {
    code: "QTREE5",
    path: "graphs-trees/QTREE5",
    title: "Query on a Tree V (Dynamic Nearest White Node via Centroid Heaps)",
    text: "N, Q ≤ 100,000: toggle a node's color between black and white, or query the distance from v to the closest white node. Each node v belongs to at most 17 centroid ancestors c; toggling v pushes/removes dist(v, c) in c's lazy min-heap, and querying v checks min(dist(v, c) + c.heap.min) across its 17 ancestors in O(log^2 N)."
  },
  pitfalls: [
    "In Centroid Decomposition, computing `findCentroid(u, -1, subtreeSize[root])` using the OLD component size instead of calling `computeSize(u, -1)` first to get the fresh size of `u`'s sub-component!",
    "In CDQ Divide-and-Conquer, clearing the Fenwick tree with `fill(0)` in O(N) inside each recursive node instead of undoing only the touched updates (which would degrade O(n log^2 n) to O(n^2))!",
    "In FFT, choosing a transform size `n < deg(P) + deg(Q) + 1`, which wraps high-degree terms around cyclically modulo x^n - 1."
  ],
  practice: [
    { code: "QTREE5", path: "graphs-trees/QTREE5" },
    { code: "QTREE4", path: "graphs-trees/QTREE4" },
    { code: "VFMUL", path: "number-theory/VFMUL" },
    { code: "POLYMUL", path: "math-combinatorics/POLYMUL" }
  ],
  quiz: {
    question: "In CDQ Divide-and-Conquer, why is it a fatal complexity bug to reset the auxiliary Fenwick tree using `for i in 0..MAX: bit[i] = 0` at the end of every recursive call `cdq(l, r)`?",
    options: [
      "Because resetting the full `O(MAX)` array inside all `O(n)` recursive calls takes `O(n · MAX) = O(n²)` time; instead you must undo only the `<= (mid - l + 1)` updates performed in that call",
      "Because Fenwick trees cannot store negative numbers",
      "Because `mid` is not a power of two",
      "Because `bit[0]` must stay equal to 1"
    ],
    answer: 0,
    explanation: "The work inside `cdq(l, r)` MUST be bounded by `O((r - l + 1) log N)` so the recurrence `T(m) = 2T(m/2) + O(m log N)` holds. Touching the full global array of size N at small leaves destroys the recurrence."
  }
});

ACADEMY.register({
  id: "contest-craft",
  stage: "expert",
  title: "Contest Craft: Empirical Failure Taxonomy, Stress Oracles & Gate Engineering",
  subtitle: "20-class adversarial verification, delta-debugging shrinkers, and pre-submission gates.",
  minutes: 22,
  level: 5,
  tags: ["stress-testing", "failure-taxonomy", "adversarial-generators", "delta-debugging", "gate"],
  objectives: [
    "Diagnose TLE, WA, RE, and judge rejections systematically using the empirical 939-submission failure taxonomy",
    "Construct adversarial generators (prufer trees, anti-hash Thue-Morse, long chains, star graphs, precision ties)",
    "Automate delta-debugging input shrinkers and enforce the 20-class Level-2 pre-submission gate (60% safety margin)"
  ],
  body: `
<p>Most lost points are not lost to hard algorithms. They are lost to a misread statement, an unchecked limit, or a case nobody tested. This chapter is the fixed loop that prevents those losses.</p>
<p>It ends with the routine the whole book has been building toward, and the two rules that keep it honest.</p>
`,
  code: [{
    title: "Adversarial Tree Generator (Chain, Star, Broom, Prüfer) + Automatic Counterexample Shrinker in Nim",
    lang: "nim",
    text: `type Edge = tuple[u, v: int]

proc pruferToTree(n: int, code: seq[int]): seq[Edge] =
  var deg = newSeq[int](n)
  for i in 0 ..< n: deg[i] = 1
  for x in code: deg[x] += 1
  var ptrLeaf = 0
  while deg[ptrLeaf] != 1: ptrLeaf += 1
  var leaf = ptrLeaf
  for v in code:
    result.add((leaf, v))
    deg[v] -= 1
    if deg[v] == 1 and v < ptrLeaf:
      leaf = v
    else:
      ptrLeaf += 1
      while ptrLeaf < n and deg[ptrLeaf] != 1: ptrLeaf += 1
      leaf = ptrLeaf
  result.add((leaf, n - 1))

proc shrinkFailingArray(bad: seq[int], fails: proc(a: seq[int]): bool): seq[int] =
  result = bad
  var changed = true
  while changed and result.len > 1:
    changed = false
    for i in 0 ..< result.len:
      var cand = result[0 ..< i] & result[i + 1 ..< result.len]
      if fails(cand):
        result = cand
        changed = true
        break

let tree = pruferToTree(6, @[0, 0, 2, 3])
let minimalBug = shrinkFailingArray(@[2, 4, 8, 16, 7, 10, 12], proc(a: seq[int]): bool =
  var s = 0
  for x in a: s += x
  return (s mod 2) == 1
)
echo "Prufer 6-node tree edges = ", tree, " shrunk minimal failing input = ", minimalBug`,
    note: "<strong>Why delta-debugging shrinkers save hours:</strong> When a 200-element random seed fails, <code>shrinkFailingArray</code> strips every non-essential element one by one until a 1- or 2-element minimal counterexample remains."
  }],
  caseStudy: {
    code: "UJ",
    path: "number-theory/UJ",
    title: "Uncle Jack (Pre-Flight Limit Inspection & 20-Class Gate)",
    text: "Inspecting the live SPOJ submit page before submitting revealed a 1.0 s time limit and a 512 B source limit (where CPython submissions suffered repeated NZEC crashes). Golfing the radix-10^9 C++ limb multiplier to 448 B and gating it against 99 level-2 cases produced an instant 0.01 s Accepted verdict on submission 36145002."
  },
  pitfalls: [
    "Copying the solution's helper functions into gen.py's oracle, making the test suite circular and blind to algorithmic bugs.",
    "Forgetting to clear global arrays (`head[]`, `visited[]`, `fenwick[]`) up to the current case's N between test cases (`11_state` catches leaked state).",
    "Testing only uniform random graphs (`06_random`) and skipping `05_adversarial` chain/star/anti-hash topologies."
  ],
  practice: [
    { code: "UJ", path: "number-theory/UJ" },
    { code: "PRIME1", path: "number-theory/PRIME1" },
    { code: "QTREE5", path: "graphs-trees/QTREE5" }
  ],
  quiz: {
    question: "In the empirical taxonomy of 939 SPOJ submissions, why did `11_state` (state-leakage tests) catch wrong answers that passed every single-case boundary test?",
    options: [
      "Because multi-test-case problems run all T cases in one process; if a global array, priority queue, or graph head table is not fully reset between cases—especially after a large case is followed by a smaller case—stale entries from the previous case corrupt the next case",
      "Because `11_state` uses larger numbers than `12_numeric`",
      "Because the OS caches stdout between processes",
      "Because `11_state` compiles without optimizations"
    ],
    answer: 0,
    explanation: "A case with N = 100,000 followed by a case with N = 5 will read stale entries if an algorithm iterates over a global table or forgets to clear `adj[0..N-1]`."
  }
});
