# JMPMNKEY — Jumping Monkey (SPOJ)

<https://www.spoj.com/problems/JMPMNKEY/>

## Problem

You are given a connected undirected graph with `n` trees labeled `0` to `n - 1` and `m` edges.
A monkey hides on one unknown tree, and after each missed shot it must jump to an adjacent tree.
Find a shortest sequence of shots that guarantees a hit, or print `Impossible`.

Input holds several test cases separated by blank lines.
Each case starts with `n` and `m` (`1 <= n <= 21`), followed by `m` distinct edges between distinct trees.
The input ends with a line containing `0 0`.

Output one line per case, printing `Impossible` if no sequence guarantees a capture.
Otherwise print `L: V1 V2 ... VL` with the shortest length `L` and lexicographically smallest sequence.

| Item | Bound |
|---|---|
| Trees `n` | `1 <= n <= 21` |
| Edges `m` | Simple connected graph, no self-loops |
| Time limit | `20000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Because `n` is at most `21`, every possible set of monkey locations fits in one `int32` bitmask.

Sample input:

```
2 1
0 1

3 3
0 1
1 2
2 0

4 3
0 1
2 3
1 3

0 0
```

Sample output:

```
2: 0 0
Impossible
4: 1 3 3 1
```

## Idea

Track the full set of trees where the monkey could still be hiding, like watching every shadow in a lit hallway.
Each shot removes one tree from the current bitmask, and every surviving tree spreads to its neighbors.
Breadth-first search from the full bitmask to `0` finds the shortest winning sequence.

Expanding queued states in order and trying shots from `0` to `n - 1` visits candidate paths in lexicographic order.
Prefix and suffix bitwise OR arrays compute each transition in constant time instead of looping over all neighbors.
Two quick structural checks reject every cyclic graph and every tree that contains the unsolvable `T(3,3,3)` subtree.

## Why It Works

1. Any cycle keeps its vertices alive forever.
   Every vertex in a cycle has at least two neighbors in the cycle, so removing one vertex still leaves every cycle vertex reachable.
   Because the input graph is connected, `m != n - 1` implies a cycle and prints `Impossible`.
2. Any tree containing `T(3,3,3)` as a subgraph is unsolvable.
   Deleting all leaves twice leaves a vertex with degree at least three if and only if the tree holds `T(3,3,3)`.
   Even allowing skipped shots, the center of `T(3,3,3)` and at least eight of its ten vertices remain alive forever.
3. Breadth-first search visits states in increasing sequence length.
   Keeping each depth sorted by shortest path and trying shots `0` to `n - 1` keeps the next depth sorted too.
   The first transition reaching mask `0` gives the shortest lexicographically smallest answer.
4. For a state with active vertices `activeVerts[0..bitCount-1]`, shooting a vertex outside the mask yields `allAdj`.
   Shooting `activeVerts[i]` yields `prefixAdj[i] or suffixAdj[i + 1]`.
   Both cases run in `O(1)` time after one pass over the active bits.
5. A timestamp array `seenStamp` marks visited states without clearing two million entries between test cases.

| Term | Meaning |
|---|---|
| `fullMask` | Bitmask `(1'i32 shl treeCount) - 1'i32` with all trees possible |
| `coreAlive` | Vertices remaining after deleting leaves once |
| `spineAlive` | Vertices remaining after deleting leaves twice |
| `prefixAdj[i]` | Bitwise OR of neighbor masks before `activeVerts[i]` |
| `suffixAdj[i + 1]` | Bitwise OR of neighbor masks after `activeVerts[i]` |

These five pieces keep every test case exact without hashing or recursion.

Traced example from `gen.py --trace` on the third sample case (`0-1-3-2`):

```
start: [0, 1, 2, 3]
step 1 shoot 1: rem=[0, 2, 3] -> next=[1, 2, 3]
step 2 shoot 3: rem=[1, 2] -> next=[0, 3]
step 3 shoot 3: rem=[0] -> next=[1]
step 4 shoot 1: rem=[] -> next=[]
```

The empty set appears on step `4`, matching `4: 1 3 3 1`.

## Code

**Leaf-peeling check.** Rejects any tree that contains `T(3,3,3)` as a subgraph.

```nim
proc hasForbiddenSubtree(treeCount: int): bool =
  for u in 0..<treeCount:
    coreAlive[u] = degree[u] >= 2
    coreDegree[u] = 0
    spineAlive[u] = false
  for u in 0..<treeCount:
    if coreAlive[u]:
      var count: int32 = 0
      let mask = adjMask[u]
      for v in 0..<treeCount:
        if coreAlive[v] and (mask and (1'i32 shl v)) != 0:
          count += 1
      coreDegree[u] = count
      if count >= 2:
        spineAlive[u] = true
  for u in 0..<treeCount:
    if spineAlive[u]:
      var count: int32 = 0
      let mask = adjMask[u]
      for v in 0..<treeCount:
        if spineAlive[v] and (mask and (1'i32 shl v)) != 0:
          count += 1
      if count >= 3:
        return true
  return false
```

Three passes peel leaves twice and return `true` when any remaining vertex still has three or more neighbors.
Each pass inspects at most `21 * 21` bit checks, so the test finishes before BFS starts.

**Prefix-suffix BFS.** Finds the shortest lexicographically smallest shot sequence from `fullMask` to `0`.

```nim
  while head < tail and not foundZero:
    let state = bfsQueue[head]
    head += 1
    var bitCount = 0
    var runningAdj: int32 = 0
    for v in 0..<treeCount:
      if (state and (1'i32 shl v)) != 0:
        activeVerts[bitCount] = v
        prefixAdj[bitCount] = runningAdj
        runningAdj = runningAdj or adjMask[v]
        bitCount += 1
    let allAdj = runningAdj
    suffixAdj[bitCount] = 0
    for i in countdown(bitCount - 1, 0):
      suffixAdj[i] = suffixAdj[i + 1] or adjMask[activeVerts[i]]
    var nextIdx = 0
    for shot in 0..<treeCount:
      var nextMask = allAdj
      if nextIdx < bitCount and activeVerts[nextIdx] == shot:
        nextMask = prefixAdj[nextIdx] or suffixAdj[nextIdx + 1]
        nextIdx += 1
      if seenStamp[nextMask] != currentStamp:
        seenStamp[nextMask] = currentStamp
        parentState[nextMask] = state
        parentShot[nextMask] = uint8(shot)
        if nextMask == 0:
          foundZero = true
          break
        bfsQueue[tail] = nextMask
        tail += 1
```

Walking `shot` in ascending order with `nextIdx` matches sorted `activeVerts` and avoids scanning all neighbors per shot.
Stopping as soon as `nextMask == 0` avoids expanding any deeper or later states.

## Complexity

Per-case cost depends on the number of reachable bitmask states `V`.

| Phase | Time | Space |
|---|---|---|
| Input read | One pass over input bytes | Input size |
| Cycle and `T(3,3,3)` check | `O(n^2 + m)` | `O(n)` |
| Bitmask BFS | `O(V * n)` | `O(2^n)` |
| Path reconstruction | `O(L)` | `O(L)` |

The preallocated arrays hold `2^21` entries once and reset in `O(1)` per case via `currentStamp`.

| Measure | Big O |
|---|---|
| Time | `O(V * n)` per solvable tree, `O(n^2 + m)` when rejected |
| Space | `O(2^n)` shared across all cases |

A naive BFS recomputes neighbor unions for every shot in `O(V * n^2)` and explores cyclic graphs unnecessarily.
Prefix-suffix OR arrays and early rejection cut both state count and transition cost.
