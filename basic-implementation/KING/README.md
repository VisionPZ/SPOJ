# KING — King (SPOJ)

Problem: https://www.spoj.com/problems/KING/

## Problem

Each test case describes `N` citizens (`3` to `1000`) who each submit two wishes about who stays in a vote. A wish asks either to keep candidate `C` (`R`, reliable) or to remove candidate `C` (`U`, unreliable). Decide whether a subset of candidates can satisfy at least one wish from every citizen.

An empty subset of candidates is legal if it satisfies every citizen. A citizen cannot write an `R` wish for itself.

- **Input:** Multiple test cases terminated by a line with `0`. Each case starts with integer `N`, then `N` lines holding two constraints (`R` or `U` followed by integer `C`, `0 <= C < 1000`). The constraints can appear with or without a separating space.
- **Output:** One line per test case containing `Y` if a valid subset exists, or `N` otherwise.

This table lists the input bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Citizens `N` | `3 <= N <= 1000` |
| Candidate ID `C` | `0 <= C < 1000` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every test case has at most `1000` citizens and `1000` candidates.

Sample input:

```text
3
R1U0
U2R1
R2R0
4
R1U0
R0U1
R0R1
U0U1
0
```

Sample output:

```text
Y
N
```

## Idea

Think of each citizen's pair of wishes as a pair of dominoes: knocking one wish down forces the other wish to stand. This structure defines 2-SAT (a satisfiability problem with two choices per rule), which reduces to a directed graph of forced choices.

Encode each candidate `C` as two nodes: `xC` (candidate stays) and `not xC` (candidate leaves). For a clause `(A or B)`, add two directed edges: `not A -> B` and `not B -> A`. Run iterative Tarjan's algorithm (a single-pass depth-first search without recursion) to group nodes into strongly connected components (clusters where every node reaches every other node).

A valid selection exists if and only if no candidate shares a component with its own negation. Checking every pair costs linear time per test case, whereas brute-force subset enumeration tries `2^N` assignments. The whole program runs in `O(N)` time and `O(N)` space per test case.

## Why It Works

1. A wish pair `(A or B)` fails only when both `A` and `B` are false. So whenever `A` is false, `B` must be true (`not A -> B`), and symmetrically `not B -> A`.
2. A directed path from node `P` to node `Q` means choosing `P` forces choosing `Q`.
3. Two nodes belong to the same strongly connected component (SCC) when each can reach the other along forced edges. Every node inside one SCC must share the same truth value.
4. If `xC` and `not xC` lie in the same SCC, then keeping `C` forces removing `C` and removing `C` forces keeping `C`. That creates a direct contradiction, so the answer is `N`.
5. If no candidate shares an SCC with its own negation, assigning SCCs in reverse topological order produces a valid subset. Thus the answer is `Y`.
6. Using an explicit stack avoids recursion depth limits and handles arbitrary chains of length `1000`.
7. Allowing optional whitespace before `R`, `U`, and digits lets one scanner read both `R1U0` and `R1 U0`.

This table maps each term in the solver to its role and integer encoding.

| Term | Meaning | Encoding |
| :--- | :--- | :--- |
| `xC` | Candidate `C` stays (`R` wish) | `C shl 1` (even) |
| `not xC` | Candidate `C` leaves (`U` wish) | `(C shl 1) or 1` (odd) |
| Negation of `lit` | Opposite truth value | `lit xor 1` |
| Edge `not A -> B` | `A` false forces `B` true | Forward-star arrays |
| `componentId[u]` | SCC number containing node `u` | `1 .. sccCount` |

Even and odd indices make negation a single `xor 1` operation.

Below is the implication graph trace for Sample 1 (`N = 3`).

```text
citizen 0: (x1 OR not x0) -> (not x1 => not x0), (x0 => x1)
citizen 1: (not x2 OR x1) -> (x2 => x1), (not x1 => not x2)
citizen 2: (x2 OR x0) -> (not x2 => x0), (not x0 => x2)
  SCC 1: ['x1']
  SCC 2: ['x0']
  SCC 3: ['x2']
  SCC 4: ['not x0']
  SCC 5: ['not x2']
  SCC 6: ['not x1']
  x0: comp(x0)=2, comp(not x0)=4 -> ok
  x1: comp(x1)=1, comp(not x1)=6 -> ok
  x2: comp(x2)=3, comp(not x2)=5 -> ok
answer: Y
```

Every candidate lands in a different SCC than its negation, so Sample 1 prints `Y`.

Below is the implication graph trace for Sample 2 (`N = 4`).

```text
citizen 0: (x1 OR not x0) -> (not x1 => not x0), (x0 => x1)
citizen 1: (x0 OR not x1) -> (not x0 => not x1), (x1 => x0)
citizen 2: (x0 OR x1) -> (not x0 => x1), (not x1 => x0)
citizen 3: (not x0 OR not x1) -> (x0 => not x1), (x1 => not x0)
  SCC 1: ['not x1', 'not x0', 'x1', 'x0']
  SCC 2: ['x2']
  SCC 3: ['not x2']
  SCC 4: ['x3']
  SCC 5: ['not x3']
  x0: comp(x0)=1, comp(not x0)=1 -> CLASH
  x1: comp(x1)=1, comp(not x1)=1 -> CLASH
  x2: comp(x2)=2, comp(not x2)=3 -> ok
  x3: comp(x3)=4, comp(not x3)=5 -> ok
answer: N
```

Nodes `x0`, `not x0`, `x1`, and `not x1` merge into SCC 1, so Sample 2 prints `N`.

## Code

Bulk input reader: reads stdin in `64 KiB` blocks into one string before parsing starts.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr readChunk[0], bytesRead)
  result = inputData
```

This loop copies raw bytes once per block, avoids per-line syscall overhead, and preserves missing trailing newlines. Total cost is linear in the input byte count.

Hand integer scanner: walks `inputData` by index and skips ASCII control bytes and spaces.

```nim
proc nextInteger(inputData: string, scanPos: var int): int =
  let totalBytes = inputData.len
  while scanPos < totalBytes and ord(inputData[scanPos]) <= 32:
    scanPos += 1
  if scanPos >= totalBytes:
    return -1
  var parsedValue = 0
  while scanPos < totalBytes:
    let digitCode = ord(inputData[scanPos])
    if digitCode < firstDigitCode or digitCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + (digitCode - firstDigitCode)
    scanPos += 1
  result = parsedValue
```

Stopping on any non-digit handles leading zeros, tabs, `CRLF` endings, and compact tokens like `R1U0`. It allocates zero heap memory.

Constraint literal decoder: reads `R` or `U` and packs the candidate ID with its polarity bit.

```nim
proc nextConstraintLiteral(inputData: string, scanPos: var int): int =
  let totalBytes = inputData.len
  while scanPos < totalBytes and ord(inputData[scanPos]) <= 32:
    scanPos += 1
  if scanPos >= totalBytes:
    return -1
  let kindChar = inputData[scanPos]
  scanPos += 1
  let isUnreliable = (kindChar == 'U')
  let candidateId = nextInteger(inputData, scanPos)
  if candidateId < 0:
    return -1
  result = candidateId shl 1
  if isUnreliable:
    result = result or 1
```

Skipping whitespace before `R`/`U` and inside `nextInteger` parses spaced and unspaced wishes identically. Each call runs in time proportional to the token width.

Implication graph builder: stores two directed edges per citizen inside reused flat forward-star arrays.

```nim
    var edgeCount = 0
    for citizenIdx in 0 ..< citizenCount:
      let firstLit = firstLiterals[citizenIdx]
      let secondLit = secondLiterals[citizenIdx]
      let negFirst = firstLit xor 1
      let negSecond = secondLit xor 1

      edgeTarget[edgeCount] = secondLit
      edgeNext[edgeCount] = headEdge[negFirst]
      headEdge[negFirst] = edgeCount
      edgeCount += 1

      edgeTarget[edgeCount] = firstLit
      edgeNext[edgeCount] = headEdge[negSecond]
      headEdge[negSecond] = edgeCount
      edgeCount += 1
```

Because `totalEdgesNeeded` is `2 * citizenCount`, the loop inserts edges without dynamic per-node lists. Using `xor 1` avoids branching when computing negated literals.

Iterative Tarjan SCC solver: finds every strongly connected component with explicit node and edge stacks.

```nim
    for startNode in 0 ..< nodeCount:
      if discoveryTime[startNode] != 0:
        continue
      visitCounter += 1
      discoveryTime[startNode] = visitCounter
      lowLink[startNode] = visitCounter
      tarjanStack[tarjanTop] = startNode
      tarjanTop += 1
      onTarjanStack[startNode] = true
      dfsNodeStack[dfsTop] = startNode
      dfsEdgeStack[dfsTop] = headEdge[startNode]
      dfsTop += 1

      while dfsTop > 0:
        let frameIdx = dfsTop - 1
        let currentNode = dfsNodeStack[frameIdx]
        let edgeIdx = dfsEdgeStack[frameIdx]
        if edgeIdx != -1:
          dfsEdgeStack[frameIdx] = edgeNext[edgeIdx]
          let neighborNode = edgeTarget[edgeIdx]
          if discoveryTime[neighborNode] == 0:
            visitCounter += 1
            discoveryTime[neighborNode] = visitCounter
            lowLink[neighborNode] = visitCounter
            tarjanStack[tarjanTop] = neighborNode
            tarjanTop += 1
            onTarjanStack[neighborNode] = true
            dfsNodeStack[dfsTop] = neighborNode
            dfsEdgeStack[dfsTop] = headEdge[neighborNode]
            dfsTop += 1
          elif onTarjanStack[neighborNode]:
            if discoveryTime[neighborNode] < lowLink[currentNode]:
              lowLink[currentNode] = discoveryTime[neighborNode]
        else:
          dfsTop -= 1
          if dfsTop > 0:
            let parentNode = dfsNodeStack[dfsTop - 1]
            if lowLink[currentNode] < lowLink[parentNode]:
              lowLink[parentNode] = lowLink[currentNode]
          if lowLink[currentNode] == discoveryTime[currentNode]:
            sccCount += 1
            while true:
              tarjanTop -= 1
              let memberNode = tarjanStack[tarjanTop]
              onTarjanStack[memberNode] = false
              componentId[memberNode] = sccCount
              if memberNode == currentNode:
                break
```

The `onTarjanStack` check stops cross-edges into finished SCCs from corrupting `lowLink`. Each node enters the stack once and each edge is scanned once.

Satisfiability check and buffered output: checks each candidate pair and flushes output in `256 KiB` blocks.

```nim
    var isSatisfiable = true
    for candidateIdx in 0 .. highestCandidate:
      let posNode = candidateIdx shl 1
      if componentId[posNode] == componentId[posNode or 1]:
        isSatisfiable = false
        break

    if isSatisfiable:
      outputBuffer.add('Y')
    else:
      outputBuffer.add('N')
    outputBuffer.add('\n')

    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Reusing `outputBuffer` with `setLen(0)` caps output memory at `flushBlockBytes` while avoiding per-line writes. The final check flushes any remaining lines after the `0` sentinel.

## Complexity

Let `N` be the number of citizens and `M` be `highestCandidate + 1` (at most `1000`). The graph has `2M` nodes and `2N` directed edges.

This table breaks down the time and space cost of each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(input bytes)` | `O(input bytes)` |
| Parse and build graph | `O(N + M)` | `O(N + M)` |
| Iterative Tarjan SCC | `O(N + M)` | `O(N + M)` |
| Conflict check and output | `O(M)` | `O(1)` amortized |
| **Total per test case** | **`O(N + M)`** | **`O(N + M)`** |

All graph and stack arrays are allocated once and reused across test cases. Brute-force checking all candidate subsets takes `O(2^N * N)` time per case, which explodes past `N = 30`. Linear-time SCC keeps runtime tiny even across hundreds of maximum-size test cases.
