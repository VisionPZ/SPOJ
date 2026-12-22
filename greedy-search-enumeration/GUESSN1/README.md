# GUESSN1 — Guess The Number With Lies v1 (SPOJ)

https://www.spoj.com/problems/GUESSN1/

## Problem

An interactive judge picks a secret integer `x` in `[1, n]` and can lie at most once per game.
You send subset queries asking whether `x` lies in `S`, then output `ANSWER y` with `y = x`.

Each game starts after you print `START_GAME` and receive `n` and the query limit `m`.
Every query line has the form `QUERY k a1 a2 ... ak` with `1 <= k < n` and strictly increasing values in `[1, n]`.
The judge replies `YES` or `NO` after each query, and the game score is `c^2` for `c` queries.

The table below lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Games `T` | `1 <= T <= 2^7 = 128` |
| Range size `n` | `2 <= n <= 2^17 = 131072` |
| Lies per game | At most `1` |
| Game score | `c^2` (lower is better) |
| Time limit | `20000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Every valid query omits eliminated numbers so output stays small and avoids `SIGXFSZ`.

Sample communication (`J` is the judge and `P` is the player):

```
J: 3

P: START_GAME
J: 2 10

P: QUERY 1 1
J: YES
P: QUERY 1 2
J: YES
P: QUERY 1 1
J: NO
P: ANSWER 2

P: START_GAME
J: 2 10

P: QUERY 1 1
J: YES
P: QUERY 1 2
J: NO
P: ANSWER 1

P: START_GAME
J: 5 25

P: QUERY 3 1 3 5
J: YES
P: QUERY 2 2 4
J: YES
P: QUERY 3 1 2 3
J: YES
P: QUERY 2 1 2
J: NO
P: ANSWER 3
```

## Idea

Sort every surviving number into two buckets by lie count, then split both buckets so both replies carry equal remaining work.
Think of two suspect lists on a whiteboard: clean suspects with zero strikes and warned suspects with one strike.

Pelc's exact theorem gives the smallest query budget `q` for any state `(zeroCount, oneCount)`.
Each query takes a balanced slice from both sorted lists, merges them in linear time, and flips to the smaller complement inside active candidates.
A naive binary search ignores the one-lie rule and wastes queries or guesses wrong when the judge lies.

## Why It Works

1. Every candidate falls into one of three states: `0` strikes (`zeroList`), `1` strike (`oneList`), or `2+` strikes (eliminated forever).
2. With `q` queries left, a zero-strike number needs `q + 1` leaves, and a one-strike number needs `1` leaf.
3. The total volume `W(q, a, b) = a * (q + 1) + b` must fit inside `2^q` possible binary reply paths.
4. When `a` is odd (`a = 2k + 1`), the larger child keeps at least `k + 1` clean suspects and `k` warned suspects.
5. That forces `(k + 1) * q + k <= 2^(q - 1)`, rejecting `(3, 0)` at `4` queries and `(5, 0)` at `5`.
6. When `a = 0`, no lies remain, so ordinary binary search finishes in `ceil(log2(b))` queries.
7. Querying the smaller half of `zeroList` plus `oneList` never changes the two child states; it swaps `YES` and `NO` and halves query bytes.
8. Merging disjoint sorted slices keeps both arrays sorted, guarantees strictly increasing queries, and omits all eliminated numbers.

The table below defines each term used in the solver.

| Term | Meaning |
| --- | --- |
| `zeroList` | Sorted active numbers with `0` conflicting replies |
| `oneList` | Sorted active numbers with `1` conflicting reply |
| `budget` | Minimum queries `q` guaranteed to finish the current state |
| `takeZero` | Count selected from `zeroList` before optional complement flip |
| `takeOne` | Count selected from `oneList` before optional complement flip |
| `flipped` | True when querying the active complement produces a shorter line |

Every value in `zeroList` and `oneList` stays inside `[1, n]`, and the two lists never overlap.

The script-generated trace below solves `n = 5` with secret `3` and one lie on query `2`.

| Step | `A` (0 lies) | `B` (1 lie) | Budget | Query `S` | Reply | Flipped |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `[1, 2, 3, 4, 5]` | `[]` | 6 | `[1, 2]` | `NO` | no |
| 2 | `[3, 4, 5]` | `[1, 2]` | 5 | `[4, 5]` | `YES` | yes |
| 3 | `[4, 5]` | `[3]` | 4 | `[4]` | `NO` | no |
| 4 | `[5]` | `[3, 4]` | 3 | `[5]` | `NO` | yes |
| 5 | `[]` | `[3, 4, 5]` | 2 | `[3]` | `YES` | no |

Step `2` flips to `[4, 5]` to send two numbers instead of three, and the game finishes with `ANSWER 3` in `5` queries.

## Code

Shared buffers and token reader (reads one line at a time so interactive pipes never block):

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  digitZeroCode = 48
  initialCapacity = 16

var
  lineBuffer = ""
  tokenList: seq[string] = @[]
  tokenPos = 0
  outputBuffer = newStringOfCap(1 shl 18)
  zeroList = newSeq[int](initialCapacity)
  oneList = newSeq[int](initialCapacity)
  nextZeroList = newSeq[int](initialCapacity)
  nextOneList = newSeq[int](initialCapacity)

proc ensureCapacity(size: int) =
  if zeroList.len < size:
    zeroList.setLen(size)
    oneList.setLen(size)
    nextZeroList.setLen(size)
    nextOneList.setLen(size)

proc nextToken(): string =
  while tokenPos >= tokenList.len:
    if not readLine(stdin, lineBuffer):
      return ""
    tokenList.setLen(0)
    tokenPos = 0
    var pos = 0
    let limit = lineBuffer.len
    while pos < limit:
      while pos < limit and lineBuffer[pos] <= ' ':
        inc pos
      if pos >= limit:
        break
      let startPos = pos
      while pos < limit and lineBuffer[pos] > ' ':
        inc pos
      tokenList.add lineBuffer[startPos ..< pos]
  result = tokenList[tokenPos]
  inc tokenPos
```

`nextToken` splits whitespace, skips blank lines, and handles `CRLF` without reading past the current reply.
`ensureCapacity` grows all four arrays lazily up to the largest `n` seen so games reuse memory.

Pelc feasibility check and minimum query budget:

```nim
proc canSolve(budget, zeroCount, oneCount: int64): bool =
  if zeroCount + oneCount <= 1:
    return true
  if budget <= 0:
    return false
  let capacity = 1'i64 shl int(budget)
  if zeroCount == 0:
    return oneCount <= capacity
  if zeroCount * (budget + 1) + oneCount > capacity:
    return false
  if (zeroCount and 1) == 1:
    let halfZero = zeroCount shr 1
    if (halfZero + 1) * budget + halfZero > (capacity shr 1):
      return false
  return true

proc minQueries(zeroCount, oneCount: int64): int64 =
  var budget = 0'i64
  while not canSolve(budget, zeroCount, oneCount):
    inc budget
  result = budget
```

The odd check rejects states where the best split leaves a child larger than `2^(budget - 1)`.
`minQueries` runs in at most `22` iterations for `n <= 2^17` and uses `int64` to avoid overflow.

Balanced split selector:

```nim
proc chooseSplit(budget, zeroCount, oneCount: int64,
                 takeZero, takeOne: var int64) =
  if zeroCount == 0:
    takeZero = 0
    takeOne = oneCount shr 1
    return
  let totalActive = zeroCount + oneCount
  let nextBudget = budget - 1
  let halfZero = zeroCount shr 1
  var found = false
  var bestDiff = high(int64)
  var bestZero = halfZero
  var bestOne = 0'i64
  for candidateZero in halfZero .. (zeroCount - halfZero):
    let targetTwo = (zeroCount - 2 * candidateZero) * nextBudget + oneCount
    var centerOne = targetTwo div 2
    if centerOne < 0:
      centerOne = 0
    if centerOne > oneCount:
      centerOne = oneCount
    var lowOne = centerOne - 2
    if lowOne < 0:
      lowOne = 0
    var highOne = centerOne + 2
    if highOne > oneCount:
      highOne = oneCount
    for candidateOne in lowOne .. highOne:
      let querySize = candidateZero + candidateOne
      if querySize <= 0 or querySize >= totalActive:
        continue
      let yesZero = candidateZero
      let yesOne = zeroCount - candidateZero + candidateOne
      let noZero = zeroCount - candidateZero
      let noOne = candidateZero + oneCount - candidateOne
      if canSolve(nextBudget, yesZero, yesOne) and canSolve(nextBudget, noZero, noOne):
        let yesVol = yesZero * budget + yesOne
        let noVol = noZero * budget + noOne
        var diff = yesVol - noVol
        if diff < 0:
          diff = -diff
        if not found or diff < bestDiff:
          found = true
          bestDiff = diff
          bestZero = candidateZero
          bestOne = candidateOne
  if found:
    takeZero = bestZero
    takeOne = bestOne
    return
  takeZero = halfZero
  let capacityHalf = 1'i64 shl int(nextBudget)
  let yesLimit = capacityHalf - halfZero * budget - (zeroCount - halfZero)
  let noNeed = oneCount - (capacityHalf - (zeroCount - halfZero) * budget - halfZero)
  var pickedOne = if noNeed > 0: noNeed else: 0'i64
  if pickedOne > oneCount:
    pickedOne = oneCount
  if yesLimit >= 0 and pickedOne > yesLimit:
    pickedOne = yesLimit
  if takeZero + pickedOne <= 0:
    pickedOne = 1
  if takeZero + pickedOne >= totalActive:
    pickedOne = totalActive - 1 - takeZero
  takeOne = pickedOne
```

The search checks at most two values of `candidateZero` and five nearby values of `candidateOne`, so each call is `O(1)`.
Guarding `querySize` keeps every query strictly inside `[1, totalActive - 1]`.

Linear-time query writer with single flush per line:

```nim
proc writeMergedQuery(leftItems: var seq[int], leftStart, leftEnd: int,
                      rightItems: var seq[int], rightStart, rightEnd: int) =
  let queryCount = (leftEnd - leftStart) + (rightEnd - rightStart)
  outputBuffer.setLen(0)
  outputBuffer.add "QUERY "
  outputBuffer.add $queryCount
  var leftIdx = leftStart
  var rightIdx = rightStart
  while leftIdx < leftEnd and rightIdx < rightEnd:
    let leftVal = leftItems[leftIdx]
    let rightVal = rightItems[rightIdx]
    outputBuffer.add ' '
    if leftVal < rightVal:
      outputBuffer.add $leftVal
      inc leftIdx
    else:
      outputBuffer.add $rightVal
      inc rightIdx
  while leftIdx < leftEnd:
    outputBuffer.add ' '
    outputBuffer.add $leftItems[leftIdx]
    inc leftIdx
  while rightIdx < rightEnd:
    outputBuffer.add ' '
    outputBuffer.add $rightItems[rightIdx]
    inc rightIdx
  outputBuffer.add '\n'
  stdout.write outputBuffer
  flushFile(stdout)
```

Merging two disjoint sorted slices writes the query in ascending order without sorting.
One `stdout.write` and one `flushFile(stdout)` per query keep interactive communication fast and deadlock-free.

Game loop with complement flip and linear-time state update:

```nim
proc playGame() =
  stdout.write "START_GAME\n"
  flushFile(stdout)
  let nToken = nextToken()
  let maxToken = nextToken()
  if nToken.len == 0 or maxToken.len == 0:
    return
  let rangeSize = parseNonNegInt(nToken)
  ensureCapacity(rangeSize)
  var zeroCount = rangeSize
  var oneCount = 0
  for i in 0 ..< rangeSize:
    zeroList[i] = i + 1
  var budget = minQueries(zeroCount.int64, 0)
  while zeroCount + oneCount > 1:
    var takeZero = 0'i64
    var takeOne = 0'i64
    chooseSplit(budget, zeroCount.int64, oneCount.int64, takeZero, takeOne)
    let splitZero = int(takeZero)
    let splitOne = int(takeOne)
    let totalActive = zeroCount + oneCount
    let queryCount = splitZero + splitOne
    let flipped = queryCount * 2 > totalActive
    if flipped:
      writeMergedQuery(zeroList, splitZero, zeroCount, oneList, splitOne, oneCount)
    else:
      writeMergedQuery(zeroList, 0, splitZero, oneList, 0, splitOne)
    let replyToken = nextToken()
    if replyToken.len == 0:
      return
    var isYes = (replyToken[0] == 'Y' or replyToken[0] == 'y')
    if flipped:
      isYes = not isYes
    var newZeroCount = 0
    var newOneCount = 0
    if isYes:
      for i in 0 ..< splitZero:
        nextZeroList[i] = zeroList[i]
      newZeroCount = splitZero
      newOneCount = appendMergedRange(zeroList, splitZero, zeroCount, oneList, 0, splitOne, nextOneList)
    else:
      let keepZero = zeroCount - splitZero
      for i in 0 ..< keepZero:
        nextZeroList[i] = zeroList[splitZero + i]
      newZeroCount = keepZero
      newOneCount = appendMergedRange(zeroList, 0, splitZero, oneList, splitOne, oneCount, nextOneList)
    swap(zeroList, nextZeroList)
    swap(oneList, nextOneList)
    zeroCount = newZeroCount
    oneCount = newOneCount
    budget = minQueries(zeroCount.int64, oneCount.int64)
  let answer = if zeroCount == 1: zeroList[0] elif oneCount == 1: oneList[0] else: 1
  outputBuffer.setLen(0)
  outputBuffer.add "ANSWER "
  outputBuffer.add $answer
  outputBuffer.add '\n'
  stdout.write outputBuffer
  flushFile(stdout)
```

Swapping buffer headers moves to the next round in `O(1)` without copying arrays.
Recomputing `budget` after each reply tightens the plan whenever the judge gives an easy answer.

## Complexity

Let `n` be the range size and `q = O(log n)` the exact query budget (`q <= 22` for `n <= 2^17`).
The table below lists time and space by phase for one game.

| Phase | Time | Space |
| --- | --- | --- |
| Initialize `zeroList` | `O(n)` | `O(n)` |
| `chooseSplit` per round | `O(1)` | `O(1)` |
| `writeMergedQuery` + state merge | `O(a + b)` | `O(n)` |
| Total per game | `O(n)` | `O(n)` |
| Total for `T` games | `O(T * n)` | `O(n)` |

Because `a + b` halves every round, the sum of all active counts across a game stays linear in `n`.
Sorting candidates every query costs `O(n log^2 n)` per game, while merging sorted slices costs `O(n)` total.
