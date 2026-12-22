# ACPC10H — Jumping Beans (SPOJ)

<https://www.spoj.com/problems/ACPC10H/>

## Problem

You receive multiple test cases ending with a line containing a single `0`.
Each test case gives an integer `T` (`0 < T < 10^9`) and a string `S` of distinct uppercase letters (`'A'..'Z'`).

At second `s` (`1 <= s <= T`), pick the leftmost bean with the fewest jumps so far.
That bean swaps with its right neighbor `s` times, wrapping from the right end to index `0` and shifting others right.
Print `k. S'` for each `1`-indexed test case `k`, where `S'` is the final order after `T` seconds.

## Idea

One swap with the right neighbor moves the jumping bean forward by one slot modulo `N = |S|`.
Even when it wraps from index `N - 1` to `0`, the other `N - 1` beans keep their exact relative order.
Therefore, jumping `s` times removes the bean from `pos` and inserts it at `(pos + s) mod N`.

Group seconds into full rounds of length `N`.
At the start of every round, all `N` beans have the same jump count.
Each step `j` in `1..N` moves the leftmost unjumped bean by `(r * N + j) mod N = j mod N`, so every round applies the same permutation `P_N`.

Decompose `P_N` into disjoint cycles for each `N` in `1..26`.
For any `T`, split `T = q * N + rem` with `q = T div N` and `rem = T mod N`.
Apply `q` full rounds by advancing each index inside its cycle, then apply the precomputed partial permutation for `rem` steps.

The table below summarizes the three stages for a string of length `N`.

| Stage | Input | Output |
| --- | --- | --- |
| Precompute partials | Length `N` (`1..26`) | `partialPerm[N][0..N]` |
| Cycle decomposition | Full-round map `partialPerm[N][N]` | Cycle id, offset, length, and node list |
| Query evaluation | `T` and string `S` | Final order after `q` rounds and `rem` steps |

All heavy work runs once before reading input, so every test case finishes in one short pass over `S`.

## Why It Works

Let `B` be the jumping bean at position `pos` when `s` swaps begin.
A single swap between `pos` and `pos + 1` (for `pos < N - 1`) leaves every other bean in the same order.
When `pos = N - 1`, moving `B` to index `0` shifts all other beans right by one, which also preserves their relative order.

By induction over `s` swaps, `B` finishes at `(pos + s) mod N` while all other beans keep their linear order.
During round `r` (seconds `r * N + 1` through `r * N + N`), each bean jumps once.
Ties always break by leftmost position, never by letter value, so the bean identities do not affect the permutation.

At the end of round `r`, `partialPerm[N][N][i]` stores the round-start position of the bean now at slot `i`.
Repeating this pull permutation `q` times walks `q` steps along the cycle containing slot `i`.
Because every cycle length is at most `26`, `q mod cycleLength` gives the exact source position without multiplying permutations.
Composing with `partialPerm[N][rem]` finishes the last `rem` seconds and yields the exact final string.

## Code

The Nim program precomputes all partial permutations and cycle tables for `1..26`, parses stdin with a byte scanner, and buffers output in chunks.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  MaxBeans = 26
  FlushThreshold = 1 shl 18

var
  partialPerm: array[MaxBeans + 1, array[MaxBeans + 1, array[MaxBeans, int]]]
  cycleId: array[MaxBeans + 1, array[MaxBeans, int]]
  cycleOffset: array[MaxBeans + 1, array[MaxBeans, int]]
  cycleLength: array[MaxBeans + 1, array[MaxBeans, int]]
  cycleNodes: array[MaxBeans + 1, array[MaxBeans, array[MaxBeans, int]]]

proc buildTables() =
  for size in 1..MaxBeans:
    var order: array[MaxBeans, int]
    var jumped: array[MaxBeans, bool]
    for i in 0..<size:
      order[i] = i
      jumped[i] = false
      partialPerm[size][0][i] = i
    for step in 1..size:
      var chosenPos = 0
      for i in 0..<size:
        if not jumped[order[i]]:
          chosenPos = i
          break
      let bean = order[chosenPos]
      jumped[bean] = true
      let targetPos = (chosenPos + step) mod size
      if targetPos > chosenPos:
        for i in chosenPos..<targetPos:
          order[i] = order[i + 1]
        order[targetPos] = bean
      elif targetPos < chosenPos:
        for i in countdown(chosenPos, targetPos + 1):
          order[i] = order[i - 1]
        order[targetPos] = bean
      for i in 0..<size:
        partialPerm[size][step][i] = order[i]
    var visited: array[MaxBeans, bool]
    var groupCount = 0
    for start in 0..<size:
      if not visited[start]:
        var current = start
        var length = 0
        while not visited[current]:
          visited[current] = true
          cycleId[size][current] = groupCount
          cycleOffset[size][current] = length
          cycleNodes[size][groupCount][length] = current
          inc(length)
          current = partialPerm[size][size][current]
        cycleLength[size][groupCount] = length
        inc(groupCount)

proc appendInt(buffer: var string, value: int) =
  var digits: array[20, char]
  var count = 0
  var current = value
  if current == 0:
    buffer.add('0')
    return
  while current > 0:
    digits[count] = chr(ord('0') + (current mod 10))
    current = current div 10
    inc(count)
  for i in countdown(count - 1, 0):
    buffer.add(digits[i])

proc main() =
  buildTables()
  var inputData = newStringOfCap(1 shl 20)
  var lineBuffer = newStringOfCap(1024)
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')
  let inputLen = inputData.len
  var cursor = 0
  var outputBuffer = newStringOfCap(1 shl 19)
  var letters: array[MaxBeans, char]
  var caseIndex = 0
  while true:
    while cursor < inputLen and ord(inputData[cursor]) <= ord(' '):
      inc(cursor)
    if cursor >= inputLen:
      break
    var totalSeconds: int64 = 0
    while cursor < inputLen and inputData[cursor] >= '0' and inputData[cursor] <= '9':
      totalSeconds = totalSeconds * 10 + int64(ord(inputData[cursor]) - ord('0'))
      inc(cursor)
    if totalSeconds == 0:
      break
    while cursor < inputLen and ord(inputData[cursor]) <= ord(' '):
      inc(cursor)
    var size = 0
    while cursor < inputLen and ord(inputData[cursor]) > ord(' '):
      if size < MaxBeans:
        letters[size] = inputData[cursor]
        inc(size)
      inc(cursor)
    if size == 0:
      break
    inc(caseIndex)
    let rounds = totalSeconds div int64(size)
    let rem = int(totalSeconds mod int64(size))
    appendInt(outputBuffer, caseIndex)
    outputBuffer.add('.')
    outputBuffer.add(' ')
    for i in 0..<size:
      let midPos = partialPerm[size][rem][i]
      let group = cycleId[size][midPos]
      let length = cycleLength[size][group]
      let shift = int(rounds mod int64(length))
      let offset = (cycleOffset[size][midPos] + shift) mod length
      let sourcePos = cycleNodes[size][group][offset]
      outputBuffer.add(letters[sourcePos])
    outputBuffer.add('\n')
    if outputBuffer.len >= FlushThreshold:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
```

## Complexity

Let `A = 26` be the alphabet size and `C` be the number of test cases.
Precomputation builds `partialPerm` and cycle tables for all `N` from `1` to `A` in `O(A^3)` time.
Each test case runs in `O(N)` time, giving `O(A^3 + C * A)` total time.

The fixed global tables use `O(A^3)` space, which is under `0.5 MB`.
Input and output buffers hold the input stream and a `256 KB` write chunk.
