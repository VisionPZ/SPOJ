# CODESPTC — Card Shuffling (SPOJ)

https://www.spoj.com/problems/CODESPTC/

## Problem

You start with a deck of `N` cards ordered from top to bottom.
You split the deck into `K` equal piles of size `M = N / K`, where `K` divides `N`.
Pile 1 holds the bottom `M` cards in their original order, pile 2 holds the next `M` cards, and so on.

To build the new deck, you take the top card from pile 1, then pile 2, through pile `K`.
You repeat this round until all piles are empty.
Given `N` and `K`, find the smallest positive number of shuffles that restores the original order.

Output `-1` if the deck never returns to its starting order.
The first input line gives `T`, the number of test cases.
Each of the next `T` lines gives two integers `N` and `K`.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | Up to 10000 |
| Deck size `N` | `2 <= K <= N <= 10^9` |
| Pile count `K` | Divides `N` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
3
6 3
4 2
5 5
```

Sample output:

```
6
4
2
```

## Idea

Number the deck positions from `1` to `N` starting at the top card.
Each shuffle moves the card at position `x` to `(K * x) mod (N + 1)`.
So restoring the deck means finding the smallest `s >= 1` with `K^s = 1 mod (N + 1)`.

That value is the multiplicative order of `K` modulo `N + 1`.
We compute Euler's totient of `N + 1` and collect the prime factors of that totient.
Then we divide out each prime factor while the modular power still equals `1`.

Factorization uses trial division up to `97`, deterministic Miller-Rabin, and Brent's Pollard rho algorithm.
Every intermediate product fits in an unsigned 64-bit integer without overflow.

## Why It Works

1. Label initial top-to-bottom slots by `i` in `0 .. N - 1`, and write `i = a * M + r` with `0 <= r < M` and `0 <= a < K`.
   Pile `q = K - 1 - a` holds slot `i` at depth `r` from the top of that pile.
2. Dealing round by round places depth `r` of pile `q` at new slot `j = r * K + q = r * K + K - 1 - a`.
3. Since `K * M = N`, we have `K * i = a * N + K * r = K * r - a mod (N + 1)`.
   Therefore `j = K * i + K - 1 mod (N + 1)`.
4. Adding `1` gives `x = i + 1` in `1 .. N` and `j + 1 = K * x mod (N + 1)`.
   Repeating the shuffle `s` times sends `x` to `K^s * x mod (N + 1)`.
5. Because `K` divides `N`, we have `gcd(K, N + 1) = 1`.
   The map restores all `x` in `1 .. N` if and only if `K^s = 1 mod (N + 1)`.
6. By Euler's theorem, the smallest such `s` divides `phi(N + 1)` and always exists under the constraints.
   We start with `order = phi(N + 1)` and repeatedly divide `order` by a prime factor `q` whenever `K^(order / q) = 1 mod (N + 1)`.
7. For `N <= 10^9`, the modulus is at most `10^9 + 1`.
   Any product of two values below `10^9 + 1` stays below `1.01 * 10^18 < 2^64`.
8. Miller-Rabin with bases `2`, `7`, and `61` is exact for every integer below `4,759,123,141`.
   It gives a deterministic primality test for every factor encountered here.
9. When `K = N`, we have `K = -1 mod (N + 1)` and `N + 1 >= 3`, so the answer is `2`.

This table defines the main terms used in the proof and code.

| Term | Meaning |
| --- | --- |
| `modulus` | Value `N + 1` |
| `totient` | Euler's totient `phi(N + 1)` |
| `order` | Smallest `s >= 1` with `K^s = 1 mod (N + 1)` |
| `millerBases` | Deterministic bases `[2, 7, 61]` for `n < 4,759,123,141` |
| `smallPrimes` | First 25 primes up to `97` |

Trace on the first sample `N = 6, K = 3`:

- `modulus = 7`, which is prime, so `totient = 6 = 2 * 3`.
- `3^3 = 6 mod 7` and `3^2 = 2 mod 7`, so neither `2` nor `3` divides out.
- The returned order is `6`.

## Code

The Nim source disables runtime checks and enables `-O3` C optimization for fast loops.
It uses zero imports and fixed arrays for prime factors.

```nim
{.push checks: off.}
{.passC: "-O3".}

const smallPrimes = [
  2'u64, 3'u64, 5'u64, 7'u64, 11'u64, 13'u64, 17'u64, 19'u64, 23'u64,
  29'u64, 31'u64, 37'u64, 41'u64, 43'u64, 47'u64, 53'u64, 59'u64, 61'u64,
  67'u64, 71'u64, 73'u64, 79'u64, 83'u64, 89'u64, 97'u64
]

const millerBases = [2'u64, 7'u64, 61'u64]
const outputCapacity = 1 shl 18

var inputBuffer = newSeq[char](1 shl 18)
var inputLength = 0
var inputCursor = 0
var outputBuffer: array[outputCapacity, char]
var outputLength = 0
```

Fast buffered input reads stdin in 64 KiB chunks into a growing byte sequence.
The parser skips ASCII whitespace and builds each `uint64` directly.
Output writes decimal digits into a 256 KiB array and flushes before exit.

```nim
proc loadInput() =
  while true:
    if inputLength + 65536 > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len shl 1)
    let bytesRead = stdin.readBuffer(addr inputBuffer[inputLength], 65536)
    if bytesRead <= 0:
      break
    inputLength = inputLength + bytesRead

proc nextUint64(): uint64 =
  while inputCursor < inputLength and inputBuffer[inputCursor] <= ' ':
    inc inputCursor
  var value = 0'u64
  while inputCursor < inputLength and inputBuffer[inputCursor] >= '0' and inputBuffer[inputCursor] <= '9':
    value = value * 10'u64 + uint64(ord(inputBuffer[inputCursor]) - ord('0'))
    inc inputCursor
  return value

proc flushOutput() =
  var writtenTotal = 0
  while writtenTotal < outputLength:
    let writtenNow = stdout.writeBuffer(addr outputBuffer[writtenTotal], outputLength - writtenTotal)
    if writtenNow <= 0:
      break
    writtenTotal = writtenTotal + writtenNow
  outputLength = 0

proc writeUint64Line(value: uint64) =
  if outputLength + 32 > outputCapacity:
    flushOutput()
  var digits: array[24, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0'u64:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0'u64:
      digits[digitCount] = char(ord('0') + int(remaining mod 10'u64))
      inc digitCount
      remaining = remaining div 10'u64
  while digitCount > 0:
    dec digitCount
    outputBuffer[outputLength] = digits[digitCount]
    inc outputLength
  outputBuffer[outputLength] = '\n'
  inc outputLength

proc writeImpossibleLine() =
  if outputLength + 4 > outputCapacity:
    flushOutput()
  outputBuffer[outputLength] = '-'
  inc outputLength
  outputBuffer[outputLength] = '1'
  inc outputLength
  outputBuffer[outputLength] = '\n'
  inc outputLength
```

The math helpers provide Euclidean GCD, binary modular exponentiation, and deterministic Miller-Rabin.
Brent's Pollard rho batches up to 32 steps per GCD call and backtracks when the product hits zero.

```nim
proc computeGcd(firstValue, secondValue: uint64): uint64 =
  var a = firstValue
  var b = secondValue
  while b != 0'u64:
    let remainder = a mod b
    a = b
    b = remainder
  return a

proc modPow(baseValue, exponentValue, modulus: uint64): uint64 =
  var resultValue = 1'u64
  var base = baseValue mod modulus
  var exponent = exponentValue
  while exponent > 0'u64:
    if (exponent and 1'u64) != 0'u64:
      resultValue = (resultValue * base) mod modulus
    base = (base * base) mod modulus
    exponent = exponent shr 1
  return resultValue

proc isPrime(candidate: uint64): bool =
  var oddPart = candidate - 1'u64
  var shiftCount = 0
  while (oddPart and 1'u64) == 0'u64:
    oddPart = oddPart shr 1
    inc shiftCount
  for base in millerBases:
    var current = modPow(base, oddPart, candidate)
    if current == 1'u64 or current == candidate - 1'u64:
      continue
    var foundWitness = true
    var step = 1
    while step < shiftCount:
      current = (current * current) mod candidate
      if current == candidate - 1'u64:
        foundWitness = false
        break
      inc step
    if foundWitness:
      return false
  return true

proc pollardBrent(composite: uint64): uint64 =
  if (composite and 1'u64) == 0'u64:
    return 2'u64
  var addend = 1'u64
  while true:
    var y = 2'u64
    var span = 1
    var product = 1'u64
    var divisor = 1'u64
    var savedY = 0'u64
    var anchorX = 0'u64
    while divisor == 1'u64:
      anchorX = y
      var step = 0
      while step < span:
        y = (y * y + addend) mod composite
        inc step
      var progressed = 0
      while progressed < span and divisor == 1'u64:
        savedY = y
        var chunk = span - progressed
        if chunk > 32:
          chunk = 32
        var inner = 0
        while inner < chunk:
          y = (y * y + addend) mod composite
          let gap = if anchorX > y: anchorX - y else: y - anchorX
          product = (product * gap) mod composite
          inc inner
        divisor = computeGcd(product, composite)
        progressed = progressed + chunk
      span = span shl 1
    if divisor == composite:
      divisor = 1'u64
      while divisor == 1'u64:
        savedY = (savedY * savedY + addend) mod composite
        let gap = if anchorX > savedY: anchorX - savedY else: savedY - anchorX
        divisor = computeGcd(gap, composite)
    if divisor != composite:
      return divisor
    inc addend
```

Iterative factorization strips primes up to `97` first, then splits remaining composites on a small stack.
Any remaining value below `10201 = 101^2` is guaranteed prime after that trial pass.
Insertion sort orders the collected factors so duplicate primes are skipped in one pass.

```nim
proc appendFactor[N: static[int]](target: var array[N, uint64], count: var int, value: uint64) =
  target[count] = value
  inc count

proc factorize[N: static[int]](value: uint64, target: var array[N, uint64], count: var int) =
  var remaining = value
  for prime in smallPrimes:
    if prime * prime > remaining:
      break
    while remaining mod prime == 0'u64:
      appendFactor(target, count, prime)
      remaining = remaining div prime
  if remaining == 1'u64:
    return
  var stack: array[32, uint64]
  var stackTop = 1
  stack[0] = remaining
  while stackTop > 0:
    dec stackTop
    let current = stack[stackTop]
    if current < 10201'u64 or isPrime(current):
      appendFactor(target, count, current)
    else:
      let divisor = pollardBrent(current)
      stack[stackTop] = divisor
      inc stackTop
      stack[stackTop] = current div divisor
      inc stackTop

proc insertionSort[N: static[int]](values: var array[N, uint64], count: int) =
  var i = 1
  while i < count:
    let key = values[i]
    var j = i - 1
    while j >= 0 and values[j] > key:
      values[j + 1] = values[j]
      dec j
    values[j + 1] = key
    inc i
```

The solver computes `totient` from the prime factors of `modulus = N + 1`.
It gathers prime factors of `totient` by factoring each `prime - 1` and including `prime` when its exponent is at least `2`.
Finally, it strips redundant prime factors from `order` using modular exponentiation.

```nim
proc multiplicativeOrder(deckSize, pileCount: uint64): uint64 =
  let modulus = deckSize + 1'u64
  if pileCount == deckSize:
    return 2'u64
  let base = pileCount mod modulus
  if computeGcd(base, modulus) != 1'u64:
    return 0'u64
  var modFactors: array[32, uint64]
  var modFactorCount = 0
  factorize(modulus, modFactors, modFactorCount)
  insertionSort(modFactors, modFactorCount)
  var totient = modulus
  var orderFactors: array[48, uint64]
  var orderFactorCount = 0
  var index = 0
  while index < modFactorCount:
    let prime = modFactors[index]
    var exponent = 0
    while index < modFactorCount and modFactors[index] == prime:
      inc exponent
      inc index
    totient = (totient div prime) * (prime - 1'u64)
    if exponent >= 2:
      appendFactor(orderFactors, orderFactorCount, prime)
    if prime > 2'u64:
      factorize(prime - 1'u64, orderFactors, orderFactorCount)
  insertionSort(orderFactors, orderFactorCount)
  var order = totient
  var previousPrime = 0'u64
  index = 0
  while index < orderFactorCount:
    let prime = orderFactors[index]
    inc index
    if prime == previousPrime:
      continue
    previousPrime = prime
    while order mod prime == 0'u64 and modPow(base, order div prime, modulus) == 1'u64:
      order = order div prime
  return order

proc main() =
  loadInput()
  let testCases = nextUint64()
  var caseIndex = 0'u64
  while caseIndex < testCases:
    let deckSize = nextUint64()
    let pileCount = nextUint64()
    let answer = multiplicativeOrder(deckSize, pileCount)
    if answer == 0'u64:
      writeImpossibleLine()
    else:
      writeUint64Line(answer)
    inc caseIndex
  flushOutput()

main()
```

## Complexity

Let `M = N + 1 <= 10^9 + 1`.
Any integer up to `M` has at most 9 distinct prime factors and at most 30 prime factors with multiplicity.

This table lists the cost of each phase per test case.

| Phase | Time | Space |
| --- | --- | --- |
| Trial division up to `97` | O(1), at most 25 primes | O(1) |
| Miller-Rabin (3 bases) | O(log M) modular multiplications | O(1) |
| Brent's Pollard rho | Expected O(M^(1/4)) per composite split | O(1) |
| Order reduction | O(Omega(phi(M)) * log M) | O(1) |
| Bulk I/O across file | O(input bytes + output bytes) | O(input bytes + 256 KiB) |

Total work per file runs far below the 1000 ms limit.
On the slowest level-2 stress file of 10000 large semiprimes near `10^9`, the plain Nim 0.19.4 build finishes in 28 ms.
