ACADEMY.addVariants("range-queries", [
  {
    key: "fenwick",
    name: "Fenwick tree (binary indexed tree)",
    tagline: "One array, two short loops: prefix sums with updates.",
    time: "O(log n) both operations",
    space: "O(n)",
    stable: null,
    idea: "<p>Each cell owns a block whose length is the lowest set bit of its index. Queries strip that bit, updates add it. Both visit about one cell per bit of the index.</p>",
    steps: [
      "Store 1-based; cell i covers the last lowbit(i) values.",
      "To query a prefix, subtract the lowest set bit repeatedly.",
      "To update, add the lowest set bit repeatedly."
    ],
    cost: "<p>About twenty steps for a million cells, with one array and no recursion. Only for operations that can be undone.</p>",
    bestWhen: "Point updates and prefix or range sums, with the smallest constant factor.",
    code: {
      title: "Update and prefix in one small array",
      lang: "nim",
      text: `var n = 8
var tree = newSeq[int](n + 1)

proc add(i: int, delta: int) =
  var p = i
  while p <= n:
    tree[p] += delta
    p += p and (-p)

proc prefix(i: int): int =
  var p = i
  while p > 0:
    result += tree[p]
    p -= p and (-p)

for i, v in [3, 1, 4, 1, 5, 9, 2, 6]:
  add(i + 1, v)
echo prefix(4), " ", prefix(8)`,
      note: "Prints 9 then 31."
    },
    anim: {
      kind: "array",
      title: "Which cells a prefix touches",
      frames: [
        { cells: [{ v: "3" }, { v: "4" }, { v: "4" }, { v: "9" }, { v: "5" }, { v: "14" }, { v: "2" }, { v: "8" }], pointers: { "query": 7 }, note: "A Fenwick tree over eight values. Querying the prefix of length 7 touches the cells shown next." },
        { cells: [{ v: "3" }, { v: "4" }, { v: "4" }, { v: "9" }, { v: "5" }, { v: "14", state: "active" }, { v: "2", state: "active" }, { v: "8", state: "active" }], pointers: { "query": 7 }, note: "<strong>Three cells only:</strong> 7, then 6, then 4. That is the number of set bits in the index." },
        { cells: [{ v: "3" }, { v: "4" }, { v: "4" }, { v: "9", state: "active" }, { v: "5" }, { v: "14", state: "active" }, { v: "2", state: "active" }, { v: "8" }], pointers: { "update": 5 }, note: "An update at index 5 touches 5, then 6, then 8 — again one step per bit." }
      ]
    },
    caseRef: { code: "MATSUM", path: "data-structures/MATSUM", text: "The same walk on two axes, with inclusion-exclusion." }
  },
  {
    key: "segment-tree",
    name: "Segment tree",
    tagline: "A balanced tree over positions; any associative combination.",
    time: "O(log n) both operations",
    space: "O(n)",
    stable: null,
    idea: "<p>Leaves hold values, parents hold the combination of their children. A query takes whole subtrees wherever the range covers them fully, which is about two nodes per level.</p>",
    steps: [
      "Store leaves at positions n to 2n−1.",
      "Build parents from children.",
      "Query by consuming covered nodes from the bottom up."
    ],
    cost: "<p>Logarithmic, and it works for minimum, maximum, gcd and tuples as well as sums — operations a Fenwick tree cannot handle.</p>",
    bestWhen: "The combination cannot be undone, or you need more than a sum.",
    code: {
      title: "Maximum over a range, with point updates",
      lang: "nim",
      text: `let n = 8
var tree = newSeq[int](2 * n)
for i, v in [3, 1, 4, 1, 5, 9, 2, 6]:
  tree[n + i] = v
for i in countdown(n - 1, 1):
  tree[i] = max(tree[2 * i], tree[2 * i + 1])

proc rangeMax(left, right: int): int =
  var lo = left + n
  var hi = right + n + 1
  result = low(int)
  while lo < hi:
    if (lo and 1) == 1:
      result = max(result, tree[lo]); lo += 1
    if (hi and 1) == 1:
      hi -= 1; result = max(result, tree[hi])
    lo = lo div 2
    hi = hi div 2

echo rangeMax(2, 5)`,
      note: "Prints 9: the largest value between positions 2 and 5."
    },
    anim: {
      kind: "tree",
      title: "Covered subtrees answer the range",
      frames: [
        { nodes: [{ id: "0-7", x: 0.5, y: 0.15 }, { id: "0-3", x: 0.25, y: 0.5 }, { id: "4-7", x: 0.75, y: 0.5 }, { id: "2-3", x: 0.15, y: 0.85 }, { id: "4-5", x: 0.6, y: 0.85 }], edges: [["0-7", "0-3"], ["0-7", "4-7"], ["0-3", "2-3"], ["4-7", "4-5"]], note: "A range tree over eight positions. The query is positions 2 to 5." },
        { nodes: [{ id: "0-7", x: 0.5, y: 0.15 }, { id: "0-3", x: 0.25, y: 0.5 }, { id: "4-7", x: 0.75, y: 0.5 }, { id: "2-3", x: 0.15, y: 0.85, state: "active" }, { id: "4-5", x: 0.6, y: 0.85, state: "active" }], edges: [["0-7", "0-3"], ["0-7", "4-7"], ["0-3", "2-3", "active"], ["4-7", "4-5", "active"]], note: "<strong>Two whole subtrees cover the range</strong> plus two single leaves. Only O(log n) nodes are visited." }
      ]
    },
    caseRef: { code: "GSS1", path: "data-structures/GSS4", text: "The same structure holding a four-part summary instead of a sum." }
  },
  {
    key: "sparse-table",
    name: "Sparse table",
    tagline: "Immutable data: precompute every power-of-two window, answer instantly.",
    time: "O(n log n) build, O(1) query",
    space: "O(n log n)",
    stable: null,
    idea: "<p>Precompute the answer for every window of length 1, 2, 4, 8 and so on. Any range is covered by two overlapping windows of the same power of two. Overlap is harmless for minimum, maximum and gcd because they are idempotent.</p>",
    steps: [
      "Level 0 is the raw array.",
      "Level k is the combination of two level k−1 windows.",
      "A query takes two overlapping windows."
    ],
    cost: "<p>Build is n log n, queries are two lookups — the fastest possible, at the price of no updates.</p>",
    bestWhen: "The array never changes and there are many range queries.",
    code: {
      title: "Two overlapping windows",
      lang: "nim",
      text: `let values = @[3, 1, 4, 1, 5, 9, 2, 6]
let n = values.len
var levels = 1
while (1 shl levels) <= n: levels += 1
var table = newSeq[seq[int]](levels)
table[0] = values
for k in 1 ..< levels:
  table[k] = newSeq[int](n - (1 shl k) + 1)
  for i in 0 ..< table[k].len:
    table[k][i] = min(table[k - 1][i], table[k - 1][i + (1 shl (k - 1))])

proc rangeMin(left, right: int): int =
  var k = 0
  while (1 shl (k + 1)) <= right - left + 1: k += 1
  min(table[k][left], table[k][right - (1 shl k) + 1])

echo rangeMin(1, 5)`,
      note: "Prints 1."
    },
    anim: {
      kind: "array",
      title: "Windows of doubling length",
      frames: [
        { cells: [{ v: "3" }, { v: "1" }, { v: "4" }, { v: "1" }, { v: "5" }], note: "Level 0: each single value." },
        { cells: [{ v: "1" }, { v: "1" }, { v: "1" }, { v: "1" }], note: "Level 1: minimum of each pair." },
        { cells: [{ v: "1" }, { v: "1" }, { v: "1" }], note: "Level 2: minimum of each four. A query combines two of these." }
      ]
    }
  }
]);

ACADEMY.registry["range-queries"].variantSummary =
  "<p><strong>How to choose:</strong> sums with updates, Fenwick; anything associative with updates, segment tree; nothing changes, sparse table; uneven updates on ranges, a tree that can skip nodes. Ask first whether anything changes at all.</p>";

ACADEMY.addVariants("trees", [
  {
    key: "euler-subtree",
    name: "Euler tour (subtree as a range)",
    tagline: "Number the nodes depth-first; each subtree becomes one interval.",
    time: "O(n) build, O(log n) queries",
    space: "O(n)",
    stable: null,
    idea: "<p>In a depth-first numbering, every subtree occupies a contiguous stretch. Recording entry and exit positions turns subtree questions into ordinary range questions.</p>",
    steps: [
      "Walk depth-first, numbering on entry.",
      "Record the exit position after all children.",
      "Subtree of v is the range from entry to exit."
    ],
    cost: "<p>Linear to build, then any range structure answers subtree questions.</p>",
    bestWhen: "Questions about a subtree: sums, maxima, distinct colours.",
    code: {
      title: "Entry and exit positions",
      lang: "nim",
      text: `let children = @[@[1, 2], @[3, 4], @[], @[], @[]]
var entry, exitPos: seq[int]
var clock = 0

proc walk(v: int) =
  entry[v] = clock
  clock += 1
  for c in children[v]: walk(c)
  exitPos[v] = clock

entry = newSeq[int](children.len)
exitPos = newSeq[int](children.len)
walk(0)
for v in 0 ..< children.len:
  echo "node ", v, ": ", entry[v], " ..< ", exitPos[v]`,
      note: "The root covers everything; each leaf covers one position."
    },
    anim: {
      kind: "tree",
      title: "Depth-first numbering",
      frames: [
        { nodes: [{ id: 0, x: 0.5, y: 0.15 }, { id: 1, x: 0.3, y: 0.55 }, { id: 2, x: 0.7, y: 0.55 }], edges: [[0, 1], [0, 2]], note: "Root with two children." },
        { nodes: [{ id: 0, x: 0.5, y: 0.15, state: "done" }, { id: 1, x: 0.3, y: 0.55, state: "done" }, { id: 2, x: 0.7, y: 0.55 }], edges: [[0, 1, "active"], [0, 2]], note: "Number the root first, then dive into the first child." },
        { nodes: [{ id: 0, x: 0.5, y: 0.15, state: "done" }, { id: 1, x: 0.3, y: 0.55, state: "done" }, { id: 2, x: 0.7, y: 0.55, state: "done" }], edges: [[0, 1, "done"], [0, 2, "done"]], note: "The subtree of the root is positions 0 to 3 — one interval." }
      ]
    },
    caseRef: { code: "EAGLE1", path: "graphs-trees/EAGLE1", text: "Subtree values combined in two passes." }
  },
  {
    key: "binary-lifting",
    name: "Binary lifting",
    tagline: "Store every 2^k-th ancestor; any jump is a sum of powers of two.",
    time: "O(n log n) build, O(log n) query",
    space: "O(n log n)",
    stable: null,
    idea: "<p>Remembering the 1st, 2nd, 4th, 8th ancestor of each node makes any ancestor reachable in about twenty steps, and the lowest common ancestor equally quick.</p>",
    steps: [
      "Store parents at level 0.",
      "Level k is the twice-taken level k−1.",
      "Equalise depths, then jump both nodes together from the top bit down."
    ],
    cost: "<p>Build is n log n, each query is log n.</p>",
    bestWhen: "Ancestor and lowest-common-ancestor questions; also powers-of-two path aggregates.",
    code: {
      title: "Jumps of doubling length",
      lang: "nim",
      text: `let parent = @[0, 0, 1, 1]
let levels = 3
var up = newSeq[seq[int]](levels)
up[0] = parent
for k in 1 ..< levels:
  up[k] = newSeq[int](parent.len)
  for v in 0 ..< parent.len:
    up[k][v] = up[k - 1][up[k - 1][v]]

proc ancestor(v, steps: int): int =
  var node = v
  var remaining = steps
  var k = 0
  while remaining > 0:
    if (remaining and 1) == 1: node = up[k][node]
    remaining = remaining shr 1
    k += 1
  node

echo ancestor(3, 2)`,
      note: "Prints 0: two steps up from node 3."
    },
    anim: {
      kind: "tree",
      title: "Doubling the jumps",
      frames: [
        { nodes: [{ id: "0", x: 0.5, y: 0.15 }, { id: "1", x: 0.3, y: 0.45 }, { id: "2", x: 0.7, y: 0.45 }, { id: "3", x: 0.2, y: 0.8 }], edges: [["0", "1"], ["0", "2"], ["1", "3"]], note: "A small tree. Level 0 stores the direct parent." },
        { nodes: [{ id: "0", x: 0.5, y: 0.15 }, { id: "1", x: 0.3, y: 0.45 }, { id: "2", x: 0.7, y: 0.45 }, { id: "3", x: 0.2, y: 0.8, state: "active" }], edges: [["0", "1"], ["0", "2"], ["1", "3", "active"]], note: "One step up from 3 reaches 1." },
        { nodes: [{ id: "0", x: 0.5, y: 0.15, state: "done" }, { id: "1", x: 0.3, y: 0.45, state: "active" }, { id: "2", x: 0.7, y: 0.45 }, { id: "3", x: 0.2, y: 0.8 }], edges: [["0", "1", "active"], ["0", "2"], ["1", "3"]], note: "Level 1 stores the grandparent, so two steps from 3 reaches 0 directly." }
      ]
    },
    caseRef: { code: "QTREE4", path: "graphs-trees/QTREE4", text: "Distances on trees maintained under updates." }
  },
  {
    key: "rerooting",
    name: "Rerooting",
    tagline: "One pass down, one pass up: an answer for every root.",
    time: "O(n)",
    space: "O(n)",
    stable: null,
    idea: "<p>The first pass computes answers using only each subtree. The second pushes the outside contribution down to each child, excluding that child's own contribution using prefix and suffix combinations rather than division.</p>",
    steps: [
      "Post-order: combine children into each node.",
      "Pre-order: for each child, combine the parent's outside answer with the siblings.",
      "Store both halves and combine."
    ],
    cost: "<p>Two passes over the edges, so linear — instead of one traversal per root.</p>",
    bestWhen: "The problem asks for the answer at every node as if it were the root.",
    code: {
      title: "Down and up",
      lang: "nim",
      text: `let adj = @[@[(1, 3)], @[(0, 3), (2, 5)], @[(1, 5)]]
let n = adj.len
var parent = @[-1, 0, 1]
var order = @[0, 1, 2]

var down = newSeq[int](n)
for i in countdown(order.len - 1, 0):
  let v = order[i]
  for (to, w) in adj[v]:
    if to != parent[v]:
      down[v] = max(down[v], w + down[to])

var up = newSeq[int](n)
var answer = newSeq[int](n)
for v in order:
  answer[v] = max(up[v], down[v])
  for (to, w) in adj[v]:
    if to == parent[v]: continue
    var siblingBest = 0
    for (other, ow) in adj[v]:
      if other != parent[v] and other != to:
        siblingBest = max(siblingBest, ow + down[other])
    up[to] = w + max(up[v], siblingBest)

echo answer`,
      note: "Each entry is the farthest reach from that node."
    },
    anim: {
      kind: "tree",
      title: "Down, then up",
      frames: [
        { nodes: [{ id: "0", x: 0.5, y: 0.2 }, { id: "1", x: 0.3, y: 0.6 }, { id: "2", x: 0.7, y: 0.6 }], edges: [["0", "1"], ["0", "2"]], note: "A path of three nodes with weights 3 and 5." },
        { nodes: [{ id: "0", x: 0.5, y: 0.2 }, { id: "1", x: 0.3, y: 0.6, state: "done" }, { id: "2", x: 0.7, y: 0.6, state: "done" }], edges: [["0", "1", "done"], ["0", "2", "done"]], note: "<strong>Down pass:</strong> each node knows the best reach inside its subtree." },
        { nodes: [{ id: "0", x: 0.5, y: 0.2, state: "active" }, { id: "1", x: 0.3, y: 0.6 }, { id: "2", x: 0.7, y: 0.6 }], edges: [["0", "1", "active"], ["0", "2", "active"]], note: "<strong>Up pass:</strong> each child also learns the best reach outside, excluding itself. Totals come out in one extra pass." }
      ]
    },
    caseRef: { code: "EAGLE1", path: "graphs-trees/EAGLE1", text: "The farthest reach from every node." }
  }
]);

ACADEMY.registry["trees"].variantSummary =
  "<p><strong>How to choose:</strong> subtree questions, depth-first numbering plus a range structure; ancestor and LCA questions, binary lifting; all-roots questions, rerooting; dynamic distances, the balance-and-recurse chapter. The numbering pass is what turns tree questions into array questions.</p>";

ACADEMY.addVariants("strings", [
  {
    key: "kmp",
    name: "Prefix function (KMP)",
    tagline: "Remember how much of the pattern still matches after a failure.",
    time: "Θ(n + m)",
    space: "O(m)",
    stable: null,
    idea: "<p>Build a table of the longest proper prefix that is also a suffix for every prefix of the pattern. On a mismatch, fall back to that length instead of moving the text pointer back.</p>",
    steps: [
      "Build the table from the pattern alone.",
      "Scan the text once, following the table on a mismatch.",
      "After a full match, fall back to find overlapping ones."
    ],
    cost: "<p>Linear: the matched length rises by at most one per character, and every fallback lowers it.</p>",
    bestWhen: "One pattern, exact matching, or finding periods of a string.",
    code: {
      title: "The table and the scan",
      lang: "nim",
      text: `proc buildTable(p: string): seq[int] =
  result = newSeq[int](p.len)
  var k = 0
  for i in 1 ..< p.len:
    while k > 0 and p[i] != p[k]: k = result[k - 1]
    if p[i] == p[k]: k += 1
    result[i] = k

proc find(text, pattern: string): seq[int] =
  let table = buildTable(pattern)
  var k = 0
  for i in 0 ..< text.len:
    while k > 0 and text[i] != pattern[k]: k = table[k - 1]
    if text[i] == pattern[k]: k += 1
    if k == pattern.len:
      result.add i - pattern.len + 1
      k = table[k - 1]

echo find("abababa", "aba")`,
      note: "Prints <code>@[0, 2, 4]</code>, including the overlapping matches."
    },
    anim: {
      kind: "array",
      title: "Fall back, do not restart",
      frames: [
        { cells: [{ v: "a", state: "compare" }, { v: "b" }, { v: "a" }, { v: "b" }, { v: "a" }, { v: "b" }, { v: "a" }], note: "Pattern aba. The first three characters match." },
        { cells: [{ v: "a", state: "done" }, { v: "b", state: "done" }, { v: "a", state: "done" }, { v: "b", state: "active" }, { v: "a" }, { v: "b" }, { v: "a" }], note: "A match ends at position 2. Instead of restarting from 1, fall back: the last <code>a</code> is also the first." },
        { cells: [{ v: "a" }, { v: "b" }, { v: "a", state: "compare" }, { v: "b" }, { v: "a" }, { v: "b" }, { v: "a" }], note: "Continue from the fallback position. The text pointer never moves backwards." }
      ]
    }
  },
  {
    key: "z-function",
    name: "Z-function",
    tagline: "For every position, the length of the longest prefix match starting there.",
    time: "Θ(n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Keep the rightmost matched interval. Inside it, a mirror value from earlier gives most of the answer for free, and only the boundary needs new comparisons.</p>",
    steps: [
      "Walk the string, maintaining the rightmost interval.",
      "Inside the interval, copy the mirrored value.",
      "Extend while characters agree, then update the interval."
    ],
    cost: "<p>Linear: the interval only moves right, so the total extension work is bounded by n.</p>",
    bestWhen: "Pattern matching with a separator, cyclic shifts, or border questions.",
    code: {
      title: "The mirrored interval",
      lang: "nim",
      text: `proc zFunction(s: string): seq[int] =
  result = newSeq[int](s.len)
  var left = 0
  var right = 0
  for i in 1 ..< s.len:
    if i <= right:
      result[i] = min(right - i + 1, result[i - left])
    while i + result[i] < s.len and s[result[i]] == s[i + result[i]]:
      result[i] += 1
    if i + result[i] - 1 > right:
      left = i
      right = i + result[i] - 1

echo zFunction("ababab")`,
      note: "Prints <code>@[0, 0, 4, 0, 2, 0]</code>."
    },
    anim: {
      kind: "array",
      title: "Copy from the mirror, extend at the edge",
      frames: [
        { cells: [{ v: "a" }, { v: "b" }, { v: "a" }, { v: "b" }, { v: "a" }, { v: "b" }], note: "Text ababab. The first matched interval starts at 2 and covers four characters." },
        { cells: [{ v: "a" }, { v: "b" }, { v: "a", state: "done" }, { v: "b", state: "done" }, { v: "a", state: "active" }, { v: "b" }], note: "Inside the interval, position 4 reuses the value from its mirror at 2." },
        { cells: [{ v: "a" }, { v: "b" }, { v: "a", state: "done" }, { v: "b", state: "done" }, { v: "a", state: "done" }, { v: "b", state: "compare" }], note: "Only the part past the interval needs fresh comparisons." }
      ]
    }
  },
  {
    key: "suffix-automaton",
    name: "Suffix automaton",
    tagline: "The smallest machine that recognises every substring, built in one pass.",
    time: "O(n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Group substrings by the set of positions where they end. Each group becomes a state with a length and a link to a smaller state. Adding a character either extends a group or splits one.</p>",
    steps: [
      "Extend the machine one character at a time.",
      "Redirect transitions when an existing group must be split.",
      "Sum the length differences to count distinct substrings."
    ],
    cost: "<p>At most two states per character, so linear in time and memory, with no collision risk at all.</p>",
    bestWhen: "Counting distinct substrings, longest repeated piece, longest common substring.",
    code: {
      title: "Counting distinct substrings exactly",
      lang: "nim",
      text: `import tables

var lengthOf = @[0]
var linkOf = @[-1]
var trans = @[initTable[char, int]()]

proc extend(c: char) =
  var current = lengthOf.len - 1
  lengthOf.add lengthOf[current] + 1
  linkOf.add 0
  trans.add initTable[char, int]()
  var p = current
  while p != -1 and not trans[p].hasKey(c):
    trans[p][c] = lengthOf.len - 1
    p = linkOf[p]
  if p == -1:
    linkOf[^1] = 0
    return
  let q = trans[p][c]
  if lengthOf[p] + 1 == lengthOf[q]:
    linkOf[^1] = q
    return
  let clone = lengthOf.len
  lengthOf.add lengthOf[p] + 1
  linkOf.add linkOf[q]
  trans.add initTable[char, int]()
  for k, v in trans[q]: trans[clone][k] = v
  while p != -1 and trans[p].getOrDefault(c) == q:
    trans[p][c] = clone
    p = linkOf[p]
  linkOf[q] = clone
  linkOf[^1] = clone

for c in "ababa": extend(c)
var total = 0
for s in 1 ..< lengthOf.len:
  total += lengthOf[s] - lengthOf[linkOf[s]]
echo total`,
      note: "Prints 9, matching the hand count."
    },
    anim: {
      kind: "graph",
      title: "States and their links",
      frames: [
        { nodes: [{ x: 0.2, y: 0.5, label: "start" }, { x: 0.5, y: 0.5, label: "a" }, { x: 0.8, y: 0.5, label: "ab" }], edges: [[0, 1, "active"], [1, 2, "active"]], note: "Each state represents a group of substrings ending in the same places." },
        { nodes: [{ x: 0.2, y: 0.5, label: "start" }, { x: 0.5, y: 0.5, label: "a", state: "active" }, { x: 0.8, y: 0.3, label: "ab" }, { x: 0.8, y: 0.7, label: "b", state: "compare" }], edges: [[0, 1, "done"], [1, 2, "done"], [0, 3, "compare"]], note: "A new character can split an existing group into two." },
        { nodes: [{ x: 0.2, y: 0.5, label: "start" }, { x: 0.5, y: 0.5, label: "a", state: "done" }, { x: 0.8, y: 0.3, label: "ab", state: "done" }, { x: 0.8, y: 0.7, label: "b", state: "done" }], edges: [[0, 1, "done"], [1, 2, "done"], [0, 3, "done"]], note: "The length differences across the links count every distinct substring exactly once." }
      ]
    },
    caseRef: { code: "SUBST1", path: "strings-text/SUBST1", text: "Counting distinct substrings with no guessing." }
  }
]);

ACADEMY.registry["strings"].variantSummary =
  "<p><strong>How to choose:</strong> one pattern, prefix function; prefix matches at every position, Z-function; counts of distinct or repeated pieces, suffix automaton; approximate speed with collisions, fingerprints. Exact counting needs an exact structure.</p>";

ACADEMY.addVariants("number-theory", [
  {
    key: "sieve",
    name: "Sieve of Eratosthenes",
    tagline: "Cross out multiples; what remains is prime.",
    time: "O(n log log n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Assume everything is prime, then for each prime cross out its multiples. Starting at the square avoids repeated work because smaller multiples were crossed earlier.</p>",
    steps: [
      "Flag everything as possibly prime.",
      "For each candidate up to the square root, cross out its multiples.",
      "Collect what is left."
    ],
    cost: "<p>Total crossings are the sum of n/p over primes, which is n log log n — very close to linear.</p>",
    bestWhen: "Many primality or factor questions below a known limit.",
    code: {
      title: "Crossing out",
      lang: "nim",
      text: `proc primesUpTo(limit: int): seq[int] =
  var crossed = newSeq[bool](limit + 1)
  var p = 2
  while p * p <= limit:
    if not crossed[p]:
      var m = p * p
      while m <= limit:
        crossed[m] = true
        m += p
    p += 1
  for v in 2 .. limit:
    if not crossed[v]: result.add v

echo primesUpTo(20)`,
      note: "Prints the eight primes below twenty."
    },
    anim: {
      kind: "array",
      title: "What survives",
      frames: [
        { cells: [{ v: "2", state: "done" }, { v: "3" }, { v: "4", state: "muted" }, { v: "5" }, { v: "6", state: "muted" }], note: "Cross out multiples of 2." },
        { cells: [{ v: "2", state: "done" }, { v: "3", state: "done" }, { v: "4", state: "muted" }, { v: "5" }, { v: "6", state: "muted" }], note: "3 survives, so cross its multiples starting at 9." },
        { cells: [{ v: "2", state: "done" }, { v: "3", state: "done" }, { v: "4", state: "muted" }, { v: "5", state: "done" }, { v: "6", state: "muted" }], note: "Continue to the square root; everything unflagged is prime." }
      ]
    },
    caseRef: { code: "PRIME1", path: "number-theory/PRIME1", text: "The same marking confined to a window." }
  },
  {
    key: "linear-sieve",
    name: "Linear sieve",
    tagline: "Every composite crossed exactly once, by its smallest prime factor.",
    time: "Θ(n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Cross each composite using its smallest prime factor and break immediately when that factor divides the current number. Then each composite is visited exactly once.</p>",
    steps: [
      "Keep a list of primes found so far.",
      "For each i, cross i·p for each prime p up to the smallest factor of i.",
      "Break as soon as p divides i."
    ],
    cost: "<p>Exactly n markings, and multiplicative functions like the totient can be computed on the way.</p>",
    bestWhen: "You need a sieve table of several multiplicative functions at once.",
    code: {
      title: "Cross once, compute the totient on the way",
      lang: "nim",
      text: `proc linearSieve(limit: int): (seq[int], seq[int]) =
  var smallestFactor = newSeq[int](limit + 1)
  var totient = newSeq[int](limit + 1)
  totient[1] = 1
  for i in 2 .. limit:
    if smallestFactor[i] == 0:
      smallestFactor[i] = i
      result[0].add i
      totient[i] = i - 1
    for p in result[0]:
      if p > smallestFactor[i] or i * p > limit: break
      smallestFactor[i * p] = p
      if i mod p == 0:
        totient[i * p] = totient[i] * p
        break
      else:
        totient[i * p] = totient[i] * (p - 1)
  result[1] = totient

let (primes, phi) = linearSieve(20)
echo primes.len, " ", phi[9]`,
      note: "Prints 8 primes and the totient of 9, which is 6."
    },
    anim: {
      kind: "array",
      title: "One crossing per composite",
      frames: [
        { cells: [{ v: "2", state: "done" }, { v: "3" }, { v: "4" }, { v: "5" }, { v: "6" }], note: "2 is prime. Cross 4 once." },
        { cells: [{ v: "2", state: "done" }, { v: "3", state: "done" }, { v: "4", state: "muted" }, { v: "5" }, { v: "6", state: "active" }], note: "3 is prime. Cross 6 and 9, then stop because 3 divides 3." },
        { cells: [{ v: "2", state: "done" }, { v: "3", state: "done" }, { v: "4", state: "muted" }, { v: "5", state: "done" }, { v: "6", state: "muted" }], note: "Each composite was crossed by its smallest factor exactly once." }
      ]
    },
    caseRef: { code: "ETF", path: "number-theory/ETF", text: "A totient table answering many queries." }
  },
  {
    key: "miller-rabin",
    name: "Miller–Rabin test",
    tagline: "For one huge number, test a property instead of hunting for factors.",
    time: "O(log³ n)",
    space: "O(1)",
    stable: null,
    idea: "<p>All primes satisfy a certain power-and-square property. Testing it with a few fixed bases gives an exact answer for everything below the 64-bit limit.</p>",
    steps: [
      "Write n−1 as an odd number times a power of two.",
      "For each base, raise and square, looking for 1 or n−1.",
      "If any base fails the pattern, the number is composite."
    ],
    cost: "<p>A dozen bases, each about sixty squarings, so microseconds per number.</p>",
    bestWhen: "A single nineteen-digit candidate, where sieving is impossible.",
    code: {
      title: "Deterministic for 64-bit integers",
      lang: "nim",
      text: `proc mulMod(a, b, m: uint64): uint64 =
  var x = a mod m
  var y = b mod m
  while y > 0:
    if (y and 1) == 1: result = if result >= m - x: result - (m - x) else: result + x
    x = if x >= m - x: x - (m - x) else: x + x
    y = y shr 1

proc powMod(b, e, m: uint64): uint64 =
  result = 1'u64 mod m
  var base = b mod m
  var exp = e
  while exp > 0:
    if (exp and 1) == 1: result = mulMod(result, base, m)
    base = mulMod(base, base, m)
    exp = exp shr 1

proc isPrime(n: uint64): bool =
  if n < 2: return false
  for p in [2'u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]:
    if n == p: return true
    if n mod p == 0: return false
  var d = n - 1
  var s = 0
  while (d and 1) == 0: d = d shr 1; s += 1
  for a in [2'u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]:
    var x = powMod(a, d, n)
    if x == 1 or x == n - 1: continue
    var composite = true
    for _ in 1 ..< s:
      x = mulMod(x, x, n)
      if x == n - 1: composite = false; break
    if composite: return false
  true

echo isPrime(341'u64), " ", isPrime(104729'u64)`,
      note: "Prints false then true: 341 is a famous composite that fools simpler tests."
    },
    anim: {
      kind: "array",
      title: "One base at a time",
      frames: [
        { cells: [{ v: "2" }, { v: "3" }, { v: "5" }, { v: "7" }, { v: "11" }], note: "The fixed bases. Each is one independent test." },
        { cells: [{ v: "pass", state: "done" }, { v: "fail", state: "bad" }, { v: "—" }, { v: "—" }, { v: "—" }], note: "For 341, base 2 already fails, so the answer is composite and the remaining bases are not even needed." },
        { cells: [{ v: "pass", state: "done" }, { v: "pass", state: "done" }, { v: "pass", state: "done" }, { v: "pass", state: "done" }, { v: "pass", state: "done" }], note: "A prime passes every base. Twelve passes and the answer is exact below 2⁶⁴." }
      ]
    },
    caseRef: { code: "PON", path: "number-theory/PON", text: "Nineteen-digit candidates, decided in microseconds." }
  }
]);

ACADEMY.registry["number-theory"].variantSummary =
  "<p><strong>How to choose:</strong> many queries below a limit, a sieve; several multiplicative functions at once, a linear sieve; one huge number, Miller–Rabin; factorisation of a huge number, add a Pollard–Rho loop. Count the queries before choosing.</p>";
