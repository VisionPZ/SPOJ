# GCJ102B — World Cup 2010 (SPOJ)

https://www.spoj.com/problems/GCJ102B/

## Problem

A knockout tournament has $2^P$ teams across $P$ rounds, and each match has a known ticket price. Each team $i$ can miss at most $M[i]$ matches it plays under every possible outcome, and you want the cheapest set of tickets that guarantees this.

The input starts with the test case count $T$. Each test case gives $P$, then $2^P$ integers $M[0] \dots M[2^P - 1]$, then $P$ lines of ticket prices from round $1$ ($2^{P-1}$ prices) to the final ($1$ price).

For each test case numbered from $1$, print `Case #x: y`, where $y$ is the minimum total ticket cost.

This table lists the input bounds and judge limits.

| Item | Limit |
| --- | --- |
| Test cases $T$ | $1 \le T \le 50$ |
| Rounds $P$ | $1 \le P \le 10$ |
| Miss limit $M[i]$ | $0 \le M[i] \le P$ |
| Match price | $0 \le \text{price} \le 100000$ |
| Time limit | 20 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

The largest valid answer is $1023 \times 100000 = 102{,}300{,}000$, which fits inside a 64-bit integer.

Sample input:

```text
2
2
1 1 0 1
1 1
1
3
1 2 3 2 1 0 1 3
100 150 50 90
500 400
800
```

Sample output:

```text
Case #1: 2
Case #2: 1350
```

## Idea

Think of planning a road trip home from the bottom of a family tree while carrying a coupon book of allowed skips spent above you.

Each team starts as a leaf in a fixed binary bracket tree, and its possible matches form the path to the final (the root). We run a bottom-up dynamic program (a table filled from leaves to root) storing `dp[slot][matchIdx][missedAbove]`, the cheapest subtree cost when `missedAbove` matches strictly above `matchIdx` go unbought.

Each node tests two choices—buy its ticket or skip it—and reads only its two children. Trying every ticket subset directly tests $2^{2^P - 1}$ choices, which reaches $2^{1023}$ when $P = 10$.

This bottom-up table solves each case in one pass over the tree with fixed flat arrays.

## Why It Works

1. Every round pairs the two lowest remaining team IDs, so winners keep their original bracket order and form a fixed full binary tree of height $P$.
2. A team can reach the final and play all $P$ matches on its path, while losing earlier only inspects a prefix of that path.
3. Because a prefix never contains more missed matches than the full path, guaranteeing at most $M[i]$ misses on every outcome means at most $M[i]$ skipped matches on team $i$'s root-to-leaf path.
4. Once we fix how many strict ancestors of a match node are skipped (`missedAbove`), the two child subtrees share no matches and solve independently.
5. At a match node, buying its ticket pays `price` and keeps `missedAbove` unchanged for both children; skipping pays $0$ and passes `missedAbove + 1` to both children.
6. Clamping sums at `infCost` ($10^{15}$) keeps impossible states safe from 64-bit overflow while staying far above the maximum real cost ($1.023 \times 10^8$).

This table defines every term in the recurrence.

| Term | Meaning |
| --- | --- |
| `roundIdx` | Current tournament round from $1$ (opening round) to $P$ (final) |
| `matchIdx` | Position of a match inside the current round, starting at $0$ |
| `missedAbove` | Count of skipped matches strictly above the current node |
| `leftIdx`, `rightIdx` | Child indices `2 * matchIdx` and `2 * matchIdx + 1` from the prior round |
| `price` | Ticket cost of the current match |
| `infCost` | Sentinel value $10^{15}$ marking an impossible state |

Each state merges its two children in constant time using the minimum of buying and skipping.

This table traces the second sample case ($P = 3$, $M = [1, 2, 3, 2, 1, 0, 1, 3]$).

| Round | Node | Price | Table indexed by `missedAbove` |
| --- | --- | --- | --- |
| 0 | team 0 ($M=1$) | — | `[0, 0, inf, inf]` |
| 0 | team 1 ($M=2$) | — | `[0, 0, 0, inf]` |
| 0 | team 2 ($M=3$) | — | `[0, 0, 0, 0]` |
| 0 | team 3 ($M=2$) | — | `[0, 0, 0, inf]` |
| 0 | team 4 ($M=1$) | — | `[0, 0, inf, inf]` |
| 0 | team 5 ($M=0$) | — | `[0, inf, inf, inf]` |
| 0 | team 6 ($M=1$) | — | `[0, 0, inf, inf]` |
| 0 | team 7 ($M=3$) | — | `[0, 0, 0, 0]` |
| 1 | match 0 (0 vs 1) | 100 | `[0, 100, inf]` |
| 1 | match 1 (2 vs 3) | 150 | `[0, 0, 150]` |
| 1 | match 2 (4 vs 5) | 50 | `[50, inf, inf]` |
| 1 | match 3 (6 vs 7) | 90 | `[0, 90, inf]` |
| 2 | match 0 (0..3) | 500 | `[100, 600]` |
| 2 | match 1 (4..7) | 400 | `[450, inf]` |
| 3 | match 0 (final) | 800 | `[1350]` |

The final root entry at `missedAbove = 0` reads `1350`, matching the sample output.

## Code

Shared constants and fixed buffers keep all tables static and avoid per-case allocation.

```nim
const
  maxRounds = 10
  maxTeams = 1 shl maxRounds
  maxStates = maxRounds + 1
  infCost = 1_000_000_000_000_000'i64
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  casePrefix = "Case #"
```

`maxTeams` equals $1024$ and `maxStates` equals $11$, matching the worst case $P = 10$.
Clamping impossible states to `infCost` stops repeated additions from overflowing `int64`.
Both I/O buffers use $2^{18}$ bytes (256 KiB).

The input scanner reads stdin in bulk chunks and parses non-negative integers directly from bytes.

```nim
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
```

Skipping bytes `<= ' '` handles blank lines, tabs, extra spaces, and CRLF endings.
Stopping on EOF inside the digit loop handles inputs without a trailing newline.
All problem values are non-negative, so no minus sign branch is needed.

The output writer formats each answer line into one reusable buffer and flushes before overflow.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt64(value: int64) =
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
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

proc writeCaseLine(caseIndex: int; answer: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  for idx in 0 ..< casePrefix.len:
    outputBuf[outputPos] = casePrefix[idx]
    inc outputPos
  appendInt64(int64(caseIndex))
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt64(answer)
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Checking `outputPos + flushMargin > outputBufSize` leaves 64 bytes of room per line.
Each case line takes at most 20 bytes, so the entire file flushes once at exit.

`solveCase` seeds the leaf layer and folds pairs of child tables upward across two alternating slots.

```nim
proc solveCase(): int64 =
  var roundCountRaw = 0'i64
  discard readNextInt64(roundCountRaw)
  let roundCount = int(roundCountRaw)
  let teamCount = 1 shl roundCount
  for teamIdx in 0 ..< teamCount:
    var limitRaw = 0'i64
    discard readNextInt64(limitRaw)
    missLimit[teamIdx] = int(limitRaw)

  var curSlot = 0
  for teamIdx in 0 ..< teamCount:
    let allowed = missLimit[teamIdx]
    for missedAbove in 0 .. roundCount:
      if missedAbove <= allowed:
        dp[curSlot][teamIdx][missedAbove] = 0'i64
      else:
        dp[curSlot][teamIdx][missedAbove] = infCost

  var matchCount = teamCount
  for roundIdx in 1 .. roundCount:
    matchCount = matchCount shr 1
    let maxMissedAbove = roundCount - roundIdx
    let nxtSlot = curSlot xor 1
    for matchIdx in 0 ..< matchCount:
      var price = 0'i64
      discard readNextInt64(price)
      let leftIdx = matchIdx shl 1
      let rightIdx = leftIdx or 1
      for missedAbove in 0 .. maxMissedAbove:
        var buyCost = price + dp[curSlot][leftIdx][missedAbove] + dp[curSlot][rightIdx][missedAbove]
        if buyCost > infCost:
          buyCost = infCost
        var skipCost = dp[curSlot][leftIdx][missedAbove + 1] + dp[curSlot][rightIdx][missedAbove + 1]
        if skipCost > infCost:
          skipCost = infCost
        if buyCost < skipCost:
          dp[nxtSlot][matchIdx][missedAbove] = buyCost
        else:
          dp[nxtSlot][matchIdx][missedAbove] = skipCost
    curSlot = nxtSlot

  return dp[curSlot][0][0]
```

`maxMissedAbove` drops from $P - 1$ in round $1$ to $0$ in the final, so `missedAbove + 1` stays in bounds.
Flipping `curSlot xor 1` replaces the old layer with zero array copies.
When the loop ends, `dp[curSlot][0][0]` holds the exact minimum cost for the whole tournament.

`main` reads the case count, runs each case in sequence, and performs the final flush.

```nim
proc main() =
  var caseCountRaw = 0'i64
  if not readNextInt64(caseCountRaw):
    return
  let caseCount = int(caseCountRaw)
  for caseIdx in 1 .. caseCount:
    let answer = solveCase()
    writeCaseLine(caseIdx, answer)
  flushOutput()

main()
```

Empty input returns cleanly without writing output.
The final `flushOutput` writes every buffered answer line in one call.

## Complexity

This table summarizes time and space per phase for a single test case.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan | $O(2^P)$ | $O(1)$ buffer |
| Leaf initialization | $O(P \cdot 2^P)$ | $O(P \cdot 2^P)$ |
| Bottom-up DP rounds | $O(P \cdot 2^P)$ | $O(P \cdot 2^P)$ |
| Output write | $O(1)$ | $O(1)$ buffer |
| Total per case | $O(P \cdot 2^P)$ | $O(P \cdot 2^P)$ |

Across all $T \le 50$ cases with $P \le 10$, the DP evaluates at most $(P - 1)2^P + 1 = 9217$ transitions per case, totaling under $4.7 \times 10^5$ transitions.
Total static memory stays under 1 MB for the two DP slots and I/O buffers.

By contrast, checking every subset of tickets takes $O(2^{2^P - 1})$ time and cannot finish past $P = 4$.
