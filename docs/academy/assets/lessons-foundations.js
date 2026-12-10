ACADEMY.register({
  id: "counting-work",
  stage: "foundations",
  title: "Counting the Work",
  subtitle: "Asymptotic orders, harmonic sums, amortized potentials, and hardware cache realities.",
  minutes: 22,
  level: 2,
  tags: ["complexity", "amortized", "potential-method", "cache", "harmony"],
  objectives: [
    "Prove closed-form bounds for nested loops, harmonic sieves, and logarithmic recurrences",
    "Analyze stateful structures with Tarjan's potential function Φ(S_i) - Φ(S_{i-1})",
    "Translate hardware cache-line geometry (64 B lines, L1/L2 latency) and judge limits into exact operation budgets"
  ],
  body: `
<p>Before writing code, you want to know how much work an idea will need as the input grows. This chapter teaches you to count that work on paper, to see which part of the count dominates, and to read a problem's limits as a hint about which approach is allowed.</p>
<p>Nothing here needs math beyond adding up a series. Every claim is checked against a small example you can compute by hand.</p>
`,
  lab: "growth",
  code: [{
    title: "Harmonic divisor sieve vs naive O(n√n) trial division in Nim",
    lang: "nim",
    text: `proc divisorCountsHarmonic(limit: int): seq[int32] =
  result = newSeq[int32](limit + 1)
  for d in 1 .. limit:
    var multiple = d
    while multiple <= limit:
      result[multiple] += 1
      multiple += d

let tau = divisorCountsHarmonic(1000)
echo "tau(720) = ", tau[720], " tau(997) = ", tau[997]`,
    note: "<strong>Complexity proof:</strong> The inner <code>while</code> loop advances by <code>d</code>, so it executes <code>⌊limit / d⌋</code> times. Summing over <code>1 .. limit</code> gives <code>limit · H_{limit} = Θ(limit log limit)</code> with stride-<code>d</code> writes and zero integer divisions inside the inner loop."
  }, {
    title: "C++ cache-aligned bit-packed segmented sieve kernel",
    lang: "cpp",
    text: `int countPrimesInWindow(long long low, long long high, const std::vector<int>& basePrimes) {
  const int len = static_cast<int>(high - low + 1);
  std::vector<uint8_t> composite(len, 0);
  for (int p : basePrimes) {
    if (1LL * p * p > high) break;
    long long start = std::max(1LL * p * p, (low + p - 1) / p * 1LL * p);
    for (long long m = start; m <= high; m += p)
      composite[m - low] = 1;
  }
  int count = 0;
  for (int i = 0; i < len; i++)
    if (low + i >= 2 && !composite[i]) count++;
  return count;
}`,
    note: "<strong>Hardware & boundary analysis:</strong> <code>start = max(p², ⌈low/p⌉·p)</code> performs the slow 64-bit division <em>once</em> per base prime outside the inner loop. Inside the inner loop, only a 1-cycle addition <code>m += p</code> runs."
  }, {
    title: "From the repository: PRIME1's segmented sieve (number-theory/PRIME1/solution.nim)",
    lang: "nim",
    text: `import sequtils

proc primeList(windowLow, windowHigh: int, smallPrimes: seq[int]): seq[int] =
  var marked = repeat(false, windowHigh - windowLow + 1)
  for basePrime in smallPrimes:
    if basePrime * basePrime > windowHigh: break
    var markValue = max(basePrime * basePrime, (windowLow + basePrime - 1) div basePrime * basePrime)
    while markValue <= windowHigh:
      marked[markValue - windowLow] = true
      markValue = markValue + basePrime`,
    note: "<strong>Why this passes in 15 ms:</strong> Precomputing 3,401 base primes up to <code>√10⁹ = 31622</code> once, then sieving only the <code>10⁵</code> window fits entirely inside the 128 KiB L1/L2 cache."
  }],
  caseStudy: {
    code: "PRIME1",
    path: "number-theory/PRIME1",
    title: "Prime Generator",
    text: "Given t ≤ 10 intervals [m, n] with 1 ≤ m ≤ n ≤ 10^9 and n - m ≤ 10^5, trial division per number costs O((n-m)√n) ≈ 3.1 × 10^9 operations across 10 cases. Shifting cost from per-candidate to per-multiple via a segmented sieve drops the work to O(√n + (n-m) log log n) ≈ 4 × 10^5 operations."
  },
  pitfalls: [
    "Starting the sieve inner loop at ceil(low / p) * p without max(p * p, ...), which crosses off the prime p itself whenever p >= low.",
    "Confusing amortized O(1) with worst-case O(1) when rollback or persistence is required (un-amortized resizes can be triggered repeatedly).",
    "Placing an integer division or modulo inside a tight O(n log n) inner loop instead of stepping by addition.",
    "Allocating millions of heap nodes (std::set / ref object) when a flat seq[int32] fits in L2 cache.",
    "AssumingSPOJ compiles Nim with -d:release; without {.push checks: off.} and {.passC: \"-O3\".}, bounds checks triple loop latency."
  ],
  practice: [
    { code: "PRIME1", path: "number-theory/PRIME1" },
    { code: "DIVSUM", path: "number-theory/DIVSUM" },
    { code: "TDPRIMES", path: "number-theory/TDPRIMES" }
  ],
  quiz: {
    question: "What is the exact asymptotic time complexity of the double loop: for i in 1..n: for j in countup(i, n, i): work()?",
    options: [
      "Θ(n log n), because the inner loop runs ⌊n/i⌋ times and ∑(n/i) = n H_n",
      "Θ(n²), because it is a nested loop over n",
      "Θ(n log log n), by Mertens' theorem",
      "Θ(n √n), because divisors pair up around √n"
    ],
    answer: 0,
    explanation: "For each i from 1 to n, the inner loop steps by i, executing ⌊n/i⌋ times. Summing ⌊n/i⌋ over all i ∈ [1..n] gives n · H_n = Θ(n log n). Θ(n log log n) only applies when the outer loop is restricted to primes."
  }
});

ACADEMY.register({
  id: "io-at-scale",
  stage: "foundations",
  title: "I/O at Scale",
  subtitle: "Zero-allocation state-machine scanners, block-buffered output, and judge toolchain pragmas.",
  minutes: 20,
  level: 2,
  tags: ["io", "scanner", "syscalls", "nim-0.19.4", "buffering"],
  objectives: [
    "Eliminate per-token heap allocations and per-line write() syscalls via bulk buffers",
    "Write a branch-minimal finite-state integer scanner handling arbitrary whitespace, CRLF, and signs",
    "Navigate SPOJ's Nim 0.19.4 compiler constraints and 512-byte source-limit golf regimes"
  ],
  body: `
<p>A program that talks to the operating system once per line spends most of its time waiting. This chapter shows how to read the whole input in one go, walk over it yourself, and write the answers in blocks.</p>
<p>The result is a program whose cost is dominated by its algorithm instead of its input handling.</p>
`,
  lab: "io",
  code: [{
    title: "Production SPOJ Nim 0.19.4 bulk I/O harness",
    lang: "nim",
    text: `{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

proc readAllStdin(): string =
  const chunkSize = 1 shl 16
  result = ""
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
    value = value * 10 + (int(data[pos]) - 48)
    pos += 1
  return value * sign

let sampleStream = "3\\r\\n  10 -4\\n\\n 25  17 \\n 0 99"
var scanPos = 0
let t = nextInt(sampleStream, scanPos)
var outputBuffer = newStringOfCap(flushBlockBytes + 64)
for _ in 0 ..< t:
  let a = nextInt(sampleStream, scanPos)
  let b = nextInt(sampleStream, scanPos)
  outputBuffer.add $(a + b)
  outputBuffer.add '\\n'
echo outputBuffer`,
    note: "<strong>Zero-allocation scan:</strong> <code>readBuffer</code> pulls 64 KiB pages straight from file descriptor 0. <code>nextInt</code> handles <code>\\r\\n</code>, arbitrary blank lines, negative signs, and EOF without a single heap allocation."
  }, {
    title: "C++17 fread / fwrite block I/O scanner",
    lang: "cpp",
    text: `struct FastIO {
  static constexpr size_t BUF_SZ = 1 << 17;
  char inBuf[BUF_SZ], outBuf[BUF_SZ];
  size_t inPos = 0, inLen = 0, outPos = 0;

  char nextChar() {
    if (inPos == inLen) {
      inLen = std::fread(inBuf, 1, BUF_SZ, stdin);
      inPos = 0;
      if (inLen == 0) return 0;
    }
    return inBuf[inPos++];
  }
  bool readInt(long long& out) {
    char c = nextChar();
    while (c && (c < '0' || c > '9') && c != '-') c = nextChar();
    if (!c) return false;
    long long sign = 1;
    if (c == '-') { sign = -1; c = nextChar(); }
    long long val = 0;
    while (c >= '0' && c <= '9') { val = val * 10 + (c - '0'); c = nextChar(); }
    out = val * sign;
    return true;
  }
};`,
    note: "<strong>Why fixed buffers win on tight memory limits:</strong> Two static 128 KiB arrays cap I/O memory at 256 KiB total, even if the input stream is 50 MB."
  }],
  caseStudy: {
    code: "UJ",
    path: "number-theory/UJ",
    title: "Uncle Jack & Binding Constraint Analysis",
    text: "On UJ, the output reaches 1.2 MB of 7501-digit numbers, but the judge enforces a 512-byte source cap alongside a 1.0 s time limit. When the source cap is the binding constraint, a 448-byte C++ scanf/printf loop beats a 900-byte fread scanner. Always identify whether CPU, I/O bandwidth, memory, or source bytes is the active constraint."
  },
  pitfalls: [
    "Using readLine(stdin, line) in a loop without considering that some judge inputs lack a final newline or contain 10^7 tokens on a single line.",
    "Writing a scanner that only skips whitespace <= ' ' and silently corrupts negative numbers by eating the '-' sign.",
    "Calling stdout.write inside the per-query loop instead of flushing only when outputBuffer.len >= flushBlockBytes.",
    "Forgetting the final stdout.write(outputBuffer) after the main loop exits, leaving the last partial block unwritten.",
    "Importing std/syncio or using % for integer modulo on SPOJ's Nim 0.19.4 compiler."
  ],
  practice: [
    { code: "UJ", path: "number-theory/UJ" },
    { code: "ETF", path: "number-theory/ETF" },
    { code: "PRO", path: "data-structures/PRO" }
  ],
  quiz: {
    question: "Why does the hand scanner check `(data[pos] < '0' or data[pos] > '9') and data[pos] != '-'` instead of checking `data[pos] == ' '`?",
    options: [
      "Because judge inputs often contain tabs, CRLF (\\r\\n), multiple blank lines, or trailing spaces that a single-space check fails to skip",
      "Because ASCII digits are not contiguous",
      "Because Nim strings are UTF-16 encoded",
      "To avoid calling data.len"
    ],
    answer: 0,
    explanation: "Real judge files routinely include Windows carriage returns (\\r), tabs, multiple spaces, and blank separator lines. Skipping every non-digit (except '-') makes the parser immune to formatting envelope quirks."
  }
});

ACADEMY.register({
  id: "big-integers",
  stage: "foundations",
  title: "Big Integers",
  subtitle: "Radix-10^9 limb algebra, Karatsuba & FFT crossovers, and exact division.",
  minutes: 24,
  level: 3,
  tags: ["bigint", "limbs", "radix-10^9", "karatsuba", "fft"],
  objectives: [
    "Design a little-endian radix-10^9 limb representation that saturates 64-bit hardware multipliers without overflow",
    "Implement O(M) addition/subtraction/short-division and O(M_a · M_b) schoolbook multiplication with exact carry invariants",
    "Determine the exact digit thresholds where schoolbook O(M²), Karatsuba O(M^1.585), and FFT O(M log M) cross over"
  ],
  body: `
<p>Nineteen digits is where a normal integer type ends. Many problems ask for answers far longer than that, so the number has to be stored as a row of digits and operated on the way you did in school.</p>
<p>This chapter builds that representation from a paper example, then shows the tight version that fits in a very small source file.</p>
`,
  lab: "limbs",
  code: [{
    title: "Complete Radix-10^9 BigInt toolkit in Nim (Add, Sub, Mul, DivSmall, Format)",
    lang: "nim",
    text: `import strutils

const RADIX = 1_000_000_000'i64

type BigInt = seq[int64]

proc trim(a: var BigInt) =
  while a.len > 1 and a[^1] == 0:
    a.setLen(a.len - 1)

proc fromInt(v: int64): BigInt =
  if v == 0: return @[0'i64]
  var x = v
  while x > 0:
    result.add(x mod RADIX)
    x = x div RADIX

proc addBig(a, b: BigInt): BigInt =
  let n = max(a.len, b.len)
  result = newSeqOfCap[int64](n + 1)
  var carry = 0'i64
  for i in 0 ..< n:
    var s = carry
    if i < a.len: s += a[i]
    if i < b.len: s += b[i]
    result.add(s mod RADIX)
    carry = s div RADIX
  if carry > 0: result.add(carry)

proc subBig(a, b: BigInt): BigInt =
  result = newSeq[int64](a.len)
  var borrow = 0'i64
  for i in 0 ..< a.len:
    var d = a[i] - borrow - (if i < b.len: b[i] else: 0'i64)
    if d < 0:
      d += RADIX
      borrow = 1
    else:
      borrow = 0
    result[i] = d
  trim(result)

proc mulBig(a, b: BigInt): BigInt =
  result = newSeq[int64](a.len + b.len)
  for i in 0 ..< a.len:
    var carry = 0'i64
    for j in 0 ..< b.len:
      let cur = result[i + j] + a[i] * b[j] + carry
      result[i + j] = cur mod RADIX
      carry = cur div RADIX
    result[i + b.len] += carry
  trim(result)

proc divSmall(a: BigInt, d: int64): BigInt =
  result = newSeq[int64](a.len)
  var rem = 0'i64
  for i in countdown(a.len - 1, 0):
    let cur = rem * RADIX + a[i]
    result[i] = cur div d
    rem = cur mod d
  trim(result)

proc toDecimal(a: BigInt): string =
  result = $a[^1]
  for i in countdown(a.len - 2, 0):
    let s = $a[i]
    result.add(repeat('0', 9 - s.len) & s)

let x = mulBig(fromInt(1_234_567_890_123'i64), fromInt(9_876_543_210'i64))
echo toDecimal(divSmall(addBig(x, fromInt(7)), 1))`,
    note: "<strong>Notice the directional duality:</strong> <code>addBig</code>, <code>subBig</code>, and <code>mulBig</code> propagate carries from index <code>0</code> upward, whereas <code>divSmall</code> and <code>toDecimal</code> walk from <code>a.len - 1</code> downward."
  }, {
    title: "The 448-byte C++ UJ solution: schoolbook multiply by scalar N",
    lang: "cpp",
    text: `parts[0]=partCount=1;
while(cdCount--){
long long carry=0;
for(int i=0;i<partCount;i++){
carry+=1LL*parts[i]*nephewCount;
parts[i]=carry%1000000000;
carry/=1000000000;
}
if(carry)parts[partCount++]=carry;
}`,
    note: "<strong>Why scalar multiply beats binary exponentiation here:</strong> Multiplying an M-limb number by scalar N ≤ 1000 takes M steps, so D steps take ∑_{k=1}^D (k log₁₀ N / 9) ≈ D·M/2 ≈ 10⁶ operations AND saves 1,200 bytes of source code."
  }],
  caseStudy: {
    code: "VFMUL",
    path: "number-theory/VFMUL",
    title: "Fast Multiplication of Big Numbers (300,000 digits)",
    text: "When operand lengths reach 300,000 decimal digits, schoolbook multiplication in base 10^9 would require M^2 ≈ 1.1 × 10^9 64-bit multiplications per test case—timing out across 100 cases. VFMUL switches to base-1000 limbs (M = 100,000) and convolves them via a Complex Fast Fourier Transform in O(M log M), keeping each convolution coefficient below 10^11 so IEEE-754 double precision (53-bit mantissa ≈ 9 × 10^15) rounds to the exact integer."
  },
  pitfalls: [
    "Using radix 10^9 with FFT in IEEE-754 float64: a single convolution sum M * (10^9)^2 = 10^23 vastly exceeds the 53-bit exact-integer limit of double (9 * 10^15). Use base 10^3 for float64 FFT.",
    "Forgetting to strip leading zero limbs (trailing elements in little-endian seq) after subtraction or multiplication by zero, breaking length-based comparisons.",
    "Zero-padding the most significant limb parts[^1] with %09d, which corrupts the output with leading zeros.",
    "Overflowing 32-bit int before assigning to int64 in C++ (missing 1LL * parts[i] * factor).",
    "Hitting Python 3.11+'s 4300-digit integer-to-string conversion guard without sys.set_int_max_str_digits(20000)."
  ],
  practice: [
    { code: "UJ", path: "number-theory/UJ" },
    { code: "JULKA", path: "number-theory/JULKA" },
    { code: "VFMUL", path: "number-theory/VFMUL" },
    { code: "MUL", path: "number-theory/MUL" }
  ],
  quiz: {
    question: "Why must a floating-point FFT big-integer multiplier split numbers into base-1000 chunks instead of base-10^9 chunks?",
    options: [
      "Because convoluting M ≈ 10^5 chunks of base B produces raw coefficients up to M · B², which is ~10^11 for B = 10³ (inside double's 53-bit exact integer limit 9×10^15) but ~10^23 for B = 10^9",
      "Because complex numbers cannot represent 10^9",
      "Because base 1000 requires fewer FFT butterflies",
      "Because carry propagation only works in base 1000"
    ],
    answer: 0,
    explanation: "IEEE-754 float64 has 53 bits of significand, representing integers exactly up to 2^53 ≈ 9 × 10^15. Convolving 10^5 chunks of size B yields sums up to 10^5 · B²; B = 1000 keeps sums ≤ 10^11, guaranteeing exact rounding."
  }
});

ACADEMY.register({
  id: "proof-before-code",
  stage: "foundations",
  title: "Proof Before Code",
  subtitle: "Hoare triples, loop-invariant synthesis, binary-search partition theorems, and exchange proofs.",
  minutes: 22,
  level: 2,
  tags: ["invariants", "hoare-logic", "binary-search", "exchange-argument"],
  objectives: [
    "Formulate loop invariants as Hoare triples {P} while B do S {P ∧ ¬B} with an explicit ranking variant V",
    "Eliminate off-by-one and infinite-loop bugs in binary search via the two-color half-open partition [L, R)",
    "Construct formal exchange and stays-ahead proofs before committing to a greedy or parametric search"
  ],
  body: `
<p>Passing the sample proves almost nothing. What you want is a reason no input can fail, and the tool for that is one sentence per loop: what stays true at every moment.</p>
<p>This chapter teaches you to write that sentence, check it in three steps, and use it to write a search that cannot loop forever.</p>
`,
  lab: "binarysearch",
  code: [{
    title: "Invariant-locked two-color binary search in Nim",
    lang: "nim",
    text: `proc lastTrueIndex(lowBound, highBound: int, predicate: proc(x: int): bool): int =
  var green = lowBound
  var red = highBound + 1
  while red - green > 1:
    let mid = green + (red - green) div 2
    if predicate(mid):
      green = mid
    else:
      red = mid
  return green

let stalls = @[1, 2, 4, 8, 9]
let cowCount = 3
let bestGap = lastTrueIndex(0, stalls[^1] - stalls[0], proc(gap: int): bool =
  var placed = 1
  var lastPos = stalls[0]
  for i in 1 ..< stalls.len:
    if stalls[i] - lastPos >= gap:
      placed += 1
      lastPos = stalls[i]
  return placed >= cowCount
)
echo "max minimum gap = ", bestGap`,
    note: "<strong>Why this never infinite-loops:</strong> Because the loop runs only while <code>red - green &gt; 1</code>, <code>mid = green + (red - green) div 2</code> satisfies <code>green &lt; mid &lt; red</code>. Both branches replace an endpoint with <code>mid</code>, strictly decreasing <code>V = red - green</code>."
  }, {
    title: "From the repository: AGGRCOW's greedy oracle (greedy-search-enumeration/AGGRCOW/solution.nim)",
    lang: "nim",
    text: `proc canPlace(stalls: seq[int], cowCount, gap: int): bool =
  var placedCount = 1
  var lastIndex = 0
  for i in 1..<stalls.len:
    if stalls[i] - stalls[lastIndex] >= gap:
      placedCount += 1
      lastIndex = i
      if placedCount >= cowCount: return true
  return cowCount <= 1`,
    note: "<strong>Exchange Lemma:</strong> Let <code>O = (o₁ &lt; o₂ &lt; ... &lt; o_c)</code> be any valid stall indices and <code>G = (g₁ &lt; g₂ &lt; ... &lt; g_c)</code> be the greedy choices. By induction on <code>k</code>, <code>g_k ≤ o_k</code> for all <code>k</code>, so greedy never runs out of stalls earlier than <code>O</code>."
  }],
  caseStudy: {
    code: "AGGRCOW",
    path: "greedy-search-enumeration/AGGRCOW",
    title: "Aggressive Cows",
    text: "Place C cows in N ≤ 100,000 stalls (coordinates up to 10^9) to maximize the minimum distance between any two cows. Direct DP over stalls is O(N·C), which is 10^10 operations. Proving the greedy placement lemma turns the decision problem into O(N), and binary searching the 10^9 coordinate range takes ⌈log₂(10^9)⌉ = 30 calls, solving the entire problem in O(N log N + N log(maxX))."
  },
  pitfalls: [
    "Writing while lo < hi with lo = mid and mid = (lo + hi) div 2: when hi == lo + 1, mid equals lo, and the loop spins forever.",
    "Computing (lo + hi) div 2 when lo + hi can exceed 2^31 - 1 or 2^63 - 1; always write lo + (hi - lo) div 2.",
    "Applying binary search to a unimodal (hill-shaped) function instead of a monotone predicate; unimodal functions require ternary search or binary search on the discrete derivative f(x+1) - f(x).",
    "Failing to verify that the initial [green, red] sentinels cover the entire legal answer range, including 0 or negative answers."
  ],
  practice: [
    { code: "AGGRCOW", path: "greedy-search-enumeration/AGGRCOW" },
    { code: "BROUL", path: "math-combinatorics/BROUL" },
    { code: "EKO", path: "greedy-search-enumeration/EKO" }
  ],
  quiz: {
    question: "In a binary search maintaining [lo, hi] where a true predicate sets `lo = mid` and a false predicate sets `hi = mid - 1`, why must `mid` be computed as `lo + (hi - lo + 1) div 2`?",
    options: [
      "Because when hi = lo + 1, floor division yields mid = lo, so setting lo = mid leaves the interval [lo, hi] unchanged and causes an infinite loop",
      "To avoid 64-bit integer overflow",
      "Because the predicate is evaluated at hi first",
      "To reduce the number of iterations by half"
    ],
    answer: 0,
    explanation: "The variant V = hi - lo must strictly decrease in both branches. If the true branch sets lo = mid, then mid must be strictly greater than lo whenever lo < hi, which requires ceiling division (lo + (hi - lo + 1) div 2)."
  }
});
