# MCLB - Magic Crystals and Laser Beams (SPOJ)

https://www.spoj.com/problems/MCLB/

## Problem

A row holds 64 magic crystals colored red (`R`) or blue (`B`).
Laser beams enter from the right end, which is the last character in the string.

When a beam hits a blue crystal, the crystal turns red and the beam keeps moving left.
When a beam hits a red crystal, the crystal turns blue and absorbs the beam.
The game ends when all 64 crystals are red.

Input starts with `T`, the number of test cases.
Each test case gives two 64-character strings: the starting state and the target state.

For each case `K` (starting at 1), print one line:
- `Case K: The goal state could be reached after X laser beams.` if reachable before the game ends.
- `Case K: The goal state will never be reached!` otherwise.

| Item | Value |
| --- | --- |
| Row length | 64 crystals (`R` or `B`) |
| Test cases `T` | Positive integer (not bounded in statement) |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
3
BBRRBRBRBRBBRBBBRBBRBRBBBRBBBRBRRRBBRBRBBRBRBRBRBBRBRBRBRRBBBBBR
BBRRBRBRBRBBRBBBRBBRBRBBBRBBBRBRRRBBRBRBBRBRBRBRBBRBRBRBRBRRRRRR
BBRRBRBRBRBBRBBBRBBRBRBBBRBBBRBRRRBBRBRBBRBRBRBRBBRBRBRBRRBBBBBR
RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR
RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR
BBRRBRBRBRBBRBBBRBBRBRBBBRBBBRBRRRBBRBRBBRBRBRBRBBRBRBRBRRBBBBBR
```

Sample output:

```
Case 1: The goal state could be reached after 2 laser beams.
Case 2: The goal state will never be reached!
Case 3: The goal state will never be reached!
```

## Idea

Encode each 64-crystal row as an unsigned 64-bit integer with `R = 0` and `B = 1`.
The rightmost crystal becomes the least significant bit.

Each laser shot acts as binary addition by 1 on this integer.
All red crystals correspond to `0`, where the game ends.

## Why It Works

1. From bit 0 upward, a laser flips every trailing `1` (`B`) to `0` (`R`).
   It stops at the first `0` (`R`) and flips that bit to `1` (`B`).
   That matches the carry rule of `x -> x + 1` in binary.
2. When `startMask == 0`, all crystals start red and the game has already ended.
   No target can be reached before the end of the game.
3. When `goalMask == 0`, the target is the all-red end state.
   Sample 2 confirms that reaching all red prints the unreachable message.
4. When `goalMask < startMask`, incrementing by 1 would have to wrap past `0` first.
   The game ends at `0` before the sequence can visit `goalMask`.
5. Otherwise, `goalMask >= startMask` with both nonzero.
   The exact beam count is `goalMask - startMask`, which ranges from `0` to `2^64 - 2`.
6. Because the answer can exceed signed 64-bit range, `appendUInt64` prints unsigned digits directly.

| Variable | Meaning |
| --- | --- |
| `startMask` | 64-bit encoding of the starting row (`R = 0`, `B = 1`) |
| `goalMask` | 64-bit encoding of the target row (`R = 0`, `B = 1`) |
| `FlushBlockBytes` | Output buffer flush threshold (`1 shl 18` bytes) |

In sample 1, the last 7 characters change from `RBBBBBR` to `BRRRRRR`.
With `R = 0` and `B = 1`, that changes `0111110` (62) to `1000000` (64).
The difference is `64 - 62 = 2` laser beams.

## Code

Reading one 64-crystal state while skipping whitespace:

```nim
proc readCrystalMask(mask: var uint64): bool =
  let dataLen = inputData.len
  var bits = 0'u64
  var crystalCount = 0
  while crystalCount < 64:
    if scanPos >= dataLen:
      return false
    let ch = inputData[scanPos]
    inc scanPos
    if ch == 'B':
      bits = (bits shl 1) or 1'u64
      inc crystalCount
    elif ch == 'R':
      bits = bits shl 1
      inc crystalCount
  mask = bits
  return true
```

Printing an unsigned 64-bit integer without signed overflow:

```nim
proc appendUInt64(value: uint64) =
  var digits: array[20, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0'u64:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0'u64:
      let nextRemaining = remaining div 10'u64
      digits[digitCount] = char(ord('0') + int(remaining - nextRemaining * 10'u64))
      inc digitCount
      remaining = nextRemaining
  for idx in countdown(digitCount - 1, 0):
    outputBuffer.add(digits[idx])
```

Main case loop and buffered output:

```nim
  for caseIndex in 1..testCaseCount:
    var startMask = 0'u64
    var goalMask = 0'u64
    if not readCrystalMask(startMask) or not readCrystalMask(goalMask):
      break
    outputBuffer.add(CasePrefix)
    appendUInt64(uint64(caseIndex))
    outputBuffer.add(CaseSeparator)
    if startMask == 0'u64 or goalMask == 0'u64 or goalMask < startMask:
      outputBuffer.add(UnreachableSuffix)
    else:
      outputBuffer.add(ReachablePrefix)
      appendUInt64(goalMask - startMask)
      outputBuffer.add(ReachableSuffix)
    if outputBuffer.len >= FlushBlockBytes:
      flushOutput()
  flushOutput()
```

## Complexity

Let `L = 64` be the fixed row length and `T` be the number of test cases.

- Time per test case: `O(L)` to scan both strings and emit up to 20 digits, which is `O(1)`.
- Total time: `O(T * L)` for input reading, scanning, and buffered output.
- Extra space: `O(1)` working variables plus the input buffer and the `FlushBlockBytes` output buffer.
