# CEBITO — The Secret Recipe (SPOJ)

https://www.spoj.com/problems/CEBITO/

## Problem

A rooted family tree holds `k` witches, and one unknown witch keeps a secret recipe. Each witch takes `x` minutes to talk and then reports whether she holds the recipe, passed it to a named daughter, or never saw it. Output a complete question plan that never queries an eliminated witch and minimizes the worst-case total time.

Input starts with `k` (`k < 10^6`). Line two gives `Name chats x min.` for the oldest witch. Remaining lines give `Name is the daughter of Mother and chats x min.` in mother-before-daughter order.

Every name has one uppercase letter followed by four lowercase letters, and all names are unique.

Output begins with the first witch to visit. After each witch, print each still-possible answer (`NEVER` or a daughter name) followed recursively by the next plan. Stop each branch when the recipe is found or only one witch remains; whitespace, numbers, and punctuation are ignored.

The table lists the problem constraints and judge limits.

| Item | Value |
| :--- | :--- |
| Witches `k` | `1 <= k < 10^6` (about `10^3` or `10^5` in tests) |
| Chat time `x` | `1 <= x <= 10^6` integer |
| Output size cap | `30 MB` |
| Time limit | `10 s` |
| Memory limit | `1536 MB` |
| Score | `max(x) / worst-case time` |

Each test averages `max(x) / T` across data sets, where `T` is the worst-case time.

Sample input:

```text
5
Alice chats 20 min.
Betty is the daughter of Alice and chats 10 min.
Chloe is the daughter of Alice and chats 10 min.
Marie is the daughter of Chloe and chats 30 min.
Suzie is the daughter of Marie and chats 10 min.
```

Sample output:

```text
Chloe Marie Suzie NEVER Marie NEVER Alice Betty Betty
```

This plan finishes in at most `50` minutes, giving a score of `30 / 50 = 0.6`.

## Idea

Think of a question as cutting a mobile in half so whichever piece stays hanging is light. Every valid plan is a rooted elimination tree (a second tree whose edges split the family tree into smaller connected pieces).

The program builds several balanced elimination trees using different split rules. On components of seven or fewer witches, exact bitmask dynamic programming picks the root. It keeps the plan with the lowest worst-case time.

Each split rule scans the current component once to weigh candidate roots and caps the largest remaining piece to keep depth logarithmic. Trying all eight rules costs `O(k log k)` time per rule, which stays fast even for huge trees. A naive search tries every remaining witch as the root, which blows up exponentially as `k` grows.

Using a small portfolio prevents any single weight shape from ruining the worst-case time.

## Why It Works

1. Every reachable set of suspect witches forms a single connected subtree of the family tree. Querying a witch `v` in that component removes `v` and splits the remaining witches into connected pieces.
2. Each piece attaches to `v` through one unique family edge. If that neighbor is the mother of `v`, the answer is `NEVER`; otherwise, the answer is that daughter name.
3. A single-witch component needs no answers because that witch holds the recipe. In a component of three or more witches, skipping a leaf never increases the worst-case time, because asking its only neighbor separates the leaf immediately.
4. Every witch appears once as a queried node, and each edge of the elimination tree emits one answer token. Total output length is `2k - 1` space-separated five-letter tokens (`12k - 6` bytes), which stays well inside the `30 MB` cap.
5. Capping the largest child piece at `75%` or `90%` of the component size or total weight guarantees logarithmic depth. Exact bitmask dynamic programming finishes any component with at most `7` witches.

The table maps each quantity used in the algorithm to its meaning.

| Term | Formula | Role |
| :--- | :--- | :--- |
| `nameCode` | base-26 encoding of 5 letters | Maps names to indices in `O(1)` |
| `subWeight[u]` | `weights[u] + sum(subWeight[c])` | Total chat time in subtree `u` |
| `subSize[u]` | `1 + sum(subSize[c])` | Node count in subtree `u` |
| `estimateCost` | `max(maxW, (W / S) * log2(S + 1))` | Approximates remaining worst-case time |
| `subtreeCost[u]` | `weights[u] + max(subtreeCost[c])` | Exact worst-case time of elimination subtree |

Comparing exact `subtreeCost` across all strategies picks the strongest valid plan.

On the sample tree, querying `Chloe` (`10`) splits the remaining witches into `{Marie, Suzie}` and `{Alice, Betty}`:

```text
Chloe (10)
  -> Marie: Suzie (10)
       -> NEVER: Marie (30)      branch time = 10 + 10 + 30 = 50
  -> NEVER: Alice (20)
       -> Betty: Betty (10)      branch time = 10 + 20 + 10 = 40
Worst-case time T = max(50, 40) = 50, score = 30 / 50 = 0.600000
```

Querying `Suzie` or `Betty` does not drop `T` below `50`, so `50` matches the exact minimum.

## Code

Bulk input reads stdin once into a single buffer and scans tokens by index.

```nim
proc readAllInput() =
  inputData = newStringOfCap(readChunkBytes)
  var chunk: array[readChunkBytes, char]
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + bytesRead)
    copyMem(addr inputData[oldLen], addr chunk[0], bytesRead)
```

Chunked `readBuffer` calls avoid line-by-line allocation overhead and handle missing trailing newlines. Total cost is linear in the input bytes.

Name parsing converts each five-letter witch name directly into a base-26 index.

```nim
proc readNameAndStore(nodeIdx: int): int32 {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and not isAsciiLetter(inputData[scanPos]):
    inc scanPos
  let nameStart = nodeIdx * nameLength
  var code = 0'i32
  for i in 0 ..< nameLength:
    let ch = inputData[scanPos]
    names[nameStart + i] = ch
    let digit = if i == 0: int32(ch) - int32('A') else: int32(ch) - int32('a')
    code = code * alphaCount + digit
    inc scanPos
  while scanPos < totalLen and isAsciiLetter(inputData[scanPos]):
    inc scanPos
  result = code
```

Direct lookup in `nameToNode` has zero hash collisions across all `26^5` possible names. It skips punctuation and extra spaces cleanly in `O(1)` time per witch.

The exact cost estimator blends the heaviest witch with a logarithmic balance term.

```nim
proc estimateCost(compWeight: int64, compMaxWeight: int32, compSize: int32): float64 {.inline.} =
  if compSize <= 1:
    return float64(compWeight)
  let averageWeight = float64(compWeight) / float64(compSize)
  let logEstimate = averageWeight * log2Table[int(compSize) + 1]
  let maxEstimate = float64(compMaxWeight)
  if maxEstimate > logEstimate:
    result = maxEstimate
  else:
    result = logEstimate
```

Using `maxEstimate` avoids hiding one costly witch inside cheap neighbors, while `logEstimate` prevents peeling one node at a time. The precomputed `log2Table` removes math calls from the inner loop.

The iterative strategy loop builds one elimination tree and scores it bottom-up.

```nim
  for i in countdown(orderLen - 1, 0):
    let node = elimOrder[i]
    var maxChild = 0'i64
    var childNode = candHead[node]
    while childNode != noNode:
      if subtreeCost[childNode] > maxChild:
        maxChild = subtreeCost[childNode]
      childNode = candNext[childNode]
    subtreeCost[node] = int64(weights[node]) + maxChild
  result = subtreeCost[candRoot]
```

Processing `elimOrder` in reverse guarantees every child cost is ready before its parent. Explicit stacks avoid call-stack overflow even on a `10^5`-node chain.

The main driver runs the strategy portfolio and keeps the lowest worst-case tree.

```nim
let strategyLimit = if witchCount > 250000: 4 else: 8
for strategy in 0 ..< strategyLimit:
  let cost = buildStrategy(strategy)
  if cost < bestCost:
    bestCost = cost
    bestRoot = candRoot
    swap(bestHead, candHead)
    swap(bestNext, candNext)
    swap(bestBridge, candBridge)
```

Swapping flat array references avoids copying the winning tree when a lower `cost` appears. Above `250000` witches, running four strategies leaves ample time margin.

Output emission walks the winning tree iteratively and flushes in `256 KiB` blocks.

```nim
proc flushIfFull(force: bool) {.inline.} =
  if force or outputBuffer.len >= flushBlockBytes:
    if outputBuffer.len > 0:
      stdout.write outputBuffer
      outputBuffer.setLen 0
```

Block flushing keeps memory bounded while avoiding one system write per token. Clearing with `setLen 0` reuses the buffer across the whole output.

## Complexity

Let `k` be the number of witches and `S` be the number of strategies (`8` for `k <= 250000`, `4` otherwise). The table breaks down time and memory by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and parse | `O(k)` | `O(k + 26^5)` |
| Precompute `log2Table` | `O(k)` | `O(k)` |
| Strategy portfolio | `O(S * k log(k * max(x)))` | `O(k)` |
| Exact DP on tiny parts (`<= 7`) | `O(k)` total | `O(1)` |
| Iterative buffered output | `O(k)` | `O(1)` block |
| **Total** | **`O(S * k log(k * max(x)))`** | **`O(k + 26^5)`** |

The name table uses a fixed `47.5 MB`, and all remaining arrays scale linearly with `k`. Exhaustive search over all elimination trees takes exponential time, whereas this portfolio runs in near-linear time.
