# STC09 — Aesthetic Text (SPOJ)

https://www.spoj.com/problems/STC09/

## Problem

You are given $N$ words in order with lengths $\text{length}(1), \dots, \text{length}(N)$ and a maximum line width $M$. You must split the words into $K \ge 1$ consecutive non-empty lines so that no line exceeds width $M$. Adjacent words on the same line are separated by a single space, so a line containing words $i$ through $j$ inclusive has length

$$\text{line}(w) = \sum_{x=i}^{j} \text{length}(x) + (j - i).$$

The aestheticism coefficient of a layout is the sum of absolute length differences between consecutive lines:

$$\sum_{w=1}^{K-1} |\text{line}(w) - \text{line}(w+1)|,$$

or $0$ when everything fits on one line. Find the minimum possible aestheticism coefficient.

| Item | Limit |
| --- | --- |
| Line width limit $M$ | $1 \le M \le 10^6$ |
| Word count $N$ | $1 \le N \le 2000$ |
| Word length | Statement writes $1 \le \text{length}(i) \le N$, though sample 1 has `5 > 4`, so we handle up to $M$ |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

With word lengths up to $M = 10^6$ and $N = 2000$, alternating words of length $1$ and $10^6$ produces $1999 \times 999{,}999 = 1{,}998{,}998{,}001$, which sits close to the 32-bit signed limit. Using 64-bit integers removes any overflow risk.

Sample input 1:

```text
6 4
4 3 2 5
```

Sample output 1:

```text
3
```

Sample input 2:

```text
4 2
1 2
```

Sample output 2:

```text
0
```

## Idea

The penalty of starting a new line depends on the length of the previous line and the length of the current line. We define `dp[j][i]` as the minimum total cost to format words `1..j` so that the final line covers words `i..j`.

If we scanned every valid start `k` of the previous line for each `(i, j)` pair, the runtime would be $O(N^3)$, which is far too slow for $N = 2000$.

Instead, fix the break point between the previous line ending at `i - 1` and the current line starting at `i`. Because every word has positive length, the previous line length strictly decreases as `k` increases, while the current line length strictly increases as `j` increases. Splitting the absolute value into two signs lets a single sliding pointer and a prefix minimum array answer every `j` in amortized $O(1)$ time.

## Why It Works

Define transformed prefix sums:

- `pref[0] = 0`
- `pref[i] = pref[i - 1] + length(i) + 1`

Then any line covering words `i..j` has exact width `len(i, j) = pref[j] - pref[i - 1] - 1`. If `len(1, N) <= M`, one line fits all words and the answer is immediately `0`.

For a fixed break before word `i` ($2 \le i \le N$):

1. Let `kMin` be the smallest index with `len(kMin, i - 1) <= M`. Since `i` only increases, `kMin` never moves left, giving $O(N)$ total pointer work.
2. As `k` rises from `kMin` to `i - 1`, `prevLen[k] = len(k, i - 1)` strictly decreases.
3. For the current line `[i, j]`, `curLen = len(i, j)` strictly increases as `j` rises from `i` while `curLen <= M`.
4. Split `dp[i - 1][k] + |prevLen[k] - curLen|` into two cases:
   - **Shorter or equal previous line (`prevLen[k] <= curLen`):** `(dp[i - 1][k] - prevLen[k]) + curLen`. As `curLen` grows, any `k` that qualifies stays qualified. Pointer `p` starts at `i - 1` and moves left while `prevLen[p] <= curLen`, maintaining the running minimum `bestSmall`.
   - **Longer previous line (`prevLen[k] > curLen`):** `(dp[i - 1][k] + prevLen[k]) - curLen`. The remaining indices form the prefix `[kMin, p]`, so a precomputed prefix minimum array `prefBig[p]` returns their exact minimum in $O(1)$.
5. Taking the minimum over valid starting indices `startIdx` of the last line ending at `N` gives the global minimum.

The table is indexed as `dp[end][start]` so the inner `k` sweep reads row `i - 1` contiguously. Row width `maxN = 2003` avoids power-of-two cache aliasing on the column writes `dp[j][i]`.

Trace on sample 1 (`M = 6, N = 4, words = [4, 3, 2, 5]`, `pref = [0, 5, 9, 12, 18]`):

| `i` | Valid `k` | `dp[j][i]` values computed |
| --- | --- | --- |
| 1 | — | `dp[1][1] = 0` (`len = 4`) |
| 2 | 1 | `dp[2][2] = 1` (`len = 3`), `dp[3][2] = 2` (`len = 6`) |
| 3 | 2 | `dp[3][3] = 2` (`len = 2`) |
| 4 | 2, 3 | `dp[4][4] = min(2 + \|6 - 5\|, 2 + \|2 - 5\|) = 3` (`len = 5`) |

At `j = 4`, only `startIdx = 4` fits within `M = 6`, giving answer `3`.

## Code

The implementation uses bulk buffered input (`readBuffer` with a 256 KiB buffer), a hand-written integer scanner, a 256 KiB output buffer with a final flush, `{.push checks: off.}`, and `{.passC: "-O3".}`. It compiles cleanly under both Nim 0.19.4 and Nim 2.4.2.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  maxN = 2003
  infCost = 1_000_000_000_000_000'i64
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  pref: array[maxN, int64]
  prefBig: array[maxN, int64]
  prevLen: array[maxN, int64]
  dp: array[maxN, array[maxN, int64]]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt64Line(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
  else:
    var revDigits: array[24, char]
    var digitCount = 0
    var rem = value
    while rem > 0'i64:
      let quot = rem div 10'i64
      revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
      inc digitCount
      rem = quot
    while digitCount > 0:
      dec digitCount
      outputBuf[outputPos] = revDigits[digitCount]
      inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solve() =
  var maxLen = 0'i64
  var wordCountRaw = 0'i64
  if not readNextInt64(maxLen):
    return
  if not readNextInt64(wordCountRaw):
    return
  let n = int(wordCountRaw)
  pref[0] = 0'i64
  for i in 1 .. n:
    var w = 0'i64
    discard readNextInt64(w)
    pref[i] = pref[i - 1] + w + 1'i64

  if pref[n] - pref[0] - 1'i64 <= maxLen:
    appendInt64Line(0'i64)
    flushOutput()
    return

  for j in 1 .. n:
    if pref[j] - 1'i64 <= maxLen:
      dp[j][1] = 0'i64
    else:
      break

  var kMin = 1
  for i in 2 .. n:
    let prevBase = pref[i - 1]
    while kMin < i and (prevBase - pref[kMin - 1] - 1'i64) > maxLen:
      inc kMin

    var bestBig = infCost
    for k in kMin ..< i:
      let pLen = prevBase - pref[k - 1] - 1'i64
      prevLen[k] = pLen
      let val = dp[i - 1][k]
      if val < infCost:
        let big = val + pLen
        if big < bestBig:
          bestBig = big
      prefBig[k] = bestBig

    var p = i - 1
    var bestSmall = infCost
    for j in i .. n:
      let curLen = pref[j] - prevBase - 1'i64
      if curLen > maxLen:
        break
      while p >= kMin and prevLen[p] <= curLen:
        let val = dp[i - 1][p]
        if val < infCost:
          let small = val - prevLen[p]
          if small < bestSmall:
            bestSmall = small
        dec p

      var best = infCost
      if bestSmall < infCost:
        let cand = bestSmall + curLen
        if cand < best:
          best = cand
      if p >= kMin:
        let big = prefBig[p]
        if big < infCost:
          let cand = big - curLen
          if cand < best:
            best = cand
      dp[j][i] = best

  var ans = infCost
  let totalBase = pref[n]
  for startIdx in 1 .. n:
    if totalBase - pref[startIdx - 1] - 1'i64 <= maxLen:
      if dp[n][startIdx] < ans:
        ans = dp[n][startIdx]

  appendInt64Line(ans)
  flushOutput()

solve()
```

## Complexity

- **Time:** $O(N^2)$. For each split index `i` from `2` to `N`, building `prefBig` scans `k` from `kMin` to `i - 1` once, sweeping `j` touches at most `N - i + 1` endpoints, and pointer `p` decrements at most `i - kMin` times. At $N = 2000$, total work is at most about $2 \times 10^6$ loop steps.
- **Space:** $O(N^2)$. The `dp` table stores `2003 x 2003` 64-bit integers (about 32 MB), alongside 1D arrays and two 256 KiB I/O buffers.
