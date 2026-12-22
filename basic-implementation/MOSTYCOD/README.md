# MOSTYCOD — Humans Life Code (SPOJ)

https://www.spoj.com/problems/MOSTYCOD/

## Problem

An input program drives a pointer across 32-bit signed wrapping integers using move, add, subtract, loop, and print actions. Simulate the program and print all visited cells on each print action up to 100 prints.

The first line gives four integers `M`, `P`, `A`, and `S`. The second line gives `M` initial 32-bit signed integers for cells `0 .. M-1`.

The next lines hold `A` space-separated actions, seven per line except possibly the last line. The seven actions are `DEEP`, `FLOAT`, `INCREASE`, `DECREASE`, `CHECKPOINT`, `MEMORY`, and `*****`.

Each `*****` prints cells `0 .. maxVisited`, one per line, in the format `index --> value`. The current pointer cell gets a leading `*`.

Separate consecutive print blocks with one blank line. Stop printing after 100 evaluations even if the program triggers more.

This table lists the stated limits and judge constraints.

| Parameter | Limit |
| :--- | :--- |
| Initial visited cells (`M`) | `0 < M < 50` |
| Starting pointer (`P`) | `0 <= P < M` |
| Action count (`A`) | `0 < A < 1000` |
| Print hint (`S`) | `0 <= S < 100` |
| Cell values | 32-bit signed wrapping integers |
| Maximum visited index | `10000` |
| Maximum loop nesting | `100` |
| Maximum printed evaluations | `100` |
| Time limit | `0.100 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input and output follow verbatim.

```text
1 0 7 1
5
DEEP CHECKPOINT MEMORY FLOAT INCREASE DECREASE *****
```

```text
*0 --> 5
1 --> 0
```

## Idea

Fold straight-line runs of moves and adds into single instructions, and collapse simple balanced loops into one arithmetic step, like replacing repeated coin drops with one multiplication. This bytecode optimizer (compiling actions into fused operations before running them) removes inner loop overhead before execution starts.

Every simple loop with no net pointer shift turns into one `opClear` or `opMulAdd` using modular inverse arithmetic modulo `2^32`. A naive step-by-step interpreter runs every increment and move one by one, turning common copy and divide loops into millions of steps.

Compiling once and running fused bytecode keeps nested loops and huge outputs well inside the `0.100 s` time limit.

## Why It Works

1. Actions `INCREASE` and `DECREASE` add `+1` and `-1` modulo `2^32`. Working in `uint32` matches 32-bit signed wrapping arithmetic with zero overflow branches.
2. Consecutive moves and adds between brackets or prints form one `opBlock`. Each block stores net pointer shift, merged `(offset, amount)` deltas, and `maxReach` (the farthest right offset touched).
3. Tracking `maxReach` keeps `maxVisited` exact even when a block runs `DEEP` then `FLOAT`. A skipped `CHECKPOINT` never runs its body, so it never raises `maxVisited`.
4. An innermost loop with no nested brackets or prints and zero net pointer shift checks its delta `stepDelta` at offset `0`.
5. When `stepDelta` is odd, it has a unique inverse `invOdd` modulo `2^32` found in five Newton steps. The loop finishes after exactly `(0 - cellVal) * invOdd` iterations modulo `2^32`.
6. When `stepDelta` is even with `trailingZeros` low zero bits, it divides `2^trailingZeros` out of `cellVal` and `stepDelta`. If `cellVal` is divisible by `2^trailingZeros`, the remaining odd step gives the exact iteration count.
7. An innermost loop with nonzero net shift and no deltas folds into `opScan`, which skips non-zero cells in a tight loop.
8. Each `*****` formats output into a fixed buffer using a two-digit lookup table and flushes every `256 KiB`.

This table maps each action token to its effect on the machine state.

| Action | Meaning | Compiled Form |
| :--- | :--- | :--- |
| `DEEP` | Move pointer right by one | Merged into `shift` and `maxReach` |
| `FLOAT` | Move pointer left by one | Merged into `shift` |
| `INCREASE` | Add `1` modulo `2^32` | Merged into `deltaPool` |
| `DECREASE` | Subtract `1` modulo `2^32` | Merged into `deltaPool` |
| `CHECKPOINT` | Jump past `MEMORY` if cell is `0` | `opJumpZero` or folded loop |
| `MEMORY` | Jump back to `CHECKPOINT` if cell is nonzero | `opJumpNonZero` or folded loop |
| `*****` | Print cells `0 .. maxVisited` | `opPrint` (capped at `100`) |

All seven tokens have unique prefixes except `DEEP` and `DECREASE`, which differ in length (`4` versus `8`).

The worked example traces Example 2 from initial array `[0, 1, 2, 3, 4]` at pointer `2`.

| Step | Event | Pointer | Array State |
| :--- | :--- | :--- | :--- |
| Start | Initial state | `2` | `[0, 1, 2, 3, 4]` |
| Block | `INCREASE INCREASE` | `2` | `[0, 1, 4, 3, 4]` |
| Loop 1 | `DECREASE DEEP *****` | `3` | `[0, 1, 3, 3, 4]` |
| Loop 2 | `INCREASE INCREASE FLOAT`, then repeat | `3` | `[0, 1, 2, 5, 4]` |
| Loop 3 | Third print inside loop | `3` | `[0, 1, 1, 7, 4]` |
| Loop 4 | Fourth print inside loop | `3` | `[0, 1, 0, 9, 4]` |
| Exit | After `MEMORY` and `*****` | `2` | `[0, 1, 0, 11, 4]` |
| Move | `DEEP *****` | `3` | `[0, 1, 0, 11, 4]` |
| End | `DECREASE *****` | `3` | `[0, 1, 0, 10, 4]` |

The loop ends on the fourth iteration after cell `2` hits `0`, leaving cell `3` at `11` and then `10`.

## Code

Role: compute the multiplicative inverse of an odd 32-bit unsigned integer modulo `2^32`.

```nim
proc modInverseOdd32(oddValue: uint32): uint32 =
  var invValue: uint32 = 1'u32
  for stepIndex in 0 .. 4:
    invValue = invValue * (2'u32 - oddValue * invValue)
  result = invValue
```

Five Newton iterations double precision from `1` bit to `32` bits (`O(1)` time). Unsigned multiplication wraps modulo `2^32` automatically.

Role: fold an innermost straight-line loop into `opClear`, `opMulAdd`, or `opScan`.

```nim
proc tryFoldSimpleLoop(blockDeltas: seq[DeltaEntry], netShift, maxReach: int32): bool =
  if netShift != 0:
    if blockDeltas.len == 0:
      instructions.add(Instruction(
        kind: opScan,
        shift: netShift,
        maxReach: maxReach
      ))
      return true
    return false
  var stepDelta: uint32 = 0'u32
  var stepPos = -1
  for entryIndex in 0 ..< blockDeltas.len:
    if blockDeltas[entryIndex].offset == 0'i32:
      stepDelta = blockDeltas[entryIndex].amount
      stepPos = entryIndex
      break
  if stepPos < 0:
    return false
  let trailingZeros = countTrailingZeros32(stepDelta)
  let oddStep = stepDelta shr trailingZeros
  let invOdd = modInverseOdd32(oddStep)
  var stepMask: uint32 = 0'u32
  if trailingZeros > 0:
    stepMask = (1'u32 shl trailingZeros) - 1'u32
  if blockDeltas.len == 1 and trailingZeros == 0:
    instructions.add(Instruction(
      kind: opClear,
      maxReach: maxReach
    ))
    return true
  let deltaStart = int32(deltaPool.len)
  var keptCount: int32 = 0
  for entryIndex in 0 ..< blockDeltas.len:
    if entryIndex != stepPos:
      deltaPool.add(blockDeltas[entryIndex])
      inc keptCount
  instructions.add(Instruction(
    kind: opMulAdd,
    maxReach: maxReach,
    stepInv: invOdd,
    stepShift: trailingZeros,
    stepMask: stepMask,
    deltaStart: deltaStart,
    deltaCount: keptCount
  ))
  return true
```

Removing offset `0` from the delta list lets execution set the loop cell to `0` once. The `stepShift` and `stepMask` fields keep even steps exact under 32-bit wrapping.

Role: execute a folded `opMulAdd` loop in one pass over its nonzero target offsets.

```nim
    of opMulAdd:
      let cellVal = tapeData[pointerIndex]
      if cellVal != 0'u32:
        if inst.stepShift == 0'i32 or (cellVal and inst.stepMask) == 0'u32:
          var iterCount: uint32
          if inst.stepShift == 0'i32:
            iterCount = (0'u32 - cellVal) * inst.stepInv
          else:
            let highMask = (not 0'u32) shr inst.stepShift
            iterCount = (((0'u32 - cellVal) shr inst.stepShift) * inst.stepInv) and highMask
          let reachIndex = pointerIndex + int(inst.maxReach)
          if reachIndex > maxVisited:
            maxVisited = reachIndex
            ensureTapeCapacity(maxVisited)
          let deltaEnd = int(inst.deltaStart + inst.deltaCount)
          var dIdx = int(inst.deltaStart)
          while dIdx < deltaEnd:
            let entry = deltaPool[dIdx]
            let cellPos = pointerIndex + int(entry.offset)
            tapeData[cellPos] = tapeData[cellPos] + entry.amount * iterCount
            inc dIdx
          tapeData[pointerIndex] = 0'u32
        else:
          while true:
            discard
```

Skipping `maxVisited` when `cellVal == 0` avoids falsely marking unvisited cells. Masking with `highMask` keeps even-step iteration counts minimal modulo `2^32`.

Role: write one evaluation snapshot into the buffered output array and flush at `256 KiB`.

```nim
proc writeEvaluation(pointerIndex, maxVisited: int, printedCount: int) =
  if printedCount > 0:
    appendChar('\n')
    if outputPos >= flushBlockBytes:
      flushOutput()
  for cellIndex in 0 .. maxVisited:
    if cellIndex == pointerIndex:
      appendChar(asteriskChar)
    appendUint32(uint32(cellIndex))
    appendArrow()
    appendInt32(cast[int32](tapeData[cellIndex]))
    appendChar('\n')
    if outputPos >= flushBlockBytes:
      flushOutput()
```

Casting `uint32` to `int32` before calling `appendInt32` formats `-2147483648` cleanly via unsigned negation. Flushing in `256 KiB` blocks bounds memory and writes megabytes in one linear pass.

## Complexity

This table lists time and space per phase for `A` actions, `E <= 100` prints, `V <= 10000` visited cells, and `K` fused steps.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(input bytes)` | `O(A + M)` |
| Compile and fold bytecode | `O(A)` | `O(A)` |
| Execute bytecode | `O(K)` | `O(V)` |
| Write evaluations | `O(E * V)` | `O(1)` (`256 KiB` buffer) |
| Total | `O(A + K + E * V)` | `O(A + V)` |

A naive interpreter executes every primitive step inside copy, clear, and multiply loops, adding up to a factor of `2^32` on large cell values. Folding simple loops reduces each such loop to `O(deltas)` work while output runs linearly in printed bytes.
