# ADV04E — Prisoner of Benda (SPOJ)

https://www.spoj.com/problems/ADV04E/

## Problem

Some minds have already been shuffled between bodies by a chain of body swaps. We must list further swaps that put every mind back into its own body.

Read the input as follows. The first line holds `t`, the number of tests. Each test starts with `n` (bodies) and `m` (swaps already done). Then `m` lines give the pairs of bodies that were swapped, in order.

Write the answer as follows. For each test, print a count, then that many swap lines. Each line names two bodies. Bodies `n+1` and `n+2` may be used as two extra bodies. Every unordered pair of bodies may be swapped at most once across the whole history, including the swaps already given. Every extra body must end in its own body. The count must be at most `3n`. Any valid sequence is accepted.

| Limit | Value |
|---|---|
| tests `t` | 1 .. 50 |
| bodies `n` | 2 .. 200 |
| existing swaps `m` | 1 .. n(n-1)/2 |
| answer swaps | at most 3n |
| extra bodies | at most 2 |
| judge time | 1 s |
| judge memory | 1536 MB |
| source limit | 50000 B |

Sample input:

```
1
2 1
1 2
```

Sample output:

```
5
1 3
2 4
2 3
1 4
3 4
```

## Idea

Treat the minds as the entries of a permutation and each swap as exchanging two entries. Undoing a cycle is easy, but the obvious undo would swap a pair of bodies a second time. Two spare bodies act as handles, like two empty slots on a shelf you are sorting.

The analogy: to reorder a shelf you pick one item up, slide others into place, and put the held item down. Here the two spare bodies are the empty hands, and after each cycle they exchange roles.

The algorithm walks every cycle of the permutation. For a cycle `a1 a2 ... ak` it emits `(a1 x)`, `(a2 x)`, ..., `(a(k-1) x)`, `(ak y)`, `(ak x)`, `(a1 y)`. Then it swaps the roles of `x` and `y`. At the end it adds `(x y)` if the roles are exchanged. Each cycle element costs O(1), so a test costs O(n + m).

The naive undo is slower in a different sense: it is not correct, because it reuses pairs that the device has already switched. The role swap avoids that with only two extra bodies.

## Why It Works

1. Replaying the given swaps on the array `mindInBody` leaves a permutation: `mindInBody[i]` is the mind sitting in body `i`.
2. A cycle `a1 -> a2 -> ... -> ak -> a1` is fixed by the block `(a1 x)(a2 x)...(a(k-1) x)(ak y)(ak x)(a1 y)`.
3. Inside that block, each `(ai x)` places `ai` correctly and moves the handle on. The pair `(ak y)` then holds `a1`, and `(ak x)`, `(a1 y)` finish both ends.
4. After the block every cycle body is correct, while `x` and `y` have traded places. The next cycle runs with the roles exchanged, so the handles flip back.
5. An odd number of cycles leaves `x` and `y` exchanged, and one final `(x y)` restores them.
6. All block pairs contain a spare body, so they never repeat an earlier switch. Bodies of one cycle appear in no other cycle, so block pairs stay distinct.
7. A cycle of length `k` costs `k+2` swaps. With `c` cycles the total is at most `n + 2c + 1`, which is at most `2n+1`, inside the `3n` cap.

Worked example for the sample, one cycle `[0, 1]` in zero-based bodies:

| Step | Pair | Effect |
|---|---|---|
| start | | `mindInBody = [1, 0]`, `x = 2`, `y = 3` |
| 1 | (0, 2) | `[2, 0, 1, 3]` |
| 2 | (1, 3) | `[2, 3, 1, 0]` |
| 3 | (1, 2) | `[2, 1, 3, 0]` |
| 4 | (0, 3) | `[0, 1, 3, 2]` |
| 5 | (2, 3) | `[0, 1, 2, 3]` |

The first four swaps fix both real bodies and leave the spares exchanged. The last swap fixes the spares, giving the sample answer `1 3, 2 4, 2 3, 1 4, 3 4`.

## Code

Bulk input: one buffer, then a hand scanner.

```
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

Replay the given swaps to build the permutation. Two entries are exchanged per line, so this is O(m).

```
  for switchIndex in 0..<switchCount:
    let firstBody = nextInt(inputData, scanPos) - 1
    let secondBody = nextInt(inputData, scanPos) - 1
    let heldMind = mindInBody[firstBody]
    mindInBody[firstBody] = mindInBody[secondBody]
    mindInBody[secondBody] = heldMind
```

The per-cycle block. It fixes the cycle and flips the two handles. The last four lines are the role exchange.

```
    let cycleLength = cycleBodies.len
    for cycleIndex in 0..<cycleLength - 1:
      switchStore.add cycleBodies[cycleIndex]
      switchStore.add bufferX
    switchStore.add cycleBodies[cycleLength - 1]
    switchStore.add bufferY
    switchStore.add cycleBodies[cycleLength - 1]
    switchStore.add bufferX
    switchStore.add cycleBodies[0]
    switchStore.add bufferY
    let roleHolder = bufferX
    bufferX = bufferY
    bufferY = roleHolder
```

Final cleanup for an odd number of cycles.

```
  if bufferX != bodyCount:
    switchStore.add bodyCount
    switchStore.add bodyCount + 1
```

Block output: the buffer is flushed only when it grows past 256 KiB.

```
proc appendSwitch(firstBody, secondBody: int) =
  appendNumber(firstBody)
  outputBuffer.add ' '
  appendNumber(secondBody)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| scan input | O(total input bytes) | O(input bytes) |
| replay swaps | O(m) per test | O(n) |
| walk cycles | O(n) per test | O(n) |
| emit answer | O(s) per test, s at most 2n+1 | O(s) |

Total time is O(input size + sum of n), and total space is O(input size + n). Big O: linear in the input. A naive undo that repeats a pair would need a search over allowed pairs, which grows with the number of bodies squared.
