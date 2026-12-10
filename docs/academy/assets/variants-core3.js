ACADEMY.addVariants("hashing", [
  {
    key: "chaining",
    name: "Separate chaining",
    tagline: "One short list per bucket; compare inside the list.",
    time: "O(1) expected, O(n) worst",
    space: "O(n)",
    stable: null,
    idea: "<p>Divide the table into buckets. Each bucket holds a small list. Lookup hashes the key, opens that bucket, and compares along the list. As long as the lists stay short, lookup is constant on average.</p>",
    steps: [
      "Hash the key and reduce it modulo the bucket count.",
      "Walk the short list in that bucket comparing keys.",
      "Insert appends to the list; delete removes from it."
    ],
    cost: "<p>With load factor α (items per bucket), the average list length is α, so lookup is O(1 + α) expected. If every key lands in one bucket, it degrades to O(n) — which is exactly what an adversarial test tries to cause.</p>",
    bestWhen: "You need deletion and insertion under a heavy load, or the keys are large objects.",
    code: {
      title: "Buckets of short lists",
      lang: "nim",
      text: `const buckets = 5
var table: array[buckets, seq[(string, int)]]

proc slot(key: string): int =
  var h = 0
  for c in key: h = (h * 31 + ord(c)) mod buckets
  h

proc put(key: string, value: int) =
  let b = slot(key)
  for i in 0 ..< table[b].len:
    if table[b][i][0] == key:
      table[b][i] = (key, value)
      return
  table[b].add (key, value)

proc get(key: string): int =
  for (k, v) in table[slot(key)]:
    if k == key: return v
  -1

put("ada", 3); put("bob", 1); put("cy", 4)
echo get("bob"), " ", get("zed")`,
      note: "Prints <code>1 -1</code>."
    },
    anim: {
      kind: "array",
      title: "Six keys into five buckets",
      frames: [
        { cells: [{ v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }], note: "Five empty buckets." },
        { cells: [{ v: "ada" }, { v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }], note: "<strong>ada</strong> hashes to bucket 0." },
        { cells: [{ v: "ada" }, { v: "—" }, { v: "bob" }, { v: "—" }, { v: "—" }], note: "<strong>bob</strong> hashes to bucket 2." },
        { cells: [{ v: "ada, cy", state: "compare" }, { v: "—" }, { v: "bob" }, { v: "—" }, { v: "—" }], note: "<strong>cy</strong> also lands in bucket 0, so that bucket now holds a two-item list. Comparing along it is the price of the collision." }
      ]
    },
    caseRef: { code: "ADAJOBS", path: "strings-text/ADAJOBS", text: "Grouping queries so repeated lookups stay cheap." }
  },
  {
    key: "open-addressing",
    name: "Open addressing",
    tagline: "One array, no lists: on a collision, look at the next slot.",
    time: "O(1) expected",
    space: "O(n), no pointers",
    stable: null,
    idea: "<p>Keep everything in one flat array. If the slot for a key is taken, step forward until you find the key or an empty slot. It uses one allocation and touches memory in order, which is why it is often faster than chaining despite the probing.</p>",
    steps: [
      "Hash to a starting slot.",
      "Step forward while the slot is occupied by a different key.",
      "Insert into the first empty slot; search the same way."
    ],
    cost: "<p>Below a load factor of about 0.7 the expected number of probes stays small. Above that, clusters grow and probes multiply quickly, so the table must be resized before it fills.</p>",
    bestWhen: "The keys are small and you want one contiguous array with no per-item allocations.",
    code: {
      title: "Linear probing in one array",
      lang: "nim",
      text: `const size = 8
const empty = low(int)

var keys = newSeq[string](size)
var values = newSeq[int](size)
for i in 0 ..< size: values[i] = empty

proc slot(key: string): int =
  var h = 0
  for c in key: h = (h * 31 + ord(c)) mod size
  h

proc put(key: string, value: int) =
  var i = slot(key)
  while values[i] != empty and keys[i] != key:
    i = (i + 1) mod size
  keys[i] = key
  values[i] = value

proc get(key: string): int =
  var i = slot(key)
  while values[i] != empty:
    if keys[i] == key: return values[i]
    i = (i + 1) mod size
  empty

put("ada", 7); put("bob", 9)
echo get("ada"), " ", get("bob"), " ", get("zed")`,
      note: "Prints <code>7 9 0</code>, where zero marks a miss."
    },
    anim: {
      kind: "array",
      title: "Probing forward on a collision",
      frames: [
        { cells: [{ v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }], note: "Eight slots, all empty." },
        { cells: [{ v: "—" }, { v: "—" }, { v: "ada" }, { v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }], note: "ada hashes to slot 2 and lands there." },
        { cells: [{ v: "—" }, { v: "—" }, { v: "ada" }, { v: "bob", state: "compare" }, { v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }], note: "bob also hashes to slot 2, which is taken, so it probes slot 3 and lands there." }
      ]
    },
    caseRef: { code: "SUBST1", path: "strings-text/SUBST1", text: "Deduplicating a large set of keys, where the table layout matters." }
  },
  {
    key: "rolling-hash",
    name: "Polynomial rolling hash",
    tagline: "A fingerprint per prefix, so any substring compares in constant time.",
    time: "O(n) build, O(1) per substring",
    space: "O(n)",
    stable: null,
    idea: "<p>Treat the text as a number written in a large base. Store the fingerprint of every prefix. A substring's fingerprint is the prefix at its end minus the prefix before it, shifted by the right power of the base.</p>",
    steps: [
      "Precompute prefix fingerprints and the powers of the base.",
      "A substring is prefix[r+1] − prefix[l] × base^(length).",
      "Compare two substrings by comparing their fingerprints."
    ],
    cost: "<p>Linear preprocessing, constant time per comparison. The risk is a false match, whose chance grows with the square of the number of comparisons — the reason a large modulus or two moduli are used.</p>",
    bestWhen: "Comparing many substrings, finding the longest repeated piece, or matching one pattern against many positions.",
    code: {
      title: "Prefix fingerprints modulo 2⁶¹ − 1",
      lang: "nim",
      text: `const MOD61 = (1'u64 shl 61) - 1'u64
const BASE = 911382323'u64

proc addM(a, b: uint64): uint64 =
  let s = a + b
  if s >= MOD61: s - MOD61 else: s

proc mulM(a, b: uint64): uint64 =
  let hi = a shr 31
  let lo = a and 0x7FFFFFFF'u64
  let bh = b shr 31
  let bl = b and 0x7FFFFFFF'u64
  let mid = hi * bl + lo * bh
  let r = hi * bh * 2'u64 + (mid shr 30) + ((mid and 0x3FFFFFFF'u64) shl 31) + lo * bl
  let folded = (r and MOD61) + (r shr 61)
  if folded >= MOD61: folded - MOD61 else: folded

var prefix = @[0'u64]
var power = @[1'u64]
proc build(s: string) =
  for c in s:
    power.add mulM(power[^1], BASE)
    prefix.add addM(mulM(prefix[^1], BASE), uint64(ord(c)))

proc subHash(l, len: int): uint64 =
  let shifted = mulM(prefix[l], power[len])
  let value = prefix[l + len]
  if value >= shifted: value - shifted else: value + MOD61 - shifted

build("abracadabra")
echo subHash(0, 4) == subHash(7, 4)`,
      note: "Prints true: both are the fingerprint of abra."
    },
    anim: {
      kind: "array",
      title: "One fingerprint per prefix",
      frames: [
        { cells: [{ v: "a" }, { v: "b" }, { v: "r" }, { v: "a" }, { v: "c" }], note: "Text abrac. Each prefix gets one number." },
        { cells: [{ v: "a", state: "done" }, { v: "b" }, { v: "r" }, { v: "a" }, { v: "c" }], note: "Prefix 'a' → fingerprint of a single letter." },
        { cells: [{ v: "a", state: "done" }, { v: "b", state: "done" }, { v: "r" }, { v: "a" }, { v: "c" }], note: "Prefix 'ab' → previous × base + b." },
        { cells: [{ v: "a", state: "compare" }, { v: "b", state: "compare" }, { v: "r" }, { v: "a", state: "compare" }, { v: "c" }], note: "<strong>Compare 'ab' at 0 with 'ab' at 3:</strong> subtract the prefix before each and shift, then compare two numbers instead of two strings." }
      ]
    },
    caseRef: { code: "SUBST1", path: "strings-text/SUBST1", text: "Substring fingerprints versus the exact structure." }
  },
  {
    key: "zobrist",
    name: "Zobrist fingerprinting (order-insensitive)",
    tagline: "Fingerprint a set or multiset, ignoring order.",
    time: "O(1) per change",
    space: "O(1) per collection",
    stable: null,
    idea: "<p>Give every possible value a fixed random number. Combine the numbers of the present values by exclusive-or for a set, or by addition for a multiset. Adding or removing one value is one operation, and the order never matters.</p>",
    steps: [
      "Fix a random number per value, using a scrambling function so small values do not collide structurally.",
      "Maintain two running values: exclusive-or and modular sum.",
      "Compare two collections by comparing both parts."
    ],
    cost: "<p>Constant time per insert or remove, and constant storage per collection — which is why it fits inside sliding windows and tree nodes.</p>",
    bestWhen: "Comparing collections while they change, such as anagrams in a window or subtree contents.",
    code: {
      title: "Two values describe the whole multiset",
      lang: "nim",
      text: `proc mix(x: uint64): uint64 =
  var z = x + 0x9E3779B97F4A7C15'u64
  z = (z xor (z shr 30)) * 0xBF58476D1CE4E5B9'u64
  z = (z xor (z shr 27)) * 0x94D049BB133111EB'u64
  z xor (z shr 31)

proc fingerprint(values: seq[int]): (uint64, uint64) =
  for v in values:
    let h = mix(uint64(v))
    result[0] = result[0] xor h
    result[1] = result[1] + h

echo fingerprint(@[3, 1, 4, 1]) == fingerprint(@[1, 4, 1, 3])`,
      note: "Prints true: same items, different order."
    },
    anim: {
      kind: "array",
      title: "Order disappears",
      frames: [
        { cells: [{ v: "3", state: "active" }, { v: "1" }, { v: "4" }, { v: "1" }], note: "Collection one. Each value is replaced by its random number." },
        { cells: [{ v: "h(3)", state: "done" }, { v: "h(1)", state: "done" }, { v: "h(4)", state: "done" }, { v: "h(1)", state: "done" }], note: "XOR all four and add them all: two numbers." },
        { cells: [{ v: "1", state: "active" }, { v: "4" }, { v: "1" }, { v: "3" }], note: "Collection two, a reordering." },
        { cells: [{ v: "h(1)", state: "done" }, { v: "h(4)", state: "done" }, { v: "h(1)", state: "done" }, { v: "h(3)", state: "done" }], note: "<strong>Same two numbers.</strong> XOR and addition do not care about order." }
      ]
    },
    caseRef: { code: "DNA", path: "strings-text/DNA", text: "Composition checks without comparing whole strings." }
  }
]);

ACADEMY.registry["hashing"].variantSummary =
  "<p><strong>How to choose:</strong> general dictionary, chaining; small keys and speed, open addressing; substring comparison, a rolling hash with a large modulus; order-insensitive collections, Zobrist. All of them are expected-time structures, so keep an exact fallback for the problems where a wrong answer is unacceptable.</p>";

ACADEMY.addVariants("union-find", [
  {
    key: "quick-find",
    name: "Quick find (flat labels)",
    tagline: "Every item stores its group label directly.",
    time: "O(1) find, O(n) union",
    space: "O(n)",
    stable: null,
    idea: "<p>The simplest possible version: an array where each entry is the group number. Asking whether two items are together is one comparison. Joining two groups means relabelling every member of the smaller group.</p>",
    steps: [
      "Give every item its own label.",
      "To join, relabel every item of one group with the other's label.",
      "To compare, read both labels."
    ],
    cost: "<p>Queries are constant, but each join scans the whole array, so n joins cost n² in the worst case. Fine for tiny inputs, hopeless beyond them.</p>",
    bestWhen: "The number of items is small or there are almost no joins.",
    code: {
      title: "Labels, and one relabelling join",
      lang: "nim",
      text: `var label = @[0, 1, 2, 3]

proc sameGroup(a, b: int): bool = label[a] == label[b]

proc join(a, b: int) =
  let fromLabel = label[b]
  let toLabel = label[a]
  if fromLabel == toLabel: return
  for i in 0 ..< label.len:
    if label[i] == fromLabel: label[i] = toLabel

join(0, 1); join(2, 3); join(1, 2)
echo sameGroup(0, 3)
echo label`,
      note: "Prints true, and the labels are all equal."
    },
    anim: {
      kind: "array",
      title: "Joining by relabelling",
      frames: [
        { cells: [{ v: "0" }, { v: "1" }, { v: "2" }, { v: "3" }], note: "Four items, four labels." },
        { cells: [{ v: "0" }, { v: "0", state: "active" }, { v: "2" }, { v: "3" }], note: "join(0,1): item 1 takes label 0." },
        { cells: [{ v: "0" }, { v: "0" }, { v: "2" }, { v: "2", state: "active" }], note: "join(2,3): item 3 takes label 2." },
        { cells: [{ v: "0" }, { v: "0" }, { v: "0", state: "done" }, { v: "0", state: "done" }], note: "<strong>join(1,2):</strong> the whole second group is relabelled to 0. That scan is the cost of this design." }
      ]
    },
    caseRef: { code: "WINDOW1", path: "geometry-grids/WINDOW1", text: "Grouping pieces, where the join count is large." }
  },
  {
    key: "weighted-quick-union",
    name: "Union by size",
    tagline: "Hang the smaller tree under the bigger root.",
    time: "O(log n) find",
    space: "O(n)",
    stable: null,
    idea: "<p>Instead of relabelling everything, give each item one parent pointer and keep the tree. To join, attach the smaller tree's root to the larger one's root. Then no chain can be longer than the logarithm of the size.</p>",
    steps: [
      "Follow parent pointers to find a root.",
      "Compare the sizes of the two roots.",
      "Attach the smaller root under the larger and add the sizes."
    ],
    cost: "<p>Every time a node's depth increases, the tree it belongs to at least doubles, so depth is at most log₂ n and each lookup costs at most that many steps.</p>",
    bestWhen: "You want a simple structure with a guaranteed logarithmic bound and no recursion.",
    code: {
      title: "Parents plus sizes",
      lang: "nim",
      text: `var parent = @[0, 1, 2, 3, 4, 5, 6, 7]
var size = @[1, 1, 1, 1, 1, 1, 1, 1]

proc find(x: int): int =
  var cur = x
  while parent[cur] != cur: cur = parent[cur]
  cur

proc join(a, b: int) =
  var ra = find(a)
  var rb = find(b)
  if ra == rb: return
  if size[ra] < size[rb]: swap(ra, rb)
  parent[rb] = ra
  size[ra] += size[rb]

join(0, 1); join(2, 3); join(1, 3)
echo find(0) == find(2), " ", size[find(0)]`,
      note: "Prints true 4: one tree of four items."
    },
    anim: {
      kind: "tree",
      title: "Small hanging under large",
      frames: [
        { nodes: [{ id: 0, x: 0.25, y: 0.75 }, { id: 1, x: 0.25, y: 0.25 }, { id: 2, x: 0.75, y: 0.25 }], edges: [], note: "Three separate items, each its own root." },
        { nodes: [{ id: 0, x: 0.25, y: 0.75 }, { id: 1, x: 0.25, y: 0.25 }], edges: [[1, 0, "active"]], note: "join(0,1): equal sizes, so 1 attaches under 0." },
        { nodes: [{ id: 0, x: 0.5, y: 0.8 }, { id: 1, x: 0.25, y: 0.4 }, { id: 2, x: 0.75, y: 0.4 }], edges: [[1, 0], [2, 0, "active"]], note: "join(1,2): now 2's tree is smaller, so it hangs under 0." },
        { nodes: [{ id: 0, x: 0.5, y: 0.8 }, { id: 1, x: 0.2, y: 0.45 }, { id: 2, x: 0.8, y: 0.45 }, { id: 3, x: 0.8, y: 0.15 }], edges: [[1, 0], [2, 0], [3, 2]], note: "Depth stays at most two, however many joins happen." }
      ]
    },
    caseRef: { code: "WINDOW1", path: "geometry-grids/WINDOW1", text: "Component labels maintained without rescanning." }
  },
  {
    key: "path-compression",
    name: "Path compression",
    tagline: "While walking to the root, point everything you pass straight at it.",
    time: "O(α(n)) amortised",
    space: "O(n)",
    stable: null,
    idea: "<p>The walk to the root already visits every node on the path. Set each of their parents directly to the root on the way back, and those nodes answer in one step forever after. Combined with union by size, the cost per operation becomes effectively constant.</p>",
    steps: [
      "Walk up to the root.",
      "On the way, rewrite each parent to point at the root.",
      "Future lookups on those nodes finish in one step."
    ],
    cost: "<p>Amortised inverse-Ackermann, at most four steps for any input that fits in memory. Without union by size, a badly shaped tree can still make a single lookup long, so keep both.</p>",
    bestWhen: "Always — this is the version to write by default.",
    code: {
      title: "Both optimisations together",
      lang: "nim",
      text: `var parent = @[0, 1, 2, 3, 4, 5, 6, 7]
var size = @[1, 1, 1, 1, 1, 1, 1, 1]

proc find(x: int): int =
  var root = x
  while parent[root] != root: root = parent[root]
  var cur = x
  while parent[cur] != root:
    let next = parent[cur]
    parent[cur] = root        # compress
    cur = next
  root

proc join(a, b: int) =
  var ra = find(a)
  var rb = find(b)
  if ra == rb: return
  if size[ra] < size[rb]: swap(ra, rb)
  parent[rb] = ra
  size[ra] += size[rb]

join(0, 1); join(1, 2); join(2, 3)
echo find(3)
echo parent`,
      note: "After find(3), every node on that chain points directly at the root."
    },
    anim: {
      kind: "tree",
      title: "Flattening the path",
      frames: [
        { nodes: [{ id: 0, x: 0.5, y: 0.15 }, { id: 1, x: 0.5, y: 0.4 }, { id: 2, x: 0.5, y: 0.65 }, { id: 3, x: 0.5, y: 0.9 }], edges: [[1, 0], [2, 1], [3, 2, "compare"]], note: "A chain of four. Looking up 3 walks three steps." },
        { nodes: [{ id: 0, x: 0.5, y: 0.15 }, { id: 1, x: 0.25, y: 0.55 }, { id: 2, x: 0.5, y: 0.55 }, { id: 3, x: 0.75, y: 0.55 }], edges: [[1, 0, "active"], [2, 0, "active"], [3, 0, "active"]], note: "<strong>Compressed:</strong> all three now point straight at the root." }
      ]
    },
    caseRef: { code: "BUGLIFE", path: "graphs-trees/BUGLIFE", text: "The same structure with an extra parity bit." }
  },
  {
    key: "parity-dsu",
    name: "Parity union-find",
    tagline: "Track whether two items are on the same side or opposite sides.",
    time: "O(α(n)) amortised",
    space: "O(n)",
    stable: null,
    idea: "<p>Attach one extra bit to each parent link, recording whether this item and its parent are on the same side or opposite sides. While walking to the root, add the bits up. Then a constraint saying two items must differ can be checked, and the structure answers bipartiteness questions.</p>",
    steps: [
      "Find both roots, accumulating the parity along each path.",
      "If the roots match, compare the two parities to detect a contradiction.",
      "Otherwise join the roots and set the link's parity so the constraint holds."
    ],
    cost: "<p>The same near-constant amortised cost as the plain version, with one extra array of bits.</p>",
    bestWhen: "The problem states relationships like different, opposite, or cannot be together.",
    code: {
      title: "Detect an odd cycle",
      lang: "nim",
      text: `var parent = @[0, 1, 2]
var parity = @[0, 0, 0]     # parity to parent

proc find(x: int): (int, int) =
  if parent[x] == x: return (x, 0)
  let (root, up) = find(parent[x])
  parent[x] = root
  parity[x] = parity[x] xor up
  (root, parity[x])

proc mustDiffer(a, b: int): bool =
  var (ra, pa) = find(a)
  var (rb, pb) = find(b)
  if ra == rb: return (pa xor pb) == 1
  parent[rb] = ra
  parity[rb] = pa xor pb xor 1
  true

echo mustDiffer(0, 1)
echo mustDiffer(1, 2)
echo mustDiffer(2, 0)`,
      note: "Prints true, true, then false: the third demand would close an odd cycle."
    },
    anim: {
      kind: "graph",
      title: "Two sides, and the contradiction",
      frames: [
        { nodes: [{ x: 0.2, y: 0.5, label: "0" }, { x: 0.5, y: 0.5, label: "1" }, { x: 0.8, y: 0.5, label: "2" }], edges: [], note: "Three items, no relationships yet." },
        { nodes: [{ x: 0.2, y: 0.5, label: "0", state: "done" }, { x: 0.5, y: 0.5, label: "1" }, { x: 0.8, y: 0.5, label: "2" }], edges: [[0, 1, "done"]], note: "0 and 1 must differ. Recorded as one parity bit." },
        { nodes: [{ x: 0.2, y: 0.5, label: "0", state: "done" }, { x: 0.5, y: 0.5, label: "1", state: "done" }, { x: 0.8, y: 0.5, label: "2" }], edges: [[0, 1, "done"], [1, 2, "done"]], note: "1 and 2 must differ too, so 0 and 2 are on the same side." },
        { nodes: [{ x: 0.2, y: 0.5, label: "0", state: "compare" }, { x: 0.5, y: 0.5, label: "1" }, { x: 0.8, y: 0.5, label: "2", state: "compare" }], edges: [[0, 1, "done"], [1, 2, "done"], [2, 0, "bad"]], note: "<strong>Now 2 and 0 must also differ.</strong> They are already known to be on the same side, so the constraint set contradicts itself." }
      ]
    },
    caseRef: { code: "BUGLIFE", path: "graphs-trees/BUGLIFE", text: "Online bipartiteness with one bit per link." }
  }
]);

ACADEMY.registry["union-find"].variantSummary =
  "<p><strong>How to choose:</strong> relabelling is only for tiny inputs; union by size gives a guaranteed logarithm; add path compression and it becomes effectively constant; add a parity bit when the problem talks about opposite sides or contradictions. Choose union by size plus compression unless you need to <em>undo</em> a join, in which case drop compression and keep a history.</p>";
