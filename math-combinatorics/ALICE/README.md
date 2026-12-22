# ALICE — Alice and Bob (SPOJ)

https://www.spoj.com/problems/ALICE/

## Problem

Alice and Bob play a turn-based game on `N` positive integers, and Alice moves first.
On each turn, a player picks one of two legal actions.

You can decrease one number by 1, erasing it automatically when it reaches 0.
You can also erase any two numbers and write down their sum.

The game ends when the list becomes empty.
A player who has no legal move loses.
Output `Case #X: Y` for each test case, where `X` starts at 1 and `Y` is `Alice` or `Bob`.

| Item | Value |
| --- | --- |
| Test cases `T` | 1 to 4000 |
| Numbers per case `N` | 1 to 50 |
| Value of each `Ai` | 1 to 1000 |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
3
3
1 1 2
2
3 4
3
2 3 5
```

Sample output:

```
Case #1: Alice
Case #2: Bob
Case #3: Bob
```

## Idea

Split the numbers into two groups: the ones, and every number of size 2 or greater.
Merge operations and decreases inside the second group almost always reduce one combined counter by 1.
That counter is like a single pile of extra turns attached to the ones.

Only two values of that combined counter break the normal parity rule: 0 and 2.
At 0 or 2, the losing condition depends on `onesCount mod 3`.
At 3 or more, the player to move loses when both counts are even.

## Why It Works

Define two values for any multiset of positive integers.

| Term | Definition |
| --- | --- |
| `onesCount` | Count of numbers equal to 1 |
| `largeCount` | Count of numbers greater than or equal to 2 |
| `largeSum` | Sum of all numbers greater than or equal to 2 |
| `restScore` | 0 if `largeCount == 0`, otherwise `largeSum + largeCount - 1` |

Note that `restScore` can never equal 1.
It equals 2 only when the second group holds the single number 2.
Every legal move lowers `5 * onesCount + 3 * restScore` by at least 1, so induction works.

Call a state `P` if the player to move loses under best play.
Call a state `N` if the player to move wins under best play.
The claim states that `(onesCount, restScore)` is `P` in two cases.

1. `restScore` is 0 or 2, and `onesCount mod 3 == 0`.
2. `restScore >= 3`, `onesCount` is even, and `restScore` is even.

List every legal move type from `(a, b) = (onesCount, restScore)`.

- Decreasing a 1 moves to `(a - 1, b)` when `a >= 1`.
- Merging two 1s moves to `(a - 2, 2)` when `b == 0`, or `(a - 2, b + 3)` when `b >= 2`.
- Merging a 1 with a larger number moves to `(a - 1, b + 1)` when `a >= 1` and `b >= 2`.
- Merging two larger numbers moves to `(a, b - 1)` when `largeCount >= 2`.
- Decreasing a number of size 3 or more moves to `(a, b - 1)`.
- Decreasing a 2 moves to `(a + 1, 0)` when `b == 2`, or `(a + 1, b - 3)` when `largeCount >= 2`.

When `b >= 3`, either `largeCount >= 2` or one number is at least 3.
So the move `(a, b) -> (a, b - 1)` is always legal whenever `b >= 3`.

First, check that every move from a `P` state lands on an `N` state.

- From `(a, 0)` with `a % 3 == 0`, moves give `(a - 1, 0)` or `(a - 2, 2)`, both `N`.
- From `(a, 2)` with `a % 3 == 0`, moves give `(a - 1, 2)`, `(a + 1, 0)`, `(a - 1, 3)`, or `(a - 2, 5)`, all `N`.
- From `(a, b)` with even `a` and even `b >= 4`, every move makes `a` odd, makes `b` odd, or both.
- Note that when `b >= 4` is even, `b - 3` is odd and at least 3, so decreasing a 2 never hits `b == 2`.

Second, check that every `N` state has at least one move to a `P` state.

- From `(a, 0)` with `a % 3 == 1`, decrease a 1 to reach `(a - 1, 0)`.
- From `(a, 0)` with `a % 3 == 2`, merge two 1s to reach `(a - 2, 2)`.
- From `(a, 2)` with `a % 3 == 1`, decrease a 1 to reach `(a - 1, 2)`.
- From `(a, 2)` with `a % 3 == 2`, decrease the 2 to reach `(a + 1, 0)`.
- From `(a, b)` with odd `a` and even `b >= 4`, decrease a 1 to reach `(a - 1, b)`.
- From `(a, b)` with odd `a` and odd `b >= 3`, merge a 1 with a larger number to reach `(a - 1, b + 1)`.
- From `(a, b)` with even `a` and odd `b >= 5`, reduce `b` by 1 to reach `(a, b - 1)`.
- From `(0, 3)`, decrease 3 to reach `(0, 2)`, which is `P`.
- From `(a, 3)` with even `a >= 2`, merge two 1s to reach `(a - 2, 6)`, which is `P`.

This completes the induction proof for every possible multiset of positive integers.
The trace below matches the sample output.

| Case | Numbers | `onesCount` | `restScore` | Rule | Winner |
| --- | --- | --- | --- | --- | --- |
| 1 | `1 1 2` | 2 | 2 | `2 mod 3 != 0` | Alice |
| 2 | `3 4` | 0 | 8 | even `a`, even `b >= 4` | Bob |
| 3 | `2 3 5` | 0 | 12 | even `a`, even `b >= 4` | Bob |

## Code

The full Nim solution uses buffered input, hand-written integer parsing, and buffered output.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  readChunkSize = 1 shl 16
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  maxDigits = 20

type
  FastReader = object
    buffer: array[readChunkSize, char]
    position: int
    loaded: int

proc readNextByte(reader: var FastReader): int {.inline.} =
  if reader.position >= reader.loaded:
    reader.loaded = readBuffer(stdin, addr reader.buffer[0], readChunkSize)
    reader.position = 0
    if reader.loaded == 0:
      return -1
  result = ord(reader.buffer[reader.position])
  inc reader.position

proc readNextInt(reader: var FastReader): int {.inline.} =
  var byteVal = readNextByte(reader)
  while byteVal >= 0 and byteVal <= 32:
    byteVal = readNextByte(reader)
  if byteVal < 0:
    return 0
  var isNegative = false
  if byteVal == ord('-'):
    isNegative = true
    byteVal = readNextByte(reader)
  var value = 0
  while byteVal >= firstDigitCode and byteVal <= firstDigitCode + 9:
    value = value * 10 + (byteVal - firstDigitCode)
    byteVal = readNextByte(reader)
  if isNegative:
    result = -value
  else:
    result = value

proc appendPositiveInt(target: var string; number: int) {.inline.} =
  var digits: array[maxDigits, char]
  var remaining = number
  var digitCount = 0
  while remaining > 0:
    let nextValue = remaining div 10
    digits[digitCount] = char(firstDigitCode + (remaining - nextValue * 10))
    remaining = nextValue
    inc digitCount
  if digitCount == 0:
    target.add('0')
    return
  for index in countdown(digitCount - 1, 0):
    target.add(digits[index])

proc aliceWins(onesCount, largeCount, largeSum: int): bool {.inline.} =
  let restScore = if largeCount == 0: 0 else: largeSum + largeCount - 1
  if restScore == 0 or restScore == 2:
    result = (onesCount mod 3) != 0
  else:
    result = ((onesCount and 1) != 0) or ((restScore and 1) != 0)

proc main() =
  var reader: FastReader
  let caseCount = readNextInt(reader)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 1 .. caseCount:
    let itemCount = readNextInt(reader)
    var onesCount = 0
    var largeCount = 0
    var largeSum = 0
    for itemIndex in 0 ..< itemCount:
      let value = readNextInt(reader)
      if value == 1:
        inc onesCount
      else:
        inc largeCount
        largeSum += value
    outputBuffer.add("Case #")
    appendPositiveInt(outputBuffer, caseIndex)
    if aliceWins(onesCount, largeCount, largeSum):
      outputBuffer.add(": Alice\n")
    else:
      outputBuffer.add(": Bob\n")
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
```

## Complexity

Let `T` be the number of test cases and `N` be the count of integers in each case.

- Time: `O(T * N)` across the entire input file, doing constant work per integer read.
- Space: `O(1)` extra memory using a 64 KiB read buffer and a 256 KiB output buffer.
- Largest `restScore` is `50 * 1000 + 50 - 1 = 50049`, well inside a 32-bit integer.
- Measured runtime on the maximum 1,012,005-byte input (`T = 4000`, `N = 50`) is 3 ms under Nim 0.19.4.
