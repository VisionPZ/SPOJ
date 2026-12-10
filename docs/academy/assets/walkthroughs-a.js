ACADEMY.addWalkthrough("counting-work", {
  title: "Solving PRIME1 end to end",
  problem: "PRIME1 - Prime Generator",
  path: "number-theory/PRIME1",
  intro: "One problem where the cost model alone rules out the obvious solution, and the fix is a different input size rather than a better constant.",
  steps: [
    { label: "Restate", text: "Read <code>t</code> followed by <code>t</code> ranges <code>[m, n]</code>. Print every prime in each range, one per line, with a blank line after each case. The ranges can reach <code>10^9</code>, but each is short: <code>n - m</code> is at most <code>10^5</code>." },
    { label: "First attempt", text: "Sieve up to <code>n</code> for every case. Cost is O(n log log n) per case with n up to 10^9 - a billion marks per query, and a billion booleans of memory. It is correct and hopeless." },
    { label: "The insight", text: "Primality of x depends only on divisors up to √x, and √(10^9) is 31623. Precompute those primes once. Then a window of at most 10^5 values can be marked with one pass per base prime: the work is proportional to the window, not to the value range." },
    { label: "Algorithm", text: "Sieve <code>2..31623</code>. For each range, allocate <code>marked[0 .. n-m]</code>. For each base prime p with <code>p² ≤ n</code>, start at <code>max(p², ceil(m/p)·p)</code> and mark every multiple inside the window. Finally print unmarked values greater than 1." },
    { label: "Correctness", text: "Any composite x in the window has a prime factor ≤ √x ≤ 31623, and that factor is in the precomputed list, so x is marked. A prime has no such factor, so it is never marked. The <code>max(p², ...)</code> avoids crossing off p itself when p lies inside the window." },
    { label: "Cost", text: "Base sieve O(√N log log √N) once. Per case, O(√N) primes examined and O((n-m+1) log log n) marks written. For 10^5-wide windows this is milliseconds - the same asymptotics as a full sieve, evaluated on a much smaller argument." }
  ],
  code: {
    title: "Complete segmented sieve in Nim",
    lang: "nim",
    text: `proc basePrimes(limit: int): seq[int] =
  var composite = newSeq[bool](limit + 1)
  for value in 2 .. limit:
    if not composite[value]:
      result.add value
      for multiple in countup(value * value, limit, value):
        composite[multiple] = true

proc primesInWindow(low, high: int, base: seq[int]): seq[int] =
  var marked = newSeq[bool](high - low + 1)
  for prime in base:
    if prime * prime > high: break
    var multiple = max(prime * prime, (low + prime - 1) div prime * prime)
    while multiple <= high:
      marked[multiple - low] = true
      multiple += prime
  for value in low .. high:
    if value > 1 and not marked[value - low]:
      result.add value

echo primesInWindow(10, 30, basePrimes(5))`,
    note: "The base sieve needs primes up to √high, not high itself. <code>countup</code> is the stepped range. Running it prints every prime from 11 to 29 - the window was marked with the five primes below √30."
  }
});

ACADEMY.addWalkthrough("io-at-scale", {
  title: "Solving UJ end to end",
  problem: "UJ - Uncle Jack",
  path: "number-theory/UJ",
  intro: "A problem with three limits at once - 1 second, 512 bytes of source, 7501-digit answers - where the solution is chosen by the tightest limit.",
  steps: [
    { label: "Restate", text: "Many lines of <code>N D</code>, terminated by <code>0 0</code>. Print <code>N^D</code> per line. <code>N ≤ 1000</code>, <code>D ≤ 2500</code>, so the biggest answer has 7501 digits." },
    { label: "First attempt", text: "A 64-bit integer overflows after about 19 digits. A full big-integer class in C++ is thousands of bytes - correct, but over the source cap. In Python it is four lines, but the goal here is the C++ path." },
    { label: "The insight", text: "The judge's source limit is 512 bytes, so the I/O strategy is forced: <code>scanf</code> and <code>printf</code> cost the fewest bytes, and the token count is small enough that they are fast. Spend the budget on the limb loop instead." },
    { label: "Algorithm", text: "Keep the number in 840 limbs of base 10^9. For each CD, multiply every limb by N carrying upward; a leftover carry becomes a new limb. Print the top limb bare and every other limb zero-padded to nine digits." },
    { label: "Correctness", text: "After k multiplications the limbs represent N^k: each pass is exactly long multiplication by N, and the carry preserves the value modulo the base while moving the quotient to the next limb. D = 0 leaves 1, which is N^0." },
    { label: "Cost", text: "O(D × M) limb operations per case, M ≤ 834 - about two million operations at the maximum, measured at a few milliseconds. The input parse is O(bytes). The binding resource was source bytes, not time." }
  ],
  code: {
    title: "The submitted program, complete (448 bytes)",
    lang: "cpp",
    text: `#include<cstdio>
int parts[840],nephewCount,cdCount,partCount;
int main(){
while(~scanf("%d%d",&nephewCount,&cdCount)&&(nephewCount|cdCount)){
parts[0]=partCount=1;
while(cdCount--){
long long carry=0;
for(int i=0;i<partCount;i++){
carry+=1LL*parts[i]*nephewCount;
parts[i]=carry%1000000000;
carry/=1000000000;
}
if(carry)parts[partCount++]=carry;
}
printf("%d",parts[--partCount]);
while(partCount--)printf("%09d",parts[partCount]);
puts("");
}
}`,
    note: "<strong>Read it as three ideas:</strong> parse until <code>0 0</code> or EOF (<code>~scanf</code>), multiply limbs with a 64-bit carry, print the top limb bare and the rest padded. Every byte earns its place - indentation was the first thing to go."
  }
});

ACADEMY.addWalkthrough("big-integers", {
  title: "Solving JULKA end to end",
  problem: "JULKA - Julka",
  path: "number-theory/JULKA",
  intro: "Addition and subtraction, but the numbers have up to 100 digits - the complement of UJ's multiplication.",
  steps: [
    { label: "Restate", text: "Ten cases. Each gives the total apples <code>T</code> and how many more Klaudia has, <code>K</code>. Print Klaudia's count then Natalia's. Both numbers can be enormous." },
    { label: "First attempt", text: "Any fixed-width integer type fails: 10^100 needs 333 bits. Reading as a floating-point number loses the exact last digits, which the judge compares byte for byte." },
    { label: "The insight", text: "The algebra is trivial - Klaudia = (T + K) / 2 and Natalia = (T - K) / 2 - so only the arithmetic needs a representation. Keep decimal digits in a sequence, little-endian, and implement add, subtract and halve. Halving is easy because T + K is even." },
    { label: "Algorithm", text: "Parse each string into digits. <code>addBig</code> walks both digit arrays with a carry. <code>half</code> walks from the most significant digit down, carrying the remainder times ten. Natalia is <code>T - Klaudia</code>, which reuses subtraction, or simply <code>T - Klaudia</code> via the same routines." },
    { label: "Correctness", text: "Each routine is the school algorithm on base-10 digits, so by induction on position it computes exactly the integer represented. <code>(T+K)/2 + (T-K)/2 = T</code> and the difference is K, so the two printed values are the required pair." },
    { label: "Cost", text: "O(d) per case for d digits - linear in the input size, which is the best possible since the output itself has d digits." }
  ],
  code: {
    title: "Base-10 digits: add and halve",
    lang: "nim",
    text: `proc normalize(digits: var seq[int]) =
  while digits.len > 1 and digits[^1] == 0:
    digits.setLen(digits.len - 1)

proc addBig(first, second: seq[int]): seq[int] =
  result = newSeq[int](max(first.len, second.len) + 1)
  var carry = 0
  for index in 0 ..< result.len:
    var digit = carry
    if index < first.len: digit += first[index]
    if index < second.len: digit += second[index]
    result[index] = digit mod 10
    carry = digit div 10
  normalize(result)

proc half(value: seq[int]): seq[int] =
  result = newSeq[int](value.len)
  var carry = 0
  for index in countdown(value.len - 1, 0):
    let current = carry * 10 + value[index]
    result[index] = current div 2
    carry = current mod 10
  normalize(result)`,
    note: "Digits are little-endian, so index 0 is the units column. <code>half</code> must run from the most significant digit down - the remainder flows leftward, the opposite direction from addition. That asymmetry between the two routines is the whole lesson."
  }
});

ACADEMY.addWalkthrough("proof-before-code", {
  title: "Solving AGGRCOW end to end",
  problem: "AGGRCOW - Aggressive Cows",
  path: "greedy-search-enumeration/AGGRCOW",
  intro: "Binary search on the answer, where the answer's predicate needs its own proof.",
  steps: [
    { label: "Restate", text: "Given stall positions and C cows, place the cows so the smallest distance between any two is as large as possible. Print that largest minimum distance." },
    { label: "First attempt", text: "Enumerating placements is exponential. But the question 'can we place all cows with distance at least d?' has a yes/no shape, and if it is possible for d it is possible for every smaller d - the predicate is monotone." },
    { label: "The insight", text: "Monotonicity turns optimization into search: binary search the largest feasible d. The remaining work is a linear check - place each cow in the earliest stall that respects d." },
    { label: "Algorithm", text: "Sort the stalls. For a candidate d, sweep left to right: put the first cow in stall 0, and every time a stall is at least d past the last placed cow, place another. If all cows are placed, d is feasible." },
    { label: "Correctness", text: "The greedy check is optimal by exchange: any valid placement can be shifted left to the greedy one without reducing the room for later cows, so if any placement exists the greedy finds one. Binary search then returns the largest feasible d." },
    { label: "Cost", text: "Sort O(n log n), then O(log(maxDistance)) checks of O(n) each: O(n log n + n log D). The upper-mid convention <code>(low + high + 1) div 2</code> is required - with the lower mid and a feasible <code>mid</code>, <code>low</code> would stay put and the loop would never end." }
  ],
  code: {
    title: "The search loop (upper mid, the part that must be right)",
    lang: "nim",
    text: `import algorithm

var stalls = @[1, 2, 4, 8, 9]
let cowCount = 3

proc canPlace(stalls: seq[int], cowCount, gap: int): bool =
  var placedCount = 1
  var lastIndex = 0
  for i in 1 ..< stalls.len:
    if stalls[i] - stalls[lastIndex] >= gap:
      placedCount += 1
      lastIndex = i
      if placedCount >= cowCount: return true
  return cowCount <= 1

stalls.sort(system.cmp[int])
var lowGap = 0
var highGap = stalls[^1] - stalls[0] + 1
while lowGap < highGap:
  let midGap = (lowGap + highGap + 1) div 2
  if canPlace(stalls, cowCount, midGap):
    lowGap = midGap
  else:
    highGap = midGap - 1
echo lowGap`,
    note: "Invariant: the answer is in <code>[lowGap, highGap]</code>. The <code>+1</code> rounds up, so a feasible mid always strictly increases low and the range shrinks. From <code>greedy-search-enumeration/AGGRCOW/solution.nim</code>."
  }
});

ACADEMY.addWalkthrough("prefix-sums", {
  title: "Solving MATSUM end to end",
  problem: "MATSUM - Matrix Summation",
  path: "data-structures/MATSUM",
  intro: "The 2D version of 'sum a range', with updates - the reason prefix tables are not enough.",
  steps: [
    { label: "Restate", text: "An N×N matrix of numbers receives commands: <code>SET x y num</code> changes one cell, <code>SUM x1 y1 x2 y2</code> asks for the sum of a rectangle, <code>END</code> closes the case. Coordinates are 0-based." },
    { label: "First attempt", text: "A plain 2D prefix table answers a rectangle in O(1) but costs O(N²) to rebuild after every SET. With many updates the rebuild dominates." },
    { label: "The insight", text: "A Fenwick tree is a prefix table that can be repaired locally: an update touches O(log N) nodes per axis, and a prefix query reads O(log N) per axis. Do it on both axes and you pay O(log² N) for both operations." },
    { label: "Algorithm", text: "Store <code>tree[i][j]</code> over 1-based indices. A point update walks <code>i += i &amp; -i</code> and <code>j += j &amp; -j</code>. A prefix query walks both downward. A rectangle is inclusion-exclusion over four prefixes." },
    { label: "Correctness", text: "The 1D proof carries over per axis: <code>tree[i][j]</code> aggregates a rectangle that tiles the prefix exactly, so summing the visited nodes gives the prefix, and four prefixes give the rectangle with the standard signs." },
    { label: "Cost", text: "O(N²) memory, O(log² N) per command. For N around 1000 that is a million cells and about 100 operations per command - comfortable." }
  ],
  code: {
    title: "2D Fenwick: update and prefix query",
    lang: "nim",
    text: `const size = 8
var tree = newSeq[seq[int64]](size + 1)
for index in 0 .. size:
  tree[index] = newSeq[int64](size + 1)

proc add(x, y: int, delta: int64) =
  var i = x + 1
  while i <= size:
    var j = y + 1
    while j <= size:
      tree[i][j] += delta
      j += j and -j
    i += i and -i

proc prefix(x, y: int): int64 =
  var i = x + 1
  while i > 0:
    var j = y + 1
    while j > 0:
      result += tree[i][j]
      j -= j and -j
    i -= i and -i

proc rectangle(x1, y1, x2, y2: int): int64 =
  prefix(x2, y2) - prefix(x1 - 1, y2) - prefix(x2, y1 - 1) + prefix(x1 - 1, y1 - 1)`,
    note: "The four-term rectangle is inclusion-exclusion with the same signs as the 1D range sum. <code>tree</code> is <code>(size+1) × (size+1)</code>, and every index is shifted by one because Fenwick is 1-based."
  }
});

ACADEMY.addWalkthrough("two-pointers", {
  title: "Solving WMELON end to end",
  problem: "WMELON - Watermelon",
  path: "geometry-grids/WMELON",
  intro: "A two-dimensional search reduced to many one-dimensional sliding windows.",
  steps: [
    { label: "Restate", text: "A field with fruit at integer cells. Find a rectangle with the smallest area that contains at least the required amount of fruit." },
    { label: "First attempt", text: "Checking every rectangle is O(Dx² · Dy²) - four nested loops over the grid. Too slow even for moderate fields." },
    { label: "The insight", text: "Fix the left and right columns. The fruit inside any row span is now a 1D array, and the best row span is the shortest window whose sum reaches the goal. That is a sliding window, O(rows) per column pair." },
    { label: "Algorithm", text: "Accumulate per-row counts as the right column advances; for each column pair run a window with a bottom index that only moves up. Track the smallest area seen." },
    { label: "Correctness", text: "For fixed columns, the window finds the shortest row span with enough fruit because counts are non-negative: extending can only increase the sum, so once the goal is met the left edge can safely advance. Trying every column pair covers every rectangle." },
    { label: "Cost", text: "O(cols² × rows) instead of O(cols² × rows²) - one quadratic factor removed. The memory is one row array." }
  ],
  code: {
    title: "The shortest window reaching a goal",
    lang: "nim",
    text: `proc shortestSpan(counts: seq[int], goal: int): int =
  result = high(int)
  var left = 0
  var total = 0
  for right in 0 ..< counts.len:
    total += counts[right]
    while total >= goal:
      result = min(result, right - left + 1)
      total -= counts[left]
      left += 1`,
    note: "This is the dual of the longest-window lab: shrink while the condition is <em>satisfied</em> and record the smallest. Both are O(n) because <code>left</code> never moves backward."
  }
});

ACADEMY.addWalkthrough("sorting-and-search", {
  title: "Solving TRANSMIT end to end",
  problem: "TRANSMIT - Transmitters",
  path: "geometry-grids/TRANSMIT",
  intro: "Geometry becomes a linear scan once the points are sorted by angle.",
  steps: [
    { label: "Restate", text: "A transmitter with radius r and a set of points. A semicircle can be rotated freely; count the most points it can cover, boundary included. N ≤ 150." },
    { label: "First attempt", text: "Trying every rotation is continuous, and checking every point per rotation is O(N²) per angle - but worse, the candidate angles are not obvious." },
    { label: "The insight", text: "Only the relative angles matter. A semicircle covers an angular interval of width π, so the best one starts at some point's angle. Sort the angles, duplicate them shifted by 2π to handle the wrap, and slide a window of width π." },
    { label: "Algorithm", text: "Filter points outside the radius. Compute <code>atan2(dy, dx)</code>, sort, append the same angles plus 2π. For each left index advance a right index while the difference is at most π (with a tiny epsilon for points exactly 180° apart), and keep the widest window." },
    { label: "Correctness", text: "For any optimal semicircle, rotate it until its left edge touches the first covered point - coverage can only improve. That configuration is a window starting at a sorted angle, and every such window is examined. The duplicate list makes wrapped windows ordinary intervals." },
    { label: "Cost", text: "O(N log N) per transmitter for the sort, O(N) for the sweep. With N ≤ 150 the sort dominates, and the window scales to thousands of points." }
  ],
  code: {
    title: "Sort angles, duplicate, sweep",
    lang: "nim",
    text: `import algorithm, math

type Point = tuple[x, y: int]

let transmitterX = 0
let transmitterY = 0
let inside = @[(x: 3, y: 4), (x: -1, y: 2), (x: 5, y: -2), (x: -4, y: -3)]

var angles = newSeq[float](inside.len)
for index, point in inside:
  angles[index] = arctan2(float(point.y - transmitterY), float(point.x - transmitterX))
angles.sort(system.cmp[float])
var doubled = angles & angles
for index in 0 ..< angles.len:
  doubled[index + angles.len] += 2 * PI

var best = 0
var right = 0
for left in 0 ..< angles.len:
  if right < left: right = left
  while right < doubled.len and doubled[right] - doubled[left] <= PI + 1e-12:
    right += 1
  best = max(best, right - left)`,
    note: "The epsilon admits points exactly on the diameter, which the statement counts as covered. <code>right</code> never moves backward, so the sweep is linear after the sort."
  }
});

ACADEMY.addWalkthrough("stacks-and-queues", {
  title: "Solving THEATRE end to end",
  problem: "THEATRE - Movie Theatre Madness",
  path: "data-structures/THEATRE",
  intro: "A monotonic stack where the pop rule encodes a physical rule: who blocks whose view.",
  steps: [
    { label: "Restate", text: "Friends sit in one column from back to front with distinct heights. For each friend, find the closest taller friend in front; if nobody is taller, the height is 1. Print the product of those heights modulo 10^9+7." },
    { label: "First attempt", text: "For each friend scan forward until a taller one appears - O(N²) in the worst case, and N can be large." },
    { label: "The insight", text: "Scan front to back and keep a stack of candidates with decreasing heights. A friend is the blocker for everyone shorter behind... precisely: when the current height is h, every stacked friend shorter than h has just found its closest taller blocker - the current one - and can be removed forever." },
    { label: "Algorithm", text: "For each height, pop while the stack top is ≤ h (equal heights are not taller, so they do not block each other). The remaining top is the closest taller friend; if the stack is empty the blocker height is 1. Multiply the blocker into the answer and push the current index." },
    { label: "Correctness", text: "Invariant: the stack holds, in order, exactly the unresolved friends with strictly decreasing heights. The pop rule removes exactly those whose first taller friend is the current one, and no later friend can be closer. The product therefore multiplies each friend's answer once." },
    { label: "Cost", text: "O(N) amortized - each index is pushed once and popped once - and O(N) memory. The product is taken modulo 10^9+7 at every step to avoid overflow." }
  ],
  code: {
    title: "One pass, one stack",
    lang: "nim",
    text: `const modulo = 1000000007
let heights = @[5, 2, 9, 1, 7]

var product = 1'i64
var stack: seq[int]
for index in 0 ..< heights.len:
  while stack.len > 0 and heights[stack[^1]] <= heights[index]:
    stack.setLen(stack.len - 1)
  let blocker = if stack.len > 0: heights[stack[^1]] else: 1
  product = product * int64(blocker) mod modulo
  stack.add index
echo product`,
    note: "Heights are distinct here, but the <code>&lt;=</code> is the correct general rule: an equal height is not taller, so it must not block. Change it to <code>&lt;</code> and equal heights start blocking each other - a classic wrong answer."
  }
});

ACADEMY.addWalkthrough("hashing", {
  title: "Solving SUBST1 end to end",
  problem: "SUBST1 - New Distinct Substrings",
  path: "strings-text/SUBST1",
  intro: "A counting problem where the intuitive hash solution is correct in expectation and dangerous in the worst case.",
  steps: [
    { label: "Restate", text: "For each string, count how many different contiguous substrings it has. Two occurrences of the same text count once." },
    { label: "First attempt", text: "Generate all O(n²) substrings as strings and put them in a set. Correct, but each substring copy costs O(n), for O(n³) total - and memory for every copy." },
    { label: "The insight", text: "Compare substrings by a fingerprint instead of by content. Polynomial prefix hashes let any substring hash be computed in O(1) after O(n) preprocessing, so the set stores one integer per substring: O(n²) hashes, expected O(n²) time." },
    { label: "Algorithm", text: "Precompute prefix hashes and powers. For every start, extend the end and update the hash incrementally, inserting each into a hash set. The set size is the answer." },
    { label: "Correctness", text: "Equal substrings always produce equal hashes, so the count is never too small - but unequal substrings may collide, so it can be too small. The answer is exact only if no collision occurs. For n = 50 000 the O(n²) approach is also too slow; the exact suffix-automaton solution is O(n)." },
    { label: "Cost", text: "O(n²) time and O(n²) memory in the worst case for the hash approach. The lesson is not 'use hashing' but 'know exactly what your hashing assumes'." }
  ],
  code: {
    title: "Distinct substrings by rolling hash",
    lang: "nim",
    text: `import sets

const base = 911382323'u64
let text = "ababa"

var seen = initHashSet[uint64]()
for startIndex in 0 ..< text.len:
  var hash = 0'u64
  for endIndex in startIndex ..< text.len:
    hash = hash * base + uint64(ord(text[endIndex]))
    seen.incl hash
echo seen.len`,
    note: "<code>uint64</code> wraps modulo 2^64, so the modulus is implicit and free. Collisions are the only way this undercounts - and an adversarial test can try to cause them. Use two hashes, or an exact structure."
  }
});

ACADEMY.addWalkthrough("union-find", {
  title: "Solving WINDOW1 end to end",
  problem: "WINDOW1 - Window",
  path: "geometry-grids/WINDOW1",
  intro: "Geometry asks a connectivity question, and union-find is the whole data structure.",
  steps: [
    { label: "Restate", text: "An axis-aligned polygon and an axis-aligned window. Count the separate pieces of the polygon's interior that lie inside the window." },
    { label: "First attempt", text: "Rasterize the window and flood-fill pieces - but coordinates reach 10^4 and the vertex count 5000, so a grid is both large and imprecise at the boundary." },
    { label: "The insight", text: "Sweep a horizontal band between consecutive y-coordinates. Inside a band every piece is a set of x-intervals; two pieces are the same piece if their intervals touch across the band boundary. That is connectivity under merges - union-find." },
    { label: "Algorithm", text: "Cut the plane at every vertex y. For each band, compute the intervals of the polygon interior, label them, and union labels that overlap between adjacent bands. At the end, count distinct roots restricted to the window." },
    { label: "Correctness", text: "The interior is a union of rectangles between consecutive critical y-values, so any connected piece is exactly a connected component of the overlap graph. Union-find computes those components by definition - no search over the grid is needed." },
    { label: "Cost", text: "O((n + k) α(n)) for k interval adjacencies - near linear in the geometry, and no dependence on coordinate magnitude." }
  ],
  code: {
    title: "The DSU core: count connected components of an open grid",
    lang: "nim",
    text: `let open = @[
  @[1, 0, 0, 1],
  @[1, 1, 0, 1],
  @[0, 1, 1, 1]]

var parent: seq[int]
for row in 0 ..< open.len:
  for column in 0 ..< open[row].len:
    if open[row][column] == 1:
      parent.add row * open[row].len + column
    else:
      parent.add -1

proc find(node: int): int =
  var current = node
  while parent[current] != current:
    parent[current] = parent[parent[current]]
    current = parent[current]
  return current

proc unite(first, second: int) =
  let rootA = find(first)
  let rootB = find(second)
  if rootA != rootB:
    parent[rootB] = rootA

for row in 0 ..< open.len:
  for column in 0 ..< open[row].len:
    if open[row][column] == 0:
      continue
    let node = row * open[row].len + column
    if column + 1 < open[row].len and open[row][column + 1] == 1:
      unite(node, node + 1)
    if row + 1 < open.len and open[row + 1][column] == 1:
      unite(node, node + open[row].len)

var componentCount = 0
for node in 0 ..< parent.len:
  if parent[node] >= 0 and find(node) == node:
    componentCount += 1
echo componentCount`,
    note: "WINDOW1's real sweep unions intervals between bands instead of cells, but the shape is identical: create one element per piece, union neighbours, count roots. The grid example keeps the geometry out of the way while showing the DSU idiom."
  }
});
