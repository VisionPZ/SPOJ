ACADEMY.addSegments("counting-work", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Two programs, one task, very different futures",
    hook: `
<p>You write a small program that adds up every pair of numbers in a list. On a list of ten numbers it finishes instantly. So does a second program that does something smarter. You cannot tell them apart.</p>
<p>Now the judge hands you a list of one hundred thousand numbers. One program finishes in a blink. The other is still running after ten seconds, and the judge has already killed it. Nothing about the code looked dangerous. The difference was hidden in how much work it asked for.</p>
<p>This chapter is about seeing that work <em>before</em> you write the code.</p>`,
    steps: [
      { text: "One loop that visits each of <code>n</code> items once does exactly <code>n</code> visits.", result: "n = 1,000 → 1,000 visits" },
      { text: "A loop inside a loop visits every pair, so it does <code>n × n</code> visits.", result: "n = 1,000 → 1,000,000 visits" },
      { text: "If one visit costs one nanosecond, compare the two.", result: "first: 0.001 ms   second: 1 ms" },
      { text: "Now grow the input a hundred times. Multiply the visit counts by 100 and 10,000.", result: "n = 100,000 → 0.1 ms versus 10,000 ms (10 s)" }
    ],
    insight: "A program's future is decided by its operation count written as a formula in the input size, not by how fast the laptop is.",
    body: `
<p>Everything in this book builds on that one habit: before coding, write down how many operations your idea needs as a function of <code>n</code>. If that function explodes with <code>n</code>, no amount of clever coding will save it.</p>`
  },
  {
    level: "Intermediate",
    tag: "counting by hand",
    title: "Counting the work with a bowl of counters",
    hook: `
<p>Imagine running the program on a tiny input with a bowl of counters beside you. Every time a comparison or an addition happens, you drop one counter in the bowl. When the program ends, you count the bowl. That number is the cost.</p>
<p>Doing this once on a small input tells you the shape of the formula. Then the shape tells you what happens on big inputs.</p>`,
    steps: [
      { text: "Take a triangular loop over four items: for each starting point i, visit every item from i to the end.", result: "i = 0 → 4 visits, i = 1 → 3, i = 2 → 2, i = 3 → 1" },
      { text: "Add them up.", result: "4 + 3 + 2 + 1 = 10" },
      { text: "Compare with the shortcut formula n·(n+1)/2 for n = 4.", result: "4 · 5 / 2 = 10 ✓" },
      { text: "Try n = 100 and use the formula instead of counting.", result: "100 · 101 / 2 = 5,050" },
      { text: "Double n to 200 and watch the result.", result: "200 · 201 / 2 = 20,100 — about four times larger, not twice" }
    ],
    insight: "When doubling the input roughly quadruples the work, you are looking at quadratic growth.",
    body: `
<p>The bowl never lies. For any loop you write, you can count on paper: how many times does the innermost action happen for n = 1, 2, 3, 4? Fit the numbers to a formula, then trust the formula for large n.</p>`,
    code: [{
      title: "Count the visits yourself, then check the formula",
      lang: "nim",
      text: `proc countVisits(n: int): int =
  for i in 0 ..< n:
    for j in i ..< n:
      result += 1

for n in [1, 2, 3, 4, 10, 100]:
  echo "n = ", n,
       "   counted = ", countVisits(n),
       "   formula = ", n * (n + 1) div 2`,
      note: "The two columns always agree. Run it and read the numbers: the counted value and the formula are the same for every n."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "The precise way to write the growth",
    hook: `
<p>Writing "it grows like n squared" is too loose for a proof. Mathematicians replace it with a short notation that means exactly one thing: an upper limit, ignoring constants and small terms.</p>`,
    insight: "Big-O keeps only the fastest-growing part, because for large inputs that part is the whole story.",
    math: `
<p>We say <code>f(n)</code> is <code>O(g(n))</code> when there is a constant <code>c &gt; 0</code> such that for all large enough <code>n</code>:</p>
$$f(n) \\le c \\cdot g(n)$$
<p>Three useful facts follow, and they are the ones you actually use:</p>
$$n + (n-1) + \\cdots + 1 = \\frac{n(n+1)}{2} = \\Theta(n^2)$$
$$\\sum_{d=1}^{n} \\left\\lfloor \\frac{n}{d} \\right\\rfloor = n H_n = \\Theta(n \\log n)$$
$$\\sum_{p \\le n,\\; p \\text{ prime}} \\frac{n}{p} = \\Theta(n \\log \\log n)$$
<p>The second line matters more than it looks. A loop that walks the multiples of every number looks nested and quadratic, but it is <em>not</em>: it is <code>n log n</code>. The third line is the same trick restricted to prime steps, and it is why a sieve is fast.</p>`,
    steps: [
      { text: "Test the middle formula on a small case: for n = 10, walk the multiples of 1..10 and count how many steps each takes.", result: "10 + 5 + 3 + 2 + 2 + 1 + 1 + 1 + 1 + 1 = 27" },
      { text: "Compare with n·ln n + 0.577·n rounded.", result: "10 · 2.30 + 5.77 ≈ 28.8 — the same size" },
      { text: "For n = 1000 the multiple-walk does about 7,500 steps, while a true pair loop would do 500,000.", result: "the multiple loop is 66 times cheaper" }
    ],
    body: `
<p>So when you see <code>for d in 1..n: for m in d, 2d, 3d... </code>, do not panic and call it quadratic. Count the inner steps as <code>n/d</code> and sum: you get <code>n log n</code>. Recognising this one sum is worth more than memorising a table of complexities.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Why the same formula can be forty times slower",
    hook: `
<p>Two programs can need the same number of operations and still differ by a factor of forty. The operations are not equally expensive. Some touch memory that is right next to the processor; some wait for a trip to main memory.</p>
<p>Choosing data layout is therefore part of the algorithm, not an afterthought.</p>`,
    steps: [
      { text: "Reading a value from L1 cache, right beside the CPU.", result: "≈ 4 cycles" },
      { text: "Reading it from main memory when it is not cached.", result: "≈ 200 cycles — fifty times more" },
      { text: "A flat array of integers walks memory in order, one cache line after another.", result: "fast, predictable" },
      { text: "A tree of separate small objects jumps around memory on every step.", result: "the same step count, forty times slower" }
    ],
    insight: "Prefer flat arrays and stride-one loops; they turn a theoretical cost into a real one you can measure.",
    body: `
<p>Two practical consequences you will reuse in every later chapter. First, store data contiguously (<code>seq[int]</code>, <code>vector&lt;int&gt;</code>) instead of one heap object per element. Second, when a problem needs many yes/no flags, pack sixty-four of them into one machine word and flip them with a single instruction.</p>`,
    code: [{
      title: "Same work, better layout: flag array versus packed bits",
      lang: "nim",
      text: `import bitops

# One byte per flag: 64 bytes touched for 64 flags
proc countFlagsBytes(flags: seq[bool]): int =
  for flag in flags:
    if flag: result += 1

# One word per 64 flags: the CPU ORs and counts them at once
proc countFlagsPacked(words: seq[uint64]): int =
  for word in words:
    result += countSetBits(word)

var bytes = newSeq[bool](256)
var packed = newSeq[uint64](4)
for i in countup(0, 255, 3):
  bytes[i] = true
  packed[i shr 6] = packed[i shr 6] or (1'u64 shl (i and 63))

echo countFlagsBytes(bytes), " vs ", countFlagsPacked(packed)`,
      note: "Both print the same count, but the packed version touches four words instead of 256 bytes."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Where this decides a verdict",
    hook: `
<p>Here is the same lesson wearing a problem statement. The numbers in the statement tell you which complexity is allowed. Reading them correctly is half the solution.</p>`,
    steps: [
      { text: "Read the largest legal input in the statement.", result: "PRIME1: ranges up to 10⁹, but each window is at most 10⁵ wide" },
      { text: "Ask what a per-candidate loop would cost over the whole range.", result: "about 3 × 10⁹ steps — far too slow" },
      { text: "Notice the window is small even though the values are huge.", result: "so mark only the window, not the range" },
      { text: "The work becomes proportional to the window, not the values.", result: "about 4 × 10⁵ steps — comfortably fast" }
    ],
    insight: "The constraints are not decoration; they are the problem telling you the shape of the intended solution.",
    body: `
<p>Keep this checklist beside you for the rest of the book:</p>
<ul>
  <li><code>n ≤ 20</code>: try every subset.</li>
  <li><code>n ≤ 500</code>: a triple loop is allowed.</li>
  <li><code>n ≤ 5,000</code>: a double loop is allowed.</li>
  <li><code>n ≤ 200,000</code>: aim for <code>n log n</code> — sort, or use a tree.</li>
  <li><code>n ≤ 2,000,000</code>: aim for a single linear pass.</li>
  <li>values up to <code>10⁹</code> or <code>10¹⁸</code>: do not loop over the values, only over the input.</li>
</ul>
<p>When the input is the whole universe and the work is a window on it, that is PRIME1 exactly. Same idea, different costumes, hundreds of times in this repository.</p>`
  }
]);

ACADEMY.addSegments("io-at-scale", [
  {
    level: "Beginner",
    tag: "start here",
    title: "A program that talks to the operating system once per line",
    hook: `
<p>Your program does two kinds of work: thinking, and talking to the outside world. Thinking is cheap. Talking is not. Every time you read a line or print a line, the program stops, hands control to the operating system, and waits to be given control back.</p>
<p>A million lines means a million of those handovers. The thinking part never gets a chance to matter.</p>`,
    steps: [
      { text: "Read one line with a formatted reader.", result: "one trip to the operating system" },
      { text: "Do that for a million lines.", result: "one million trips" },
      { text: "Each trip costs a few microseconds even when the line is tiny.", result: "a million trips ≈ several seconds, before any real work" },
      { text: "Read the same million lines in blocks of 128 KiB instead.", result: "a few dozen trips, total — the cost nearly disappears" }
    ],
    insight: "Go to the operating system rarely and carry a lot: read the whole input, then parse it in memory.",
    body: `
<p>The fix is not a faster library. It is a different shape: take everything in one go, keep it in memory, and walk over it yourself. The same applies to output.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Walking the bytes with one finger",
    hook: `
<p>Once the whole input sits in one string, reading a number is just pointing at characters. You move one finger along the string: skip anything that is not a digit, then collect digits until they stop.</p>`,
    steps: [
      { text: "Input text in memory: <code>\"3  10 -4\"</code>. The finger starts at the first character." },
      { text: "Skip characters until a digit or a minus sign appears.", result: "finger at <code>'3'</code>" },
      { text: "Collect digits, growing the value as you go: value = value × 10 + digit.", result: "3" },
      { text: "The next character is a space, so the number ends." },
      { text: "Repeat. Spaces, tabs, blank lines and carriage returns are all skipped by the same rule.", result: "next numbers: 10, then −4" }
    ],
    insight: "Skipping every character that is not part of a number makes the reader immune to spacing, blank lines and Windows line endings at no extra cost.",
    body: `
<p>Notice what this reader does <em>not</em> do: it does not split the text into a million little strings. It only moves an index. That is why it allocates nothing and stays fast.</p>`,
    code: [{
      title: "A number reader that moves one finger",
      lang: "nim",
      text: `proc nextInt(data: string, pos: var int): int =
  # skip everything that is not part of a number
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  if pos >= data.len:
    return 0
  var sign = 1
  if data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + (ord(data[pos]) - 48)
    pos += 1
  return value * sign

let text = "3  10 -4"
var pos = 0
echo nextInt(text, pos), " ", nextInt(text, pos), " ", nextInt(text, pos)`,
      note: "<code>pos</code> is passed by reference, so the caller keeps the finger position between calls. The program prints <code>3 10 -4</code>."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Collecting output without flushing a thousand times",
    hook: `
<p>The output side has the mirror problem. Printing a line at a time hands control to the operating system a thousand times. Instead, collect answers in one growing buffer and hand it over in large blocks.</p>`,
    insight: "Flush when the buffer is full, not after every answer; the buffer size becomes your memory ceiling and your performance guarantee at the same time.",
    math: `
<p>If the output has <code>B</code> bytes in total and you flush every <code>2^{17}</code> bytes, the number of handovers is at most:</p>
$$K = \\left\\lceil \\frac{B}{2^{17}} \\right\\rceil$$
<p>For ten megabytes of output that is about eighty handovers instead of one per line. The memory used never exceeds one block:</p>
$$\\text{memory} \\le 2^{17}\\ \\text{bytes} + \\text{one answer}$$
<p>Both statements hold no matter how long the output grows, which is why this pattern is safe on unbounded output.</p>`,
    steps: [
      { text: "Ten megabytes of output, printed one line at a time.", result: "tens of thousands of handovers" },
      { text: "Same output, buffered in 128 KiB blocks.", result: "⌈10,000,000 / 131,072⌉ = 77 handovers" },
      { text: "Peak extra memory.", result: "128 KiB, regardless of how much is printed" }
    ],
    body: `
<p>Two rules keep this safe. Flush when the buffer crosses the block size, and always flush once more after the loop, or the last partial block is lost. A missing final flush is one of the most common wrong answers in output-heavy problems.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "The full reading and writing harness",
    hook: `
<p>Here is the complete pattern that every fast solution in this repository uses: read all input, walk it with one finger, collect answers, flush in blocks.</p>`,
    steps: [
      { text: "Read the whole standard input into one string using fixed-size chunks." },
      { text: "Parse numbers with the finger reader." },
      { text: "Append each answer plus a newline to an output buffer." },
      { text: "When the buffer is large, write it and clear it without giving back its memory." },
      { text: "After the loop, write whatever is left." }
    ],
    insight: "One read loop, one parse loop, one flush rule. Everything else in the program is your actual algorithm.",
    body: `
<p>A note specific to this judge: its Nim compiler is old and does not enable release optimisations. The two pragmas at the top restore them, and without them even correct code runs several times slower.</p>`,
    code: [{
      title: "Read everything, parse, flush in blocks",
      lang: "nim",
      text: `{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

proc readAll(): string =
  const chunkSize = 1 shl 16
  var chunk = newString(chunkSize)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunkSize)
    if got <= 0: break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc nextInt(data: string, pos: var int): int =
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
  return value * sign

let data = readAll()
var pos = 0
var outBuf = newStringOfCap(flushBlockBytes + 64)

let caseCount = nextInt(data, pos)
for _ in 0 ..< caseCount:
  let a = nextInt(data, pos)
  let b = nextInt(data, pos)
  outBuf.add $(a + b)
  outBuf.add '\\n'
  if outBuf.len >= flushBlockBytes:
    stdout.write outBuf
    outBuf.setLen 0

stdout.write outBuf`,
      note: "<code>setLen 0</code> keeps the allocated memory and reuses it, so no new allocation happens per flush. The final write drains the remainder."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "Which limit is actually squeezing you",
    hook: `
<p>Before making input faster, find out what is really limiting you. Sometimes it is time. Sometimes it is memory. Sometimes it is not the input at all but a cap on how many bytes of source you may submit.</p>`,
    steps: [
      { text: "A problem with millions of tokens.", result: "the hand-written reader wins; the formatted one is the bottleneck" },
      { text: "A problem with a few thousand tokens but a tiny source cap.", result: "the short formatted calls win; a long reader would not fit" },
      { text: "A problem printing megabytes.", result: "block buffering is mandatory" },
      { text: "A problem with tight memory.", result: "block buffering also caps memory, so it helps twice" }
    ],
    insight: "Choose the input style by which resource the judge is actually rationing.",
    body: `
<p>The repository example is a problem where the source file may not exceed 512 bytes but the answers have thousands of digits. There, a compact formatted reader and writer is the correct choice, and it passed in one hundredth of a second. The lesson is not "always hand-write a reader"; it is "know what is being rationed."</p>`
  }
]);

ACADEMY.addSegments("big-integers", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Nineteen digits is a wall",
    hook: `
<p>A normal integer type in a programming language holds about nineteen decimal digits. Past that, it silently wraps around and gives you nonsense.</p>
<p>Many problems ask for answers far longer than nineteen digits: a factorial, a large power, an exact count. When the answer does not fit, you have to store the number the way you learned in school: one digit at a time, in a row.</p>`,
    steps: [
      { text: "Multiply 999,999,999 by itself with a 64-bit integer.", result: "fits: about 10¹⁸, just under the limit" },
      { text: "Now multiply three such numbers.", result: "about 10²⁷ — no longer fits, wraps to a wrong value" },
      { text: "Count the digits of the answer to a problem like 1000^2500.", result: "7501 digits — hundreds of times too long for one word" }
    ],
    insight: "If the answer can be longer than nineteen digits, you must represent it as a sequence of digits instead of a single number.",
    body: `
<p>Two honest options exist. Use a language with built-in large integers (Python, Java), or store the digits yourself. Both are correct; the choice depends on the judge's language list and on caps, which later chapters cover.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Multiplying the way you did on paper",
    hook: `
<p>Take the number 123 and multiply it by 10, digit by digit, starting from the right. That is exactly the procedure the computer will follow, just packaged nine digits at a time.</p>`,
    steps: [
      { text: "Store the digits from least significant to most: 123 becomes <code>[3, 2, 1]</code>." },
      { text: "Multiply the first digit by 10.", result: "3 × 10 = 30 → write 0, carry 3" },
      { text: "Multiply the next digit by 10 and add the carry.", result: "2 × 10 + 3 = 23 → write 3, carry 2" },
      { text: "Last digit with its carry.", result: "1 × 10 + 2 = 12 → write 2, carry 1" },
      { text: "A leftover carry becomes a new digit on the left.", result: "digits [0, 3, 2, 1] → the number 1230 ✓" }
    ],
    insight: "Multiplication is a single sweep over the digits carrying the overflow upward; nothing else is needed.",
    body: `
<p>Doing this nine decimal digits at a time instead of one is a pure speed choice: one machine multiplication handles nine digits, and the intermediate product still fits comfortably inside a 64-bit word.</p>`,
    code: [{
      title: "Multiply a digit list by a small number",
      lang: "nim",
      text: `# digits stored least significant first, each between 0 and 9
proc multiplyBy(digits: var seq[int], factor: int) =
  var carry = 0
  for i in 0 ..< digits.len:
    let cur = digits[i] * factor + carry
    digits[i] = cur mod 10
    carry = cur div 10
  while carry > 0:
    digits.add carry mod 10
    carry = carry div 10

var digits = @[3, 2, 1]        # the number 123
multiplyBy(digits, 10)
for i in countdown(digits.len - 1, 0):
  stdout.write digits[i]
echo ""`,
      note: "Read the loop as the paper procedure: multiply, keep the last digit, carry the rest upward. The output is <code>1230</code>."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Why nine digits at a time, and why it cannot overflow",
    hook: `
<p>If the storage base is small, the loop runs many times. If it is too large, the intermediate product overflows. There is one sweet spot, and it is determined by the size of a machine word.</p>`,
    insight: "Pick the largest base whose worst-case product still fits in one machine word; for 64-bit arithmetic that base is 10⁹.",
    math: `
<p>Store the number as a polynomial in a base <code>B</code>:</p>
$$A = \\sum_{i=0}^{M-1} a_i B^i, \\qquad 0 \\le a_i < B$$
<p>When two limbs meet, the largest possible intermediate value is:</p>
$$a_i b_j + r + c \\le (B-1)^2 + 2(B-1) = B^2 - 1$$
<p>With <code>B = 10^9</code> this is <code>10^{18} - 1</code>, which is below the largest signed 64-bit value <code>2^{63} - 1 ≈ 9.2 \\times 10^{18}</code>. The product can never overflow. With <code>B = 10^{10}</code> it would, which is why nine is the limit for decimal limbs.</p>
<p>The number of limbs grows by one for every nine decimal digits, so a 7,501-digit answer uses:</p>
$$M = \\left\\lceil \\frac{7501}{9} \\right\\rceil = 834 \\text{ limbs}$$`,
    steps: [
      { text: "Try the bound with <code>B = 10⁹</code>.", result: "(10⁹ − 1)² ≈ 10¹⁸, safe" },
      { text: "Try it with <code>B = 10¹⁰</code>.", result: "10²⁰ > 2⁶³ ≈ 9.2 × 10¹⁸, overflow" },
      { text: "Count limbs for a 7,501-digit answer.", result: "834 limbs" }
    ],
    body: `
<p>This is a general pattern worth remembering: the storage base is not arbitrary, it is chosen so the hottest arithmetic fits in one word. The same reasoning makes base <code>2^{64}</code> and base <code>2^{30}</code> popular in big-number libraries.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "A complete large integer that adds, multiplies and prints",
    hook: `
<p>Here is the whole thing working: addition, multiplication by a small number, and printing with the correct zero padding. This is exactly the shape of the accepted solution for the judge problem in the next layer.</p>`,
    steps: [
      { text: "Adding: sweep both numbers together, carrying one digit at a time." },
      { text: "Multiplying by a scalar: sweep one number, carrying upward." },
      { text: "Printing: the leftmost limb prints bare; every other limb prints padded to nine digits." },
      { text: "Normalise: drop leading zero limbs so zero has exactly one representation." }
    ],
    insight: "The only subtle part is printing, because an interior zero must appear as nine zeros, not one.",
    body: `
<p>Getting the padding wrong produces a number that looks almost right and is wrong by many orders of magnitude. Test printing with a number that contains an interior zero block, like <code>1000000001</code>.</p>`,
    code: [{
      title: "Large integer with add, multiply and padded printing",
      lang: "nim",
      text: `import strutils

const BASE = 1_000_000_000'i64

type Big = seq[int64]   # least significant limb first

proc normalise(a: var Big) =
  while a.len > 1 and a[^1] == 0:
    a.setLen(a.len - 1)

proc add(a, b: Big): Big =
  let n = max(a.len, b.len)
  result = newSeq[int64](n + 1)
  var carry = 0'i64
  for i in 0 ..< n:
    var s = carry
    if i < a.len: s += a[i]
    if i < b.len: s += b[i]
    result[i] = s mod BASE
    carry = s div BASE
  result[n] = carry
  normalise(result)

proc multiplyBy(a: Big, factor: int64): Big =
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
  normalise(result)

proc toText(a: Big): string =
  result = $a[^1]
  for i in countdown(a.len - 2, 0):
    result.add align($a[i], 9, '0')

# 1000 raised to the 25th power
var power: Big = @[1'i64]
for _ in 1 .. 25:
  power = multiplyBy(power, 1000)
echo toText(power), "   (", toText(power).len, " digits)"`,
      note: "The printing uses <code>align(..., 9, '0')</code> for every limb except the last, which is exactly the padded format."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "When the source file itself is the constraint",
    hook: `
<p>The judge problem UJ asks for powers with up to 7,501 digits, allows one second, and caps the submitted source at 512 bytes. Three limits, and the smallest one decides the design.</p>`,
    steps: [
      { text: "A general-purpose large integer class in C++.", result: "correct, but several thousand bytes — does not fit" },
      { text: "The same idea written tightly for this one task.", result: "448 bytes, fits with room to spare" },
      { text: "Time used at the maximum case.", result: "about 0.01 s, forty times inside the limit" },
      { text: "In Python, the same thing is four lines.", result: "large integers are built in, so the cap does not bite" }
    ],
    insight: "When the source is capped, write only what this problem needs; when it is not, use the language's built-in big integers.",
    body: `
<p>This is the pattern to carry forward: read all the limits, then choose the smallest design that satisfies all of them. In this case a scalar multiply inside a loop beats a general library, and also beats binary exponentiation, because the answers are long but the multiplier is small.</p>`,
    code: [{
      title: "The judged answer, complete (448 bytes of C++)",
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
      note: "Reading it in order: loop until the terminating pair, build the power limb by limb, print the top limb bare, then the rest padded. Every byte is doing work."
    }]
  }
]);

ACADEMY.addSegments("proof-before-code", [
  {
    level: "Beginner",
    tag: "start here",
    title: "Passing the sample proves almost nothing",
    hook: `
<p>You test your program on the example from the statement. It prints the right answer. You submit. It is rejected.</p>
<p>The sample is one input out of infinitely many. Passing it tells you that one path through your code works. It says nothing about the path where the list is empty, or where the answer is at the very end, or where two values are equal.</p>
<p>What you want instead is a reason that <em>no</em> input can fail. That is what this chapter is about.</p>`,
    steps: [
      { text: "Test on the sample only.", result: "one input checked" },
      { text: "Add a few hand-made cases: empty, one element, largest value.", result: "four or five inputs checked" },
      { text: "Write the sentence your loop keeps true.", result: "every possible input covered, up to your proof being right" }
    ],
    insight: "A test finds bugs; a reason rules them out. Learn to write the reason.",
    body: `
<p>The tool is small and you already use it informally. It is called a <em>loop invariant</em>: one sentence that is true before the loop, stays true after every pass, and by itself gives the answer when the loop ends.</p>`
  },
  {
    level: "Intermediate",
    tag: "step by step",
    title: "Finding the invariant in a loop you already wrote",
    hook: `
<p>Take the simplest loop there is: find the largest number in a list. Run it on <code>[7, 3, 9, 4]</code> and watch what is true after each step.</p>`,
    steps: [
      { text: "Start with best = 7, the first element." },
      { text: "Compare with 3; 3 is smaller, so best stays 7.", result: "best = 7 after looking at 2 elements" },
      { text: "Compare with 9; 9 is larger, so best becomes 9.", result: "best = 9 after 3 elements" },
      { text: "Compare with 4; smaller, so best stays 9.", result: "best = 9 after 4 elements" },
      { text: "State the pattern you just saw in words.", result: "\"after k steps, best is the largest of the first k elements\"" }
    ],
    insight: "The invariant is just a careful description of what the variable means at each moment, written as a rule instead of a hope.",
    body: `
<p>Once you have the sentence, check it the same way every time. Is it true at the start? Yes, after one element the largest so far is that element. Does one pass keep it true? Yes, comparing with the next element and taking the larger preserves "largest so far". Does it give the answer at the end? Yes, when k equals the length, "largest so far" is "largest".</p>`,
    code: [{
      title: "The invariant written as a comment-free check",
      lang: "nim",
      text: `proc largest(values: seq[int]): int =
  doAssert values.len > 0
  result = values[0]
  # invariant: result == max(values[0 .. i])
  for i in 1 ..< values.len:
    if values[i] > result:
      result = values[i]
    # still true here
  # at exit i is past the end, so result == max(values)

doAssert largest(@[7, 3, 9, 4]) == 9
doAssert largest(@[5]) == 5
doAssert largest(@[-2, -9, -1]) == -1
echo "all checks passed"`,
      note: "The three assertions are the three obligations: a normal case, a single element, and all-negative values."
    }]
  },
  {
    level: "Advanced",
    tag: "the rule",
    title: "Binary search, where invariants earn their keep",
    hook: `
<p>Binary search is the most famous place to lose an hour to an off-by-one error. It is also the place where a two-line invariant removes the guessing completely.</p>`,
    insight: "Keep a range that provably still contains the answer, and shrink it without ever discarding the answer.",
    math: `
<p>Picture the candidates arranged in a line, each one either green (the condition holds) or red (it does not). Because the condition is monotone, all greens sit to the left of all reds. Keep two markers with the rule:</p>
$$\\text{green is green}, \\qquad \\text{red is red}, \\qquad \\text{red} - \\text{green} > 1$$
<p>Each step tests the middle of the gap:</p>
$$\\text{mid} = \\text{green} + \\left\\lfloor \\frac{\\text{red} - \\text{green}}{2} \\right\\rfloor$$
<p>Because the gap is at least two, the middle is strictly between the markers, so whichever way we move, the gap shrinks by at least one. The loop cannot run forever, and it stops with the two markers adjacent — the last green and the first red. That is the answer.</p>`,
    steps: [
      { text: "Hunt for the first square at least 50 among 0..9." },
      { text: "Markers at green = 0, red = 10." },
      { text: "Test the middle, 5: 5² = 25 is too small, so move green to 5.", result: "green = 5, red = 10" },
      { text: "Test 7: 7² = 49 is too small, so green becomes 7.", result: "green = 7, red = 10" },
      { text: "Test 8: 8² = 64 is large enough, so red becomes 8.", result: "green = 7, red = 8 — adjacent, so the answer is 8" }
    ],
    body: `
<p>Notice that the loop never needed a special case, never used an inclusive/exclusive convention argument, and finished in three steps. The invariant did the reasoning for us.</p>`
  },
  {
    level: "Expert",
    tag: "making it fast",
    title: "Using the rule to search for an answer that is not in the array",
    hook: `
<p>The most valuable use of this idea is not searching an array. It is searching for the best value of a parameter, when you can only tell whether a candidate is good enough.</p>
<p>For example: what is the largest spacing at which all cows still fit in the stalls? You cannot look this up. But you can check any proposed spacing quickly.</p>`,
    steps: [
      { text: "Propose a spacing of 1.", result: "obviously all cows fit" },
      { text: "Propose something absurd, like the whole field width.", result: "they do not fit, so it is too big" },
      { text: "So there is a cut-off: every spacing below it works, every spacing above it fails." },
      { text: "That cut-off is exactly a green-to-red boundary, so binary search finds it." },
      { text: "Each check places cows greedily from the left, in one pass." }
    ],
    insight: "If you can check a candidate quickly, and bigger candidates are never easier, binary search turns a search over a huge range into about thirty checks.",
    body: `
<p>Two things must be true for this to be valid, and both are easy to verify: the check must be monotone (a larger spacing is never easier), and the check must be fast (one pass over the stalls). The greedy placement is correct because putting a cow in the earliest legal stall can only leave more room for the cows after it.</p>`,
    code: [{
      title: "Searching for the best spacing, not for an element",
      lang: "nim",
      text: `import algorithm

proc canPlace(stalls: seq[int], cows, gap: int): bool =
  var placed = 1
  var last = stalls[0]
  for i in 1 ..< stalls.len:
    if stalls[i] - last >= gap:
      placed += 1
      last = stalls[i]
      if placed >= cows: return true
  return placed >= cows

proc bestSpacing(stallsIn: seq[int], cows: int): int =
  var stalls = stallsIn
  stalls.sort(system.cmp[int])
  var green = 0
  var red = stalls[^1] - stalls[0] + 1
  while red - green > 1:
    let mid = green + (red - green) div 2
    if canPlace(stalls, cows, mid):
      green = mid
    else:
      red = mid
  return green

doAssert bestSpacing(@[1, 2, 4, 8, 9], 3) == 3
doAssert bestSpacing(@[1, 2, 3], 2) == 2
echo "spacing checks passed"`,
      note: "The two assertions are the two interesting shapes: a wide field with a tight answer, and three stalls with two cows."
    }]
  },
  {
    level: "Synthesis",
    tag: "real problems",
    title: "The habit that replaces debugging",
    hook: `
<p>Every algorithm in the rest of this book comes with a sentence like the one you just used. Learning to state it, and to check the three obligations, is the difference between guessing and knowing.</p>`,
    steps: [
      { text: "Write the sentence before the loop." },
      { text: "Check it is true before the first pass." },
      { text: "Check one pass preserves it." },
      { text: "Check the exit condition turns it into the answer." },
      { text: "Only then write the code." }
    ],
    insight: "Four checks on paper save an hour of printing variables.",
    body: `
<p>In the real problem AGGRCOW, this habit is what makes the greedy check trustworthy: the exchange argument says the earliest legal stall never hurts later cows, so the check can be a single pass. In binary search problems, it is what lets you write the loop once and never touch the bounds again.</p>
<p><strong>Practice order:</strong> start with the smallest problem where the idea can fail, then generalise. If the idea survives the smallest case, the invariant is usually the reason.</p>`
  }
]);
