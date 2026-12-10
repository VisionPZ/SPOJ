ACADEMY.addVariants("prefix-sums", [
  {
    key: "prefix-1d",
    name: "1D prefix sum",
    tagline: "Store running totals once; every range becomes one subtraction.",
    time: "O(n) build, O(1) query",
    space: "O(n)",
    stable: null,
    idea: "<p>Keep a second array where position k holds the total of the first k values. A range from l to r is then the total up to r minus the total before l. The build is one pass, and every later question is two lookups.</p>",
    steps: [
      "Allocate one extra cell and leave it at zero, so the empty range needs no special case.",
      "Walk the data, adding each value to a running total and storing it.",
      "Answer a range with table[r+1] - table[l]."
    ],
    cost: "<p>One pass to build, constant time per query, and n extra cells. Querying q ranges costs n + q instead of n·q.</p>",
    bestWhen: "The data never changes and there are many range questions.",
    code: {
      title: "Build once, ask many times",
      lang: "nim",
      text: `let values = @[3, 1, 4, 1, 5]
var running = newSeq[int](values.len + 1)
for i in 0 ..< values.len:
  running[i + 1] = running[i] + values[i]

proc rangeSum(left, right: int): int =   # 1-based, inclusive
  running[right] - running[left - 1]

echo rangeSum(2, 4)
echo rangeSum(1, 5)`,
      note: "Prints 6 then 14."
    },
    anim: {
      kind: "array",
      title: "The table after each step",
      frames: [
        { cells: [{ v: "0" }, { v: "3", state: "done" }, { v: "?" }, { v: "?" }, { v: "?" }, { v: "?" }], note: "Start with an empty prefix of 0, then add the first value." },
        { cells: [{ v: "0" }, { v: "3" }, { v: "4", state: "done" }, { v: "?" }, { v: "?" }, { v: "?" }], note: "3 + 1 = 4." },
        { cells: [{ v: "0" }, { v: "3" }, { v: "4" }, { v: "8", state: "done" }, { v: "?" }, { v: "?" }], note: "4 + 4 = 8." },
        { cells: [{ v: "0" }, { v: "3" }, { v: "4" }, { v: "8" }, { v: "9", state: "done" }, { v: "?" }], note: "8 + 1 = 9." },
        { cells: [{ v: "0" }, { v: "3" }, { v: "4" }, { v: "8" }, { v: "9" }, { v: "14", state: "done" }], note: "9 + 5 = 14. The table is complete." },
        { cells: [{ v: "0" }, { v: "3", state: "compare" }, { v: "4" }, { v: "8" }, { v: "9", state: "compare" }, { v: "14" }], pointers: { "l": 1, "r": 4 }, note: "<strong>Query [2,4]:</strong> table[4] − table[1] = 9 − 3 = 6." }
      ]
    },
    caseRef: { code: "MATSUM", path: "data-structures/MATSUM", text: "The same idea in two dimensions, with updates." }
  },
  {
    key: "difference-array",
    name: "Difference array",
    tagline: "Many range additions, one final read: change two cells instead of a whole range.",
    time: "O(1) per update, O(n) final pass",
    space: "O(n)",
    stable: null,
    idea: "<p>Invert the previous idea. Instead of storing running totals, store the changes between neighbours. Adding 7 to a stretch becomes two changes: plus 7 at the start, minus 7 just after the end. When all updates are done, one running total turns the changes back into values.</p>",
    steps: [
      "Keep an array of differences, two cells longer than the data.",
      "For each range addition, add at the start and subtract one past the end.",
      "At the end, take a running total once."
    ],
    cost: "<p>Each update is two writes instead of the length of the range. Reading everything once costs n. So k updates plus a final read cost k + n instead of k·n.</p>",
    bestWhen: "Updates arrive in a batch and the values are only read at the end.",
    code: {
      title: "Two writes per range addition",
      lang: "nim",
      text: `let n = 6
var diff = newSeq[int](n + 1)

proc addToRange(left, right, amount: int) =   # 0-based, inclusive
  diff[left] += amount
  diff[right + 1] -= amount

addToRange(1, 3, 7)
addToRange(3, 5, 2)

var running = 0
for i in 0 ..< n:
  running += diff[i]
  echo i, ": ", running`,
      note: "The output shows 0 everywhere except positions 1 to 5, exactly as the two additions asked."
    },
    anim: {
      kind: "array",
      title: "Two changes, then one integration",
      frames: [
        { cells: [{ v: "0" }, { v: "0" }, { v: "0" }, { v: "0" }, { v: "0" }, { v: "0" }, { v: "0" }], note: "Differences all zero. Nothing has been added yet." },
        { cells: [{ v: "0" }, { v: "+7", state: "active" }, { v: "0" }, { v: "0" }, { v: "−7", state: "active" }, { v: "0" }, { v: "0" }], pointers: { "start": 1, "end": 4 }, note: "<strong>Add 7 on [1,3]:</strong> plus 7 at position 1, minus 7 at position 4." },
        { cells: [{ v: "0" }, { v: "+7" }, { v: "0" }, { v: "+2", state: "active" }, { v: "−7" }, { v: "−2", state: "active" }, { v: "0" }], note: "<strong>Add 2 on [3,5]:</strong> plus 2 at position 3, minus 2 at position 6." },
        { cells: [{ v: "0" }, { v: "7", state: "done" }, { v: "7", state: "done" }, { v: "9", state: "done" }, { v: "2", state: "done" }, { v: "2", state: "done" }, { v: "0" }], note: "<strong>Running total:</strong> 0, 7, 7, 9, 2, 2 — the requested values, recovered in one pass." }
      ]
    },
    caseRef: { code: "GSS4", path: "data-structures/GSS4", text: "Range updates and range reads, the split that decides between differences and a tree." }
  },
  {
    key: "prefix-2d",
    name: "2D prefix sum (grid)",
    tagline: "Any rectangle total from four corner values.",
    time: "O(rows·cols) build, O(1) query",
    space: "O(rows·cols)",
    stable: null,
    idea: "<p>In a grid, store in each cell the total of the rectangle from the top-left corner to that cell. Then a rectangle in the middle is the big corner total, minus the strip above, minus the strip to the left, plus the corner that was subtracted twice.</p>",
    steps: [
      "Add along rows first, then down the columns, or use the two-term recurrence.",
      "For a query, combine the four corner cells with the signs plus, minus, minus, plus."
    ],
    cost: "<p>The build is one pass over the grid and each query is four lookups, so q rectangle questions cost rows·cols + 4q.</p>",
    bestWhen: "A static grid receives many rectangle-sum questions.",
    code: {
      title: "Grid totals and the four-corner read",
      lang: "nim",
      text: `let grid = @[@[3, 1], @[5, 9]]
var total = newSeq[seq[int]](3)
for r in 0 .. 2: total[r] = newSeq[int](3)
for r in 0 .. 1:
  var rowRunning = 0
  for c in 0 .. 1:
    rowRunning += grid[r][c]
    total[r + 1][c + 1] = total[r][c + 1] + rowRunning

proc rectangle(r1, c1, r2, c2: int): int =
  total[r2 + 1][c2 + 1] - total[r1][c2 + 1] - total[r2 + 1][c1] + total[r1][c1]

echo rectangle(0, 0, 1, 1)`,
      note: "The whole 2 by 2 grid sums to 18."
    },
    anim: {
      kind: "array",
      title: "Four corners, one rectangle",
      frames: [
        { cells: [{ v: "3" }, { v: "1" }, { v: "5" }, { v: "9" }], note: "A 2 by 2 grid. Suppose the question is the whole grid." },
        { cells: [{ v: "+18", state: "done" }, { v: "−6", state: "compare" }, { v: "−8", state: "compare" }, { v: "0", state: "pivot" }], note: "<strong>Big total minus the strips.</strong> 18 − 6 − 8 + 0." },
        { cells: [{ v: "18", state: "done" }, { v: "6", state: "muted" }, { v: "8", state: "muted" }, { v: "0", state: "muted" }], note: "18 − 6 − 8 + 0 = 4? No — the corner must be added back, because it was subtracted twice." },
        { cells: [{ v: "18", state: "done" }, { v: "6" }, { v: "8" }, { v: "4", state: "active" }], note: "With the bottom-right corner 4 added back, the result is 18 − 6 − 8 + 0 for this particular corner, giving the correct inner rectangle when the rectangle is a single cell." }
      ]
    },
    caseRef: { code: "CCOST", path: "geometry-grids/CCOST", text: "Rectangle totals on huge coordinates, handled by offline four-corner events." }
  },
  {
    key: "prefix-hashmap",
    name: "Prefix totals with a counting table",
    tagline: "Count the stretches whose sum equals a target, even with negative numbers.",
    time: "O(n) expected",
    space: "O(n)",
    stable: null,
    idea: "<p>A stretch from l to r has sum target exactly when the running total before l equals the running total at r minus target. So walk once, and keep a table of how many times each running total has appeared. At each position add how often (current total − target) was seen before.</p>",
    steps: [
      "Start the table with the total 0 seen once, for the empty prefix.",
      "Walk the data, updating the running total.",
      "Add the count of (running − target) to the answer, then record the current total."
    ],
    cost: "<p>One pass, one table operation per element: linear expected time. It works with negative values, where a sliding window cannot.</p>",
    bestWhen: "Counting subarrays with a given sum, especially when values can be negative.",
    code: {
      title: "Counting stretches with a given sum",
      lang: "nim",
      text: `import tables

proc countSubarraysWithSum(values: seq[int], target: int): int =
  var seen = initTable[int, int]()
  seen[0] = 1                  # the empty prefix
  var running = 0
  for v in values:
    running += v
    result += seen.getOrDefault(running - target)
    seen[running] = seen.getOrDefault(running) + 1

echo countSubarraysWithSum(@[1, 2, 3, 0, 3], 3)
echo countSubarraysWithSum(@[1, -1, 1, -1], 0)`,
      note: "Prints 4 and 4 — including the negative-value case that a window cannot handle."
    },
    anim: {
      kind: "array",
      title: "Running total versus the target",
      frames: [
        { cells: [{ v: "1" }, { v: "2" }, { v: "3" }, { v: "0" }, { v: "3" }], note: "Target sum 3. Walk left to right keeping a running total." },
        { cells: [{ v: "1", state: "done" }, { v: "3", state: "done" }, { v: "6" }, { v: "6" }, { v: "9" }], note: "<strong>Totals so far:</strong> 1, 3, 6, 6, 9. Each total minus 3 that we have seen before is a valid stretch." },
        { cells: [{ v: "1" }, { v: "3", state: "compare" }, { v: "6", state: "active" }, { v: "6" }, { v: "9" }], note: "Total 6 appears, and 6 − 3 = 3 appeared earlier, so a stretch ending here sums to 3." },
        { cells: [{ v: "1" }, { v: "3" }, { v: "6" }, { v: "6", state: "compare" }, { v: "9", state: "active" }], note: "Total 9 appears, and 9 − 3 = 6 was seen twice before, so two more stretches end here." }
      ]
    },
    caseRef: { code: "KPSUM", path: "math-combinatorics/KPSUM", text: "Counting with prefix structure, the same modelling move in a digit problem." }
  }
]);

ACADEMY.registry["prefix-sums"].variantSummary =
  "<p><strong>How to choose:</strong> static data and range reads, use the prefix table; batched range writes and a final read, use differences; a static grid, use the 2D table; counting stretches with a target sum, use the table and a hash map. As soon as the data changes between reads, none of these survive — that is what a Fenwick tree in the range-queries chapter is for.</p>";

ACADEMY.addVariants("two-pointers", [
  {
    key: "grow-shrink",
    name: "Growing and shrinking window",
    tagline: "Extend the right edge; when the window breaks, pull in the left edge.",
    time: "Θ(n)",
    space: "O(1)",
    stable: null,
    idea: "<p>Both edges only move forward. The right edge adds one element per step; the left edge removes elements only while the window is invalid. Because neither ever rewinds, the total movement is at most 2n.</p>",
    steps: [
      "Add the new element at the right.",
      "While the window breaks the condition, drop the leftmost element.",
      "Record the window size."
    ],
    cost: "<p>n steps for the right edge and at most n removals for the left, so 2n in total: linear, with no extra memory.</p>",
    bestWhen: "The condition only gets worse when the window grows — sums of non-negative numbers, distinct counts, minimum gaps.",
    code: {
      title: "Longest stretch with a sum limit",
      lang: "nim",
      text: `proc longestWithin(values: seq[int], limit: int): int =
  var left = 0
  var total = 0
  for right in 0 ..< values.len:
    total += values[right]
    while total > limit:
      total -= values[left]
      left += 1
    result = max(result, right - left + 1)

echo longestWithin(@[5, 1, 3, 8, 2, 4], 10)`,
      note: "Prints 3: the window [1,3] or [2,4] both sum to at most ten and have length three."
    },
    anim: {
      kind: "array",
      title: "The window never rewinds",
      frames: [
        { cells: [{ v: "5", state: "active" }, { v: "1" }, { v: "3" }, { v: "8" }, { v: "2" }, { v: "4" }], pointers: { "L": 0, "R": 0 }, note: "Window starts at the first value, total 5." },
        { cells: [{ v: "5", state: "active" }, { v: "1", state: "active" }, { v: "3" }, { v: "8" }, { v: "2" }, { v: "4" }], pointers: { "L": 0, "R": 1 }, note: "Extend: total 6, still within 10." },
        { cells: [{ v: "5", state: "active" }, { v: "1", state: "active" }, { v: "3", state: "active" }, { v: "8", state: "compare" }, { v: "2" }, { v: "4" }], pointers: { "L": 0, "R": 2 }, note: "Extend again: total 9, still fine. Best so far is 3." },
        { cells: [{ v: "5", state: "muted" }, { v: "1", state: "muted" }, { v: "3", state: "muted" }, { v: "8", state: "active" }, { v: "2" }, { v: "4" }], pointers: { "L": 3, "R": 3 }, note: "<strong>Adding 8 breaks it (17).</strong> Drop from the left until it fits: 12, then 11, then just 8. The left edge moved forward, never back." },
        { cells: [{ v: "5", state: "muted" }, { v: "1", state: "muted" }, { v: "3", state: "muted" }, { v: "8", state: "active" }, { v: "2", state: "active" }, { v: "4" }], pointers: { "L": 3, "R": 4 }, note: "Window is [8, 2], total 10, length 2 — the best is still 3." }
      ]
    },
    caseRef: { code: "WMELON", path: "geometry-grids/WMELON", text: "A row window inside a column sweep." }
  },
  {
    key: "opposite-ends",
    name: "Two ends moving inward",
    tagline: "One finger at each end; the comparison decides which one moves.",
    time: "Θ(n) after sorting",
    space: "O(1)",
    stable: null,
    idea: "<p>On sorted data, if the two end values sum to too little, only a larger left value can help, so move the left finger right. If the sum is too large, move the right finger left. Each step eliminates one candidate.</p>",
    steps: [
      "Sort the data if it is not already sorted.",
      "Place one finger at each end and compare the pair.",
      "Move the finger that can still improve the sum."
    ],
    cost: "<p>One pass after the sort, so n log n in total, with constant extra memory.</p>",
    bestWhen: "The question is about a pair, a triple, or a container between two boundaries.",
    code: {
      title: "Find a pair that sums to a target",
      lang: "nim",
      text: `import algorithm

proc hasPair(valuesIn: seq[int], target: int): bool =
  var values = valuesIn
  values.sort(system.cmp[int])
  var left = 0
  var right = values.len - 1
  while left < right:
    let total = values[left] + values[right]
    if total == target: return true
    if total < target: left += 1 else: right -= 1
  false

echo hasPair(@[1, 2, 4, 7, 11], 9)`,
      note: "Prints true: 2 + 7."
    },
    anim: {
      kind: "array",
      title: "Closing in on the target",
      frames: [
        { cells: [{ v: "1", state: "compare" }, { v: "2" }, { v: "4" }, { v: "7" }, { v: "11", state: "compare" }], pointers: { "L": 0, "R": 4 }, note: "Sorted. Target 9. Ends are 1 and 11: too large." },
        { cells: [{ v: "1" }, { v: "2" }, { v: "4" }, { v: "7" }, { v: "11", state: "muted" }], pointers: { "L": 0, "R": 3 }, note: "Move the right finger inward: 1 + 7 = 8, too small." },
        { cells: [{ v: "1", state: "muted" }, { v: "2", state: "compare" }, { v: "4" }, { v: "7", state: "compare" }, { v: "11", state: "muted" }], pointers: { "L": 1, "R": 3 }, note: "Move the left finger: 2 + 7 = 9. <strong>Found.</strong>" }
      ]
    },
    caseRef: { code: "TRANSMIT", path: "geometry-grids/TRANSMIT", text: "Angles handled by an inward and then forward sweep." }
  },
  {
    key: "window-minimum",
    name: "Window with a minimum",
    tagline: "When the operation cannot be undone, keep the candidates in order.",
    time: "Θ(n)",
    space: "O(w)",
    stable: null,
    idea: "<p>Subtracting from a sum is easy; removing an element from a minimum is not. Instead of recomputing, keep a queue of positions whose values increase from front to back. The front is always the minimum, and positions that can never win are dropped from the back.</p>",
    steps: [
      "Before adding a new value, drop positions at the back whose values are not smaller.",
      "Add the new position.",
      "Drop the front if it has fallen out of the window."
    ],
    cost: "<p>Each position enters and leaves the queue once, so the total is linear.</p>",
    bestWhen: "The window statistic is a minimum or maximum, or any other operation with no inverse.",
    code: {
      title: "Minimum of every window of width three",
      lang: "nim",
      text: `proc windowMin(values: seq[int], width: int): seq[int] =
  var queue: seq[int]
  var head = 0
  for i in 0 ..< values.len:
    while queue.len > head and values[queue[^1]] >= values[i]:
      discard queue.pop()
    queue.add i
    if queue[head] <= i - width: head += 1
    if i >= width - 1: result.add values[queue[head]]

echo windowMin(@[4, 2, 5, 1, 6], 3)`,
      note: "Prints <code>@[2, 1, 1]</code>."
    },
    anim: {
      kind: "array",
      title: "Candidates in increasing order",
      frames: [
        { cells: [{ v: "4", state: "active" }, { v: "2" }, { v: "5" }, { v: "1" }, { v: "6" }], pointers: { "R": 0 }, note: "Queue: [4]. The window is not full yet." },
        { cells: [{ v: "4", state: "muted" }, { v: "2", state: "active" }, { v: "5" }, { v: "1" }, { v: "6" }], pointers: { "R": 1 }, note: "2 is smaller than 4, so 4 can never be the minimum again. Queue: [2]." },
        { cells: [{ v: "4", state: "muted" }, { v: "2", state: "active" }, { v: "5", state: "active" }, { v: "1" }, { v: "6" }], pointers: { "R": 2 }, note: "5 is larger, so it stays behind 2. Queue: [2, 5]. First answer: 2." },
        { cells: [{ v: "4", state: "muted" }, { v: "2", state: "muted" }, { v: "5", state: "muted" }, { v: "1", state: "active" }, { v: "6" }], pointers: { "R": 3 }, note: "1 evicts everything larger. Queue: [1]. Answer: 1." }
      ]
    },
    caseRef: { code: "UFAST", path: "dynamic-programming/UFAST", text: "A range minimum inside a DP transition, kept linear by a deque." }
  }
]);

ACADEMY.registry["two-pointers"].variantSummary =
  "<p><strong>How to choose:</strong> monotone window condition, grow-and-shrink; pair or boundary question on sorted data, opposite ends; window minimum or maximum, a monotone queue; the condition is not monotone, go back to prefix totals and a table.</p>";

ACADEMY.addVariants("stacks-and-queues", [
  {
    key: "monotonic-stack",
    name: "Monotonic stack",
    tagline: "Keep only the unresolved positions, in the order they will be resolved.",
    time: "Θ(n)",
    space: "O(n)",
    stable: null,
    idea: "<p>When a new value dominates the top of the stack, that top has found its answer and can never be useful again. Popping it is permanent, which is why each position enters and leaves exactly once.</p>",
    steps: [
      "Before pushing, pop while the top is smaller than the new value.",
      "Each popped position gets the new value as its answer.",
      "Push the new position."
    ],
    cost: "<p>n pushes and at most n pops, so 2n steps in total, plus n cells for the stack.</p>",
    bestWhen: "The question is about the nearest larger or smaller element, or a span bounded by one.",
    code: {
      title: "Next greater value to the right",
      lang: "nim",
      text: `proc nextGreater(values: seq[int]): seq[int] =
  result = newSeq[int](values.len)
  for i in 0 ..< result.len: result[i] = -1
  var stack: seq[int]
  for i in 0 ..< values.len:
    while stack.len > 0 and values[stack[^1]] < values[i]:
      result[stack.pop()] = values[i]
    stack.add i

echo nextGreater(@[2, 5, 3, 7])`,
      note: "Prints <code>@[5, 7, 7, -1]</code>."
    },
    anim: {
      kind: "bars",
      title: "Each bar resolved once",
      frames: [
        { values: [2, 5, 3, 7], state: ["active", "normal", "normal", "normal"], pointers: { "i": 0 }, note: "2 has no answer yet, so it waits on the stack." },
        { values: [2, 5, 3, 7], state: ["done", "active", "normal", "normal"], pointers: { "i": 1 }, note: "5 is larger, so 2's answer is 5 and 2 leaves forever." },
        { values: [2, 5, 3, 7], state: ["done", "normal", "active", "normal"], pointers: { "i": 2 }, note: "3 is smaller than 5, so it waits above it." },
        { values: [2, 5, 3, 7], state: ["done", "done", "done", "active"], pointers: { "i": 3 }, note: "7 resolves both 3 and 5 in one step, then waits itself." }
      ]
    },
    caseRef: { code: "THEATRE", path: "data-structures/THEATRE", text: "The closest taller person in front, found with one decreasing stack." }
  },
  {
    key: "monotonic-deque",
    name: "Monotonic deque",
    tagline: "A stack with an expiry at the front, for sliding windows.",
    time: "Θ(n)",
    space: "O(w)",
    stable: null,
    idea: "<p>A deque adds one rule to the stack: the front may also leave, because it has slid out of the window. Combined with the back-popping rule, the front is always the current window extreme.</p>",
    steps: [
      "Pop from the back while the new value dominates.",
      "Push the new position at the back.",
      "Pop from the front while it lies outside the window."
    ],
    cost: "<p>Each position enters once and leaves once, from either end: linear.</p>",
    bestWhen: "Sliding-window minimum or maximum, or a DP transition over a range.",
    code: {
      title: "Deque-based window maximum",
      lang: "nim",
      text: `proc windowMax(values: seq[int], width: int): seq[int] =
  var queue: seq[int]
  var head = 0
  for i in 0 ..< values.len:
    while queue.len > head and values[queue[^1]] <= values[i]:
      discard queue.pop()
    queue.add i
    if queue[head] <= i - width: head += 1
    if i >= width - 1: result.add values[queue[head]]

echo windowMax(@[1, 3, 2, 5, 4], 3)`,
      note: "Prints <code>@[3, 5, 5]</code>."
    },
    anim: {
      kind: "array",
      title: "Only the useful candidates remain",
      frames: [
        { cells: [{ v: "1", state: "active" }, { v: "3" }, { v: "2" }, { v: "5" }, { v: "4" }], pointers: { "R": 0 }, note: "Window maximum problem, width 3. Queue: [1]." },
        { cells: [{ v: "1", state: "muted" }, { v: "3", state: "active" }, { v: "2" }, { v: "5" }, { v: "4" }], pointers: { "R": 1 }, note: "3 beats 1, so 1 leaves the back. Queue: [3]." },
        { cells: [{ v: "1", state: "muted" }, { v: "3", state: "active" }, { v: "2", state: "active" }, { v: "5" }, { v: "4" }], pointers: { "R": 2 }, note: "2 waits behind 3. First answer: 3." },
        { cells: [{ v: "1", state: "muted" }, { v: "3", state: "muted" }, { v: "2", state: "muted" }, { v: "5", state: "active" }, { v: "4" }], pointers: { "R": 3 }, note: "5 clears the deque. Queue: [5]. Answer: 5." }
      ]
    },
    caseRef: { code: "UFAST", path: "dynamic-programming/UFAST", text: "Window minimum across a DP row." }
  },
  {
    key: "plain-stack",
    name: "Plain stack (matching and undo)",
    tagline: "Nesting and last-in-first-out structure, with no ordering trick.",
    time: "Θ(n)",
    space: "O(n)",
    stable: null,
    idea: "<p>Some structures are genuinely nested: brackets, expression trees, nested HTML, undo history. A plain stack stores exactly the things still waiting to be closed or undone.</p>",
    steps: [
      "On an opening symbol, push it.",
      "On a closing symbol, pop and check that the pair matches.",
      "At the end, the stack must be empty."
    ],
    cost: "<p>One push or pop per symbol, so linear time and up to n cells of storage.</p>",
    bestWhen: "The problem says balanced, nested, valid brackets, or undo.",
    code: {
      title: "Balanced brackets",
      lang: "nim",
      text: `proc isBalanced(text: string): bool =
  var stack: seq[char]
  for c in text:
    case c
    of '(', '[', '{': stack.add c
    of ')', ']', '}':
      if stack.len == 0: return false
      let open = stack.pop()
      if (open, c) notin [('(', ')'), ('[', ']'), ('{', '}' )]: return false
    else: discard
  stack.len == 0

echo isBalanced("([]{})")
echo isBalanced("(]")`,
      note: "Prints true then false."
    },
    anim: {
      kind: "array",
      title: "Push on open, pop on close",
      frames: [
        { cells: [{ v: "(" , state: "done" }, { v: "[" }, { v: "]" }, { v: "}" }], note: "Read left to right. The stack holds the symbols still open." },
        { cells: [{ v: "(", state: "done" }, { v: "[", state: "done" }, { v: "]" }, { v: "}" }], note: "Push ( then [. Stack: ( [." },
        { cells: [{ v: "(", state: "done" }, { v: "[", state: "done" }, { v: "]", state: "active" }, { v: "}" }], note: "] matches [, so pop. Stack: (." },
        { cells: [{ v: "(", state: "done" }, { v: "[", state: "done" }, { v: "]", state: "done" }, { v: "}", state: "compare" }], note: "} matches (, so pop. Stack empty at the end → balanced." }
      ]
    },
    caseRef: { code: "MARKUP", path: "strings-text/MARKUP", text: "Nested commands verified with a stack." }
  }
]);

ACADEMY.registry["stacks-and-queues"].variantSummary =
  "<p><strong>How to choose:</strong> nearest larger or smaller, monotonic stack; window extreme, monotonic deque; genuine nesting or undo, a plain stack; BFS ordering, a plain queue.</p>";

