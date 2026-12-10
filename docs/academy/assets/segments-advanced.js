ACADEMY.addSegments("range-queries", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Many questions, and the data keeps changing",
    hook: `
<p>Earlier we built a running-total table so that range sums became one subtraction. That works until a value changes. Then the whole table after that point is wrong, and rebuilding it costs a full pass.</p>
<p>When updates and questions alternate, you need something that can be repaired locally.</p>`,
    steps: [
      { text: "Build the running totals once, then answer a range.", result: "one subtraction, instant" },
      { text: "Now change one value in the middle." },
      { text: "Every total after that position is now wrong." },
      { text: "Repair them all.", result: "a full pass per update" },
      { text: "A thousand updates means a thousand passes." }
    ],
    insight: "If updates and questions alternate, a table that must be rebuilt is the wrong shape; you need one that repairs a small part.",
    body: `
<p>The structure that repairs a small part is a tree of ranges. Each node owns a stretch, and both updates and questions touch only the few nodes that cover the positions involved, which is about twenty for a million items.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Climbing a tree of ranges",
    hook: `
<p>Picture the positions arranged as the leaves of a balanced tree. Each parent holds the total of its two children. Changing one leaf fixes about twenty parents above it; asking about a range combines about twenty nodes.</p>`,
    steps: [
      { text: "Eight values. Pair them up into four parents, pair those into two, and one root.", result: "the root holds the total of all eight" },
      { text: "Change one value. Update its parent, then that parent's parent, and so on." },
      { text: "That is three levels for eight values, four for sixteen.", result: "one level per doubling of the size" },
      { text: "To sum a range, walk up and take whole nodes wherever the range fully covers them." },
      { text: "At most two nodes per level are ever partially covered." }
    ],
    insight: "A balanced tree over the positions lets both an update and a query touch about one node per level.",
    body: `
<p>The number of levels is the logarithm of the number of positions. For a million positions that is twenty, which is why these structures are described as nearly constant in practice.</p>`,
    code: [{
      title: "Sum tree: update one value, ask about a range",
      lang: "nim",
      text: `let values = @[3, 1, 4, 1, 5, 9, 2, 6]
let n = values.len

# leaves live at [n, 2n); parents hold the sum of their two children
var tree = newSeq[int](2 * n)
for i in 0 ..< n: tree[n + i] = values[i]
for i in countdown(n - 1, 1): tree[i] = tree[2 * i] + tree[2 * i + 1]

proc update(position, newValue: int) =
  var i = n + position
  tree[i] = newValue
  i = i div 2
  while i >= 1:
    tree[i] = tree[2 * i] + tree[2 * i + 1]
    i = i div 2

proc rangeSum(left, right: int): int =
  var lo = left + n
  var hi = right + n + 1
  while lo < hi:
    if (lo and 1) == 1:
      result += tree[lo]
      lo += 1
    if (hi and 1) == 1:
      hi -= 1
      result += tree[hi]
    lo = lo div 2
    hi = hi div 2

echo rangeSum(2, 5)   # 4 + 1 + 5 + 9
update(3, 10)
echo rangeSum(2, 5)`,
      note: "The first query prints 19; after changing position 3 from 1 to 10 it prints 28."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "What the tree can hold, and what it cannot",
    hook: `
<p>A tree of ranges works for any way of combining that is associative — sums, products, minimums, maximums, greatest common divisors, even pairs of numbers. It fails for a different reason: updates that are not uniform across a range.</p>`,
    insight: "Any associative combination works in a range tree; the problem is an update that changes each element differently, like replacing each by its own square root.",
    math: `
<p>The tree works when the combination satisfies:</p>
$$
(a \\oplus b) \\oplus c = a \\oplus (b \\oplus c)
$$
<p>so a node's value can be computed from its children alone. Sum, product, minimum, maximum and greatest common divisor all satisfy this. A range-wide update works when the update distributes over the combination:</p>
$$
f(a \\oplus b) = f(a) \\oplus f(b)
$$
<p>Adding a constant to every element distributes over sums, so a whole range can be updated by recording the addition once and adjusting the node's total by the constant times the range length. But replacing each element by its own square root does <em>not</em> distribute: the square root of a sum is not the sum of square roots.</p>
<p>For updates like that, the trick is to avoid applying them at all where they cannot change the answer:</p>
$$
\\lfloor\\sqrt{x}\\rfloor = \\lfloor\\sqrt{\\lfloor\\sqrt{x}\\rfloor}\\rfloor, \\qquad \\lfloor\\sqrt{1}\\rfloor = 1
$$
<p>Once every element in a node is already one, the update does nothing to it. Because a 64-bit number reaches one after at most six square roots, each element is genuinely updated at most six times in the entire run.</p>`,
    steps: [
      { text: "Sum: does adding a constant distribute?", result: "yes — update the node total by constant × length" },
      { text: "Square root of each element: does it distribute?", result: "no — the square root of a sum is not the sum of roots" },
      { text: "But how many times can one element change under square roots?", result: "at most six, then it is 1 forever" },
      { text: "So skip any node whose maximum is already 1.", result: "total work stays small" }
    ],
    body: `
<p>That last observation is the whole idea behind this family of problems. You stop trying to make the update lazy and instead prove that it cannot happen often.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Storing the maximum so the update can be skipped",
    hook: `
<p>To skip a node you must know whether it is already at the fixed point. Storing the maximum alongside the sum answers that in one comparison.</p>`,
    steps: [
      { text: "Each node stores two things: the sum of its range and the largest value in it." },
      { text: "On a square-root update, if the node's maximum is at most one, return immediately." },
      { text: "Otherwise descend to the leaves and apply the update there." },
      { text: "On the way back up, recompute both values." },
      { text: "A range sum question is unchanged." }
    ],
    insight: "Store one extra fact — the maximum — and an update that cannot change anything can be ruled out with a single comparison.",
    body: `
<p>This is the general pattern for updates that are not lazy-friendly: find a monotonically decreasing quantity, store enough information to test it, and skip. The proof of speed is that the quantity can only improve a bounded number of times.</p>`,
    code: [{
      title: "Square-root updates with a skip test",
      lang: "nim",
      text: `import math

var segSum = newSeq[int64](4 * 8)
var segMax = newSeq[int64](4 * 8)
let base = @[16'i64, 25, 36, 49, 1, 4, 9, 16]

proc build(node, left, right: int) =
  if right - left == 1:
    segSum[node] = base[left]
    segMax[node] = base[left]
    return
  let mid = (left + right) div 2
  build(2 * node, left, mid)
  build(2 * node + 1, mid, right)
  segSum[node] = segSum[2 * node] + segSum[2 * node + 1]
  segMax[node] = max(segMax[2 * node], segMax[2 * node + 1])

proc applyRoot(node, left, right, queryLeft, queryRight: int) =
  if queryRight <= left or right <= queryLeft: return
  if segMax[node] <= 1: return                 # nothing can change here
  if right - left == 1:
    let rooted = int64(sqrt(float(segSum[node])))
    segSum[node] = rooted
    segMax[node] = rooted
    return
  let mid = (left + right) div 2
  applyRoot(2 * node, left, mid, queryLeft, queryRight)
  applyRoot(2 * node + 1, mid, right, queryLeft, queryRight)
  segSum[node] = segSum[2 * node] + segSum[2 * node + 1]
  segMax[node] = max(segMax[2 * node], segMax[2 * node + 1])

build(1, 0, base.len)
echo segSum[1]
applyRoot(1, 0, base.len, 0, base.len)
applyRoot(1, 0, base.len, 0, base.len)
echo segSum[1]`,
      note: "The total drops sharply, then the second application changes almost nothing — most nodes are already at one and return immediately."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Choosing the right range structure",
    hook: `
<p>Four questions pick the structure. Ask them in order and the choice is forced.</p>`,
    steps: [
      { text: "Does anything change between questions?", result: "no: build a running total table, instant questions" },
      { text: "Can the combination be undone (only sums and exclusive-or)?", result: "yes: a lighter tree with a smaller constant" },
      { text: "Is every update on a whole range with a uniform rule?", result: "a range tree with a deferred tag" },
      { text: "Does the update change elements unevenly?", result: "a range tree that can skip nodes, with a proof that skipping is rare" }
    ],
    insight: "Read the operation mix first: what changes, how it changes, and whether it can be undone.",
    body: `
<p>The repository problem about square-root updates and range sums is the fourth kind, and its proof of speed is the six-step argument above. The matrix-summation problem is the two-dimensional version of the second kind.</p>
<p><strong>Carry forward:</strong> never build a heavy tree before checking whether a table would do; and never apply an uneven update without a reason it cannot happen often.</p>`
  }
]);

ACADEMY.addSegments("trees", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Getting lost in a tree",
    hook: `
<p>A company has a manager, managers below them, and so on. Two questions come up constantly: who is in charge of this whole branch, and how are two people related?</p>
<p>If you walk up the chain each time, the walk is long for deep trees. Remembering a few shortcuts turns it into a few steps.</p>`,
    steps: [
      { text: "A chain of ten people, from the top to the bottom." },
      { text: "To find someone's manager, step up once.", result: "fast" },
      { text: "To find the boss of a branch, walk all the way up.", result: "up to ten steps" },
      { text: "Store each person's 2nd, 4th and 8th manager instead." },
      { text: "Now any jump is a sum of powers of two, so at most four steps." }
    ],
    insight: "Storing jumps of doubling length turns a walk of n steps into a walk of log n steps.",
    body: `
<p>The same idea answers "what is the closest common manager of two people", which is the single most reused tree primitive.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Subtree as a contiguous stretch",
    hook: `
<p>Here is a trick that costs nothing and unlocks a lot. Number the nodes in the order a depth-first walk visits them. Then every subtree occupies one contiguous stretch of numbering.</p>`,
    steps: [
      { text: "Walk from the root, numbering each node the first time you reach it." },
      { text: "A node in a branch, say node 3, is numbered before its children." },
      { text: "All of its descendants are numbered immediately after it, before any sibling." },
      { text: "Record the entry and exit numbers.", result: "the subtree is exactly the stretch between them" },
      { text: "So any subtree question becomes an ordinary range question on a flat array." }
    ],
    insight: "A depth-first numbering turns every subtree into a contiguous interval, so tree questions become array questions.",
    body: `
<p>This is why trees and range structures are taught together. Once subtrees are intervals, a range tree can answer subtree sums, subtree maxima or subtree colouring without knowing anything about trees.</p>`,
    code: [{
      title: "Numbering nodes so each subtree is one stretch",
      lang: "nim",
      text: `let children = @[
  @[1, 2],      # 0
  @[3, 4],      # 1
  @[],          # 2
  @[],          # 3
  @[]           # 4
]

var entry = newSeq[int](children.len)
var exitTime = newSeq[int](children.len)
var clock = 0

proc walk(node: int) =
  entry[node] = clock
  clock += 1
  for child in children[node]:
    walk(child)
  exitTime[node] = clock

walk(0)
for node in 0 ..< children.len:
  echo "node ", node, " subtree is the stretch ", entry[node], " ..< ", exitTime[node]`,
      note: "Node 0's subtree covers everything (0 ..< 5); node 1's covers just its own branch (1 ..< 4)."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Long paths need a different numbering",
    hook: `
<p>Subtrees became intervals. Paths did not. A path from one node to another wanders in and out of subtrees, so it is not contiguous in the depth-first numbering.</p>
<p>The fix is to choose which child to number first more carefully.</p>`,
    insight: "Always number the largest child's branch first, and any root-to-node path breaks into only a logarithmic number of contiguous stretches.",
    math: `
<p>Call a child <em>heavy</em> if its subtree is the largest among its siblings. Number heavy branches first. Every time a path crosses a light edge upward, the subtree size at least doubles:</p>
$$
\\text{size}(\\text{light child}) \\le \\frac{1}{2}\\,\\text{size}(\\text{parent})
$$
<p>Doubling can happen at most <code>\\log_2 n</code> times, so any path crosses at most <code>\\log_2 n</code> light edges, and therefore consists of at most:</p>
$$
2\\lfloor \\log_2 n \\rfloor + 1 \\ \\text{contiguous stretches}
$$
<p>Each stretch is a normal array interval, so a range tree answers along the path in <code>log</code> steps per stretch:</p>
$$
O(\\log^2 n) \\ \\text{per path query}
$$`,
    steps: [
      { text: "A path tree of 1,000 nodes: one heavy branch all the way down.", result: "one stretch — a path is one interval" },
      { text: "A bushy tree of 1,000 nodes: each light edge at least halves the branch.", result: "at most ten stretches" },
      { text: "Each stretch is handled by the range tree.", result: "about ten times twenty steps" }
    ],
    body: `
<p>The name for this is heavy-light decomposition, and the only change from the previous layer is the ordering rule during the numbering walk.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "An answer for every possible root",
    hook: `
<p>One more tree pattern is worth its own layer, because it appears whenever a problem asks for the answer at every node rather than at one root.</p>
<p>Computing from scratch for each root would be one full traversal per node. Two passes give all answers at once.</p>`,
    steps: [
      { text: "First pass, bottom-up: for each node, combine the answers of its children.", result: "the answer for the subtree below each node" },
      { text: "Second pass, top-down: for each child, combine everything outside its subtree." },
      { text: "The outside part includes the parent's outside answer and all the sibling answers." },
      { text: "Precompute prefix and suffix combinations across the siblings so each child excludes itself in constant time." },
      { text: "Every node now knows its own full answer.", result: "two passes instead of n" }
    ],
    insight: "Combine the answers of all children except one by precomputing prefix and suffix combinations, so no division and no rescan is needed.",
    body: `
<p>The prefix-and-suffix trick matters because the usual alternative is to divide by the child's contribution, which fails when the combination is a maximum or when a factor is zero. Prefix and suffix arrays work for any associative combination.</p>`,
    code: [{
      title: "Every node's farthest reach, in two passes",
      lang: "nim",
      text: `# weighted tree given as adjacency lists
let adj = @[
  @[(to: 1, w: 3), (to: 2, w: 4)],
  @[(to: 0, w: 3)],
  @[(to: 0, w: 4), (to: 3, w: 8)],
  @[(to: 2, w: 8)]
]
let n = adj.len

var parent = newSeq[int](n)
var order: seq[int]
parent[0] = -1
var stack = @[0]
while stack.len > 0:
  let v = stack.pop()
  order.add v
  for edge in adj[v]:
    if edge.to != parent[v]:
      parent[edge.to] = v
      stack.add edge.to

var down = newSeq[int](n)          # best reach inside the subtree
for i in countdown(order.len - 1, 0):
  let v = order[i]
  for edge in adj[v]:
    if edge.to != parent[v]:
      down[v] = max(down[v], edge.w + down[edge.to])

var up = newSeq[int](n)            # best reach outside the subtree
var answer = newSeq[int](n)
for v in order:
  var branches: seq[tuple[child, weight, reach: int]]
  for edge in adj[v]:
    if edge.to != parent[v]:
      branches.add (child: edge.to, weight: edge.w, reach: edge.w + down[edge.to])
  let m = branches.len
  var prefix = newSeq[int](m + 1)
  var suffix = newSeq[int](m + 1)
  for i in 0 ..< m: prefix[i + 1] = max(prefix[i], branches[i].reach)
  for i in countdown(m - 1, 0): suffix[i] = max(suffix[i + 1], branches[i].reach)
  answer[v] = max(up[v], prefix[m])
  for i in 0 ..< m:
    let outside = max(up[v], max(prefix[i], suffix[i + 1]))
    up[branches[i].child] = branches[i].weight + outside

echo answer`,
      note: "Every entry of <code>answer</code> is the farthest point reachable from that node, computed in two passes over the edges."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Four tree questions, four tools",
    hook: `
<p>Nearly every tree problem is one of four shapes. Naming the shape chooses the tool.</p>`,
    steps: [
      { text: "'Everything inside this branch.'", result: "depth-first numbering, then a range tree" },
      { text: "'Along the path between two nodes.'", result: "heavy-first numbering, then a range tree per stretch" },
      { text: "'Give the answer for every node as the root.'", result: "two passes with prefix and suffix combinations" },
      { text: "'Repeatedly ask about the closest marked node.'", result: "split the tree at its balance point and recurse" }
    ],
    insight: "Subtree, path, all-roots, or balance-and-recurse; the wording tells you which.",
    body: `
<p>Two of these appear as repository problems: the farthest-reach problem is the all-roots shape, and the dynamic nearest-marked-node problem is the balance-and-recurse shape. Both become fast only because the tree was preprocessed once into a form where the question is an interval or a short walk.</p>
<p><strong>Carry forward:</strong> preprocess the tree into intervals or into a short walk; then reuse the structures you already know.</p>`
  }
]);

ACADEMY.addSegments("strings", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Searching inside text without starting over",
    hook: `
<p>You are looking for a word inside a long text. The plain method compares the word at every position. When it almost matches and then fails, you back up and start again one character later.</p>
<p>The waste is obvious: those characters were already compared. A smarter method remembers how much of the word was still matching and continues from there.</p>`,
    steps: [
      { text: "Looking for <code>abab</code> inside <code>ababab</code>." },
      { text: "Compare at position 1 and it fails near the end.", result: "the plain method restarts at position 2" },
      { text: "But the text already showed <code>aba</code>, which is the start of the word." },
      { text: "A table recording how much of the word still matches after a failure avoids the restart." },
      { text: "Now the scan moves forward once through the text." }
    ],
    insight: "Remember how much of the pattern was still matching, so a failure never forces you to re-read the text.",
    body: `
<p>The table of "how much still matches" is built from the pattern alone, once, before any searching. That is the idea behind the classic matching algorithm and behind the family of string algorithms in this chapter.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Building the fallback table by hand",
    hook: `
<p>The table answers one question for each position of the pattern: after matching up to here, how much of the beginning of the pattern is also the end of what I just matched?</p>`,
    steps: [
      { text: "Pattern <code>abab</code>. At the first character, nothing precedes it.", result: "table entry 0" },
      { text: "At <code>ab</code>, does it start with its own end?", result: "no — entry 0" },
      { text: "At <code>aba</code>, the end <code>a</code> is also the start.", result: "entry 1" },
      { text: "At <code>abab</code>, the end <code>ab</code> is also the start.", result: "entry 2" },
      { text: "So a failure after four characters falls back to having matched two." }
    ],
    insight: "Each entry is the length of the longest proper beginning that is also an ending of the prefix.",
    math: `
<p>Let <code>\\pi[i]</code> be the length of the longest proper prefix of the first <code>i+1</code> characters that is also a suffix of them:</p>
$$
\\pi[i] = \\max \\left\\{\\, k < i+1 \\; : \\; s[0..k-1] = s[i-k+1..i] \\,\\right\\}
$$
<p>On a mismatch after <code>k</code> matched characters, the next position to try is <code>\\pi[k-1]</code>, because that much of the beginning is known to match the ending of what was already read.</p>
<p>The cost is linear, and the reason is a counting argument rather than inspection. The matched length increases by at most one per character read, and every fallback strictly decreases it, so the total number of decreases across the whole scan is at most the number of increases:</p>
$$
\\text{increases} \\le n, \\qquad \\text{decreases} \\le n \\implies O(n)
$$`,
    steps: [
      { text: "Compute the table for <code>abab</code>.", result: "[0, 0, 1, 2]" },
      { text: "Search inside <code>ababab</code>: the first four characters match completely.", result: "a match ending at position 4" },
      { text: "Instead of restarting, fall back to having matched two.", result: "the next comparison continues from there, and the second match is found without re-reading" }
    ],
    body: `
<p>Note how the cost argument works: the matched length can grow by at most one per character, and every fallback shrinks it, so the total shrinking is bounded by the total growing. That is the same amortised counting you saw with stacks and windows.</p>`
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Counting different substrings without guessing",
    hook: `
<p>A common question is how many <em>different</em> contiguous pieces a text contains. Fingerprints can answer it quickly but can also, rarely, be wrong. There is a way to answer it exactly.</p>`,
    insight: "Sort all suffixes; each suffix contributes its own length minus the length it shares with the previous one, and that shared length is computed in linear time.",
    math: `
<p>Sort the suffixes lexicographically and let <code>L[i]</code> be the length of the longest common prefix of suffix <code>i</code> and suffix <code>i-1</code>. Every distinct substring appears as a prefix of exactly one suffix, but the first <code>L[i]</code> prefixes of suffix <code>i</code> were already counted by its predecessor:</p>
$$
\\text{distinct} = \\sum_{i} \\left( (n - SA[i]) - L[i] \\right) = \\frac{n(n+1)}{2} - \\sum_{i \\ge 1} L[i]
$$
<p>The shared lengths are computable in linear time because of a small observation: when moving from suffix <code>k</code> to suffix <code>k+1</code> in text order, the shared length with its sorted neighbour drops by at most one. So the running value can be carried along and adjusted, and the total adjustment across the whole text is bounded by <code>2n</code>.</p>`,
    steps: [
      { text: "Text <code>ababa</code>, five characters, so 15 substrings if all were different." },
      { text: "Sort the suffixes.", result: "a, aba, ababa, ba, baba" },
      { text: "Shared lengths with the previous suffix.", result: "0, 1, 3, 0, 2" },
      { text: "Total shared: 6." },
      { text: "Different substrings: 15 − 6 = 9." }
    ],
    body: `
<p>You can check that by hand: a, ab, aba, abab, ababa, b, ba, bab, baba. Nine, exactly.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "A machine that recognises every substring at once",
    hook: `
<p>Many string questions become easy with one structure: a small machine whose states are groups of substrings that always occur in the same places.</p>`,
    steps: [
      { text: "Feed the text in one character at a time, extending the machine." },
      { text: "Each state remembers the longest substring it represents and a link to a smaller state." },
      { text: "Every distinct substring belongs to exactly one state, at a known set of lengths." },
      { text: "Counting different substrings is then adding up those length ranges." },
      { text: "Following the links gives the occurrences and the longest repeated pieces." }
    ],
    insight: "Group substrings by the set of positions where they end; the number of groups is linear in the text length.",
    math: `
<p>For a substring <code>t</code>, let <code>end(t)</code> be the set of positions where an occurrence of <code>t</code> ends. This partitions all substrings into groups. The number of groups, and therefore the number of machine states, is bounded by:</p>
$$
\\text{states} \\le 2n - 1
$$
<p>A state representing lengths from <code>\\text{len}(\\text{link}(u)) + 1</code> up to <code>\\text{len}(u)</code> contributes exactly that many different substrings:</p>
$$
\\text{distinct} = \\sum_{u \\ne \\text{start}} \\left( \\text{len}(u) - \\text{len}(\\text{link}(u)) \\right)
$$`,
    steps: [
      { text: "The text grows one character at a time." },
      { text: "Each new character either extends an existing group or splits one." },
      { text: "The total number of splits over the whole text is bounded, so the structure stays linear." },
      { text: "Adding up the length ranges gives the count of distinct substrings." }
    ],
    body: `
<p>This structure is the exact answer to the problem the fingerprint approach struggled with. It is more code, but it has no failure probability and it scales to long texts.</p>`,
    code: [{
      title: "Counting different substrings exactly",
      lang: "nim",
      text: `import tables

# A compact suffix machine: length per state, link per state, transitions
var lengthOf = @[0]
var linkOf = @[-1]
var transitions = @[initTable[char, int]()]

proc extend(letter: char) =
  var current = lengthOf.len - 1
  lengthOf.add lengthOf[current] + 1
  linkOf.add 0
  transitions.add initTable[char, int]()
  var position = current
  while position != -1 and not transitions[position].hasKey(letter):
    transitions[position][letter] = lengthOf.len - 1
    position = linkOf[position]
  if position == -1:
    linkOf[^1] = 0
    return
  let target = transitions[position][letter]
  if lengthOf[position] + 1 == lengthOf[target]:
    linkOf[^1] = target
    return
  let clone = lengthOf.len
  lengthOf.add lengthOf[position] + 1
  linkOf.add linkOf[target]
  transitions.add initTable[char, int]()
  for key, value in transitions[target]:
    transitions[clone][key] = value
  while position != -1 and transitions[position].getOrDefault(letter) == target:
    transitions[position][letter] = clone
    position = linkOf[position]
  linkOf[target] = clone
  linkOf[^1] = clone

for letter in "ababa":
  extend(letter)

var distinctCount = 0
for state in 1 ..< lengthOf.len:
  distinctCount += lengthOf[state] - lengthOf[linkOf[state]]
echo distinctCount`,
      note: "Prints 9, agreeing with the hand count from the previous layer."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Choosing a string tool from the question",
    hook: `
<p>String problems are decided by two questions: one pattern or many, and does the answer need to be exact?</p>`,
    steps: [
      { text: "One pattern, find where it occurs.", result: "the fallback table, linear time" },
      { text: "Many patterns at once.", result: "build a dictionary tree and follow failure links between its branches" },
      { text: "Substring equality, fast but approximate.", result: "fingerprints" },
      { text: "Count different substrings, or longest repeated piece.", result: "suffix structure — exact and linear" },
      { text: "Parse a format character by character.", result: "a small state machine" }
    ],
    insight: "Exactness and the number of patterns decide the tool before you look at the code.",
    body: `
<p>The repository has one problem of each kind: a single-pattern search, a large dictionary matched against many queries, and a distinct-substring count. In each case the code is short once the tool is named, and painfully long when it is not.</p>
<p><strong>Carry forward:</strong> if the answer is a count of distinct things, do not fingerprint; the collision risk is exactly on the number you are asked to output.</p>`
  }
]);

ACADEMY.addSegments("number-theory", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Every number is built out of primes",
    hook: `
<p>Every whole number bigger than one is a product of primes in exactly one way: 12 is two twos and a three, 35 is five and seven.</p>
<p>That single fact explains almost everything in this chapter. Divisibility, common factors, and counting problems all reduce to which primes appear and how often.</p>`,
    steps: [
      { text: "Check 12.", result: "12 = 2 × 2 × 3" },
      { text: "Check 18.", result: "18 = 2 × 3 × 3" },
      { text: "The largest common factor uses the shared primes.", result: "2 × 3 = 6" },
      { text: "The smallest common multiple uses the maximum power of each.", result: "2² × 3² = 36" },
      { text: "Both answers come from the factorisations, not from dividing repeatedly." }
    ],
    insight: "Common factors and multiples are decided by the prime factorisations, so finding primes efficiently solves both.",
    body: `
<p>The practical question becomes: how do we list primes, and how do we find the factorisation of a number, without doing too much work?</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Crossing out multiples",
    hook: `
<p>To find all primes up to some limit, write the numbers in a row and cross out the multiples of each prime you find. What survives is prime.</p>`,
    steps: [
      { text: "Write 2 to 20 and assume all are prime." },
      { text: "2 is prime. Cross out its multiples: 4, 6, 8, 10, 12, 14, 16, 18, 20." },
      { text: "3 is still standing. Cross out 6, 9, 12, 15, 18.", result: "6, 12 and 18 were already crossed, which is harmless" },
      { text: "Start crossing at 9, not at 3.", result: "multiples below 9 were already crossed by smaller primes" },
      { text: "Continue up to the square root of the limit." },
      { text: "What is left is prime.", result: "2, 3, 5, 7, 11, 13, 17, 19" }
    ],
    insight: "Cross a composite out using its smallest prime factor, and start at that prime squared.",
    body: `
<p>That "start at the square" rule is what keeps the work small. Without it you cross out the same composite many times.</p>`,
    code: [{
      title: "Cross out multiples, then read off the primes",
      lang: "nim",
      text: `proc primesUpTo(limit: int): seq[int] =
  var crossed = newSeq[bool](limit + 1)
  var candidate = 2
  while candidate * candidate <= limit:
    if not crossed[candidate]:
      var multiple = candidate * candidate     # start at the square
      while multiple <= limit:
        crossed[multiple] = true
        multiple += candidate
    candidate += 1
  for value in 2 .. limit:
    if not crossed[value]: result.add value

echo primesUpTo(30)
echo primesUpTo(30).len`,
      note: "Prints the primes up to thirty, then the count ten. Verify by hand: 2, 3, 5, 7, 11, 13, 17, 19, 23, 29."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "How much work crossing out really is",
    hook: `
<p>Crossing out looks expensive because it is two loops. Counting the actual steps shows it is not, and the same count explains many other fast algorithms.</p>`,
    insight: "The outer loop visits primes, and a prime p is crossed out of n/p cells, so the total is a sum over primes, which grows like n log log n.",
    math: `
<p>For each prime <code>p</code>, the inner loop performs about <code>n/p</code> steps. Summing over all primes up to <code>n</code>:</p>
$$
\\sum_{p \\le n} \\frac{n}{p} = n \\sum_{p \\le n} \\frac{1}{p} = \\Theta(n \\log \\log n)
$$
<p>which grows so slowly that for <code>n = 10^7</code> it is only about three times the work of <code>n = 10^6</code> divided by ten. A related sum, over all numbers rather than only primes, gives the harmonic bound:</p>
$$
\\sum_{d=1}^{n} \\left\\lfloor \\frac{n}{d} \\right\\rfloor = n H_n = \\Theta(n \\log n)
$$
<p>This second form is the one you meet when marking the multiples of every number, for example when counting divisors or summing them.</p>`,
    steps: [
      { text: "n = 100: steps are about 100 × (sum of 1/p over primes below 100).", result: "roughly 200 steps" },
      { text: "n = 1,000,000: the same formula grows only by a small factor.", result: "about forty million steps — fine in a fraction of a second" }
    ],
    body: `
<p>So a sieve up to a million costs roughly the same as a few passes over the array, which is why precomputing a table of answers once and answering many questions from it is so effective.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Deciding primality for a nineteen-digit number",
    hook: `
<p>Sieves need the numbers written down. If a single number has nineteen digits, there are far too many to write. A different test is needed, and it is based on a property of primes rather than on division.</p>`,
    steps: [
      { text: "Fermat's observation: for a prime p, any a raised to the power p−1 leaves remainder 1." },
      { text: "So if some a violates that, the number is definitely not prime." },
      { text: "One test catches most composites." },
      { text: "A few carefully chosen bases catch every composite below the 64-bit limit." },
      { text: "Each test is about sixty squarings, so the whole decision takes microseconds." }
    ],
    insight: "Testing a property that all primes satisfy is far cheaper than searching for factors, and with the right bases it is exact for 64-bit numbers.",
    math: `
<p>Write <code>n - 1 = d \\cdot 2^s</code> with <code>d</code> odd. For a candidate base <code>a</code>, compute <code>a^d</code> and then square it up to <code>s</code> times. The number is definitely composite when the chain never reaches <code>1</code> or <code>n-1</code>:</p>
$$
a^d \\not\\equiv 1, \\qquad a^{d \\cdot 2^r} \\not\\equiv n - 1 \\ \\text{for all } 0 \\le r < s
$$
<p>The twelve bases</p>
$$
2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37
$$
<p>give a decision that is correct for every <code>n &lt; 2^{64}</code>, with no randomness at all. The cost is twelve exponentiation chains, each about sixty squarings.</p>`,
    steps: [
      { text: "Test 341, which fools a naive Fermat check." },
      { text: "Base 2 gives a chain that never reaches 340.", result: "declared composite, correctly" },
      { text: "A prime like 13 passes every base." },
      { text: "Twelve bases, no guessing." }
    ],
    body: `
<p>The multiplication step is the practical hazard: two 62-bit numbers multiplied exceed 64 bits, so the arithmetic must double and reduce rather than multiply directly.</p>`,
    code: [{
      title: "Deterministic primality for 64-bit numbers",
      lang: "nim",
      text: `proc mulMod(a, b, m: uint64): uint64 =
  # double and add, avoiding 128-bit intermediate overflow
  var x = a mod m
  var y = b mod m
  while y > 0:
    if (y and 1'u64) == 1'u64:
      result = if result >= m - x: result - (m - x) else: result + x
    x = if x >= m - x: x - (m - x) else: x + x
    y = y shr 1

proc powMod(base, exponent, m: uint64): uint64 =
  result = 1'u64 mod m
  var b = base mod m
  var e = exponent
  while e > 0:
    if (e and 1'u64) == 1'u64: result = mulMod(result, b, m)
    b = mulMod(b, b, m)
    e = e shr 1

proc isPrime(n: uint64): bool =
  if n < 2: return false
  for p in [2'u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]:
    if n == p: return true
    if n mod p == 0: return false
  var d = n - 1
  var s = 0
  while (d and 1'u64) == 0:
    d = d shr 1
    s += 1
  for a in [2'u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]:
    var x = powMod(a, d, n)
    if x == 1 or x == n - 1: continue
    var composite = true
    for _ in 1 ..< s:
      x = mulMod(x, x, n)
      if x == n - 1:
        composite = false
        break
    if composite: return false
  true

echo isPrime(341'u64)        # false
echo isPrime(104729'u64)     # true
echo isPrime(1000000007'u64) # true`,
      note: "Three checks: a composite that fools simpler tests, a modest prime, and a large prime."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Precompute once, answer many times",
    hook: `
<p>The most common shape in this chapter is not a clever single test but a table built once. Many questions then become one lookup.</p>`,
    steps: [
      { text: "Many questions about the number of coprime values.", result: "precompute a table once, answer each question by indexing" },
      { text: "Many questions about the sum of divisors.", result: "walk each divisor's multiples once and accumulate" },
      { text: "One huge number to factor.", result: "the property test above, plus a factoring loop" },
      { text: "Count answers modulo something.", result: "precompute powers and inverse factorials" }
    ],
    insight: "If the same arithmetic will be asked many times, build the table once; if it will be asked once, use a direct test.",
    body: `
<p>Both repository examples follow this rule: a sieve behind many questions, and a 64-bit property test behind a few. The decision is entirely about how many questions arrive.</p>
<p><strong>Carry forward:</strong> count the questions first. One question wants a direct test; a million questions want a table.</p>`
  }
]);

ACADEMY.addSegments("geometry", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Which side of a line",
    hook: `
<p>Three points on a plane. Are they turning left, turning right, or in a straight line? Almost every geometric program ends up asking this question, and answering it with angles leads to rounding errors.</p>
<p>There is an exact answer using only whole numbers.</p>`,
    steps: [
      { text: "Points A(0,0), B(4,0), C(4,3). Start at A, go to B, then to C." },
      { text: "You turned left at B. The area of the triangle is 6." },
      { text: "Now take C(4,−3) instead." },
      { text: "You turned right. The area is still 6, but on the other side." },
      { text: "So the sign of twice the area tells you the direction, and twice the area is a whole number." }
    ],
    insight: "Twice the signed area of a triangle is an exact integer computed from differences of coordinates, and its sign says left or right.",
    body: `
<p>Using this integer instead of an angle avoids every rounding problem, and it is the foundation for hulls, intersections and sweeps.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Building the fence around a set of points",
    hook: `
<p>Given points on a map, wrap a rubber band around them. The band touches only the outermost ones. That outline is the convex hull, and there is a simple way to construct it.</p>`,
    steps: [
      { text: "Sort the points by x, then by y." },
      { text: "Walk left to right, keeping a stack of corners of the lower boundary." },
      { text: "Before adding a new point, check the last two on the stack and the new one." },
      { text: "If they turn the wrong way, the middle one is inside and gets removed." },
      { text: "Repeat the same walk right to left for the upper boundary." },
      { text: "Together they form the closed outline." }
    ],
    insight: "Keep only corners that turn correctly; anything that would make an inward turn is inside the hull.",
    body: `
<p>Run it on five points and you can follow the stack by hand. Each point enters and leaves the stack at most once, so after the sort the walk is linear.</p>`,
    code: [{
      title: "The fence around a set of points",
      lang: "nim",
      text: `import algorithm

type Point = tuple[x, y: int64, id: int]

proc turn(a, b, c: Point): int64 =
  (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)

proc hullOf(points: seq[Point]): seq[Point] =
  var sortedPoints = points
  sortedPoints.sort(proc(a, b: Point): int =
    if a.x != b.x: return cmp(a.x, b.x)
    if a.y != b.y: return cmp(a.y, b.y)
    cmp(a.id, b.id))
  var unique: seq[Point]
  for p in sortedPoints:
    if unique.len == 0 or unique[^1].x != p.x or unique[^1].y != p.y:
      unique.add p
  if unique.len <= 2: return unique

  var lower: seq[Point]
  for p in unique:
    while lower.len >= 2 and turn(lower[^2], lower[^1], p) <= 0:
      discard lower.pop()
    lower.add p
  var upper: seq[Point]
  for i in countdown(unique.len - 1, 0):
    while upper.len >= 2 and turn(upper[^2], upper[^1], unique[i]) <= 0:
      discard upper.pop()
    upper.add unique[i]

  lower.setLen(lower.len - 1)
  upper.setLen(upper.len - 1)
  lower & upper

let corners = hullOf(@[
  (x: 0'i64, y: 0'i64, id: 1), (x: 10'i64, y: 0'i64, id: 2),
  (x: 10'i64, y: 5'i64, id: 3), (x: 3'i64, y: 3'i64, id: 4),
  (x: 0'i64, y: 5'i64, id: 5)])
echo corners.len, " corners"
for c in corners: echo c.id`,
      note: "The middle point is inside the fence and is not reported. Four corners come back."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "The exact formula, and the cases that break it",
    hook: `
<p>Two small rules decide whether a hull program is right or subtly wrong, and both are about boundary cases rather than the main loop.</p>`,
    insight: "Pop only on a strict inward turn if you want to keep collinear boundary points; pop on any non-outward turn if you want only corners.",
    math: `
<p>For three points, twice the signed area is:</p>
$$
2A = (B_x - A_x)(C_y - A_y) - (B_y - A_y)(C_x - A_x)
$$
<p>Its sign gives the turn, and its zero case is collinear. The pop condition therefore decides the whole behaviour:</p>
$$
2A \\le 0 \\ \\text{pop} \\implies \\text{keep only strict corners}
$$
$$
2A &lt; 0 \\ \\text{pop} \\implies \\text{keep collinear boundary points}
$$
<p>Two degenerate cases must also be handled explicitly. One distinct point gives a fence of length zero. All points collinear give a fence that walks out and back, so its length is twice the distance between the two ends:</p>
$$
\\text{perimeter} = 2 \\cdot \\text{distance}(\\text{first}, \\text{last})
$$`,
    steps: [
      { text: "One point only.", result: "length 0, one corner" },
      { text: "Two points.", result: "out and back, so twice the distance" },
      { text: "All collinear.", result: "same as two points: twice the end-to-end distance" },
      { text: "A real polygon.", result: "the ordinary closed walk" }
    ],
    body: `
<p>Repository problems love these cases precisely because they catch programs that only tested a real polygon. Test all four shapes before trusting a hull.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Rotating calipers: the answer is always at a corner",
    hook: `
<p>A classic optimisation asks for the farthest pair of points. Trying all pairs is quadratic.</p>
<p>The answer is always two points on the hull, and as you rotate a direction, the extreme points walk around the hull in order. That means one linear walk finds the best pair.</p>`,
    steps: [
      { text: "Two fingers on a polygon, pushed apart as far as possible." },
      { text: "Rotate the pair together around the shape." },
      { text: "The fingers only move forward; they never need to back up." },
      { text: "Record the largest separation seen while rotating." },
      { text: "One full turn suffices." }
    ],
    insight: "As the direction rotates, the extreme points move monotonically along the hull, so one sweep covers every candidate.",
    body: `
<p>The same idea answers the widest, narrowest and smallest enclosing shapes, which is why it is worth adding to your toolkit once rather than rediscovering it per problem.</p>`,
    code: [{
      title: "Farthest pair on a convex outline",
      lang: "nim",
      text: `type P = tuple[x, y: int64]

proc area2(a, b, c: P): int64 =
  (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)

proc dist2(a, b: P): int64 =
  let dx = a.x - b.x
  let dy = a.y - b.y
  dx * dx + dy * dy

proc farthestPairSq(hull: seq[P]): int64 =
  let m = hull.len
  if m < 2: return 0
  if m == 2: return dist2(hull[0], hull[1])
  var j = 1
  for i in 0 ..< m:
    let nextI = (i + 1) mod m
    while area2(hull[i], hull[nextI], hull[(j + 1) mod m]) > area2(hull[i], hull[nextI], hull[j]):
      j = (j + 1) mod m
    result = max(result, max(dist2(hull[i], hull[j]), dist2(hull[nextI], hull[j])))

let rectangle = @[(x: 0'i64, y: 0'i64), (x: 10'i64, y: 0'i64), (x: 10'i64, y: 5'i64), (x: 0'i64, y: 5'i64)]
echo farthestPairSq(rectangle)`,
      note: "For a 10 by 5 rectangle the farthest pair are opposite corners, whose squared distance is 100 + 25 = 125."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Geometry is mostly careful bookkeeping",
    hook: `
<p>There are only a handful of geometric primitives, and most failures are not geometric at all — they are boundary cases and unit conversions.</p>`,
    steps: [
      { text: "Turn direction and area.", result: "one determinant, exact integers" },
      { text: "Fence around a set of points.", result: "sort, then two monotone walks" },
      { text: "Extreme pairs and widths.", result: "one rotation around the fence" },
      { text: "Count lattice points inside a polygon.", result: "area and boundary counts, combined by a formula" }
    ],
    insight: "Use exact integer arithmetic for every decision, and floating point only for the final printed distance.",
    body: `
<p>The repository's fence problem is deliberately built to contain all four degeneracies, and the polygon-projection problem reduces a continuous rotation to a handful of corner events. In both, the geometry is simple; the care is in the cases.</p>
<p><strong>Carry forward:</strong> decide with integers, print with decimals, and test the degenerate shapes before the general one.</p>`
  }
]);

ACADEMY.addSegments("flows", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Pushing as much as possible through a network",
    hook: `
<p>Water flows from a source through pipes to a destination. Each pipe has a maximum flow. How much can reach the destination?</p>
<p>The answer is not simply the widest pipe, because several pipes share downstream capacity. You have to find routes and keep pushing until none remains.</p>`,
    steps: [
      { text: "Source feeds two pipes, of capacities 3 and 2." },
      { text: "Both feed a single pipe of capacity 3." },
      { text: "Push 3 along the first route.", result: "the shared pipe is now full" },
      { text: "The second route has nothing left to give." },
      { text: "Total flow is 3, not 5 — the shared pipe was the limit." }
    ],
    insight: "The amount that can flow equals the capacity of the narrowest place that every route must pass through.",
    body: `
<p>That statement has a precise form: the maximum flow equals the capacity of the cheapest way to cut the network in two. This chapter builds the algorithm and the habit of using that equality as a correctness check.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Allowing yourself to undo",
    hook: `
<p>The naive approach — find any route with spare capacity and push — can get stuck. A poor early choice may block a better combination.</p>
<p>The fix is elegant: record every push so that it can be taken back.</p>`,
    steps: [
      { text: "Push 2 units along a route that turns out to be wasteful." },
      { text: "Record, alongside each pipe, that 2 units are flowing." },
      { text: "Later, a better route appears that needs part of that pipe going the other way." },
      { text: "Because the push was recorded, it can be reduced." },
      { text: "The algorithm effectively changes its mind at no extra cost." }
    ],
    insight: "Store every push as a reversible record, and an early bad choice costs nothing.",
    body: `
<p>In code, each pipe gets a twin: the forward direction with capacity, and a backward direction with zero. Pushing along one reduces it and increases its twin, which is exactly the record that allows undoing.</p>`,
    code: [{
      title: "Push along a route and record it reversibly",
      lang: "nim",
      text: `type Pipe = object
  to: int
  twin: int        # index of the reverse entry
  spare: int       # capacity still available

var pipes: seq[Pipe]
var outgoing = newSeq[seq[int]](4)

proc addPipe(a, b, capacity: int) =
  outgoing[a].add pipes.len
  pipes.add Pipe(to: b, twin: pipes.len + 1, spare: capacity)
  outgoing[b].add pipes.len
  pipes.add Pipe(to: a, twin: pipes.len - 1, spare: 0)

proc pushAlong(path: seq[int], amount: int) =
  for pipeIndex in path:
    pipes[pipeIndex].spare -= amount
    pipes[pipes[pipeIndex].twin].spare += amount

addPipe(0, 1, 3)
addPipe(0, 2, 2)
addPipe(1, 3, 2)
addPipe(2, 3, 3)
echo "pipes built: ", pipes.len`,
      note: "Each pipe is stored twice, so <code>twin</code> is one XOR away. That pairing is what makes undoing a push a two-line operation."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Why pushing until nothing is left is optimal",
    hook: `
<p>Stopping when no route with spare capacity remains feels like a local stopping rule. It is actually a proof, and the proof comes with a certificate you can check.</p>`,
    insight: "When no route remains, the vertices you can still reach from the source form a cut whose capacity equals the flow you pushed, and no flow can exceed any cut.",
    math: `
<p>Let <code>f</code> be the flow when no route from source to sink has spare capacity. Let <code>S</code> be the set of vertices still reachable from the source using spare capacity, and <code>T</code> the rest. Every pipe from <code>S</code> to <code>T</code> must be full, and every pipe from <code>T</code> to <code>S</code> must be empty, so:</p>
$$
\\text{flow}(f) = \\sum_{\\text{pipe } S \\to T} \\text{capacity} = \\text{capacity of the cut } (S, T)
$$
<p>Every cut bounds every flow from above, so:</p>
$$
\\max \\text{ flow} = \\min \\text{ cut}
$$
<p>This is why the algorithm can stop without doubt: the cut is a witness that nothing more is possible.</p>`,
    steps: [
      { text: "After the last push, mark everything reachable from the source through spare capacity." },
      { text: "The unmarked side is the sink side." },
      { text: "Add up the capacities of pipes crossing from marked to unmarked.", result: "it equals the total pushed" },
      { text: "That equality proves optimality." }
    ],
    body: `
<p>The practical value is that you can print the cut and compare it with the flow when debugging. If they differ, there is a bug in the residual updates, not in the theory.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Sending many units per trip",
    hook: `
<p>The simple version finds one route at a time. Grouping routes by distance and pushing everything possible along each group before moving on makes it much faster.</p>`,
    steps: [
      { text: "Label each vertex with its distance from the source in the spare-capacity network." },
      { text: "Only follow pipes that move one step further away." },
      { text: "Push as much as possible through that restricted network before relabelling." },
      { text: "Each vertex's outgoing pipes are examined once per round, not once per route." },
      { text: "The number of rounds is bounded, so the total work stays near linear on the common inputs." }
    ],
    insight: "Restrict the search to strictly increasing distance and mark each pipe as exhausted once, so no pipe is examined twice in the same round.",
    body: `
<p>This is the standard fast version, and the pair of ideas — distance labels plus an exhausted-pipe marker — is what separates a solution that passes from one that times out on dense inputs.</p>`,
    code: [{
      title: "Distance labels, then push as much as possible",
      lang: "nim",
      text: `const INF = high(int) div 4

type Edge = object
  to, twin, spare: int

var edges: seq[Edge]
var graph = newSeq[seq[int]](0)
var distance: seq[int]
var nextUnused: seq[int]

proc buildGraph(n: int) =
  graph = newSeq[seq[int]](n)
  distance = newSeq[int](n)
  nextUnused = newSeq[int](n)

proc addEdge(a, b, capacity: int) =
  graph[a].add edges.len
  edges.add Edge(to: b, twin: edges.len + 1, spare: capacity)
  graph[b].add edges.len
  edges.add Edge(to: a, twin: edges.len - 1, spare: 0)

proc labelLevels(source, sink: int): bool =
  for i in 0 ..< distance.len: distance[i] = -1
  distance[source] = 0
  var queue = @[source]
  var front = 0
  while front < queue.len:
    let v = queue[front]
    front += 1
    for e in graph[v]:
      if edges[e].spare > 0 and distance[edges[e].to] == -1:
        distance[edges[e].to] = distance[v] + 1
        queue.add edges[e].to
  distance[sink] != -1

proc push(v, sink: int, limit: int): int =
  if v == sink: return limit
  while nextUnused[v] < graph[v].len:
    let e = graph[v][nextUnused[v]]
    let target = edges[e].to
    if edges[e].spare > 0 and distance[target] == distance[v] + 1:
      let sent = push(target, sink, min(limit, edges[e].spare))
      if sent > 0:
        edges[e].spare -= sent
        edges[edges[e].twin].spare += sent
        return sent
    nextUnused[v] += 1
  0

proc maxFlow(source, sink: int): int =
  while labelLevels(source, sink):
    for i in 0 ..< nextUnused.len: nextUnused[i] = 0
    while true:
      let sent = push(source, sink, INF)
      if sent == 0: break
      result += sent

buildGraph(4)
addEdge(0, 1, 3); addEdge(0, 2, 2)
addEdge(1, 2, 1); addEdge(1, 3, 2)
addEdge(2, 3, 3)
echo maxFlow(0, 3)`,
      note: "Prints 3. The shared capacity near the sink is the limit, exactly as described in the opening example."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Modelling is the whole problem",
    hook: `
<p>The algorithm is short and memoryless. The difficulty is always the model: what is a vertex, what is a pipe, and what does one unit of flow represent?</p>`,
    steps: [
      { text: "Assign people to tasks they are willing to do.", result: "source to each person, person to willing tasks, tasks to sink, all capacity one" },
      { text: "Assign with costs.", result: "add a price per pipe and send along the cheapest routes first" },
      { text: "Count maximum non-overlapping placements in a grid where rows and columns conflict.", result: "one side per row segment, one side per column segment, a cell is a pipe" },
      { text: "A vertex with its own limit.", result: "split it into an entry and an exit joined by a pipe of that capacity" }
    ],
    insight: "If one unit of flow does not correspond to exactly one real-world choice, the model is wrong.",
    body: `
<p>The grid problem in this repository is the third kind: cutting each row into obstacle-free stretches and each column into stretches turns every valid cell into a pipe between a row stretch and a column stretch, and the answer is the maximum flow. The assignment problem is the second kind, where the price per pipe forces a cost-aware version.</p>
<p><strong>Carry forward:</strong> draw the network and label what one unit means before writing any code.</p>`
  }
]);

ACADEMY.addSegments("divide-and-conquer", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Split it, solve the pieces, join the answers",
    hook: `
<p>Sorting a big pile of cards by hand is easy if you split it into two halves, sort each, then merge the two sorted halves.</p>
<p>Each half is sorted the same way, until the halves are single cards. The joining is the only real work, and it is linear.</p>`,
    steps: [
      { text: "Eight cards. Split into two piles of four." },
      { text: "Sort each pile of four by splitting it again.", result: "piles of two, then single cards" },
      { text: "Join pairs of single cards into sorted pairs." },
      { text: "Join sorted pairs into sorted fours, then into eight." },
      { text: "Each joining pass touches every card once." }
    ],
    insight: "If splitting halves the work and joining costs one pass, the total is one pass times the number of halvings.",
    body: `
<p>That is the entire idea, and it generalises far beyond sorting. Whenever the join step is cheap, splitting repeatedly is the right shape.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Counting passes: the logarithm appears here",
    hook: `
<p>How many halvings does a pile need before it is single cards? That number is the number of passes, and it is the logarithm of the size.</p>`,
    steps: [
      { text: "1,000 cards." },
      { text: "Halve: 500, 250, 125, 63, 32, 16, 8, 4, 2, 1." },
      { text: "That is ten halvings.", result: "2¹⁰ = 1,024, so ten halvings reach single cards" },
      { text: "Each halving pass touches every card once.", result: "ten passes over a thousand cards" },
      { text: "Total work: about ten thousand touches instead of a million pair comparisons." }
    ],
    insight: "The number of halvings is the base-two logarithm, so a linear pass per level gives n log n in total.",
    math: `
<p>If the work obeys</p>
$$
T(n) = 2\\,T\\!\\left(\\frac{n}{2}\\right) + O(n)
$$
<p>then writing out the recursion gives about <code>\\log_2 n</code> levels, each costing <code>O(n)</code>:</p>
$$
T(n) = O(n \\log n)
$$
<p>Two other shapes matter. If the join is cheaper than linear, the total is dominated by the leaves. If the join is more expensive than linear, the total is dominated by the top level. In all three cases, the comparison of the join cost with <code>n</code> decides the answer.</p>`,
    steps: [
      { text: "Join cost linear, two halves.", result: "n log n — sorting" },
      { text: "Only one half is kept each time.", result: "n — a scan" },
      { text: "Join cost quadratic.", result: "n² — splitting bought nothing" }
    ],
    body: `
<p>That last row is the useful warning. Dividing does not help by itself; it helps when the join is cheap.</p>`
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Splitting a tree so that both sides are small",
    hook: `
<p>Arrays have an obvious middle. Trees do not, which is why tree divide-and-conquer needs a careful choice of where to cut.</p>`,
    insight: "Cut at the vertex that leaves every remaining piece at most half the size; then the recursion can only be logarithmically deep.",
    math: `
<p>Such a vertex always exists. To find it, compute each subtree's size and walk down into whichever child has more than half of the vertices. The walk cannot loop, because at most one child can be that large.</p>
<p>Removing it leaves pieces of size at most <code>n/2</code>, so the recursion depth is bounded:</p>
$$
\\text{depth} \\le \\lfloor \\log_2 n \\rfloor
$$
<p>and each level does work proportional to the piece it is working on:</p>
$$
T(n) = \\sum_{\\text{pieces}} T(\\text{piece}) + O(n) = O(n \\log n)
$$`,
    steps: [
      { text: "A star with one centre and twenty leaves." },
      { text: "Cut at the centre.", result: "twenty pieces of size one — done in one level" },
      { text: "A long chain of twenty nodes." },
      { text: "Cut at the middle.", result: "two chains of ten" },
      { text: "Repeat.", result: "about five levels" }
    ],
    body: `
<p>This is why the technique works on any tree shape, however unbalanced it looks.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Counting pairs across a split",
    hook: `
<p>The most useful pattern is not sorting but counting. Many problems ask "for how many pairs does some property hold", and the answer comes from counting pairs that cross a split.</p>`,
    steps: [
      { text: "Split the list in the middle." },
      { text: "Count pairs entirely in the left half and entirely in the right half by recursion." },
      { text: "Count pairs that cross the split by a linear sweep." },
      { text: "Add the three counts." },
      { text: "If the crossing sweep is linear, the whole thing is n log n." }
    ],
    insight: "Every pair crosses exactly one split during the recursion, so counting crossing pairs at each level counts every pair once.",
    body: `
<p>Counting inversions is the cleanest example: a pair is an inversion exactly when the larger element sits before the smaller one, and a merge can count all such pairs across the split in one sweep.</p>`,
    code: [{
      title: "Counting inversions while merging",
      lang: "nim",
      text: `proc countInversions(values: var seq[int], buffer: var seq[int], left, right: int): int64 =
  if right - left <= 1: return 0
  let mid = (left + right) div 2
  result = countInversions(values, buffer, left, mid) +
           countInversions(values, buffer, mid, right)
  var i = left
  var j = mid
  var k = left
  while i < mid and j < right:
    if values[i] <= values[j]:
      buffer[k] = values[i]
      i += 1
    else:
      # every remaining element on the left is larger than values[j]
      result += int64(mid - i)
      buffer[k] = values[j]
      j += 1
    k += 1
  while i < mid:
    buffer[k] = values[i]; i += 1; k += 1
  while j < right:
    buffer[k] = values[j]; j += 1; k += 1
  for index in left ..< right:
    values[index] = buffer[index]

var data = @[2, 4, 1, 3, 5]
var scratch = newSeq[int](data.len)
echo countInversions(data, scratch, 0, data.len),
     " inversions, sorted: ", data`,
      note: "Prints <code>3 inversions, sorted: @[1, 2, 3, 4, 5]</code>. The three inversions are (2,1), (4,1) and (4,3)."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "The split that makes the join cheap",
    hook: `
<p>The design question is never "should I divide" but "which split makes the join cheap". Three answers cover most problems.</p>`,
    steps: [
      { text: "Split by position.", result: "sorting, inversions, closest pair in one dimension" },
      { text: "Split by balance point in a tree.", result: "path counting, nearest marked node" },
      { text: "Split by value or by transform.", result: "polynomial multiplication, subset convolutions" },
      { text: "Split by time.", result: "offline queries with updates — a third dimension becomes a sweep" }
    ],
    insight: "Choose the split that turns the hard part of the problem into a linear cross step.",
    body: `
<p>The repository's nearest-marked-node problem is the tree case, where cutting at balance points gives every node only a logarithmic number of ancestors to check. The larger-number multiplication problem is the transform case, where the polynomial split turns multiplication into two transforms, a pointwise product, and an inverse transform.</p>
<p><strong>Carry forward:</strong> write down what the join costs. If it is linear, the split will pay; if it is not, rethink the split.</p>`
  }
]);

ACADEMY.addSegments("contest-craft", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Read first, code second",
    hook: `
<p>Most lost points are not lost to hard algorithms. They are lost to a misread statement, an unexpected output format, or a limit nobody checked.</p>
<p>Five minutes of reading before typing saves an hour of debugging after.</p>`,
    steps: [
      { text: "Restate the task in one sentence, in your own words." },
      { text: "Copy the exact input and output shape from the statement." },
      { text: "Write down the largest legal input." },
      { text: "Check the judge page: time limit, memory limit, allowed languages, source cap." },
      { text: "Only now choose an approach." }
    ],
    insight: "The limits are part of the problem statement; reading them is not optional preparation.",
    body: `
<p>The last two items are pure discipline, and they decide more verdicts than any clever idea. One of the repository problems was unsubmittable for hours because the source cap was 512 bytes, and nobody had checked the submit page.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Building a case that breaks your own program",
    hook: `
<p>The sample is designed to be friendly. Your job is to design the opposite.</p>`,
    steps: [
      { text: "The smallest possible input.", result: "empty, or one element" },
      { text: "The largest possible input.", result: "checks speed and memory" },
      { text: "All values equal, or all values sorted, or all reversed.", result: "checks assumptions about order" },
      { text: "Values at the boundary of the stated range.", result: "checks overflow and off-by-one" },
      { text: "An input with no trailing newline, or with Windows line endings.", result: "checks the reader" }
    ],
    insight: "Write the case you would least like to receive, and run it first.",
    body: `
<p>This is exactly the checklist the repository's verification suite automates: boundary cases, structured cases, huge cases, and formatting oddities. Doing it by hand first teaches you what the automation is for.</p>`,
    code: [{
      title: "Compare a fast solution against a brute force on small cases",
      lang: "nim",
      text: `proc fast(values: seq[int]): int =
  var best = 0
  var running = 0
  for v in values:
    running = max(0, running + v)
    best = max(best, running)
  best

proc brute(values: seq[int]): int =
  result = low(int)
  for l in 0 ..< values.len:
    var s = 0
    for r in l ..< values.len:
      s += values[r]
      result = max(result, s)

# systematic small cases, including all-negative input
for a in -2 .. 2:
  for b in -2 .. 2:
    for c in -2 .. 2:
      let sample = @[a, b, c]
      doAssert fast(sample) == brute(sample), "mismatch on " & $sample
echo "all small cases agree"`,
      note: "The nested loops generate every small case, so this either proves agreement on that range or prints the exact failing input."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "The three numbers that decide a submission",
    hook: `
<p>Before submitting, three measurements matter. If any of them is wrong, the verdict is already decided.</p>`,
    insight: "Time, memory and source size are separate budgets; exceeding any one fails, no matter how good the others are.",
    math: `
<p>The local measurement must leave room, because the judge machine is slower and shared:</p>
$$
T_{\\text{local}} \\le 0.60 \\cdot T_{\\text{judge}}
$$
<p>Memory must fit the stated limit with room for the language runtime:</p>
$$
M_{\\text{peak}} \\le 0.75 \\cdot M_{\\text{judge}}
$$
<p>And the file must fit the cap:</p>
$$
\\text{bytes}(\\text{source}) \\le \\text{cap}
$$
<p>The 60 percent rule is not superstition. The judge is compiling, starting processes and running other submissions at the same time.</p>`,
    steps: [
      { text: "Measure the slowest legal case, not the sample." },
      { text: "Multiply the judge limit by 0.6 and compare.", result: "1000 ms limit means staying under 600 ms locally" },
      { text: "Measure peak memory on the largest case." },
      { text: "Measure the source file size against the cap." }
    ],
    body: `
<p>All three are one command each, and together they prevent most time-limit and runtime-error verdicts before the submission exists.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "When a program is wrong but only sometimes",
    hook: `
<p>The hardest failure is the one that appears on one case in fifty. Random testing finds it, and shrinking makes it readable.</p>`,
    steps: [
      { text: "Generate small random inputs and compare against a brute force." },
      { text: "Stop at the first disagreement." },
      { text: "Remove elements one at a time, keeping the disagreement alive." },
      { text: "What remains is the smallest input that still fails." },
      { text: "That input names the bug." }
    ],
    insight: "Shrink the failing case until nothing can be removed without losing the failure; the remainder is the bug written down.",
    body: `
<p>In the example below the bug is a search that starts its best value at zero, which is wrong when every number is negative. The shrinker reduces a five-element failure to the single negative number that proves it.</p>`,
    code: [{
      title: "Find and shrink a failing case automatically",
      lang: "nim",
      text: `proc buggy(values: seq[int]): int =
  var running = 0
  for v in values:
    running = max(0, running + v)
    result = max(result, running)

proc correct(values: seq[int]): int =
  result = low(int)
  for l in 0 ..< values.len:
    var s = 0
    for r in l ..< values.len:
      s += values[r]
      result = max(result, s)

proc shrink(failing: seq[int]): seq[int] =
  result = failing
  var changed = true
  while changed and result.len > 1:
    changed = false
    for i in 0 ..< result.len:
      var trial = result
      trial.delete i
      if buggy(trial) != correct(trial):
        result = trial
        changed = true
        break

let start = @[-5, -2, -9, -1, -4]
doAssert buggy(start) != correct(start)
let smallest = shrink(start)
echo smallest`,
      note: "Prints <code>@[-9]</code>: one negative number is enough to expose the bug, which immediately points at the wrong starting value."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "The loop that turns practice into skill",
    hook: `
<p>The routine below is what the whole book has been building toward. It is boring, it is repeatable, and it is what makes results consistent.</p>`,
    steps: [
      { text: "Read the statement, restate it, write the limits." },
      { text: "Choose the approach from the limits, not from habit." },
      { text: "Write the smallest correct version first." },
      { text: "Test the awkward cases before the sample." },
      { text: "Measure time, memory and source size." },
      { text: "Submit; if rejected, find a counterexample, fix the cause, keep the case as a test." }
    ],
    insight: "A fixed loop beats inspiration: it finds the same classes of mistakes every time, and it can be improved.",
    body: `
<p>Two rules keep the loop honest. After two rejections on the same problem, stop and move on; the expected value of a third guess is negative. And after every problem, write down what actually went wrong — the failure you do not record is the one you repeat.</p>
<p><strong>Carry forward:</strong> the repository's own workflow is this loop made mechanical: an independent brute force, twenty classes of generated cases, a 60 percent timing gate, and one recorded verdict per attempt.</p>`
  }
]);

