# PAAAARTY — Party! (SPOJ)

https://www.spoj.com/problems/PAAAARTY/

## Problem

A closed ring of bulbs starts in a given string of states from `N`, `R`, `G`, and `B`. Each second, every bulb updates simultaneously by combining its state with its right neighbor using the given table. Output how many seconds pass before all bulbs reach `N`, or output `Party!` if that never happens.

The input is one string containing `N`, `R`, `G`, and `B`, where the first bulb sits to the right of the last bulb. The output is one non-negative integer or `Party!`, followed by a newline.

This table lists the input limits and judge constraints for the problem.

| Item | Limit |
| --- | --- |
| String length | 1 to 1,234,567 |
| Alphabet | `N`, `R`, `G`, `B` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source limit | 50,000 bytes |

A length of 1,234,567 makes step-by-step simulation far too slow.

Sample input:

```text
RGBG
```

Sample output:

```text
4
```

## Idea

The transition table is bitwise exclusive-or (XOR) after mapping `N` to `0`, `R` to `1`, `G` to `2`, and `B` to `3`. Like jumping ahead by doubling strides along a repeating tape, jumping by any power of two compares each bulb with only one partner.

Factor the ring length as `period * oddPart`, where `period` is the largest power of two dividing the length. The ring reaches all `N` if and only if its string repeats every `period` bulbs. On a repeating ring of power-of-two length, binary halving finds the exact stopping second in linear time, while simulating second by second takes quadratic time.

One stride check settles termination, and halving finds the exact step count.

## Why It Works

These four facts prove the stride test and the halving loop.

1. Encoding `N=0`, `R=1`, `G=2`, `B=3` makes every row of the transition table match bitwise XOR (`a ^ b`).
2. After `t` seconds, each bulb equals the XOR of shifted copies selected by binomial coefficients modulo 2. By Lucas's theorem, jumping `2^k` seconds sets bulb `idx` to `bulbs[idx] ^ bulbs[(idx + 2^k) mod n]`.
3. In polynomials modulo `x^n - 1` over the two-element field, `x^n - 1 = (x + 1)^period * Q(x)^period` with `Q(1) != 0`. Advancing forever annihilates the ring if and only if `(x + 1)^period` kills it, meaning `bulbs[idx] == bulbs[idx + period]` for all indices.
4. Once `bulbs` repeats with power-of-two length `activeLength`, testing `halfLength = activeLength / 2` checks whether `halfLength` steps already produce all zeros. If both halves match, the stopping time is at most `halfLength`; otherwise, XORing the two halves advances `halfLength` steps and adds `halfLength` to `elapsed`.

The table summarizes each mathematical term and its exact role.

| Term | Formula | Role |
| --- | --- | --- |
| State encoding | `N=0, R=1, G=2, B=3` | Turns table lookup into bitwise XOR |
| Power-of-two factor | `period = bulbCount and (-bulbCount)` | Largest power of two dividing length |
| Termination test | `bulbs[idx] == bulbs[idx + period]` | True iff the ring eventually reaches all `N` |
| Power-of-two jump | `bulbs[idx] = bulbs[idx] xor bulbs[idx + halfLength]` | Advances the ring by `halfLength` seconds |

Each term runs in a single sequential pass without modulo arithmetic.

This script-generated trace follows `RGBG` (length 4, `period = 4`) through the halving loop.

| Step | `activeLength` | `halfLength` | Left half | Right half | Differs | New left half | `elapsed` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 4 | 2 | `RG` | `BG` | Yes | `GN` | 2 |
| 2 | 2 | 1 | `G` | `N` | Yes | `G` | 3 |

The loop stops at `activeLength = 1` with one glowing bulb `G`, so the answer is `elapsed + 1 = 4`.

This second trace follows `RNRNRNRN` (length 8, `period = 8`), where matching halves skip jumps.

| Step | `activeLength` | `halfLength` | Left half | Right half | Differs | New left half | `elapsed` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 8 | 4 | `RNRN` | `RNRN` | No | `RNRN` | 0 |
| 2 | 4 | 2 | `RN` | `RN` | No | `RN` | 0 |
| 3 | 2 | 1 | `R` | `N` | Yes | `R` | 1 |

The loop skips two zero jumps, takes one jump of 1, and returns `elapsed + 1 = 2`.

## Code

Bulk input reads stdin in fixed chunks into one string buffer.

```nim
proc readAllStdin(): string =
  result = newStringOfCap(maxInputBytes + 64)
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLength = result.len
    result.setLen(previousLength + bytesRead)
    copyMem(addr result[previousLength], addr readChunk[0], bytesRead)
```

`readChunk` has size `readChunkBytes` (`1 shl 16`), so each read copies at most 64 KiB. Stopping on `bytesRead <= 0` handles missing trailing newlines and CRLF endings. Total cost is linear in input bytes.

State extraction converts valid bulb characters into compact `uint8` values.

```nim
proc extractBulbs(rawInput: string): seq[uint8] =
  result = newSeqOfCap[uint8](rawInput.len)
  var scanPos = 0
  let totalBytes = rawInput.len
  while scanPos < totalBytes:
    case rawInput[scanPos]
    of 'N':
      result.add(stateNone)
    of 'R':
      result.add(stateRed)
    of 'G':
      result.add(stateGreen)
    of 'B':
      result.add(stateBlue)
    else:
      discard
    scanPos += 1
```

`scanPos` runs from `0` to `totalBytes - 1`. Ignoring other bytes skips spaces, tabs, carriage returns, and blank lines without corrupting the ring. Total cost is linear in input bytes.

These helpers compute the power-of-two period, verify periodicity, and check for any glowing bulb.

```nim
proc lowestPowerOfTwo(value: int): int =
  result = value and (-value)

proc isPeriodicWithStride(bulbs: seq[uint8], stride: int): bool =
  let checkLimit = bulbs.len - stride
  var idx = 0
  while idx < checkLimit:
    if bulbs[idx] != bulbs[idx + stride]:
      return false
    idx += 1
  return true

proc hasGlowingBulb(bulbs: seq[uint8], length: int): bool =
  var idx = 0
  while idx < length:
    if bulbs[idx] != stateNone:
      return true
    idx += 1
  return false
```

`checkLimit` equals `bulbs.len - stride`, which avoids modulo because `stride` divides `bulbs.len`. Checking only `0 ..< period` in `hasGlowingBulb` suffices once periodicity holds. Both loops run in linear time.

The solver applies the stride test and then halves `activeLength` down to `1`.

```nim
proc computeTwinkleSeconds(bulbs: var seq[uint8]): int =
  let bulbCount = bulbs.len
  if bulbCount == 0:
    return 0
  let period = lowestPowerOfTwo(bulbCount)
  if not isPeriodicWithStride(bulbs, period):
    return -1
  if not hasGlowingBulb(bulbs, period):
    return 0
  var elapsed = 0
  var activeLength = period
  while activeLength > 1:
    let halfLength = activeLength shr 1
    var hasDifference = false
    var idx = 0
    while idx < halfLength:
      if bulbs[idx] != bulbs[idx + halfLength]:
        hasDifference = true
        break
      idx += 1
    if hasDifference:
      idx = 0
      while idx < halfLength:
        bulbs[idx] = bulbs[idx] xor bulbs[idx + halfLength]
        idx += 1
      elapsed += halfLength
    activeLength = halfLength
  return elapsed + 1
```

Checking `hasDifference` before mutating `bulbs` preserves the first half when a jump would produce all zeros. Because `period` starts nonzero and each jump keeps it nonzero, the final bulb at `activeLength = 1` always clears in one more second. The halving widths sum to `period - 1`, keeping total work linear.

Output uses one buffered string flushed at the end of `main`.

```nim
proc main() =
  let rawInput = readAllStdin()
  var bulbs = extractBulbs(rawInput)
  let answer = computeTwinkleSeconds(bulbs)
  if answer < 0:
    appendOutput("Party!\n")
  else:
    appendOutput($answer)
    appendOutput("\n")
  flushOutput()
```

Returning `-1` marks non-terminating rings, so `main` prints `Party!` for negative answers and the integer otherwise. Calling `flushOutput` once emits the trailing newline in a single write. Total cost is constant.

## Complexity

Let `n` be the number of bulbs and `p` be the largest power of two dividing `n`.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input read | O(n) | O(n) |
| State extraction | O(n) | O(n) |
| Period check | O(n) | O(1) |
| Zero check | O(p) | O(1) |
| Binary halving | O(p) | O(1) |
| Buffered output | O(1) | O(1) |
| **Total** | **O(n)** | **O(n)** |

Every phase stays linear in `n` because `p <= n` and the geometric halving sum is below `p`.

Naive second-by-second simulation takes up to `O(n^2)` time on power-of-two rings and does not terminate cleanly without cycle detection. Power-of-two periodicity and halving solve the full ring in one linear pass and `O(n)` memory.
