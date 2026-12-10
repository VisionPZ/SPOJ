ACADEMY.addVariants("counting-work", [
  {
    key: "loop-counting",
    name: "Counting loops by hand",
    tagline: "Write the exact number of iterations as a sum, then simplify.",
    time: "—",
    space: "—",
    stable: null,
    idea: "<p>For any loop you write, count how many times the innermost statement runs for n = 1, 2, 3, 4. The four numbers name the shape: constant, linear, triangular or explosive.</p>",
    steps: [
      "Find the statement that runs most often.",
      "Count its executions on the smallest four inputs.",
      "Fit a formula and check it on a fifth input."
    ],
    cost: "<p>A single loop is n. A loop whose inner bound depends on the outer index is a triangle, n(n+1)/2. A loop over multiples of every number is n log n, not n².</p>",
    bestWhen: "Before writing anything, on every problem, without exception.",
    code: {
      title: "Count, then compare with the formula",
      lang: "nim",
      text: `proc countPairs(n: int): int =
  for i in 0 ..< n:
    for j in i ..< n:
      result += 1

for n in [1, 2, 3, 4, 10]:
  echo n, " counted ", countPairs(n),
       " formula ", n * (n + 1) div 2`,
      note: "The two columns agree for every n, which is why the formula can be trusted for a million."
    },
    anim: {
      kind: "bars",
      title: "Work grows with the input",
      frames: [
        { values: [1, 3, 6, 10, 15], state: ["normal", "normal", "normal", "normal", "normal"], note: "Pairs counted for n = 1..5: 1, 3, 6, 10, 15 — the triangular numbers." },
        { values: [1, 3, 6, 10, 15], state: ["done", "done", "done", "done", "done"], note: "Each step adds n, so doubling the input roughly quadruples the work." }
      ]
    }
  },
  {
    key: "harmonic-sums",
    name: "Loops over multiples (harmonic sums)",
    tagline: "A nested loop that looks quadratic is often n log n.",
    time: "Θ(n log n)",
    space: "O(1)",
    stable: null,
    idea: "<p>Walking the multiples of every number looks like a double loop, but the inner loop runs n/d times, and the sum of n/d over d = 1..n is n times the harmonic sum, which is about n ln n.</p>",
    steps: [
      "Count the inner steps for one outer value d: it is n/d.",
      "Add those counts over all d.",
      "Recognise the harmonic sum and use it."
    ],
    cost: "<p>Θ(n log n). Restricting the outer loop to primes gives Θ(n log log n), which is the sieve.</p>",
    bestWhen: "Sieves, divisor counting, and any loop that steps by the outer index.",
    code: {
      title: "The multiple loop and its exact count",
      lang: "nim",
      text: `proc countMultipleSteps(n: int): int =
  for d in 1 .. n:
    var m = d
    while m <= n:
      result += 1
      m += d

echo countMultipleSteps(10)
echo countMultipleSteps(1000)`,
      note: "Ten gives 27 and a thousand gives 7,483 — much closer to n log n than to n²."
    },
    anim: {
      kind: "bars",
      title: "Steps per outer value",
      frames: [
        { values: [10, 5, 3, 2, 2], state: ["normal", "normal", "normal", "normal", "normal"], note: "For n = 10: d = 1 takes 10 steps, d = 2 takes 5, d = 3 takes 3, and so on." },
        { values: [10, 5, 3, 2, 2], state: ["done", "done", "done", "done", "done"], note: "Adding them gives 27. Most of the work is in the first few values of d." }
      ]
    },
    caseRef: { code: "DIVSUM", path: "number-theory/DIVSUM", text: "Divisor sums computed by walking multiples." }
  },
  {
    key: "amortised",
    name: "Amortised counting",
    tagline: "An expensive step that destroys its own cause is cheap on average.",
    time: "amortised O(1) per step",
    space: "O(n)",
    stable: null,
    idea: "<p>A dynamic array occasionally copies everything when it grows. That looks expensive, but the copying happens only after many cheap appends, so the total copying over n appends is at most n.</p>",
    steps: [
      "Assign each element a credit when it is inserted.",
      "When a resize copies elements, pay for it from their credits.",
      "The total cost stays proportional to the number of appends."
    ],
    cost: "<p>n appends cost O(n) in total, so O(1) amortised each — even though a single append may cost O(n).</p>",
    bestWhen: "A structure sometimes does a large amount of work, but only after many cheap operations.",
    code: {
      title: "Growth without quadratic cost",
      lang: "nim",
      text: `proc appendDemo(count: int): int =
  var data = newSeqOfCap[int](1)
  var capacity = 1
  for i in 0 ..< count:
    if data.len == capacity:
      capacity *= 2           # occasionally copy everything
      result += 1
    data.add i

echo appendDemo(1024)
echo appendDemo(4096)`,
      note: "Prints 10 and 12: the number of resizes grows like log n, not like n."
    },
    anim: {
      kind: "bars",
      title: "Resizes are rare",
      frames: [
        { values: [1, 2, 4, 8, 16], state: ["normal", "normal", "normal", "normal", "normal"], note: "Capacity after each resize: 1, 2, 4, 8, 16. It doubles." },
        { values: [1, 2, 4, 8, 16], state: ["done", "done", "done", "done", "done"], note: "To hold 16 items there were only four copies, not sixteen." }
      ]
    }
  }
]);

ACADEMY.registry["counting-work"].variantSummary =
  "<p><strong>How to choose:</strong> count the innermost statement and fit a formula; a loop that steps by its outer index is a harmonic sum, not a quadratic one; a structure that occasionally rebuilds is usually constant amortised. The question is always \"what happens when n doubles\".</p>";

ACADEMY.addVariants("io-at-scale", [
  {
    key: "whole-read",
    name: "Read everything at once",
    tagline: "One big read, then walk the bytes yourself.",
    time: "O(total bytes)",
    space: "O(input size)",
    stable: null,
    idea: "<p>Instead of one call per line, pull the whole stream into a single string in fixed-size chunks. Everything after that is memory access, which costs a fraction of a system call.</p>",
    steps: [
      "Read in chunks of a few tens of kilobytes.",
      "Append each chunk to one buffer, preserving what came before.",
      "Parse from the buffer, never from the stream again."
    ],
    cost: "<p>Total time is proportional to the bytes, and the number of system calls drops from one per line to one per chunk.</p>",
    bestWhen: "The input has more than a few thousand tokens.",
    code: {
      title: "One buffer, read in chunks",
      lang: "nim",
      text: `proc readAll(): string =
  const chunkSize = 1 shl 16
  var chunk = newString(chunkSize)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunkSize)
    if got <= 0: break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

let data = readAll()
echo data.len, " bytes in one buffer"`,
      note: "One allocation strategy, no per-line work."
    },
    anim: {
      kind: "array",
      title: "One buffer instead of many calls",
      frames: [
        { cells: [{ v: "read" , state: "active"}, { v: "read" }, { v: "read" }, { v: "parse" }, { v: "parse" }], note: "Three reads fill the buffer; parsing then happens entirely in memory." },
        { cells: [{ v: "read", state: "done" }, { v: "read", state: "done" }, { v: "read", state: "done" }, { v: "parse", state: "done" }, { v: "parse", state: "done" }], note: "Total system calls: three, regardless of how many tokens there were." }
      ]
    }
  },
  {
    key: "scanner",
    name: "Hand-written number scanner",
    tagline: "Skip anything that is not a digit, then accumulate.",
    time: "O(bytes)",
    space: "O(1) extra",
    stable: null,
    idea: "<p>A scanner is one index over one buffer. It advances past separators, then reads digits while building the value. It allocates nothing and handles tabs, blank lines and Windows line endings without special cases.</p>",
    steps: [
      "Advance while the current byte is not a digit or a minus sign.",
      "Read digits, multiplying by ten and adding.",
      "Leave the index on the first byte after the number."
    ],
    cost: "<p>Each byte is examined once, so parsing costs the same as reading.</p>",
    bestWhen: "Millions of tokens, or a judge that mixes formatting styles.",
    code: {
      title: "The scanner",
      lang: "nim",
      text: `proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  if pos >= data.len: return 0
  var sign = 1
  if data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + (ord(data[pos]) - 48)
    pos += 1
  value * sign

let text = "3  10 -4"
var pos = 0
echo nextInt(text, pos), " ", nextInt(text, pos), " ", nextInt(text, pos)`,
      note: "Prints <code>3 10 -4</code> and copes with the double space."
    },
    anim: {
      kind: "array",
      title: "Skip, then accumulate",
      frames: [
        { cells: [{ v: "3", state: "compare" }, { v: " " }, { v: " " }, { v: "1" }, { v: "0" }], pointers: { "pos": 0 }, note: "The index starts at the first byte." },
        { cells: [{ v: "3", state: "done" }, { v: " " }, { v: " " }, { v: "1" }, { v: "0" }], pointers: { "pos": 1 }, note: "A digit was found and consumed; the value is 3." },
        { cells: [{ v: "3", state: "done" }, { v: " ", state: "active" }, { v: " ", state: "active" }, { v: "1" }, { v: "0" }], pointers: { "pos": 3 }, note: "Next call skips both spaces in one loop." },
        { cells: [{ v: "3", state: "done" }, { v: " " }, { v: " " }, { v: "1", state: "done" }, { v: "0", state: "done" }], pointers: { "pos": 5 }, note: "Both digits consumed; the value is 10." }
      ]
    },
    caseRef: { code: "PRO", path: "data-structures/PRO", text: "Millions of integers read behind a sub-second limit." }
  },
  {
    key: "block-writes",
    name: "Block-buffered output",
    tagline: "Collect answers and flush in blocks.",
    time: "O(output size)",
    space: "O(block size)",
    stable: null,
    idea: "<p>Appending to a buffer is memory work; writing to the stream is a system call. Accumulate until the buffer crosses a fixed size, then write it once and reuse the memory.</p>",
    steps: [
      "Append each answer plus a newline to one string.",
      "When it crosses the block size, write and clear it without freeing.",
      "After the loop, write whatever is left."
    ],
    cost: "<p>At most ⌈total / block⌉ writes, so for ten megabytes about eighty writes instead of tens of thousands.</p>",
    bestWhen: "Any problem that prints more than a few thousand lines.",
    code: {
      title: "Buffer, flush, and never forget the last block",
      lang: "nim",
      text: `const blockBytes = 1 shl 17
var outBuf = newStringOfCap(blockBytes + 64)

proc emit(text: string) =
  outBuf.add text
  outBuf.add '\\n'
  if outBuf.len >= blockBytes:
    stdout.write outBuf
    outBuf.setLen 0

for i in 1 .. 10:
  emit($i)
stdout.write outBuf`,
      note: "The final write is what many solutions forget, losing the last block."
    },
    anim: {
      kind: "array",
      title: "Flush only when full",
      frames: [
        { cells: [{ v: "12" }, { v: "34" }, { v: "56" }, { v: "78" }, { v: "—" }], note: "Answers accumulate in the buffer, not in the stream." },
        { cells: [{ v: "12", state: "done" }, { v: "34", state: "done" }, { v: "56", state: "done" }, { v: "78", state: "done" }, { v: "—" }], note: "When the buffer is full, one write sends all of it." },
        { cells: [{ v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }, { v: "—" }], note: "The buffer is cleared but keeps its memory, ready to refill." }
      ]
    },
    caseRef: { code: "UJ", path: "number-theory/UJ", text: "Megabytes of digits printed within one second." }
  }
]);

ACADEMY.registry["io-at-scale"].variantSummary =
  "<p><strong>How to choose:</strong> bulk read when there are many tokens; a hand scanner when the byte stream is messy; block buffering whenever the output is large. Check which resource the judge rations — time, memory or source bytes — before choosing.</p>";

ACADEMY.addVariants("big-integers", [
  {
    key: "limbs",
    name: "Base-10⁹ limbs",
    tagline: "Nine decimal digits per machine word, carried like paper arithmetic.",
    time: "O(limbs) per small operation",
    space: "O(limbs)",
    stable: null,
    idea: "<p>Store the number as a sequence of chunks of nine digits, least significant first. Adding, multiplying by a small number and printing all become single sweeps.</p>",
    steps: [
      "Split the decimal text into chunks of nine from the right.",
      "Operate chunk by chunk with a carry.",
      "Print the top chunk plain and every other chunk padded to nine digits."
    ],
    cost: "<p>Linear in the number of chunks for add, subtract and multiply-by-small; quadratic for full multiplication.</p>",
    bestWhen: "The answer is long but the operations are simple, and the source size is limited.",
    code: {
      title: "Multiply by a small number, print padded",
      lang: "nim",
      text: `const BASE = 1_000_000_000'i64

proc multiplyBy(a: seq[int64], factor: int64): seq[int64] =
  result = newSeq[int64](a.len + 2)
  var carry = 0'i64
  for i in 0 ..< a.len:
    let cur = a[i] * factor + carry
    result[i] = cur mod BASE
    carry = cur div BASE
  var pos = a.len
  while carry > 0:
    result[pos] = carry mod BASE
    carry = carry div BASE
    pos += 1
  result.setLen(pos)

var power = @[1'i64]
for _ in 1 .. 25:
  power = multiplyBy(power, 1000)
echo power.len, " limbs"`,
      note: "One thousand to the twenty-fifth needs only three limbs."
    },
    anim: {
      kind: "array",
      title: "Carry moves left",
      frames: [
        { cells: [{ v: "321", state: "active" }, { v: "654" }, { v: "987" }], note: "The number 987654321, stored as three chunks of three for this picture." },
        { cells: [{ v: "963", state: "done" }, { v: "961", state: "active" }, { v: "987" }], pointers: { "carry": 1 }, note: "Multiply the first chunk and keep the overflow as the carry." },
        { cells: [{ v: "963", state: "done" }, { v: "961", state: "done" }, { v: "962", state: "active" }], pointers: { "carry": 1 }, note: "The carry joins the next chunk. Leftover carry becomes a new chunk." }
      ]
    },
    caseRef: { code: "UJ", path: "number-theory/UJ", text: "Powers with thousands of digits in 448 bytes of source." }
  },
  {
    key: "schoolbook",
    name: "Schoolbook multiplication",
    tagline: "Every chunk of one number meets every chunk of the other.",
    time: "Θ(M·N)",
    space: "Θ(M+N)",
    stable: null,
    idea: "<p>For each chunk of the first number, multiply across the second and add into the result with a carry. It is the method from school, chunked.</p>",
    steps: [
      "Allocate a result with room for all chunks.",
      "For every pair (i, j), add the product into position i+j.",
      "Normalise carries from the bottom up."
    ],
    cost: "<p>Quadratic in the number of chunks, which is fine up to a few thousand decimal digits.</p>",
    bestWhen: "General large multiplication with lengths up to a few thousand digits.",
    code: {
      title: "Two numbers, chunk by chunk",
      lang: "nim",
      text: `const BASE = 1_000_000_000'i64

proc multiply(a, b: seq[int64]): seq[int64] =
  result = newSeq[int64](a.len + b.len)
  for i in 0 ..< a.len:
    var carry = 0'i64
    for j in 0 ..< b.len:
      let cur = result[i + j] + a[i] * b[j] + carry
      result[i + j] = cur mod BASE
      carry = cur div BASE
    result[i + b.len] += carry

echo multiply(@[123'i64], @[456'i64])`,
      note: "Two one-chunk numbers give <code>@[56088]</code>."
    },
    anim: {
      kind: "array",
      title: "Filling the result grid",
      frames: [
        { cells: [{ v: "0" }, { v: "0" }, { v: "0" }], note: "Two-digit by two-digit: three result positions." },
        { cells: [{ v: "6", state: "active" }, { v: "0" }, { v: "0" }], note: "3 × 2 goes into position 0." },
        { cells: [{ v: "6" }, { v: "1", state: "active" }, { v: "0" }], note: "Cross terms fill the middle, then carries settle the final digits." }
      ]
    }
  },
  {
    key: "fft-multiply",
    name: "Transform multiplication",
    tagline: "Turn multiplication into pointwise products, then transform back.",
    time: "Θ(M log M)",
    space: "Θ(M)",
    stable: null,
    idea: "<p>Multiplying two polynomials is a convolution. Evaluate both at many points, multiply the values, and interpolate back. The transform makes evaluation and interpolation fast, so the whole product becomes near linear.</p>",
    steps: [
      "Split both numbers into small chunks so the convolution sums stay exact in floating point.",
      "Transform both chunk lists, multiply pointwise, transform back.",
      "Run one carry pass."
    ],
    cost: "<p>Θ(M log M), which is why it wins beyond a few tens of thousands of digits.</p>",
    bestWhen: "Hundreds of thousands of digits, or polynomial multiplication.",
    code: {
      title: "Convolution with small chunks, exact in double precision",
      lang: "nim",
      text: `import math

proc convolve(a, b: seq[float]): seq[float] =
  # a direct convolution kept short for illustration;
  # a real implementation replaces this loop with a transform
  result = newSeq[float](a.len + b.len - 1)
  for i in 0 ..< a.len:
    for j in 0 ..< b.len:
      result[i + j] += a[i] * b[j]

echo convolve(@[345.0, 12.0], @[789.0, 6.0])`,
      note: "Gives <code>@[272205.0, 11538.0, 72.0]</code>, which after a base-1000 carry pass is 12345 × 6789 = 83810205."
    },
    anim: {
      kind: "array",
      title: "Transform, multiply, invert",
      frames: [
        { cells: [{ v: "a" }, { v: "b" }, { v: "c" }, { v: "d" }], note: "Two polynomials, four coefficients each in a real case." },
        { cells: [{ v: "A" }, { v: "B" }, { v: "C" }, { v: "D", state: "active" }], note: "Transform both: now they are values at points." },
        { cells: [{ v: "A·A'", state: "done" }, { v: "B·B'", state: "done" }, { v: "C·C'", state: "done" }, { v: "D·D'", state: "done" }], note: "Multiply point by point — linear work." },
        { cells: [{ v: "c0", state: "compare" }, { v: "c1", state: "compare" }, { v: "c2", state: "compare" }, { v: "c3", state: "compare" }], note: "Invert the transform to get the product's coefficients." }
      ]
    },
    caseRef: { code: "VFMUL", path: "number-theory/VFMUL", text: "Three hundred thousand digits per number." }
  }
]);

ACADEMY.registry["big-integers"].variantSummary =
  "<p><strong>How to choose:</strong> few operations and a small source limit, base-10⁹ limbs; general multiplication up to a few thousand digits, schoolbook; very long numbers, a transform. Never build the whole number when only a remainder is needed.</p>";

ACADEMY.addVariants("proof-before-code", [
  {
    key: "loop-invariant",
    name: "Loop invariant",
    tagline: "One sentence that is true at every moment of the loop.",
    time: "—",
    space: "—",
    stable: null,
    idea: "<p>Write down what a variable means at each step. Then check three things: it is true before the loop, one pass keeps it true, and at the end it is the answer.</p>",
    steps: [
      "State the sentence, for example: after k steps, best is the largest of the first k values.",
      "Check it before the loop starts.",
      "Check a pass preserves it, and that the exit condition turns it into the answer."
    ],
    cost: "<p>No runtime cost; it replaces debugging.</p>",
    bestWhen: "Every loop that accumulates, searches or scans.",
    code: {
      title: "Three checks for a maximum scan",
      lang: "nim",
      text: `proc largest(values: seq[int]): int =
  result = values[0]
  # invariant: result == max(values[0 .. i])
  for i in 1 ..< values.len:
    if values[i] > result: result = values[i]
  # at exit, result == max of everything

doAssert largest(@[7, 3, 9, 4]) == 9
doAssert largest(@[5]) == 5
doAssert largest(@[-2, -9, -1]) == -1
echo "checks passed"`,
      note: "The three assertions are a normal case, a single element, and all negatives."
    },
    anim: {
      kind: "bars",
      title: "The invariant holds after every step",
      frames: [
        { values: [7, 3, 9, 4], state: ["done", "normal", "normal", "normal"], pointers: { "i": 0 }, note: "Before the loop: best = 7, the largest of the first one." },
        { values: [7, 3, 9, 4], state: ["done", "done", "normal", "normal"], pointers: { "i": 1 }, note: "After one pass: best = 7, largest of the first two." },
        { values: [7, 3, 9, 4], state: ["done", "done", "done", "normal"], pointers: { "i": 2 }, note: "After two passes: best = 9, largest of the first three." }
      ]
    }
  },
  {
    key: "two-colour",
    name: "Two-colour bounds",
    tagline: "Green below, red above; shrink the gap without losing the answer.",
    time: "O(log n) steps",
    space: "O(1)",
    stable: null,
    idea: "<p>Maintain two markers with a strict rule: green satisfies the condition, red does not, and the gap is more than one. Testing the middle always shrinks the gap, so the loop terminates with the markers adjacent.</p>",
    steps: [
      "Place green and red so the rule holds.",
      "Test the middle of the gap.",
      "Move whichever marker the test allows."
    ],
    cost: "<p>Each step at least halves the gap, so about log₂ n tests.</p>",
    bestWhen: "Any monotone yes/no condition over an ordered domain.",
    code: {
      title: "Two markers, no off-by-one",
      lang: "nim",
      text: `proc firstAtLeast(values: seq[int], target: int): int =
  var green = -1
  var red = values.len
  while red - green > 1:
    let mid = green + (red - green) div 2
    if values[mid] < target: green = mid
    else: red = mid
  red

echo firstAtLeast(@[2, 5, 8, 12], 8)
echo firstAtLeast(@[2, 5, 8, 12], 9)`,
      note: "Prints 2 then 3: the first value at least 8, and the first at least 9."
    },
    anim: {
      kind: "array",
      title: "Green and red close in",
      frames: [
        { cells: [{ v: "2", state: "done" }, { v: "5", state: "done" }, { v: "8" }, { v: "12", state: "compare" }], pointers: { "green": 1, "red": 3 }, note: "Green at 5, red at 12. Gap is two." },
        { cells: [{ v: "2", state: "done" }, { v: "5", state: "done" }, { v: "8", state: "done" }, { v: "12", state: "compare" }], pointers: { "green": 2, "red": 3 }, note: "Test the middle: 8 is large enough, so red moves to 8. Gap is one: the answer is red." }
      ]
    },
    caseRef: { code: "AGGRCOW", path: "greedy-search-enumeration/AGGRCOW", text: "The same two markers over a gap instead of an array." }
  },
  {
    key: "exchange",
    name: "Exchange argument",
    tagline: "Swap the greedy choice into any good solution and show nothing got worse.",
    time: "—",
    space: "—",
    stable: null,
    idea: "<p>Take the best possible solution. Replace its first choice with the greedy one. If the result is still just as good, the greedy choice was safe. Repeat for every position.</p>",
    steps: [
      "Let the greedy choice be g and the optimal first choice be o.",
      "Show swapping o for g costs nothing.",
      "Conclude the greedy solution is optimal by induction."
    ],
    cost: "<p>No runtime cost; it is what turns a plausible rule into a correct algorithm.</p>",
    bestWhen: "Proving a greedy rule, or deciding whether a table is really necessary.",
    code: {
      title: "A rule that survives, checked against brute force",
      lang: "nim",
      text: `proc greedyLongestRun(values: seq[int]): int =
  var last = low(int)
  for v in values:
    if v > last:
      result += 1
      last = v

proc bruteLongestRun(values: seq[int]): int =
  for i in 0 ..< values.len:
    var length = 1
    var last = values[i]
    for j in i + 1 ..< values.len:
      if values[j] > last:
        length += 1
        last = values[j]
    result = max(result, length)

doAssert greedyLongestRun(@[1, 2, 3, 2, 4]) == bruteLongestRun(@[1, 2, 3, 2, 4])
echo "the rule matches brute force here"`,
      note: "On a strictly increasing prefix greedy is right; the assertion shows where the two agree, and a counterexample would break it."
    },
    anim: {
      kind: "bars",
      title: "Greedy versus the best solution",
      frames: [
        { values: [1, 2, 3, 2, 4], state: ["done", "done", "done", "muted", "done"], note: "Greedy takes every value larger than the last: 1, 2, 3, then 4 — length four." },
        { values: [1, 2, 3, 2, 4], state: ["done", "done", "done", "muted", "done"], note: "Brute force finds the same length here. On data where greedy fails, the two would differ and the assertion would stop the program." }
      ]
    }
  }
]);

ACADEMY.registry["proof-before-code"].variantSummary =
  "<p><strong>How to choose:</strong> loops need an invariant; monotone searches need the two-marker rule; greedy rules need an exchange argument. All three are written before the code, and all three are checked against a small case.</p>";
