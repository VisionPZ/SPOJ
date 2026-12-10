ACADEMY.addVariants("sorting-and-search", [
  {
    key: "merge-sort",
    name: "Merge sort",
    tagline: "Split the list in half, sort each half, then zip the two sorted halves together.",
    time: "Θ(n log n)",
    space: "Θ(n)",
    stable: true,
    idea: "<p>Divide until every piece has one element. A single element is already sorted. Then repeatedly merge pairs of sorted pieces: look at the front of each and take the smaller one. Merging two sorted lists of combined length k costs exactly k comparisons, and there are about log n rounds of merging, so the total is n log n.</p>",
    steps: [
      "Split the list into two halves and sort each half the same way.",
      "To merge, keep one finger on each half and repeatedly take the smaller front value.",
      "When one half runs out, copy the rest of the other half."
    ],
    cost: "<p>Every round touches all n elements once, and there are ⌈log₂ n⌉ rounds, giving n log n comparisons in the worst case — and also in the best case, because it never looks at whether the data is already sorted. The extra n cells for merging are the price of that predictable behaviour.</p>",
    bestWhen: "You need a guaranteed n log n, you need equal keys to keep their original order (sorting records by several fields), or you are counting inversions at the same time.",
    code: {
      title: "Merge sort, with the merge step visible",
      lang: "nim",
      text: `proc mergeSort(a: var seq[int], buffer: var seq[int], left, right: int) =
  if right - left <= 1: return
  let mid = (left + right) div 2
  mergeSort(a, buffer, left, mid)
  mergeSort(a, buffer, mid, right)
  var i = left
  var j = mid
  var k = left
  while i < mid and j < right:
    if a[i] <= a[j]:          # <= keeps equal keys in input order
      buffer[k] = a[i]; i += 1
    else:
      buffer[k] = a[j]; j += 1
    k += 1
  while i < mid: buffer[k] = a[i]; i += 1; k += 1
  while j < right: buffer[k] = a[j]; j += 1; k += 1
  for t in left ..< right: a[t] = buffer[t]

var data = @[38, 27, 43, 3, 9, 82, 10, 55]
var scratch = newSeq[int](data.len)
mergeSort(data, scratch, 0, data.len)
echo data`,
      note: "The single comparison <code>a[i] &lt;= a[j]</code> is what makes the sort stable; changing it to <code>&lt;</code> breaks ties in the wrong order."
    },
    anim: {
      kind: "bars",
      title: "Merging two sorted halves",
      frames: [
        { values: [3, 9, 27, 38, 10, 43, 55, 82], state: ["sorted", "sorted", "sorted", "sorted", "normal", "normal", "normal", "normal"], note: "Left half and right half are each sorted. Now zip them." },
        { values: [3, 9, 27, 38, 10, 43, 55, 82], state: ["done", "sorted", "sorted", "sorted", "compare", "normal", "normal", "normal"], pointers: { "left": 0, "right": 4 }, note: "<strong>Compare 3 and 10.</strong> 3 is smaller, so it goes first." },
        { values: [3, 9, 27, 38, 10, 43, 55, 82], state: ["done", "done", "sorted", "sorted", "compare", "normal", "normal", "normal"], pointers: { "left": 1, "right": 4 }, note: "<strong>Compare 9 and 10.</strong> 9 wins." },
        { values: [3, 9, 27, 38, 10, 43, 55, 82], state: ["done", "done", "compare", "sorted", "compare", "normal", "normal", "normal"], pointers: { "left": 2, "right": 4 }, note: "<strong>Compare 27 and 10.</strong> Now the right half wins." },
        { values: [3, 9, 10, 27, 38, 43, 55, 82], state: ["done", "done", "done", "sorted", "sorted", "normal", "normal", "normal"], note: "One element has crossed over. The merge continues the same way until one half is empty, then the rest is copied." },
        { values: [3, 9, 10, 27, 38, 43, 55, 82], state: ["done", "done", "done", "done", "done", "done", "done", "done"], note: "<strong>Done.</strong> 8 elements needed at most 8 comparisons at this level, and there were 3 levels, so about 24 comparisons in total." }
      ]
    },
    caseRef: { code: "TRANSMIT", path: "geometry-grids/TRANSMIT", text: "Sorting points by angle is the step that makes the semicircle sweep possible." }
  },
  {
    key: "quick-sort",
    name: "Quicksort",
    tagline: "Pick a pivot, move smaller values left and larger right, then sort the two sides.",
    time: "Θ(n log n) average, O(n²) worst",
    space: "O(log n) stack",
    stable: false,
    idea: "<p>Choose one value as a pivot. Walk the list once, pushing everything smaller than the pivot to its left and everything larger to its right. The pivot is now in its final position — it will never move again. Then repeat on the two sides. No merging is needed at all, which is why it sorts in place.</p>",
    steps: [
      "Pick a pivot. Taking the middle value is safer than taking the first, which an already-sorted input would punish.",
      "Scan with two fingers, swapping values that are on the wrong side of the pivot.",
      "Put the pivot between the sides, then recurse on each side."
    ],
    cost: "<p>On average each scan costs n and the sides are roughly equal, giving n log n. The bad case is an unbalanced split: if the pivot is always the smallest, the sides have sizes 0 and n−1, giving n + (n−1) + … = n²/2. Choosing a random or middle pivot makes that case astronomically unlikely on real data, and a deliberately adversarial input still needs the random choice.</p>",
    bestWhen: "You sort primitive numbers in place and want the smallest constant factor, or you only need the k-th smallest element (one partial pass instead of a full sort).",
    code: {
      title: "Quicksort with a middle pivot",
      lang: "nim",
      text: `proc quickSort(a: var seq[int], left, right: int) =
  if left >= right: return
  let pivot = a[(left + right) div 2]
  var i = left
  var j = right
  while i <= j:
    while a[i] < pivot: i += 1
    while a[j] > pivot: j -= 1
    if i <= j:
      swap(a[i], a[j])
      i += 1
      j -= 1
  quickSort(a, left, j)
  quickSort(a, i, right)

var data = @[38, 27, 43, 3, 9, 82, 10, 55]
quickSort(data, 0, data.len - 1)
echo data`,
      note: "Taking the pivot from the middle and comparing with <code>&lt;</code> and <code>&gt;</code> (not <code>&lt;=</code>) is what stops equal values from causing endless swaps."
    },
    anim: {
      kind: "bars",
      title: "One partition pass around a pivot",
      frames: [
        { values: [38, 27, 43, 3, 9, 82, 10, 55], state: ["normal", "normal", "normal", "normal", "pivot", "normal", "normal", "normal"], pointers: { "i": 0, "j": 7 }, note: "<strong>Pivot is 9 (middle).</strong> Two fingers start at the ends." },
        { values: [38, 27, 43, 3, 9, 82, 10, 55], state: ["compare", "normal", "normal", "normal", "pivot", "normal", "normal", "compare"], pointers: { "i": 0, "j": 7 }, note: "Left finger stops at 38 (not smaller). Right finger stops at 55 (not larger). Swap them." },
        { values: [55, 27, 43, 3, 9, 82, 10, 38], state: ["done", "normal", "normal", "normal", "pivot", "normal", "normal", "done"], pointers: { "i": 1, "j": 6 }, note: "After the swap, both fingers step inward." },
        { values: [55, 27, 43, 3, 9, 82, 10, 38], state: ["done", "compare", "normal", "normal", "pivot", "normal", "compare", "done"], pointers: { "i": 1, "j": 6 }, note: "27 and 10 are on the wrong sides, so swap them too." },
        { values: [9, 38, 43, 3, 55, 82, 27, 10], state: ["normal", "normal", "normal", "normal", "pivot", "normal", "normal", "normal"], note: "The fingers crossed: everything left of the pivot is smaller and everything right is larger. The pivot will never move again."  },
        { values: [3, 9, 38, 43, 55, 82, 27, 10], state: ["done", "pivot", "normal", "normal", "normal", "normal", "normal", "normal"], note: "<strong>Pivot placed.</strong> Now the same procedure runs on the left part and the right part independently." }
      ]
    },
    caseRef: { code: "TRANSMIT", path: "geometry-grids/TRANSMIT", text: "The same divided-and-conquered ordering idea, applied to angles rather than values." }
  },
  {
    key: "heap-sort",
    name: "Heap sort",
    tagline: "Build a binary heap, then repeatedly move the largest element to the end.",
    time: "Θ(n log n) worst case",
    space: "O(1)",
    stable: false,
    idea: "<p>Arrange the array as a binary tree where every parent is at least as large as its children. The largest value is then always at the front. Swap it with the last element, shrink the tree by one, and repair the front. Repeat. Everything happens inside the original array, so no extra memory is used.</p>",
    steps: [
      "Build the heap bottom-up: from the middle of the array back to the front, push each value down to its place.",
      "Swap the front (largest) with the last unsorted position.",
      "Shrink the heap by one and push the new front down again."
    ],
    cost: "<p>Building the heap costs only n, not n log n, because most nodes are near the bottom and sink almost nowhere. Each of the n removals then costs at most log n, so the total is n log n in the worst case — and unlike quicksort, there is no bad input. The cost is that the memory access pattern jumps around the array, so it is often slower in practice than quicksort despite the better guarantee.</p>",
    bestWhen: "You need a hard n log n guarantee with O(1) extra memory, or you need the largest k elements repeatedly.",
    code: {
      title: "Heap sort, in place",
      lang: "nim",
      text: `proc siftDown(a: var seq[int], start, finish: int) =
  var root = start
  while true:
    var child = 2 * root + 1
    if child > finish: break
    if child + 1 <= finish and a[child] < a[child + 1]: child += 1
    if a[root] >= a[child]: break
    swap(a[root], a[child])
    root = child

proc heapSort(a: var seq[int]) =
  let n = a.len
  for start in countdown(n div 2 - 1, 0):
    siftDown(a, start, n - 1)          # build the heap
  var endIndex = n - 1
  while endIndex > 0:
    swap(a[0], a[endIndex])            # largest goes to the back
    endIndex -= 1
    siftDown(a, 0, endIndex)           # repair the front

var data = @[38, 27, 43, 3, 9, 82, 10, 55]
heapSort(data)
echo data`,
      note: "The array itself is the tree: children of position i are at 2i+1 and 2i+2. No pointers, no allocation."
    },
    anim: {
      kind: "bars",
      title: "Building the heap, then draining it",
      frames: [
        { values: [38, 27, 43, 3, 9, 82, 10, 55], state: ["normal", "normal", "normal", "normal", "normal", "normal", "normal", "normal"], note: "Start from the raw array. Its tree shape is only implicit in the positions." },
        { values: [38, 82, 43, 55, 9, 27, 10, 3], state: ["normal", "done", "normal", "done", "normal", "normal", "normal", "normal"], note: "<strong>Build phase:</strong> sinking the middle nodes moves 82 and 55 upward until every parent beats its children." },
        { values: [82, 55, 43, 38, 9, 27, 10, 3], state: ["done", "normal", "normal", "normal", "normal", "normal", "normal", "normal"], note: "<strong>Heap ready.</strong> The largest value, 82, is now at the front." },
        { values: [3, 55, 43, 38, 9, 27, 10, 82], state: ["muted", "normal", "normal", "normal", "normal", "normal", "normal", "sorted"], note: "Swap 82 to the back and shrink the heap by one. The back is now final." },
        { values: [55, 38, 43, 10, 9, 27, 3, 82], state: ["done", "normal", "normal", "normal", "normal", "normal", "normal", "sorted"], note: "Sink the new front (3) down until the heap property returns." },
        { values: [3, 9, 10, 27, 38, 43, 55, 82], state: ["sorted", "sorted", "sorted", "sorted", "sorted", "sorted", "sorted", "sorted"], note: "<strong>Done.</strong> Every drain did at most log n work, and there were n drains." }
      ]
    },
    caseRef: { code: "PRO", path: "data-structures/PRO", text: "Two heaps keep the largest and smallest receipt of each day available in constant time." }
  },
  {
    key: "priority-queue",
    name: "Priority queue (heap-backed selection)",
    tagline: "Do not sort everything — keep only the k items that matter.",
    time: "O(n log k)",
    space: "O(k)",
    stable: false,
    idea: "<p>Often you do not need the whole order, only the best k. Keep a heap of exactly k items; for each new item, compare it with the smallest currently kept. If it is larger, replace that smallest. The heap never grows past k, so every step costs log k instead of log n.</p>",
    steps: [
      "Fill the heap with the first k items.",
      "For each remaining item, compare with the heap's minimum.",
      "If the new item is larger, remove the minimum and insert the new one."
    ],
    cost: "<p>Each of the n items costs at most one comparison plus one log k operation, giving n log k. When k is small compared with n, this is enormously cheaper than sorting: for a million items and the top ten, it is about three comparisons per item instead of twenty.</p>",
    bestWhen: "You need the k largest or smallest, a running median, or the next cheapest option in a search (that is exactly what the shortest-path chapter uses).",
    code: {
      title: "The k largest values, without sorting",
      lang: "nim",
      text: `import heapqueue

proc kLargest(values: seq[int], k: int): seq[int] =
  var smallestFirst = initHeapQueue[int]()   # min-heap of the kept items
  for v in values:
    if smallestFirst.len < k:
      smallestFirst.push(v)
    elif v > smallestFirst[0]:
      discard smallestFirst.pop()
      smallestFirst.push(v)
  while smallestFirst.len > 0:
    result.add smallestFirst.pop()

echo kLargest(@[38, 27, 43, 3, 9, 82, 10, 55], 3)`,
      note: "Prints <code>@[43, 55, 82]</code>. Note that only k items are ever stored, so memory stays flat regardless of how many values arrive."
    },
    anim: {
      kind: "bars",
      title: "Keeping only the top three",
      frames: [
        { values: [38, 27, 43, 3, 9, 82, 10, 55], state: ["normal", "normal", "normal", "muted", "muted", "muted", "muted", "muted"], note: "Items arrive left to right. The heap holds only what it has seen so far, and never more than three." },
        { values: [38, 27, 43, 3, 9, 82, 10, 55], state: ["done", "done", "done", "compare", "normal", "normal", "normal", "normal"], note: "<strong>3 arrives.</strong> The smallest kept is 27, and 3 is not larger, so it is dropped immediately." },
        { values: [38, 27, 43, 3, 9, 82, 10, 55], state: ["muted", "done", "done", "muted", "muted", "done", "normal", "normal"], note: "<strong>82 arrives.</strong> It beats the smallest kept (27), so 27 leaves and 82 stays." },
        { values: [38, 27, 43, 3, 9, 82, 10, 55], state: ["muted", "muted", "done", "muted", "muted", "done", "done", "muted"], note: "<strong>10 arrives.</strong> The smallest kept is now 38, so 10 is dropped." },
        { values: [38, 27, 43, 3, 9, 82, 10, 55], state: ["muted", "muted", "done", "muted", "muted", "done", "done", "done"], note: "<strong>Done.</strong> Three kept values: 43, 55, 82. The other five were each rejected in one comparison." }
      ]
    },
    caseRef: { code: "PRO", path: "data-structures/PRO", text: "A promotion problem where each day only the extreme receipts matter, so a heap beats sorting." }
  },
  {
    key: "counting-radix",
    name: "Counting and radix sort",
    tagline: "When values are small integers, count them instead of comparing them.",
    time: "Θ(n + k) counting, Θ(d(n + k)) radix",
    space: "Θ(n + k)",
    stable: true,
    idea: "<p>Comparing pairs is what the n log n lower bound is about. If the values are small integers, you can skip comparisons entirely: count how many times each value appears, then write the values out in order as many times as they were counted. For larger keys, do the same thing one digit at a time, from the least significant digit upward.</p>",
    steps: [
      "Count occurrences of each value in a table of size k.",
      "Turn the counts into starting positions by adding them up.",
      "Place each value at its starting position, advancing that position."
    ],
    cost: "<p>Counting sort costs n to count plus k to walk the table, so it wins exactly when k is not much larger than n. Radix sort repeats the pass for each digit, giving d(n + k) where d is the number of digits — for 32-bit integers that is four passes of 8 bits. Both are stable, which is precisely why the least-significant-digit pass works.</p>",
    bestWhen: "Keys are bounded non-negative integers (ages, scores, 32-bit ids) and you need speed with a guaranteed linear-ish bound.",
    code: {
      title: "Counting sort, then base-256 radix on 32-bit keys",
      lang: "nim",
      text: `proc countingSort(values: seq[int], maxValue: int): seq[int] =
  var count = newSeq[int](maxValue + 1)
  for v in values: count[v] += 1
  var position = 0
  for v in 0 .. maxValue:
    for _ in 1 .. count[v]:
      result.add v
      position += 1

proc radixSort32(a: var seq[uint32]) =
  var buffer = newSeq[uint32](a.len)
  for shift in [0, 8, 16, 24]:
    var count: array[256, int]
    for x in a: count[int((x shr shift) and 0xFF'u32)] += 1
    var start = 0
    for b in 0 .. 255:
      let c = count[b]
      count[b] = start
      start += c
    for x in a:
      let bucket = int((x shr shift) and 0xFF'u32)
      buffer[count[bucket]] = x
      count[bucket] += 1
    swap(a, buffer)

echo countingSort(@[3, 1, 4, 1, 5, 9, 2, 6], 9)
var words = @[82'u32, 3, 55, 9, 27]
radixSort32(words)
echo words`,
      note: "Four passes of eight bits each, and the array is sorted with no comparisons at all."
    },
    anim: {
      kind: "bars",
      title: "Counting, then placing",
      frames: [
        { values: [3, 1, 4, 1, 5], state: ["normal", "normal", "normal", "normal", "normal"], note: "Five values between 0 and 5. Instead of comparing, count." },
        { values: [0, 2, 0, 1, 1, 1], state: ["muted", "done", "muted", "done", "done", "done"], note: "<strong>Counts:</strong> one 1, one 3, one 4, one 5 — wait, there are two 1s. Counts are [0, 2, 0, 1, 1, 1] by value 0..5." },
        { values: [1, 1, 3, 4, 5], state: ["done", "done", "done", "done", "done"], note: "<strong>Write them back in order.</strong> The two 1s come out adjacent, automatically." },
        { values: [1, 1, 3, 4, 5], state: ["done", "done", "done", "done", "done"], note: "<strong>Cost:</strong> n reads plus k table cells. Here 5 reads and 6 cells — cheaper than the roughly 7 comparisons a merge would need." }
      ]
    },
    caseRef: { code: "CCOST", path: "geometry-grids/CCOST", text: "Compressing coordinates into small ranks is what makes a counting-friendly key space." }
  }
]);

ACADEMY.registry["sorting-and-search"].variantSummary =
  "<p><strong>How to choose:</strong> need stability or a hard worst case, take merge sort; need raw speed in place on numbers, take quicksort; need a guaranteed bound with no extra memory, take heap sort; need only the top k, take a priority queue; keys are small integers, take counting or radix. Every one of them is <code>n log n</code> or better, so the deciding factors are memory, stability and how adversarial the input might be.</p>";
