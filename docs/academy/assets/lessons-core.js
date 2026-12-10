ACADEMY.register({
  id: "prefix-sums",
  stage: "core",
  title: "Prefix Sums & Difference Calculus",
  subtitle: "Abelian group cancellation, 2D inclusion-exclusion, discrete derivatives, and SOS DP.",
  minutes: 20,
  level: 2,
  tags: ["prefix-sums", "difference-array", "inclusion-exclusion", "sos-dp", "nim"],
  objectives: [
    "Identify when an operation forms an Abelian group (allowing O(1) prefix cancellation) vs a mere monoid",
    "Apply discrete integration (P) and discrete differentiation (D) as exact inverse linear operators",
    "Extend prefix accumulation to 2D grids and d-dimensional hypercubes (Sum Over Subsets DP)"
  ],
  body: `
<p>Adding up the same numbers for every question is wasteful. If you store the running totals once, every range question becomes two lookups and a subtraction.</p>
<p>The chapter starts with a shop counting customers, builds the table by hand, then shows when the trick is legal and when it is not.</p>
`,
  lab: "prefix",
  code: [{
    title: "1D, 2D prefix sums and 2D difference array in Nim",
    lang: "nim",
    text: `proc build2DPrefix(grid: seq[seq[int64]]): seq[seq[int64]] =
  let rows = grid.len
  let cols = grid[0].len
  result = newSeq[seq[int64]](rows + 1)
  for r in 0 .. rows: result[r] = newSeq[int64](cols + 1)
  for r in 0 ..< rows:
    var rowRunning = 0'i64
    for c in 0 ..< cols:
      rowRunning += grid[r][c]
      result[r + 1][c + 1] = result[r][c + 1] + rowRunning

proc queryRect(pref: seq[seq[int64]], r1, c1, r2, c2: int): int64 =
  pref[r2 + 1][c2 + 1] - pref[r1][c2 + 1] - pref[r2 + 1][c1] + pref[r1][c1]

let g = @[
  @[3'i64, 1, 4, 1],
  @[5'i64, 9, 2, 6],
  @[5'i64, 3, 5, 8]
]
let p = build2DPrefix(g)
doAssert queryRect(p, 1, 1, 2, 3) == 9 + 2 + 6 + 3 + 5 + 8
echo "2D rect sum [1..2, 1..3] = ", queryRect(p, 1, 1, 2, 3)`,
    note: "<strong>Axis-by-axis accumulation:</strong> Maintaining <code>rowRunning</code> builds <code>P[r+1][c+1]</code> in 2 additions instead of 3."
  }, {
    title: "Sum Over Subsets (SOS DP): 20-dimensional prefix sums in O(d * 2^d)",
    lang: "nim",
    text: `proc sumOverSubsets(values: seq[int64], bits: int): seq[int64] =
  result = values
  let totalMasks = 1 shl bits
  for bit in 0 ..< bits:
    let bitMask = 1 shl bit
    for mask in 0 ..< totalMasks:
      if (mask and bitMask) != 0:
        result[mask] += result[mask xor bitMask]

let f = @[1'i64, 2, 4, 8, 16, 32, 64, 128]
let sos = sumOverSubsets(f, 3)
doAssert sos[0b101] == f[0b000] + f[0b001] + f[0b100] + f[0b101]
echo "SOS(0b101) = ", sos[0b101]`,
    note: "<strong>Why SOS DP is just a prefix sum:</strong> Iterating the outer loop over dimensions <code>bit ∈ 0 ..&lt; d</code> and adding <code>mask xor (1 shl bit)</code> into <code>mask</code> is literally a 1D prefix sum of length 2 along each of the <code>d</code> axes of the hypercube!"
  }],
  caseStudy: {
    code: "CCOST",
    path: "geometry-grids/CCOST",
    title: "Calculate The Cost",
    text: "Given 100,000 weighted points and 50,000 query rectangles on a 10^7 × 10^7 grid, a static 2D prefix array would require 10^14 cells. CCOST decomposes each query rectangle into 4 signed prefix corners F(x, y) via 2D inclusion-exclusion, sorts all points and corners by x, and sweeps a 1D Fenwick tree along compressed y-coordinates in O((N + Q) log N)."
  },
  pitfalls: [
    "Applying prefix subtraction to non-invertible operations like min, max, or gcd.",
    "Off-by-one errors when mixing 0-based inclusive queries [l, r] with 1-padded prefix arrays P[0..n].",
    "Using 32-bit int for prefix sums when N = 10^5 and values reach 10^5 (total sum 10^10 overflows int32).",
    "In SOS DP, putting the mask loop outside and the bit loop inside, which double-counts subsets across dimensions!"
  ],
  practice: [
    { code: "CCOST", path: "geometry-grids/CCOST" },
    { code: "MATSUM", path: "data-structures/MATSUM" },
    { code: "KPSUM", path: "math-combinatorics/KPSUM" }
  ],
  quiz: {
    question: "Why must the outer loop of Sum Over Subsets (SOS DP) iterate over the bit dimension `bit in 0..<d` rather than the mask `mask in 0..<2^d`?",
    options: [
      "Because each stage `bit` assumes both `dp[mask]` and `dp[mask xor 2^bit]` already aggregate all subsets differing only in bits `0 .. bit-1`; reversing the loops mixes partially aggregated states and double-counts",
      "To improve CPU cache locality",
      "Because bitwise XOR is non-associative",
      "Because `1 shl bit` overflows inside the inner loop"
    ],
    answer: 0,
    explanation: "SOS DP is a sequence of d orthogonal 1D prefix passes along the axes of {0,1}^d. Stage `bit` combines two hyperplanes along axis `bit` that have both finished stages `0 .. bit-1`."
  }
});

ACADEMY.register({
  id: "two-pointers",
  stage: "core",
  title: "Two Pointers & Sliding Windows",
  subtitle: "Monotone frontier theorems, two-stack queue reductions, and circular sweeps.",
  minutes: 20,
  level: 2,
  tags: ["two-pointers", "sliding-window", "monotone-frontier", "two-stack-queue"],
  objectives: [
    "Prove the Monotone Frontier Theorem that collapses O(n²) range searches to O(n)",
    "Maintain non-invertible monoid aggregates over a sliding window in O(1) using two-stack queue simulation",
    "Transform circular angle sweeps and 2D submatrix searches into linear two-pointer passes"
  ],
  body: `
<p>Instead of restarting a search at every position, keep a window with two edges and let them move forward only. This chapter shows why that works, when it stops working, and how to recognise a problem where it applies.</p>
<p>The worked example is a small list with a size limit, followed by two harder variants.</p>
`,
  lab: "window",
  code: [{
    title: "Amortized O(1) sliding-window GCD via two-stack monoid queue in Nim",
    lang: "nim",
    text: `proc gcd(a, b: int64): int64 =
  var x = a
  var y = b
  while y != 0:
    let t = x mod y
    x = y
    y = t
  return x

type MonoidQueue = object
  frontVal, frontAgg: seq[int64]
  backVal, backAgg: seq[int64]

proc push(q: var MonoidQueue, v: int64) =
  q.backVal.add v
  let g = if q.backAgg.len == 0: v else: gcd(q.backAgg[^1], v)
  q.backAgg.add g

proc pop(q: var MonoidQueue) =
  if q.frontVal.len == 0:
    while q.backVal.len > 0:
      let v = q.backVal.pop()
      discard q.backAgg.pop()
      q.frontVal.add v
      let g = if q.frontAgg.len == 0: v else: gcd(v, q.frontAgg[^1])
      q.frontAgg.add g
  discard q.frontVal.pop()
  discard q.frontAgg.pop()

proc queryGcd(q: MonoidQueue): int64 =
  if q.frontAgg.len == 0 and q.backAgg.len == 0: return 0
  if q.frontAgg.len == 0: return q.backAgg[^1]
  if q.backAgg.len == 0: return q.frontAgg[^1]
  return gcd(q.frontAgg[^1], q.backAgg[^1])

let arr = @[12'i64, 18, 24, 36, 45, 30]
var mq: MonoidQueue
for i in 0 ..< 3: mq.push(arr[i])
echo "window [0..2] gcd = ", mq.queryGcd()
mq.pop(); mq.push(arr[3])
echo "window [1..3] gcd = ", mq.queryGcd()`,
    note: "<strong>Why two stacks eliminate the O(log n) segment tree factor:</strong> Each element is pushed to <code>backVal</code> once, moved to <code>frontVal</code> once, and popped once—3 monoid operations amortized per element."
  }],
  caseStudy: {
    code: "WMELON",
    path: "geometry-grids/WMELON",
    title: "Watermelon (2D rectangle compression to 1D sliding window)",
    text: "Given fruit counts on a 1000 × 1000 field, find the minimum-area axis-aligned rectangle containing at least K fruits. Enumerating all 4 boundaries is O(R² C²). Fixing the left and right columns reduces the vertical choice to a 1D non-negative array of row sums, where a two-pointer window finds the shortest valid row span for every column pair in O(R) total."
  },
  pitfalls: [
    "Using a sliding window on an array with negative numbers for subarray sum <= K; negative values break hereditary validity and frontier monotonicity.",
    "Resetting right = left on each outer loop iteration instead of keeping right where it stopped.",
    "In circular sweeps (like TRANSMIT), forgetting to duplicate the sorted array with period +2π and cap the window length at N."
  ],
  practice: [
    { code: "WMELON", path: "geometry-grids/WMELON" },
    { code: "TRANSMIT", path: "geometry-grids/TRANSMIT" },
    { code: "ALIEN2", path: "dynamic-programming/ALIEN2" }
  ],
  quiz: {
    question: "How does the two-stack queue maintain an associative, non-invertible operation (such as GCD or matrix product) over a sliding window in amortized O(1) monoid calls?",
    options: [
      "The back stack maintains prefix aggregates from the split point rightward, and when the front stack empties, pouring the back stack into the front stack builds suffix aggregates from the split point leftward",
      "It computes the inverse element modulo a prime",
      "It rebuilds a segment tree whenever the window shifts",
      "It requires the operation to be commutative and idempotent"
    ],
    answer: 0,
    explanation: "At any moment the window is partitioned into frontStack (reversed, holding suffix products up to the split point) and backStack (holding prefix products from the split point to the right end). One product joins the two halves."
  }
});

ACADEMY.register({
  id: "sorting-and-search",
  stage: "core",
  title: "Sorting, Order Statistics & Coordinate Compression",
  subtitle: "Information-theoretic Ω(n log n), radix passes, offline compression, and Meet-in-the-Middle.",
  minutes: 22,
  level: 3,
  tags: ["sorting", "coordinate-compression", "radix-sort", "meet-in-the-middle"],
  objectives: [
    "Prove the decision-tree lower bound log₂(n!) = n log₂ n - n/ln 2 + O(log n) and bypass it with Radix Sort",
    "Compress sparse coordinates in [-10^9, 10^9] onto dense ranks [0 .. k-1] for Fenwick/Segment indexing",
    "Split exponential n = 40 search spaces into two sorted halves of size 2^20 via Meet-in-the-Middle"
  ],
  body: `
<p>Sorting costs time, so why pay it? Because a sorted list answers questions cheaply — about twenty looks instead of a million. This chapter covers the sorting idea, the halving search it enables, and two practical skills that use both.</p>
<p>Each claim is checked on a small list first.</p>
`,
  lab: "mergesort",
  code: [{
    title: "Order-isomorphic coordinate compression in Nim",
    lang: "nim",
    text: `import algorithm

proc compressCoordinates(raw: seq[int64]): tuple[ranks: seq[int], uniqueVals: seq[int64]] =
  var sortedUnique = raw
  sortedUnique.sort(system.cmp[int64])
  var writeIdx = 0
  for i in 0 ..< sortedUnique.len:
    if i == 0 or sortedUnique[i] != sortedUnique[i - 1]:
      sortedUnique[writeIdx] = sortedUnique[i]
      writeIdx += 1
  sortedUnique.setLen(writeIdx)

  var ranks = newSeq[int](raw.len)
  for i, v in raw:
    var lo = 0
    var hi = sortedUnique.len
    while lo < hi:
      let mid = lo + (hi - lo) div 2
      if sortedUnique[mid] < v: lo = mid + 1
      else: hi = mid
    ranks[i] = lo
  return (ranks, sortedUnique)

let pts = @[1000000000'i64, -500, 42, -500, 1000000000]
let (r, u) = compressCoordinates(pts)
echo "ranks: ", r, " unique table: ", u`,
    note: "<strong>Why in-place deduplication matters:</strong> Sorting a copy and compacting distinct elements in one pass allocates zero hash tables and keeps the rank table contiguous for cache-friendly binary searches."
  }, {
    title: "Meet-in-the-Middle subset sum (O(2^(n/2)) with sorted merge)",
    lang: "nim",
    text: `proc generateSubsetSums(arr: openArray[int64]): seq[int64] =
  result = @[0'i64]
  for x in arr:
    let curLen = result.len
    var i = 0
    var j = 0
    var merged = newSeqOfCap[int64](curLen * 2)
    while i < curLen and j < curLen:
      if result[i] <= result[j] + x:
        merged.add result[i]; i += 1
      else:
        merged.add result[j] + x; j += 1
    while i < curLen: merged.add result[i]; i += 1
    while j < curLen: merged.add result[j] + x; j += 1
    result = merged

let leftSums = generateSubsetSums([3'i64, 14, 15, 92, 65])
let rightSums = generateSubsetSums([35'i64, 89, 79, 32, 38])
echo "sorted subset sums generated without O(N log N) sort: ", leftSums.len`,
    note: "<strong>Expert optimization:</strong> Instead of generating <code>2^{n/2}</code> sums and sorting them in <code>O(N log N)</code> with <code>N = 2^{n/2}</code>, merging <code>result</code> with <code>result + x</code> at each item keeps the array sorted in <code>∑_{k=0}^{n/2} 2^k = O(2^{n/2})</code> linear time—removing the logarithmic factor completely!"
  }],
  caseStudy: {
    code: "TRANSMIT",
    path: "geometry-grids/TRANSMIT",
    title: "Transmitters & Angular Sorting",
    text: "Rotating a semicircle of radius R around a transmitter to cover the maximum number of points reduces to sorting all points within distance R by polar angle θ = atan2(dy, dx), appending θ + 2π to unwrap the circle, and running a two-pointer scan for the longest interval with θ[r] - θ[l] ≤ π."
  },
  pitfalls: [
    "Compressing query endpoints [L, R] without also inserting L-1 or R+1 when adjacent empty gaps change the semantics of discrete interval coverage.",
    "Writing a non-transitive comparator (such as return a <= b instead of a < b) in C++ std::sort, which causes out-of-bounds memory corruption.",
    "Sorting 2^20 elements with comparison sort when incremental two-list merge builds the sorted subset-sum array in linear O(2^20) time."
  ],
  practice: [
    { code: "TRANSMIT", path: "geometry-grids/TRANSMIT" },
    { code: "CCOST", path: "geometry-grids/CCOST" },
    { code: "BGSHOOT", path: "data-structures/BGSHOOT" }
  ],
  quiz: {
    question: "How can all 2^(n/2) subset sums of an array be produced in sorted order in O(2^(n/2)) time without an extra log(2^(n/2)) sorting factor?",
    options: [
      "Start with `[0]` and for each new element `x`, merge the already-sorted list `S` with the shifted list `S + x` in linear time",
      "Use quicksort with median-of-three pivoting",
      "Insert all sums into a binary search tree",
      "Use binary search before each insertion"
    ],
    answer: 0,
    explanation: "If S is sorted, then S + x is also sorted. Merging two sorted lists of size 2^k takes 2^{k+1} steps, and summing 2^{k+1} for k = 0 .. n/2 - 1 gives O(2^{n/2}) total work."
  }
});

ACADEMY.register({
  id: "stacks-and-queues",
  stage: "core",
  title: "Monotonic Stacks, Deques & Cartesian Trees",
  subtitle: "Dominance frontiers, largest histogram rectangles, and O(n) Cartesian tree construction.",
  minutes: 22,
  level: 3,
  tags: ["monotonic-stack", "monotonic-deque", "cartesian-tree", "histogram"],
  objectives: [
    "Prove the Pareto-dominance invariant of a monotonic stack and monotonic deque",
    "Solve all-nearest-smaller-values, largest histogram rectangle, and Contribution-to-Sum (∑ min(a[l..r])) in O(n)",
    "Construct the Cartesian tree of a sequence in O(n) using a right-spine monotonic stack"
  ],
  body: `
<p>Many problems ask about the nearest element to the left or right that is somehow better. Most candidates can be thrown away immediately, and a stack is the container that keeps only the ones still useful.</p>
<p>The chapter builds the idea from a queue of people, then shows the two problems where it shines.</p>
`,
  lab: "stack",
  code: [{
    title: "Sum of subarray minimums with asymmetric tie-breaking & Cartesian Tree in Nim",
    lang: "nim",
    text: `proc sumSubarrayMins(a: seq[int64]): int64 =
  let n = a.len
  var leftBound = newSeq[int](n)
  var rightBound = newSeq[int](n)
  var st: seq[int]
  for i in 0 ..< n:
    while st.len > 0 and a[st[^1]] >= a[i]:
      discard st.pop()
    leftBound[i] = if st.len == 0: -1 else: st[^1]
    st.add i
  st.setLen(0)
  for i in countdown(n - 1, 0):
    while st.len > 0 and a[st[^1]] > a[i]:
      discard st.pop()
    rightBound[i] = if st.len == 0: n else: st[^1]
    st.add i
  for i in 0 ..< n:
    let ways = int64(i - leftBound[i]) * int64(rightBound[i] - i)
    result += a[i] * ways

proc buildCartesianTree(a: seq[int]): tuple[root: int, leftChild, rightChild: seq[int]] =
  let n = a.len
  var l = newSeq[int](n)
  var r = newSeq[int](n)
  for i in 0 ..< n: l[i] = -1; r[i] = -1
  var spine: seq[int]
  for i in 0 ..< n:
    var lastPopped = -1
    while spine.len > 0 and a[spine[^1]] > a[i]:
      lastPopped = spine.pop()
    l[i] = lastPopped
    if spine.len > 0:
      r[spine[^1]] = i
    spine.add i
  return (spine[0], l, r)

echo "sum of subarray mins of [3, 1, 2, 4, 1]: ", sumSubarrayMins(@[3'i64, 1, 2, 4, 1])
let ct = buildCartesianTree(@[9, 3, 7, 1, 8, 12, 10, 20, 15, 18, 5])
echo "Cartesian tree root index = ", ct.root`,
    note: "<strong>Verify on duplicates:</strong> On <code>[3, 1, 2, 4, 1]</code>, asymmetric tie-breaking (<code>&gt;=</code> on the left pass, <code>&gt;</code> on the right pass) assigns subarrays containing both <code>1</code>s exclusively to the <em>rightmost</em> <code>1</code>."
  }],
  caseStudy: {
    code: "DRUIDEOI",
    path: "data-structures/DRUIDEOI",
    title: "Fata7y Ya Warda! (Circular Monotonic Stack)",
    text: "N people stand in a circle; for each person, find the closest strictly taller person walking left and walking right. The Nim solution unrolls the circle to length 2N and runs two monotonic decreasing stack passes. Equal heights must be popped (<=) because an equal-height neighbour cannot be the strictly taller blocker."
  },
  pitfalls: [
    "Using symmetric strict comparisons (< on both left and right passes) when counting subarray minimums/maximums, which double-counts subarrays with duplicate extrema.",
    "Popping on < instead of <= in a visibility problem where equal heights block or fail to satisfy strict taller conditions.",
    "In a circular array of length N, unrolling to 2N without taking indices modulo N or capping distances at N."
  ],
  practice: [
    { code: "THEATRE", path: "data-structures/THEATRE" },
    { code: "DRUIDEOI", path: "data-structures/DRUIDEOI" },
    { code: "HISTOGRA", path: "data-structures/HISTOGRA" }
  ],
  quiz: {
    question: "When computing ∑_{l<=r} min(a[l..r]) on an array with duplicate elements, why do we pop on `a[stack.top] >= a[i]` during the left scan and `a[stack.top] > a[i]` during the right scan?",
    options: [
      "Asymmetric comparisons (< on one side, <= on the other) attribute every subarray with tied minimums to a unique canonical index (the rightmost or leftmost tie), preventing both double-counting and omission",
      "To make the right scan run faster than the left scan",
      "Because the stack cannot store duplicate indices",
      "To sort the elements in place"
    ],
    answer: 0,
    explanation: "If two indices i < j have a[i] == a[j] == min(a[l..r]), symmetric bounds would either include [l, r] in both i's and j's ranges or exclude it from both. Asymmetric tie-breaking partitions the subarrays cleanly."
  }
});

ACADEMY.register({
  id: "hashing",
  stage: "core",
  title: "Universal Hashing, Rolling Fingerprints & Anti-Hash Defense",
  subtitle: "Schwartz-Zippel collision bounds, Mersenne 2^61-1 arithmetic, and SplitMix64.",
  minutes: 22,
  level: 3,
  tags: ["hashing", "mersenne-2^61-1", "splitmix64", "zobrist", "schwartz-zippel"],
  objectives: [
    "Bound polynomial hash collision probabilities rigorously via the Schwartz-Zippel Lemma",
    "Implement lock-free, division-free polynomial rolling hashes modulo the Mersenne prime 2^61 - 1",
    "Defeat Thue-Morse anti-hash attacks and unordered_map bucket-collision bombs with SplitMix64 and Zobrist XOR hashes"
  ],
  body: `
<p>A hash table turns a key into a drawer number, so looking something up is one calculation instead of a scan. This chapter covers the counting use you will reach for constantly, and the fingerprint version used to compare long strings.</p>
<p>It also covers the risk: fingerprints can be wrong, and the chapter shows how to estimate that risk before trusting it.</p>
`,
  lab: "hash",
  code: [{
    title: "Division-free Mersenne 2^61 - 1 rolling hash + SplitMix64 Zobrist hash in Nim",
    lang: "nim",
    text: `const MOD61 = (1'u64 shl 61) - 1'u64
const BASE61 = 911382323'u64

proc addMod61(a, b: uint64): uint64 =
  result = a + b
  if result >= MOD61: result -= MOD61

proc subMod61(a, b: uint64): uint64 =
  result = if a >= b: a - b else: a + MOD61 - b

proc mulMod61(a, b: uint64): uint64 =
  let aHi = a shr 31
  let aLo = a and 0x7FFFFFFF'u64
  let bHi = b shr 31
  let bLo = b and 0x7FFFFFFF'u64
  let mid = aHi * bLo + aLo * bHi
  let res = aHi * bHi * 2'u64 + (mid shr 30) + ((mid and 0x3FFFFFFF'u64) shl 31) + aLo * bLo
  result = (res and MOD61) + (res shr 61)
  if result >= MOD61: result -= MOD61

proc splitMix64(x: uint64): uint64 =
  var z = x + 0x9e3779b97f4a7c15'u64
  z = (z xor (z shr 30)) * 0xbf58476d1ce4e5b9'u64
  z = (z xor (z shr 27)) * 0x94d049bb133111eb'u64
  return z xor (z shr 31)

let s = "abracadabra"
var pref = newSeq[uint64](s.len + 1)
var pw = newSeq[uint64](s.len + 1)
pw[0] = 1'u64
for i in 0 ..< s.len:
  pw[i + 1] = mulMod61(pw[i], BASE61)
  pref[i + 1] = addMod61(mulMod61(pref[i], BASE61), uint64(ord(s[i])))

proc subHash(l, r: int): uint64 =
  subMod61(pref[r + 1], mulMod61(pref[l], pw[r - l + 1]))

doAssert subHash(0, 3) == subHash(7, 10)
echo "61-bit Mersenne hash('abra') = ", subHash(0, 3), " splitMix64(42) = ", splitMix64(42)`,
    note: "<strong>Why mulMod61 is fast and portable:</strong> By splitting 61-bit operands at bit 31 (<code>a = aHi · 2³¹ + aLo</code>), every cross product fits inside standard 64-bit unsigned integers without requiring <code>__int128</code> or hardware division."
  }],
  caseStudy: {
    code: "SUBST1",
    path: "strings-text/SUBST1",
    title: "New Distinct Substrings & The Birthday Collision Trap",
    text: "A string of length 50,000 has 1.25 × 10^9 substrings. Hashing them with a single 32-bit modulus (10^9 + 7) fails on almost every test case due to the Birthday Paradox (K^2 / 2M >> 1). Even with 64-bit hashes, O(N^2) distinct inserts exceed the time limit at N = 50,000, motivating the O(N) Suffix Automaton or Suffix Array + LCP."
  },
  pitfalls: [
    "Using a single 32-bit modulus 10^9 + 7 when comparing or deduplicating more than ~3,000 substrings (Birthday Paradox collision rate > 0.5%).",
    "Using unsigned 64-bit overflow (mod 2^64) on open-hack platforms where Thue-Morse strings collide deterministically for every odd base.",
    "Mapping characters 'a'->0 instead of 'a'->1, which gives \"a\", \"aa\", and \"aaa\" the identical hash 0!"
  ],
  practice: [
    { code: "SUBST1", path: "strings-text/SUBST1" },
    { code: "NHAY", path: "strings-text/NHAY" },
    { code: "DNA", path: "strings-text/DNA" }
  ],
  quiz: {
    question: "If you insert K = 10^5 distinct substrings of length L into a hash set using a single prime modulus M = 10^9 + 7, what is the approximate order of the collision probability?",
    options: [
      "Virtually 100% (K² / 2M ≈ 5 >> 1 by the Birthday Paradox), so a single 32-bit hash will silently undercount",
      "Roughly 1 / (10^9 + 7) ≈ 10^-9",
      "Roughly K / M ≈ 10^-4",
      "Exactly 0 because 10^9 + 7 is prime"
    ],
    answer: 0,
    explanation: "The Birthday Paradox governs all-pairs comparisons among K items: there are K(K-1)/2 ≈ 5 × 10^9 pairs, exceeding M = 10^9 + 7 by a factor of 5. You need M ≥ 10^18 (Mersenne 2^61 - 1 or double hashing)."
  }
});

ACADEMY.register({
  id: "union-find",
  stage: "core",
  title: "Disjoint-Set Forests, Potential Potentials & Rollback DSU",
  subtitle: "Inverse-Ackermann α(n), bipartite parity potentials, and offline dynamic connectivity.",
  minutes: 22,
  level: 3,
  tags: ["dsu", "union-find", "bipartite-dsu", "rollback-dsu", "ackermann"],
  objectives: [
    "Implement Union by Size + Path Compression and explain why their combination yields O(α(n))",
    "Augment DSU edges with group potentials (parity / modular distance to root) to maintain online bipartiteness",
    "Build a Rollback DSU (union by size without path compression) to support undo operations in offline divide-and-conquer"
  ],
  body: `
<p>Sometimes the only question is whether two things belong to the same group, after a series of merges. One parent pointer per item answers that in nearly constant time. This chapter builds it from a group of people joining teams, then adds the two habits that keep it fast.</p>
<p>It closes with the restriction that defines the tool: it can join groups but never split them.</p>
`,
  lab: "dsu",
  code: [{
    title: "Potential-augmented Bipartite DSU + Rollback DSU in Nim",
    lang: "nim",
    text: `type BipartiteDSU = object
  parent, sz, parity: seq[int]
  bipartite: bool

proc initBipartiteDSU(n: int): BipartiteDSU =
  result.parent = newSeq[int](n)
  result.sz = newSeq[int](n)
  result.parity = newSeq[int](n)
  result.bipartite = true
  for i in 0 ..< n:
    result.parent[i] = i
    result.sz[i] = 1

proc findRoot(d: var BipartiteDSU, x: int): tuple[root, par: int] =
  if d.parent[x] == x:
    return (x, 0)
  let (r, p) = d.findRoot(d.parent[x])
  d.parent[x] = r
  d.parity[x] = d.parity[x] xor p
  return (r, d.parity[x])

proc addEdge(d: var BipartiteDSU, u, v: int): bool =
  var (ru, pu) = d.findRoot(u)
  var (rv, pv) = d.findRoot(v)
  if ru == rv:
    if (pu xor pv) == 0:
      d.bipartite = false
    return d.bipartite
  if d.sz[ru] < d.sz[rv]:
    swap(ru, rv); swap(pu, pv)
  d.parent[rv] = ru
  d.parity[rv] = pu xor pv xor 1
  d.sz[ru] += d.sz[rv]
  return d.bipartite

var g = initBipartiteDSU(4)
discard g.addEdge(0, 1)
discard g.addEdge(1, 2)
echo "after 0-1-2, bipartite=", g.bipartite
discard g.addEdge(2, 0)
echo "after odd cycle 0-1-2-0, bipartite=", g.bipartite`,
    note: "<strong>Why parity[rv] = pu xor pv xor 1 works:</strong> After attaching <code>rv → ru</code>, the path from <code>v</code> to <code>ru</code> has parity <code>pv xor parity[rv]</code>, which equals <code>pu xor 1</code>—forcing <code>u</code> and <code>v</code> to have opposite colors."
  }],
  caseStudy: {
    code: "WINDOW1",
    path: "geometry-grids/WINDOW1",
    title: "Window (Sweep-Line Component Merging with DSU)",
    text: "To count connected interior fragments of a 5,000-vertex rectilinear polygon clipped to a window without rasterizing a 10,000 × 10,000 grid, WINDOW1 slices the plane into horizontal slabs at vertex y-coordinates and uses a DSU to unite overlapping x-intervals across adjacent slabs."
  },
  pitfalls: [
    "Using path compression inside a Rollback DSU, which mutates O(log n) parent pointers per find and corrupts the O(1) undo stack.",
    "In weighted/parity DSU, reading parity[u] directly without calling findRoot(u) first to compress and update the path to the current root.",
    "Confusing union by rank (height upper bound, incremented by 1 only on equal-rank ties) with union by size (subtree count, always added: sz[a] += sz[b])."
  ],
  practice: [
    { code: "WINDOW1", path: "geometry-grids/WINDOW1" },
    { code: "BUGLIFE", path: "graphs-trees/BUGLIFE" },
    { code: "WORDS1", path: "graphs-trees/WORDS1" }
  ],
  quiz: {
    question: "Why must a Rollback DSU omit path compression and rely solely on Union by Size?",
    options: [
      "Because Union by Size already guarantees O(log n) tree height while modifying only two scalars per union (easy to push onto an undo stack), whereas path compression mutates an arbitrary number of parent pointers during queries",
      "Because path compression changes the number of connected components",
      "Because Union by Size is O(1) worst-case without path compression",
      "Because Rollback DSU only works on trees"
    ],
    answer: 0,
    explanation: "Without path compression, the tree height is still bounded by log₂ n via Union by Size, so find takes O(log n) worst-case without mutating any state, and each union records a single O(1) undo record."
  }
});
