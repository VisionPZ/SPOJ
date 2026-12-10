ACADEMY.addSegments("prefix-sums", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Adding up the same numbers over and over",
    hook: `
<p>A shop owner wants to know how many customers came between any two days of the year. You have a list of daily counts. The obvious answer is: add the days up each time somebody asks.</p>
<p>Ask once and that is fine. Ask a thousand times and you are re-adding the same early days a thousand times. There is a way to answer every question with one subtraction.</p>`,
    steps: [
      { text: "Daily counts for five days.", result: "[3, 1, 4, 1, 5]" },
      { text: "Question: how many in days 2 to 4? Add them.", result: "1 + 4 + 1 = 6" },
      { text: "Now ask again for days 1 to 4, and again for days 3 to 5.", result: "you keep re-adding 1, 4, 1" },
      { text: "Write the running totals instead.", result: "0, 3, 4, 8, 9, 14" },
      { text: "Days 2 to 4 is the running total after day 4 minus the running total before day 2.", result: "9 − 3 = 6 ✓" }
    ],
    insight: "Store the running totals once; then any range answer is two lookups and one subtraction.",
    body: `
<p>Nothing about the numbers changed. We simply paid once to build a table, and every later question became nearly free.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Building the running total table",
    hook: `
<p>Building the table is one pass with one box. Start the box at zero, add each day, and write the box down before moving on.</p>`,
    steps: [
      { text: "Start with the box at 0 and record it.", result: "table = [0]" },
      { text: "Add the first day, 3, and record.", result: "table = [0, 3]" },
      { text: "Add the second day, 1, and record.", result: "table = [0, 3, 4]" },
      { text: "Continue to the end.", result: "table = [0, 3, 4, 8, 9, 14]" },
      { text: "The table has one more entry than the list, because the empty prefix is a real entry.", result: "5 days → 6 entries" }
    ],
    insight: "Recording the empty prefix as zero removes every special case at the left edge of the list.",
    body: `
<p>That extra leading zero is not decoration. It means the question "days 1 to 4" no longer needs its own branch: it is simply table[4] minus table[0], and table[0] is zero.</p>`,
    code: [{
      title: "Build the table and answer a range",
      lang: "nim",
      text: `let days = @[3, 1, 4, 1, 5]

# running[i] = sum of the first i days
var running = newSeq[int](days.len + 1)
for i in 0 ..< days.len:
  running[i + 1] = running[i] + days[i]

proc totalBetween(firstDay, lastDay: int): int =
  # days are 1-based here: firstDay..lastDay inclusive
  running[lastDay] - running[firstDay - 1]

echo running
echo totalBetween(2, 4)   # 1 + 4 + 1
echo totalBetween(1, 5)   # everything`,
      note: "The table prints as <code>@[0, 3, 4, 8, 9, 14]</code>. The two queries print 6 and 14."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "The one condition the trick needs",
    hook: `
<p>The subtraction works because there is a zero we can subtract from. Some operations do not have one: the smallest number in a range cannot be recovered by subtracting two prefixes, because "smallest" cannot be undone.</p>`,
    insight: "Prefix subtraction works exactly for operations that can be undone; for operations that cannot, you need a different structure.",
    math: `
<p>Let the operation be <code>⊕</code> with identity <code>e</code>, and let the prefix table be:</p>
$$P_k = a_0 \\oplus a_1 \\oplus \\cdots \\oplus a_{k-1}, \\qquad P_0 = e$$
<p>For a range to be a difference of two prefixes, we need an inverse <code>P_l^{-1}</code>:</p>
$$a_l \\oplus \\cdots \\oplus a_r = P_l^{-1} \\oplus P_{r+1}$$
<p>So addition and multiplication modulo a prime qualify, and so does exclusive-or, because every value is its own inverse. Minimum, maximum and greatest-common-divisor do <em>not</em>: there is no way to remove a prefix from them. Those need a tree that stores whole ranges, which is a later chapter.</p>`,
    steps: [
      { text: "Addition: is there an inverse?", result: "yes, minus — prefix sums work" },
      { text: "Exclusive-or: is there an inverse?", result: "yes, exclusive-or again — prefix xors work" },
      { text: "Minimum: is there an inverse?", result: "no — a prefix table cannot answer range minimums" }
    ],
    body: `
<p>This single test tells you in advance whether the prefix trick applies to a problem. If the operation has an inverse, you get constant-time range queries. If it does not, budget for a tree.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Two dimensions, and adding to a range instead of reading it",
    hook: `
<p>The same idea extends in two useful directions: to grids, and to the reverse question, where many ranges are updated and the final values are read once.</p>`,
    steps: [
      { text: "In a grid, build running totals along rows first, then down the columns.", result: "every cell holds the total of its top-left rectangle" },
      { text: "To read a rectangle, combine four corner values: add the big one, subtract two strips, add back the corner subtracted twice.", result: "four lookups per rectangle" },
      { text: "For many range additions and one final read, store the differences instead of the totals." },
      { text: "Adding 7 to days 2..4 becomes: add 7 at day 2, subtract 7 after day 4.", result: "two changes instead of three" },
      { text: "At the end, run a cumulative total once to recover all values.", result: "one pass" }
    ],
    insight: "Totals and differences are the same information in two forms; pick the form that matches whether you mostly read or mostly write.",
    body: `
<p>In two dimensions the four-corner rule is the only part that trips people. Write it once, carefully, and test it on a two-by-two rectangle by hand before trusting it on a large grid.</p>`,
    code: [{
      title: "Grid totals and the four-corner rectangle read",
      lang: "nim",
      text: `let grid = @[
  @[3, 1, 4, 1],
  @[5, 9, 2, 6],
  @[5, 3, 5, 8]
]

let rows = grid.len
let cols = grid[0].len

# total[r][c] = sum of the rectangle from (0,0) to (r-1,c-1)
var total = newSeq[seq[int]](rows + 1)
for r in 0 .. rows: total[r] = newSeq[int](cols + 1)
for r in 0 ..< rows:
  var rowRunning = 0
  for c in 0 ..< cols:
    rowRunning += grid[r][c]
    total[r + 1][c + 1] = total[r][c + 1] + rowRunning

proc rectangle(r1, c1, r2, c2: int): int =
  total[r2 + 1][c2 + 1] - total[r1][c2 + 1] - total[r2 + 1][c1] + total[r1][c1]

echo rectangle(1, 1, 2, 3)`,
      note: "Rows and columns are 0-based here. The answer is 9 + 2 + 6 + 3 + 5 + 8 = 33."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "When the question is written as a difference",
    hook: `
<p>A whole family of problems is just this trick in disguise: count the subarrays whose sum equals some target. The trick is to rewrite the condition as equality between two running totals.</p>`,
    steps: [
      { text: "We want the number of stretches whose values add to 3." },
      { text: "A stretch from l to r has sum running[r] − running[l−1]." },
      { text: "Saying that equals 3 is the same as saying running[l−1] = running[r] − 3." },
      { text: "So walk left to right and keep a counting table of the running totals you have already seen." },
      { text: "At each step, add how many times (running[r] − 3) was seen before." }
    ],
    insight: "Turn a range condition into an equality between two prefixes, then count with a table.",
    body: `
<p>This works even when the numbers can be negative, which is exactly where sliding windows fail. It is the standard answer to "count the subarrays with sum k", and it is the same running-total table you built in layer two, used as a lookup instead of a subtraction.</p>
<p>If the data changes between questions, the table must be repaired after each change. That is what the Fenwick tree does, and it is why <code>MATSUM</code> in this repository uses a two-dimensional Fenwick tree rather than a static table.</p>`
  }
]);

ACADEMY.addSegments("two-pointers", [
  {
    level: "Beginner",
    tag: "start here",
    title: "A window that slides instead of restarting",
    hook: `
<p>You want the longest stretch of a list whose values add up to at most ten. The brute-force way tries every start and end, which is a lot of stretches once the list is long.</p>
<p>Instead, imagine a window with a left edge and a right edge. You push the right edge forward to take in a new value. If the window becomes too heavy, you pull the left edge in. Neither edge ever moves backwards.</p>`,
    steps: [
      { text: "Window empty; total 0." },
      { text: "Take 5 in.", result: "total 5, window [5]" },
      { text: "Take 1 in.", result: "total 6, window [5, 1]" },
      { text: "Take 3 in.", result: "total 9, window [5, 1, 3]" },
      { text: "Take 8 in.", result: "total 17, too heavy — pull the left edge: drop 5, total 12; drop 1, total 11; drop 3, total 8" },
      { text: "Continue.", result: "the answer is the longest window seen" }
    ],
    insight: "If adding an item can only make a window worse, then trimming from the left is the only repair needed, and each item enters and leaves at most once.",
    body: `
<p>That last sentence is the whole reason this is fast. The nested-looking loop still runs in one pass, because the left edge never rewinds.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Writing the window as three lines",
    hook: `
<p>Every sliding window has the same three beats: extend the right edge, repair with the left edge, record the answer.</p>`,
    steps: [
      { text: "Extend: add the new element to the running total." },
      { text: "Repair: while the total is over the limit, remove from the left." },
      { text: "Record: the window is now valid, so measure it." },
      { text: "Order matters, and repair uses 'while', never 'if' — the window may need several removals." }
    ],
    insight: "Extend, repair, record. Swap those and the answer silently drifts.",
    body: `
<p>The next layer shows the code. Before you read it, predict what happens for the list <code>[4, 2, 5]</code> with limit 6 and check yourself: the best window is <code>[4, 2]</code>, length two.</p>`,
    code: [{
      title: "Longest window whose sum stays within a limit",
      lang: "nim",
      text: `proc longestWithin(values: seq[int], limit: int): int =
  var left = 0
  var total = 0
  for right in 0 ..< values.len:
    total += values[right]          # extend
    while total > limit:            # repair
      total -= values[left]
      left += 1
    result = max(result, right - left + 1)   # record
  return result

doAssert longestWithin(@[5, 1, 3, 8, 2, 4], 10) == 3
doAssert longestWithin(@[4, 2, 5], 6) == 2
echo "window checks passed"`,
      note: "<code>right - left + 1</code> is the window length because both edges are inclusive."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Why the window never needs to rewind",
    hook: `
<p>The algorithm looks quadratic. It is not. The proof is one sentence about the left edge, and it is worth understanding because it is the same argument used in stacks and deques.</p>`,
    insight: "Count how far each edge moves across the whole run; if that total is at most n, the loop is linear no matter how it is nested.",
    math: `
<p>Let <code>L</code> and <code>R</code> be the final positions of the two edges after the whole run. Both start at <code>0</code>, neither ever decreases, and neither passes the end of the list. The total movement of the two edges is therefore bounded by:</p>
$$\\Delta L + \\Delta R \\le 2n$$
<p>Every iteration of the inner repair loop performs exactly one increment of <code>left</code>. So across the entire execution, the inner loop body runs at most <code>n</code> times in total:</p>
$$\\text{total work} = \\underbrace{n}_{\\text{outer}} + \\underbrace{\\sum \\Delta L}_{\\le\\, n} = O(n)$$
<p>Where the theorem can fail: if the condition is not monotone, the left edge would have to move backwards, and this bound collapses.</p>`,
    steps: [
      { text: "Outer loop advances the right edge exactly n times.", result: "n steps" },
      { text: "Inner loop advances the left edge; across the whole run it advances at most n times.", result: "at most n more steps" },
      { text: "Total.", result: "at most 2n steps — linear" },
      { text: "Now imagine a list with negative numbers and an upper limit on the sum.", result: "a window that was too heavy can become light again, so repair must undo work: the window is invalid" }
    ],
    body: `
<p>The last step is the important warning. With negative values, "too heavy" is not permanent, so the left edge would need to rewind. That is why the prefix-table chapter exists, and why "count subarrays summing to k" uses a table rather than a window.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Counting exactly-k ranges, and windows whose operation cannot be undone",
    hook: `
<p>Two harder questions show up constantly. "Exactly k distinct values" cannot be done with a plain window, because shrinking can drop below k. "Minimum inside the window" cannot be undone either.</p>
<p>Both have clean answers that are worth knowing.</p>`,
    steps: [
      { text: "Exactly k is the same as at most k minus at most k−1.", result: "two easy passes instead of one hard one" },
      { text: "At most k prunes safely, because shrinking can only reduce the count.", result: "a normal window" },
      { text: "For minimums, keep a queue of candidate positions, smallest at the front.", result: "the front is always the window minimum" },
      { text: "When a new value is smaller than the back, the back can never be the minimum again.", result: "remove it at no real cost" }
    ],
    insight: "When a hard condition can be written as the difference of two easy ones, do the two easy ones.",
    body: `
<p>The second trick is the monotonic deque. Each position is added once and removed once, so the minimum of a sliding window costs constant amortised time instead of rescanning.</p>`,
    code: [{
      title: "At most k distinct, twice, to get exactly k",
      lang: "nim",
      text: `proc countAtMost(values: seq[int], k, maxValue: int): int =
  if k <= 0: return 0
  var freq = newSeq[int](maxValue + 1)
  var distinctCount = 0
  var left = 0
  for right in 0 ..< values.len:
    if freq[values[right]] == 0: distinctCount += 1
    freq[values[right]] += 1
    while distinctCount > k:
      freq[values[left]] -= 1
      if freq[values[left]] == 0: distinctCount -= 1
      left += 1
    result += right - left + 1

proc countExactly(values: seq[int], k, maxValue: int): int =
  countAtMost(values, k, maxValue) - countAtMost(values, k - 1, maxValue)

doAssert countExactly(@[1, 2, 1, 2, 3], 2, 5) == 7
echo "exactly-k checks passed"`,
      note: "<code>right - left + 1</code> counts all valid windows ending at <code>right</code>, because every shorter suffix is also valid."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Windows in places that do not look like windows",
    hook: `
<p>The window shows up far from lists of numbers: around a circle of angles, and inside a two-dimensional grid. The key is to rearrange the data until a window is possible.</p>`,
    steps: [
      { text: "Cover the most points with a rotating half-circle.", result: "turn each point into an angle, sort, and slide a window of width half a turn" },
      { text: "The circle wraps around, so a window can straddle the seam." },
      { text: "Fix it by repeating the sorted angles shifted by a full turn.", result: "wrapping windows become ordinary ones" },
      { text: "Best rectangle in a grid with at least k items.", result: "fix the left and right columns, then slide a row window" }
    ],
    insight: "Sort or duplicate the data first, then the window applies unchanged.",
    body: `
<p>This is the pattern used by the repository problems on angles and on grid rectangles. In both, the algorithm is a linear window after an <code>n log n</code> sort, and the sort is what makes the monotonicity true.</p>`
  }
]);

ACADEMY.addSegments("sorting-and-search", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Why bother sorting",
    hook: `
<p>Sorting costs time. Why would you ever pay it?</p>
<p>Because an unsorted list answers "is this value here?" by looking at everything. A sorted list answers it by looking at about twenty places out of a million. Sort once, ask a thousand questions cheaply.</p>`,
    steps: [
      { text: "Search a list of one thousand unsorted values.", result: "up to 1,000 checks" },
      { text: "Look them up in sorted order instead.", result: "about 10 checks per question" },
      { text: "Ask a hundred questions.", result: "100,000 checks versus 1,000 checks — the sort already paid for itself" },
      { text: "Sorting a thousand values costs about 10,000 steps." }
    ],
    insight: "Sorting is a purchase: you pay once and every later question becomes cheap.",
    body: `
<p>The same purchase enables a lot of other cheap operations: finding duplicates, finding the closest pair, merging two lists, and scanning with two pointers.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Halving, and the one rule that keeps it correct",
    hook: `
<p>Every sorted search does the same thing: look at the middle, decide which half cannot contain the answer, and throw that half away.</p>`,
    steps: [
      { text: "Values: 2, 5, 8, 12, 16, 23, 38, 56. Looking for 23." },
      { text: "Middle is 12. 23 is larger, so the left half cannot contain it." },
      { text: "Remaining: 16, 23, 38, 56." },
      { text: "Middle is 23. Found." },
      { text: "Three looks instead of eight.", result: "and for a million values it is twenty looks" }
    ],
    insight: "Each look must eliminate at least one candidate, or the loop can stall forever.",
    body: `
<p>When you write the loop, the danger is the rounding. If the middle can equal the lower bound, and the code then sets the lower bound to the middle, the range never shrinks. The next layer makes that impossible by construction.</p>`,
    code: [{
      title: "Find the first value that is at least a target",
      lang: "nim",
      text: `proc firstAtLeast(values: seq[int], target: int): int =
  var low = 0
  var high = values.len
  while low < high:
    let mid = low + (high - low) div 2
    if values[mid] < target:
      low = mid + 1
    else:
      high = mid
  return low

let sorted = @[2, 5, 8, 12, 16, 23, 38, 56]
echo firstAtLeast(sorted, 23)   # index 5
echo firstAtLeast(sorted, 20)   # index 5, the first value above 20
echo firstAtLeast(sorted, 100)  # 8, i.e. past the end`,
      note: "Half-open bounds <code>[low, high)</code> remove the ambiguity entirely: the loop ends exactly when the two meet."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Why no comparison sort can beat n log n",
    hook: `
<p>Sorting by comparing pairs has a hard ceiling, and the argument is unusually clean: it is a counting argument, not an algorithm.</p>`,
    insight: "A comparison answers one yes-or-no question, so every comparison sequence is a path in a binary tree, and the tree needs enough leaves for every possible ordering.",
    math: `
<p>There are <code>n!</code> possible orderings of <code>n</code> distinct values, and the sort must distinguish all of them. Each comparison has two outcomes, so a decision tree of depth <code>h</code> has at most <code>2^h</code> leaves. We need:</p>
$$2^h \\ge n! \\implies h \\ge \\log_2(n!)$$
<p>and by Stirling's approximation:</p>
$$\\log_2(n!) = n \\log_2 n - \\frac{n}{\\ln 2} + O(\\log n) = \\Omega(n \\log n)$$
<p>So any comparison sort needs at least <code>n log n</code> comparisons in the worst case. To beat it you must stop comparing pairs and look at the digits or bits of the values directly — that is radix sort, and it needs the values to be small integers.</p>`,
    steps: [
      { text: "n = 10 values: possible orderings.", result: "10! = 3,628,800" },
      { text: "Comparisons needed at minimum.", result: "log₂(3,628,800) ≈ 22" },
      { text: "n = 1,000,000.", result: "about 20 million comparisons, no matter what clever comparison sort you use" }
    ],
    body: `
<p>This bound is why "just write a faster quicksort" cannot rescue a design. If the sort is the bottleneck and the values are small integers, count them instead of comparing them.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Compressing coordinates and searching over an answer",
    hook: `
<p>Two practical skills turn sorting into a tool you reach for without thinking: squeezing huge coordinates into a small range, and searching over answers rather than arrays.</p>`,
    steps: [
      { text: "Coordinates range up to a billion, but only 100,000 distinct values appear.", result: "sort the distinct values and replace each with its rank" },
      { text: "The ranks keep the order and fit in a small array.", result: "do all further work on ranks" },
      { text: "A question asks for the smallest capacity that finishes the work in D days." },
      { text: "Checking a capacity is easy; larger capacities never need more days.", result: "so binary search the capacity" },
      { text: "About thirty checks instead of trying every capacity." }
    ],
    insight: "When the answers are ordered and the check is cheap, search the answers themselves.",
    body: `
<p>Coordinate compression is what makes tree structures usable on huge ranges. Searching the answer is what makes optimisation problems solvable without cleverness — provided the check is monotone, which you must verify, not assume.</p>`,
    code: [{
      title: "Squeeze huge coordinates into small ranks",
      lang: "nim",
      text: `import algorithm

proc compress(raw: seq[int64]): tuple[rank: seq[int], values: seq[int64]] =
  var ordered = raw
  ordered.sort(system.cmp[int64])
  var distinctValues: seq[int64]
  for v in ordered:
    if distinctValues.len == 0 or distinctValues[^1] != v:
      distinctValues.add v
  result.values = distinctValues
  for v in raw:
    var low = 0
    var high = distinctValues.len
    while low < high:
      let mid = low + (high - low) div 2
      if distinctValues[mid] < v: low = mid + 1
      else: high = mid
    result.rank.add low

let points = @[1_000_000_000'i64, -500'i64, 42'i64, -500'i64]
let packed = compress(points)
echo packed.rank      # @[3, 0, 2, 0]
echo packed.values    # @[-500, 42, 1000000000]`,
      note: "Equal coordinates get equal ranks, and the order is preserved, which is all later structures need."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Sorting first changes the algorithm",
    hook: `
<p>Many problems stop being hard the moment the data is sorted. The sort is not a preliminary chore; it is the step that makes the rest possible.</p>`,
    steps: [
      { text: "Which points can one rotating half-circle cover?", result: "sort by angle, then one linear window" },
      { text: "Which two numbers are closest together?", result: "sort, then compare neighbours only" },
      { text: "Which rectangles contain which labels?", result: "sort by one coordinate, sweep the other with a tree" },
      { text: "Are there duplicate records?", result: "sort, then look at neighbours" }
    ],
    insight: "Before inventing a structure, ask whether sorting makes the question trivial; it usually does.",
    body: `
<p>The repository problems for angles and for grid rectangles both follow this shape. In each, an <code>n log n</code> sort is followed by one linear pass, and the linear pass is only correct because the data is ordered.</p>
<p><strong>Carry forward:</strong> sort when you will ask many order-dependent questions of the same data; use a heap when the data keeps changing.</p>`
  }
]);

ACADEMY.addSegments("stacks-and-queues", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Who is still relevant",
    hook: `
<p>People stand in a queue to buy tickets. You want, for each person, the nearest person behind them who is strictly taller.</p>
<p>For the tallest person, everyone behind is shorter, so the answer is nobody. For a very short person, the answer is probably the very next person. Keeping every person who has ever appeared would be wasteful — most of them can never be the answer again.</p>`,
    steps: [
      { text: "People, front to back: 5, 2, 9, 1, 7." },
      { text: "Person 1 is 5. Nobody behind has been considered yet." },
      { text: "Person 2 is 2. Shorter than 5, so 5 stays a candidate for people further back." },
      { text: "Person 3 is 9. Taller than both 5 and 2, so those two can never be the nearest taller person for anyone later." },
      { text: "Drop them and keep 9.", result: "the candidate list shrinks instead of growing" }
    ],
    insight: "When a new value dominates an older one — closer to the future and better in the way that matters — the older one is useless forever.",
    body: `
<p>That rule is the engine behind a whole family of linear algorithms. The container that holds the still-relevant candidates in order is a stack.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Next greater value, in one pass",
    hook: `
<p>Now turn the question around: for each position, what is the next value to its right that is larger? The stack holds positions whose answer is still unknown.</p>`,
    steps: [
      { text: "Values 2, 5, 3, 7. Start: stack empty." },
      { text: "Read 2. Nobody to compare, so remember position 1.", result: "stack: [1]" },
      { text: "Read 5. It is larger than the value at position 1, so 5 is that position's answer. Remember 2.", result: "answer[1] = 5, stack: [2]" },
      { text: "Read 3. Smaller than 5, so it cannot answer position 2. Remember it.", result: "stack: [2, 3]" },
      { text: "Read 7. Larger than both 3 and 5, so it answers positions 3 and 2.", result: "answer[3] = 7, answer[2] = 7" },
      { text: "Whatever remains on the stack at the end has no larger value to its right.", result: "answer[4] = none" }
    ],
    insight: "Push every position once; pop it at most once, when its answer arrives.",
    body: `
<p>Read that as a single loop: while the top of the stack is smaller than the new value, it has found its answer and leaves. Then push the new position.</p>`,
    code: [{
      title: "Next greater value, one pass, one stack",
      lang: "nim",
      text: `proc nextGreater(values: seq[int]): seq[int] =
  result = newSeq[int](values.len)
  for i in 0 ..< result.len: result[i] = -1
  var stack: seq[int]     # positions whose answer is unknown
  for i in 0 ..< values.len:
    while stack.len > 0 and values[stack[^1]] < values[i]:
      result[stack.pop()] = values[i]
    stack.add i

echo nextGreater(@[2, 5, 3, 7, 4, 6])`,
      note: "Prints <code>@[5, 7, 7, -1, 6, -1]</code>. The last element has no larger value to its right, so it stays −1."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Why one pass is enough",
    hook: `
<p>The loop looks quadratic because of the inner while. The same counting argument as the sliding window shows it is not.</p>`,
    insight: "Each position is pushed exactly once and popped at most once, so the inner loop does at most n units of work in total.",
    math: `
<p>Let <code>p</code> be the number of pushes and <code>q</code> the number of pops during the whole run. Every push happens exactly once per position, and a pop can only remove something that was pushed:</p>
$$p = n, \\qquad q \\le p = n$$
<p>So the total number of inner-loop iterations across the entire algorithm is bounded by <code>n</code>:</p>
$$\\text{total work} = \\underbrace{n}_{\\text{pushes}} + \\underbrace{q}_{\\le\\, n} = O(n)$$
<p>This is the same amortised style of argument as before, and it is why a nested loop can still be linear.</p>`,
    steps: [
      { text: "Count pushes for a list of 1,000 values.", result: "exactly 1,000" },
      { text: "Count pops over the whole run.", result: "at most 1,000, because only pushed items can pop" },
      { text: "Total loop iterations.", result: "at most 2,000" }
    ],
    body: `
<p>Here is the practical value: once you can recognise this counting argument, you stop being afraid of nested loops and start looking for whether each item enters and leaves a structure only a constant number of times.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "The largest rectangle, and a window whose minimum cannot be undone",
    hook: `
<p>Two classic problems are the same stack in disguise: the largest rectangle inside a row of bars, and the minimum inside a sliding window.</p>`,
    steps: [
      { text: "Bars of heights 2, 1, 5, 6, 2, 3. For each bar, the best rectangle using it as the shortest bar needs the nearest shorter bar on each side." },
      { text: "That is exactly a next-smaller lookup, so the same stack finds both bounds." },
      { text: "A height-5 bar with a height-6 bar beside it can extend to width two.", result: "area 10, the best in this row" },
      { text: "For a sliding window minimum, keep the same idea but also drop the front when it leaves the window." },
      { text: "The front of the container is then always the window minimum." }
    ],
    insight: "The stack stores the still-useful positions in the order their answers will be found; a deque adds an expiry at the front.",
    body: `
<p>Two small details decide correctness. Pop on <code>&lt;=</code>, not <code>&lt;</code>, when equal heights must not block each other. And in a circular version of the problem, repeat the array twice and cap distances at the original length.</p>`,
    code: [{
      title: "Largest rectangle in a row of bars",
      lang: "nim",
      text: `proc largestRectangle(heights: seq[int64]): int64 =
  var stack: seq[int]
  let n = heights.len
  for i in 0 .. n:
    # the extra 0 at the end forces every remaining bar to be processed
    let here = if i == n: 0'i64 else: heights[i]
    while stack.len > 0 and heights[stack[^1]] >= here:
      let h = heights[stack.pop()]
      let leftEdge = if stack.len == 0: -1 else: stack[^1]
      result = max(result, h * int64(i - leftEdge - 1))
    stack.add i

doAssert largestRectangle(@[2'i64, 1, 5, 6, 2, 3]) == 10
doAssert largestRectangle(@[2'i64, 4]) == 4
echo "rectangle checks passed"`,
      note: "The sentinel 0 at the end is what makes the trailing bars pop, so no separate cleanup pass is needed."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Spotting a stack problem",
    hook: `
<p>Stack problems rarely announce themselves. The signal is in the wording: something about the nearest element that satisfies a one-way property.</p>`,
    steps: [
      { text: "Wording contains 'nearest larger', 'nearest smaller', 'first one to the left that blocks'.", result: "monotonic stack" },
      { text: "Wording contains 'largest area', 'longest span before something smaller'.", result: "monotonic stack with both bounds" },
      { text: "Wording contains 'minimum of every window'.", result: "monotonic deque" },
      { text: "Wording contains 'matched brackets', 'undo', 'nesting'.", result: "plain stack" }
    ],
    insight: "Name the pattern from the wording, then the code is twelve lines.",
    body: `
<p>The repository problems on sight lines, circular queues and sliding-window dynamic programming all reduce to this. Once you see the shape, the implementation is mechanical and the only remaining question is the tie-breaking rule for equal values.</p>`
  }
]);

ACADEMY.addSegments("hashing", [
  {
    level: "Beginner",
    tag: "start here",
    title: "A wardrobe with numbered drawers",
    hook: `
<p>You need to answer "have I seen this word before?" millions of times. Comparing against a growing list would get slower and slower.</p>
<p>Instead, imagine a wardrobe. A small calculation turns each word into a drawer number, and the word is stored in that drawer. To check whether a word is known, do the same calculation and look in that one drawer.</p>`,
    steps: [
      { text: "Six words, five drawers. Each word is turned into a drawer number." },
      { text: "Store the word there." },
      { text: "To look it up, compute the drawer number again and open that drawer." },
      { text: "Usually the drawer holds one word, so the check is instant." },
      { text: "Sometimes two words land in the same drawer.", result: "then the drawer holds a short list, and you compare within it" }
    ],
    insight: "One small calculation replaces a scan over everything, as long as the drawers stay roughly equally full.",
    body: `
<p>The whole cost story is about how full the drawers get. Fill them evenly and lookups stay nearly constant; pile everything into one drawer and you are back to scanning.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Counting occurrences with a table",
    hook: `
<p>The most common use is not storing words but counting them. The table maps each key to a number, and "add one" is all you need.</p>`,
    steps: [
      { text: "Read the first word and count it.", result: "table: {ada: 1}" },
      { text: "Second word is new.", result: "{ada: 1, bob: 1}" },
      { text: "Third word is 'ada' again.", result: "{ada: 2, bob: 1}" },
      { text: "At the end, the table answers every frequency question directly." }
    ],
    insight: "Store a count per key and the frequency question becomes one lookup.",
    body: `
<p>Two language notes save real debugging time. Looking up a missing key must not throw: use the "get or default" form. And the iteration order of a table is unspecified, so never let your answer depend on it.</p>`,
    code: [{
      title: "Counting words with a table",
      lang: "nim",
      text: `import tables

var counts = initTable[string, int]()
for word in ["ada", "bob", "ada", "cy", "ada"]:
  counts[word] = counts.getOrDefault(word) + 1

echo counts["ada"]
echo counts.getOrDefault("zed")`,
      note: "Prints 3 and then 0. The default form is what makes the first line safe for a key that has not been seen."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Fingerprints: comparing long things cheaply",
    hook: `
<p>Sometimes the key is not a word but a long stretch of a string, and there are millions of stretches to compare. Comparing them character by character is too slow, so we compare a short number computed from each stretch instead.</p>
<p>That number is a fingerprint. Two stretches almost always get different fingerprints, and equal stretches always get the same one.</p>`,
    insight: "A fingerprint turns comparison of long things into comparison of short numbers, at the price of a tiny chance of a false match.",
    math: `
<p>Treat a stretch of text as a number written in a base <code>B</code>, then keep only the remainder modulo a large prime <code>M</code>:</p>
$$H = \\left( s_0 B^{k-1} + s_1 B^{k-2} + \\cdots + s_{k-1} \\right) \\bmod M$$
<p>Prefix fingerprints let any stretch be computed in constant time:</p>
$$H(l, r) = \\left( P_{r+1} - P_l \\cdot B^{\\,r-l+1} \\right) \\bmod M$$
<p>The chance that two different stretches share a fingerprint is roughly <code>1/M</code> per pair. But when comparing <code>K</code> stretches there are about <code>K^2/2</code> pairs, so the chance of at least one false match grows as:</p>
$$\\frac{K^2}{2M}$$
<p>With <code>K = 10^5</code> and a 32-bit modulus <code>M ≈ 10^9</code>, that ratio is about five: a false match is essentially certain. With a 61-bit modulus it is negligible.</p>`,
    steps: [
      { text: "One comparison with a 32-bit modulus.", result: "false-match chance about 10⁻⁹" },
      { text: "A hundred thousand stretches, so about five billion pairs.", result: "false-match chance far above one — guaranteed trouble" },
      { text: "Same comparison with a 61-bit modulus.", result: "chance about 10⁻⁹ overall — safe" }
    ],
    body: `
<p>This is why experienced competitors use a large modulus, or two moduli at once. It is not superstition; it is the arithmetic above.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Order-insensitive fingerprints for sets and multisets",
    hook: `
<p>A text fingerprint depends on order. Sometimes you want to know whether two collections contain the same items, ignoring order. Then a different kind of fingerprint is needed.</p>`,
    steps: [
      { text: "Give every possible value a fixed random 64-bit number.", result: "a lookup table of fingerprints, one per value" },
      { text: "Combine the numbers of the present values with exclusive-or.", result: "ignores order, and cancels pairs" },
      { text: "To keep track of how many times each value appears, combine them by adding instead.", result: "order-insensitive, multiplicities preserved" },
      { text: "Two collections are probably equal when both combinations match." }
    ],
    insight: "Exclusive-or fingerprints sets; modular addition fingerprints multisets. Both are order-blind and constant-time to update.",
    body: `
<p>The great advantage is that these fingerprints can be updated incrementally: adding or removing one element is one exclusive-or or one addition. That is what makes them usable inside sliding windows and dynamic tree structures.</p>`,
    code: [{
      title: "Order-insensitive multiset fingerprint",
      lang: "nim",
      text: `proc mix(x: uint64): uint64 =
  # a fixed scramble so small integers do not collide by structure
  var z = x + 0x9E3779B97F4A7C15'u64
  z = (z xor (z shr 30)) * 0xBF58476D1CE4E5B9'u64
  z = (z xor (z shr 27)) * 0x94D049BB133111EB'u64
  z xor (z shr 31)

proc fingerprint(values: seq[int]): tuple[xorPart, sumPart: uint64] =
  for v in values:
    let h = mix(uint64(v))
    result.xorPart = result.xorPart xor h
    result.sumPart = result.sumPart + h

let a = @[3, 1, 4, 1]
let b = @[1, 4, 1, 3]
doAssert fingerprint(a) == fingerprint(b)   # same items, different order
echo fingerprint(a).sumPart`,
      note: "The two lists are reorderings of each other, so both parts of the fingerprint agree."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Hashing is a bet; know what you are betting",
    hook: `
<p>A fingerprint answer is a very likely answer, not a proof. Whether that is acceptable depends on the problem, and the repository offers a pointed example.</p>`,
    steps: [
      { text: "Problem asks how many different substrings a text has." },
      { text: "The fingerprint approach inserts every substring fingerprint into a set.", result: "fast and simple, but a false match silently undercounts" },
      { text: "The text is 50,000 characters, so there are 1.25 billion substrings.", result: "also too many to insert one by one" },
      { text: "The exact solution builds a suffix structure and counts without guessing.", result: "linear time and no collision risk" }
    ],
    insight: "Use fingerprints when a vanishing error is acceptable; switch to an exact structure when a silent undercount would be wrong.",
    body: `
<p>Both answers teach something. The fingerprint one teaches you to estimate collision risk before trusting it. The exact one teaches you that when the count itself is the answer, and the data is adversarial, a provable structure is worth the extra code.</p>
<p><strong>Decision rule:</strong> small inputs or a single comparison — fingerprints are fine. Large deduplication or counting distinct structures — reach for the exact structure.</p>`
  }
]);

ACADEMY.addSegments("union-find", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Who belongs to which group",
    hook: `
<p>People keep forming teams. The only question you ever need to answer is "are these two people on the same team?"</p>
<p>You do not care how the teams formed or what the whole team is. One representative per team is enough: everyone points to their captain, and the captain points to nobody.</p>`,
    steps: [
      { text: "Everybody starts as their own captain.", result: "eight separate teams" },
      { text: "Two people join up: one becomes captain of the other.", result: "seven teams" },
      { text: "To check whether two people are teammates, follow pointers until they stop." },
      { text: "Same stopping point means same team." }
    ],
    insight: "Store one parent per person; two people are together exactly when following parents leads to the same person.",
    body: `
<p>That is the entire data structure. Everything else is bookkeeping to keep the pointer chains short.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Joining teams without building long chains",
    hook: `
<p>If you always make the first person the captain, chains can grow long: a member of eight teams could need seven steps to reach the top. Two habits prevent that.</p>`,
    steps: [
      { text: "Habit one: when joining two teams, hang the smaller team under the bigger one's captain." },
      { text: "Team of 1 joins team of 7.", result: "the single person points at the big captain — chains stay short" },
      { text: "Habit two: when you walk to the captain, make everyone you passed point straight at the captain." },
      { text: "Next time those people answer in one step instead of three." }
    ],
    insight: "Hang small under large, and flatten as you walk; together they keep every lookup nearly constant.",
    body: `
<p>The flattening step is where the speed comes from. It costs nothing extra, because you were already walking that path to find the captain.</p>`,
    code: [{
      title: "Eight people, three joins, two questions",
      lang: "nim",
      text: `var parent = newSeq[int](8)
var size = newSeq[int](8)
for i in 0 ..< 8:
  parent[i] = i
  size[i] = 1

proc find(x: int): int =
  var cur = x
  while parent[cur] != cur:
    parent[cur] = parent[parent[cur]]   # flatten while walking
    cur = parent[cur]
  cur

proc join(a, b: int) =
  var ra = find(a)
  var rb = find(b)
  if ra == rb: return
  if size[ra] < size[rb]: swap(ra, rb)
  parent[rb] = ra
  size[ra] += size[rb]

join(0, 1)
join(2, 3)
join(1, 3)
echo find(0) == find(2)   # true: 0,1,3,2 are one team
echo find(0) == find(5)   # false`,
      note: "Prints <code>true</code> then <code>false</code>. The four people who joined form one team; person 5 never joined anyone."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Nearly constant, and why",
    hook: `
<p>The two habits are not merely practical. They bound the work in a way that has a name, and the bound is so small it is effectively constant.</p>`,
    insight: "Hanging small trees under large ones bounds the depth by the logarithm of the size, and flattening makes later walks even shorter, so the amortised cost per operation is essentially one.",
    math: `
<p>Consider the first habit alone. Every time a person's captain changes, the new team is at least twice as large as the old one, because the smaller team is the one that moves:</p>
$$\\text{size}_{\\text{new}} \\ge 2 \\cdot \\text{size}_{\\text{old}}$$
<p>Doubling at most <code>\\log_2 n</code> times gives a depth bound:</p>
$$\\text{depth} \\le \\lfloor \\log_2 n \\rfloor$$
<p>Adding the second habit lowers the amortised cost further, to the inverse Ackermann function <code>\\alpha(n)</code>, which is at most four for any input that could ever be stored in a computer:</p>
$$T(m, n) = \\Theta(m \\cdot \\alpha(n)) \\approx \\Theta(m)$$
<p>In plain terms: a million joins and lookups take about a million units of work, not a million times a chain length.</p>`,
    steps: [
      { text: "One million people, hanging small under large.", result: "chains never longer than about twenty" },
      { text: "Add flattening while walking.", result: "almost every later lookup is one step" },
      { text: "Total for a million operations.", result: "about a million units — linear in the operations" }
    ],
    body: `
<p>This is why union-find appears inside fast solutions to problems that look unrelated: minimum spanning trees, connected components, and grouping equal objects.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "When the groups must respect a condition",
    hook: `
<p>Sometimes joining groups is not enough: you also need to know whether two people are on the <em>same side</em> or <em>opposite sides</em>. Two-colouring a graph is the classic case.</p>`,
    steps: [
      { text: "Store, alongside each parent link, whether this person and their captain are on the same side or opposite sides." },
      { text: "When walking to the captain, add up those parities along the way." },
      { text: "When joining two people who must be on opposite sides, set the new link so that fact holds." },
      { text: "If a new constraint contradicts what is already known, the groups cannot be two-coloured." }
    ],
    insight: "Attach one extra bit to each link, and union-find can answer consistency questions as well as membership ones.",
    body: `
<p>This is the tool behind the classic "is this graph bipartite" and "can these equality-and-inequality statements all hold" problems. The extra bit costs almost nothing and converts a membership structure into a constraint structure.</p>`,
    code: [{
      title: "Union-find that also tracks same-side and opposite-side",
      lang: "nim",
      text: `var parent = newSeq[int](6)
var size = newSeq[int](6)
var oppositeToParent = newSeq[int](6)   # 0 same side, 1 opposite side

for i in 0 ..< 6:
  parent[i] = i
  size[i] = 1

proc find(x: int): tuple[root, parity: int] =
  if parent[x] == x:
    return (x, 0)
  let (root, parity) = find(parent[x])
  parent[x] = root
  oppositeToParent[x] = oppositeToParent[x] xor parity
  (root, oppositeToParent[x])

proc addOpposite(a, b: int): bool =
  var (ra, pa) = find(a)
  var (rb, pb) = find(b)
  if ra == rb:
    return (pa xor pb) == 1      # already consistent?
  if size[ra] < size[rb]:
    swap(ra, rb)
    swap(pa, pb)
  parent[rb] = ra
  oppositeToParent[rb] = pa xor pb xor 1
  size[ra] += size[rb]
  true

echo addOpposite(0, 1)   # true
echo addOpposite(1, 2)   # true
echo addOpposite(2, 0)   # false: that would close an odd cycle`,
      note: "The third call fails because 0 and 2 are already on the same side, so demanding they be opposite contradicts the earlier joins."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Groups under merges, never under splits",
    hook: `
<p>Union-find is fast precisely because it refuses to do one thing. Recognising that restriction is how you know when to reach for it.</p>`,
    steps: [
      { text: "Question is 'are these connected' after a series of joins.", result: "union-find" },
      { text: "Question is 'how many groups are left'.", result: "union-find, counting merges" },
      { text: "Question is 'what is the cheapest way to connect everything'.", result: "sort edges, union-find to skip cycles — that is Kruskal" },
      { text: "Question needs to undo a join as well.", result: "union-find cannot; keep a rollback log or use another approach" }
    ],
    insight: "If the world only ever merges groups, union-find answers in nearly constant time; if it also splits, you need something else.",
    body: `
<p>The repository problem that counts separate interior pieces of a clipped polygon is exactly this: sweep horizontal bands, and each time two pieces touch across a band boundary, join them. At the end, count the roots.</p>
<p><strong>Carry forward:</strong> the pattern is "create one element per object, join when two objects touch, count roots at the end".</p>`
  }
]);
