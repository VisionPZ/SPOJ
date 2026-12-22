# CDGOLF1 — Alice and Bob plays again (SPOJ)

https://www.spoj.com/problems/CDGOLF1/

## Problem

Each test case gives a binary string of length `n` containing `'0'` and `'1'` characters.
Find whether Alice needs fewer bit changes to place every `'1'` before every `'0'`, or Bob needs fewer to place every `'0'` before every `'1'`.

Input starts with `t`, the number of test cases.
Each test case gives `n`, followed by a binary array of length `n`.
Output prints `Alice m` or `Bob m` with the minimum move count `m`, or `Draw` when both need the same count.

The table below lists the statement bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `t` | `1 <= t <= 1024` |
| Array length `n` | `0 <= n <= 512` |
| Alphabet | `'0'` and `'1'` |
| Time limit | `10 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

Every case stays within these limits, and `n = 0` represents an empty array.

Sample input:

```
3
5
11100
7
0001111
9
011010010
```

Sample output:

```
Alice 0
Bob 0
Alice 3
```

## Idea

Slide a divider across the array once to score every split point in a single pass.
Like sorting red and blue cards by choosing where the border sits, each card on the wrong side costs one move.

Track a running balance (`zerosPrefix - onesPrefix`, zeros seen minus ones seen so far) along with its lowest and highest values.
From those two extremes and the total count of `'1'`s, both players' minimum move counts drop out in constant time.
Checking every split separately takes `O(n^2)` work per case, while the running balance takes `O(n)`.

## Why It Works

1. Any valid goal for Alice has the form `1^k 0^(n - k)` for some split `k` with `0 <= k <= n`.
2. At split `k`, Alice flips each `'0'` in the left prefix and each `'1'` in the right suffix.
3. Since `onesSuffix = onesCount - onesPrefix`, Alice's cost equals `onesCount + (zerosPrefix - onesPrefix) = onesCount + balance[k]`.
4. Any valid goal for Bob has the form `0^k 1^(n - k)` for some split `k` with `0 <= k <= n`.
5. Bob flips the exact complement set of positions, so Bob's cost equals `zerosCount - balance[k]`.
6. Minimizing `onesCount + balance[k]` over all `k` yields `onesCount + minBalance`.
7. Minimizing `zerosCount - balance[k]` over all `k` yields `zerosCount - maxBalance`.
8. Initializing `balance`, `minBalance`, and `maxBalance` to `0` covers the empty prefix `k = 0` and handles `n = 0` automatically.

The table below defines each variable in the single-pass balance formula.

| Term | Meaning |
| --- | --- |
| `arrayLength` | Length `n` of the current binary array |
| `onesCount` | Total count of `'1'` bits read in the current case |
| `zerosCount` | Total count of `'0'` bits (`arrayLength - onesCount`) |
| `balance` | Running difference `zerosPrefix - onesPrefix` after reading `k` bits |
| `minBalance` | Minimum `balance` seen across `0 <= k <= arrayLength` |
| `maxBalance` | Maximum `balance` seen across `0 <= k <= arrayLength` |

Both players share one scan because their move counts depend on the same running difference.

The script-generated trace below evaluates the sample array `011010010` (`n = 9`, `onesCount = 4`, `zerosCount = 5`).

| `k` | Bit read | `balance` | `minBalance` | `maxBalance` | Alice cost | Bob cost |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | 0 | 4 | 5 |
| 1 | `0` | 1 | 0 | 1 | 5 | 4 |
| 2 | `1` | 0 | 0 | 1 | 4 | 5 |
| 3 | `1` | -1 | -1 | 1 | 3 | 6 |
| 4 | `0` | 0 | -1 | 1 | 4 | 5 |
| 5 | `1` | -1 | -1 | 1 | 3 | 6 |
| 6 | `0` | 0 | -1 | 1 | 4 | 5 |
| 7 | `0` | 1 | -1 | 1 | 5 | 4 |
| 8 | `1` | 0 | -1 | 1 | 4 | 5 |
| 9 | `0` | 1 | -1 | 1 | 5 | 4 |

Alice finishes at `4 + (-1) = 3` and Bob finishes at `5 - 1 = 4`, so the output is `Alice 3`.

## Code

Runtime pragmas, constants, and shared I/O buffers:

```nim
{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

var
  inputData = ""
  inputLine = ""
  outputBuffer = ""
  scanPos = 0
```

`flushBlockBytes` caps each output flush at `256 KiB`.
`firstDigitValue` converts ASCII digits without magic literals.

Hand scanners and block flusher:

```nim
proc readNextInt(value: var int): bool =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= inputData.len:
    return false
  value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  return true

proc readNextBit(): char =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  result = inputData[scanPos]
  inc scanPos

proc flushIfLarge() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Skipping bytes `<= ' '` ignores blank lines, tabs, spaces, and carriage returns.
Each scanner advances `scanPos` in place without allocating token strings.

Bulk input read:

```nim
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

Every input line joins one buffer before parsing begins.
The loop runs in linear time over the total input size.

Single-pass balance loop and buffered answer output:

```nim
var caseCount = 0
if readNextInt(caseCount):
  for caseIndex in 0 ..< caseCount:
    var arrayLength = 0
    if not readNextInt(arrayLength):
      break
    var onesCount = 0
    var balance = 0
    var minBalance = 0
    var maxBalance = 0
    for bitIndex in 0 ..< arrayLength:
      if readNextBit() == '1':
        inc onesCount
        dec balance
        if balance < minBalance:
          minBalance = balance
      else:
        inc balance
        if balance > maxBalance:
          maxBalance = balance
    let zerosCount = arrayLength - onesCount
    let aliceMoves = onesCount + minBalance
    let bobMoves = zerosCount - maxBalance
    if aliceMoves < bobMoves:
      outputBuffer.add "Alice "
      outputBuffer.add $aliceMoves
      outputBuffer.add '\n'
    elif bobMoves < aliceMoves:
      outputBuffer.add "Bob "
      outputBuffer.add $bobMoves
      outputBuffer.add '\n'
    else:
      outputBuffer.add "Draw\n"
    flushIfLarge()

if outputBuffer.len > 0:
  stdout.write outputBuffer
```

For `arrayLength = 0`, the bit loop skips cleanly and outputs `Draw`.
A final write after the loop flushes any remaining bytes inside `outputBuffer`.

## Complexity

Let `t` be the number of test cases, `N` the sum of all array lengths, and `B` the total input byte count.
The table below lists time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input read | `O(B)` | `O(B)` |
| Single-pass balance scan | `O(N + t)` | `O(1)` |
| Buffered output | `O(t)` | `O(1)` (`256 KiB` buffer) |
| Total | `O(B + N + t)` | `O(B)` |

Checking every split position from scratch costs `O(n^2)` per case.
Tracking the running balance extremes finishes every case in one linear pass with constant working memory.
