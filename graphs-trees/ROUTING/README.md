# ROUTING — Routing (SPOJ)

https://www.spoj.com/problems/ROUTING/

## Problem

You configure switches inside an n-Benes network (a recursive grid of 2-input, 2-output switches) to route bottom computers to top computers along wire-disjoint paths. Among all valid switch layouts, output the lexicographically smallest one when reading rows from top to bottom.

Each test case starts with an integer `n` (`1 <= n <= 13`), followed by `2^n` integers forming a permutation. The `i`-th integer is the top computer paired with bottom computer `i`. A line with `n = 0` ends the input.

For each case, print `2n - 1` lines of length `2^(n - 1)` using `0` (switch off) and `1` (switch on). Separate consecutive case outputs with one blank line.

The table below lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Network order `n` | `1 <= n <= 13` |
| Computers `2^n` | `2` to `8192` |
| Rows `2n - 1` | `1` to `25` |
| Switches per row `2^(n - 1)` | `1` to `4096` |
| Time limit | `0.100 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every valid input has at least one routing configuration.

Sample input:

```
2
3 2 1 0
3
3 7 4 0 2 6 1 5
0
```

Sample output:

```
00
11
11

0011
0000
0110
1111
1101
```

## Idea

Assign every connected pair of switches to opposite halves like coloring seats around a dinner table where neighbors must alternate. At each depth, walk the alternating cycles between top and bottom switches, setting the first switch of each cycle to `0`.

This costs `O(1)` work per computer at each of the `n` layers, or `O(n * 2^n)` total per case. A naive search over all switch combinations tries up to `2^((2n - 1) * 2^(n - 1))` states and blows past any time budget.

One row-by-row cycle pass fixes both outer rows and splits the problem into two independent halves.

## Why It Works

1. Every top switch `j` links two top computers (`2j` and `2j + 1`) that must enter opposite child subnetworks (left `0` or right `1`).
2. Every bottom switch `k` links two bottom computers (`2k` and `2k + 1`) that must exit opposite child subnetworks.
3. Each pair `(t, b)` with `p[b] = t` must use the same subnetwork, forcing a 2-coloring across the bipartite conflict graph.
4. Both matchings (pairs on the same switch, and `p` connections) are 1-regular, so every connected component is an even cycle.
5. Choosing `topSwitch[start] = 0` for the smallest unassigned switch `start` forces every switch in that cycle uniquely.
6. Scanning `start` from left to right gives the lexicographically smallest top row without changing later choices in other cycles.
7. Once depth `d` fixes its top rows, all paired bottom rows at `2n - 2 - d` are completely forced.
8. At depth `n - 1`, each 1-Benes subproblem holds two computers and sets its middle switch directly to `p[0]`.

The table below defines each variable in the iterative level-by-level transition.

| Term | Meaning |
| :--- | :--- |
| `permBuf[curBuf]` | Current layer permutations packed left to right |
| `permBuf[nxtBuf]` | Next layer left and right child permutations |
| `invPerm[topNode]` | Local bottom index mapped to top computer `topNode` |
| `topMark[topIdx]` | Visit stamp avoiding full array clears per subproblem |
| `botSwitch[botIdx]` | Forced bit for local bottom switch `botIdx` |
| `subSize` | Computers per subnetwork at the current depth (`2^(n - d)`) |

Each level halves `subSize` and doubles `subCount`, keeping total computers fixed at `2^n`.

The script-generated trace below walks the second sample (`n = 3`, `p = [3, 7, 4, 0, 2, 6, 1, 5]`).

```
depth=0 col=0 sub=[3, 7, 4, 0, 2, 6, 1, 5]
  cycles=[['t0->b3', 't5->b7'], ['t2->b4', 't7->b1']]
  top=0011 bot=1101
  left=[3, 0, 1, 2] right=[1, 2, 3, 0]
  depth=1 col=0 sub=[3, 0, 1, 2]
    cycles=[['t0->b1', 't2->b3']]
    top=00 bot=11
    left=[0, 1] right=[1, 0]
    depth=2 col=0 sub=[0, 1] -> mid=0
    depth=2 col=1 sub=[1, 0] -> mid=1
  depth=1 col=2 sub=[1, 2, 3, 0]
    cycles=[['t0->b3', 't2->b1']]
    top=00 bot=11
    left=[1, 0] right=[0, 1]
    depth=2 col=2 sub=[1, 0] -> mid=1
    depth=2 col=3 sub=[0, 1] -> mid=0
```

Reading rows `0` through `4` yields `0011`, `0000`, `0110`, `1111`, and `1101`, matching the sample.

## Code

Each block below comes verbatim from `solution.nim`.

Role: read all stdin bytes once into a single buffer.

```nim
proc loadAllInput() =
  inputData = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let gotBytes = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let prevLen = inputData.len
    inputData.setLen(prevLen + gotBytes)
    copyMem(addr inputData[prevLen], addr chunk[0], gotBytes)
  scanPos = 0
```

Bulk reading avoids per-line syscall overhead and handles arbitrary whitespace, tabs, and blank lines. Total cost is linear in the input byte count.

Role: parse the next non-negative integer by scanning characters.

```nim
proc readNextInt(): int {.inline.} =
  let limit = inputData.len
  while scanPos < limit and int(inputData[scanPos]) <= spaceCeiling:
    inc scanPos
  if scanPos >= limit:
    return 0
  var value = 0
  while scanPos < limit:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  result = value
```

This scanner allocates zero strings per token and returns `0` cleanly at EOF. It handles leading zeros and missing trailing newlines.

Role: walk alternating cycles in the current subproblem to set top switches.

```nim
      for startSwitch in 0 ..< subHalf:
        if topMark[startSwitch] == markStamp:
          continue
        var topNode = startSwitch shl 1
        while true:
          let topIdx = topNode shr 1
          if topMark[topIdx] == markStamp:
            break
          topMark[topIdx] = markStamp
          let topBit = topNode and 1
          outputBuffer[topRowStart + colOffset + topIdx] = char(firstDigitValue + topBit)
          let botNode = int(invPerm[topNode])
          let botIdx = botNode shr 1
          let botBit = botNode and 1
          botSwitch[botIdx] = int8(botBit)
          let partnerBot = botNode xor 1
          topNode = int(permBuf[curBuf][offset + partnerBot]) xor 1
```

Starting at `startSwitch shl 1` pins the earliest unassigned top switch to `0`. Every node in the cycle runs once, keeping the loop strictly `O(subSize)`. The `markStamp` counter avoids clearing `topMark` between subproblems or test cases.

Role: write forced bottom switches and split the permutation into left and right children.

```nim
      for botIdx in 0 ..< subHalf:
        let swBit = int(botSwitch[botIdx])
        outputBuffer[botRowStart + colOffset + botIdx] = char(firstDigitValue + swBit)
        let pairBase = offset + (botIdx shl 1)
        let evenTop = permBuf[curBuf][pairBase] shr 1
        let oddTop = permBuf[curBuf][pairBase + 1] shr 1
        if swBit == 0:
          permBuf[nxtBuf][offset + botIdx] = evenTop
          permBuf[nxtBuf][offset + subHalf + botIdx] = oddTop
        else:
          permBuf[nxtBuf][offset + botIdx] = oddTop
          permBuf[nxtBuf][offset + subHalf + botIdx] = evenTop
```

Each bottom switch sends one partner to the left child (`offset + botIdx`) and the other to the right child (`offset + subHalf + botIdx`). Alternating `curBuf` and `nxtBuf` removes recursion and avoids extra array copies.

Role: emit the middle row directly from the remaining 2-element subproblems.

```nim
  let midBuf = (bitCount - 1) and 1
  let midRowStart = basePos + (bitCount - 1) * rowStride
  for colIdx in 0 ..< halfSwitches:
    let midBit = int(permBuf[midBuf][colIdx shl 1])
    outputBuffer[midRowStart + colIdx] = char(firstDigitValue + midBit)
  outputBuffer[midRowStart + halfSwitches] = '\n'
```

When `n = 1`, the outer depth loop runs zero times and this block prints the single switch bit. Writing directly into `outputBuffer` skips an intermediate grid buffer and flushes in 256 KiB blocks.

## Complexity

Total cost is `O(n * 2^n)` time and `O(n * 2^n)` output space per case, with `O(2^n)` working memory.

The table below lists time and space per phase for one case of size `N = 2^n`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(N)` | `O(input bytes)` |
| Build `invPerm` across `n - 1` depths | `O(N * n)` | `O(N)` |
| Cycle walk and child split | `O(N * n)` | `O(N)` |
| Middle row emission | `O(N)` | `O(1)` extra |
| Buffered output write | `O(N * n)` | `O(256 KiB)` buffer cap |
| Total per case | `O(n * 2^n)` | `O(n * 2^n)` output, `O(2^n)` work |

Exhaustive backtracking over switch assignments runs in exponential time in `N`, while this cycle-based pass scales nearly linearly with the output size.
