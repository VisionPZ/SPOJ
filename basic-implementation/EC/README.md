# EC — Eliminate the Conflict (SPOJ)

https://www.spoj.com/problems/EC/

## Problem

Alice and Bob play N rounds of Rock, Paper, and Scissors, and Alice knows every move Bob will play. Bob adds M rules requiring Alice to play either the same item or different items on two chosen rounds. Decide whether Alice can avoid losing every round while following every rule.

Each input starts with T test cases. Every case gives N and M, then N integers B_i in {1, 2, 3} for Rock, Paper, and Scissors.

The next M lines each hold A, B, and K, where K = 0 requires equal items and K = 1 requires different items. Print `Case #X: yes` or `Case #X: no` for each case number X starting at 1.

The table below lists the statement bounds and judge limits.

| Field | Value |
| :--- | :--- |
| Test cases (T) | 1 to 50 |
| Rounds (N) | 1 to 10,000 |
| Rules (M) | 1 to 10,000 |
| Bob moves (B_i) | 1 (Rock), 2 (Paper), 3 (Scissors) |
| Time limit | 0.100 s |
| Source limit | 50,000 B |

These limits allow up to 500,000 rules across one input file.

Sample input and output:

```text
2
3 3
1 1 1
1 2 1
1 3 1
2 3 1
5 5
1 2 3 2 1
1 2 1
1 3 1
1 4 1
1 5 1
2 3 0
```

```text
Case #1: no
Case #2: yes
```

## Idea

Each round leaves Alice with two switches, like flipping a coin between tie and win. Because every round has two legal moves, the whole puzzle reduces to 2-SAT (two-option boolean logic).

The program builds a directed implication graph with 2N nodes. Iterative Tarjan's algorithm finds strongly connected components (mutual reachability groups) in O(N + M) time per case.

Checking all 2^N move choices directly would explode on N = 10,000. Turning each rule into directed edges keeps both time and memory linear in N + M.

## Why It Works

1. Bob's move fixes exactly two non-losing choices for Alice: tie (`B_i`, bit 0) or beat (`nextItemTable[B_i]`, bit 1).
2. Each round `r` maps to two literal nodes: `2 * r` for tie and `2 * r + 1` for beat.
3. For any two rounds `A` and `B`, at most one pair of items overlaps when `bobA != bobB`, so every rule produces two or four implications.
4. A directed path from a literal to its opposite means choosing that literal forces a contradiction.
5. A valid assignment exists if and only if no round puts both `2 * r` and `2 * r + 1` inside the same strongly connected component.

The table below lists all six rule shapes and the directed edges added for `litA = 2 * roundA` and `litB = 2 * roundB`.

| Rule K | Relationship of Bob moves | Alice restriction | Directed edges added |
| :--- | :--- | :--- | :--- |
| 0 | `bobA == bobB`, `roundA != roundB` | `x_A == x_B` | `litA <-> litB`, `litA+1 <-> litB+1` |
| 0 | `bobA == bobB`, `roundA == roundB` | Always true | None |
| 0 | `nextItemTable[bobA] == bobB` | `x_A = 1`, `x_B = 0` | `litA -> litA+1`, `litB+1 -> litB` |
| 0 | `nextItemTable[bobB] == bobA` | `x_A = 0`, `x_B = 1` | `litA+1 -> litA`, `litB -> litB+1` |
| 1 | `bobA == bobB`, `roundA == roundB` | Impossible | Set `possible = false` |
| 1 | `bobA == bobB`, `roundA != roundB` | `x_A != x_B` | `litA <-> litB+1`, `litA+1 <-> litB` |
| 1 | `nextItemTable[bobA] == bobB` | Not `(1, 0)` | `litA+1 -> litB+1`, `litB -> litA` |
| 1 | `nextItemTable[bobB] == bobA` | Not `(0, 1)` | `litA -> litB`, `litB+1 -> litA+1` |

Every rule adds at most four directed edges, so total edge count stays at most 4M.

Take the second sample case: `N = 5`, `M = 5`, `B = [1, 2, 3, 2, 1]`. Alice's two options per round are `1:{1,2}`, `2:{2,3}`, `3:{3,1}`, `4:{2,3}`, and `5:{1,2}`. The table below converts each rule into edges.

| Rule `(A, B, K)` | Bob pair | Added edges |
| :--- | :--- | :--- |
| `(1, 2, 1)` | `(1, 2)` | `1->3`, `2->0` |
| `(1, 3, 1)` | `(1, 3)` | `0->4`, `5->1` |
| `(1, 4, 1)` | `(1, 2)` | `1->7`, `6->0` |
| `(1, 5, 1)` | `(1, 1)` | `0->9`, `8->1`, `1->8`, `9->0` |
| `(2, 3, 0)` | `(2, 3)` | `2->3`, `5->4` |

No literal node can reach its opposite in this graph, so Tarjan's algorithm returns `yes`. One valid move list for Alice is `[1, 3, 3, 2, 2]`, which ties or beats Bob in every round and satisfies all five rules.

Self-loops with `K = 1` fail right away because no round can differ from itself. The program still reads all remaining rules of that case before moving to the next case.

## Code

Bulk input reader and integer scanner (reads stdin once and parses unsigned integers by index):

```nim
proc loadAllInput() =
  var usedBytes = 0
  while true:
    if usedBytes == inputData.len:
      inputData.setLen(inputData.len * 2)
    let freeBytes = inputData.len - usedBytes
    let gotBytes = stdin.readBuffer(addr inputData[usedBytes], freeBytes)
    if gotBytes <= 0:
      break
    usedBytes += gotBytes
  inputData.setLen(usedBytes)
  inputBytes = usedBytes

proc nextInt(): int {.inline.} =
  while scanPos < inputBytes:
    let digitVal = int(inputData[scanPos]) - firstDigitValue
    if digitVal >= 0 and digitVal <= 9:
      break
    inc scanPos
  var parsedVal = 0
  while scanPos < inputBytes:
    let digitVal = int(inputData[scanPos]) - firstDigitValue
    if digitVal < 0 or digitVal > 9:
      break
    parsedVal = parsedVal * 10 + digitVal
    inc scanPos
  parsedVal
```

This loop doubles the buffer when needed and stops cleanly on EOF without a trailing newline. Skipping non-digits handles blank lines, tabs, spaces, and CRLF line endings. Total cost is linear in the input byte count.

Iterative Tarjan strongly connected component check (replaces recursion with explicit stacks):

```nim
proc hasValidAssignment(literalCount: int): bool =
  var nextOrder = 0'i32
  var nextComp = 0'i32
  var stackTop = 0
  for startLit in 0 ..< literalCount:
    if discOrder[startLit] != 0'i32:
      continue
    var callTop = 0
    callNode[0] = int32(startLit)
    callEdge[0] = headEdge[startLit]
    inc nextOrder
    discOrder[startLit] = nextOrder
    lowLink[startLit] = nextOrder
    tarjanStack[stackTop] = int32(startLit)
    inc stackTop
    inStack[startLit] = true
    while callTop >= 0:
      let currLit = callNode[callTop]
      let currEdge = callEdge[callTop]
      if currEdge != -1'i32:
        callEdge[callTop] = edgeNext[currEdge]
        let targetLit = edgeTarget[currEdge]
        if discOrder[targetLit] == 0'i32:
          inc nextOrder
          discOrder[targetLit] = nextOrder
          lowLink[targetLit] = nextOrder
          tarjanStack[stackTop] = targetLit
          inc stackTop
          inStack[targetLit] = true
          inc callTop
          callNode[callTop] = targetLit
          callEdge[callTop] = headEdge[targetLit]
        elif inStack[targetLit]:
          if discOrder[targetLit] < lowLink[currLit]:
            lowLink[currLit] = discOrder[targetLit]
      else:
        if lowLink[currLit] == discOrder[currLit]:
          inc nextComp
          while true:
            dec stackTop
            let memberLit = tarjanStack[stackTop]
            inStack[memberLit] = false
            compId[memberLit] = nextComp
            if compId[memberLit xor 1'i32] == nextComp:
              return false
            if memberLit == currLit:
              break
        dec callTop
        if callTop >= 0:
          let parentLit = callNode[callTop]
          if lowLink[currLit] < lowLink[parentLit]:
            lowLink[parentLit] = lowLink[currLit]
  true
```

`callNode` and `callEdge` simulate recursion safely even on chains of length 10,000. Popping each component checks `memberLit xor 1'i32` right away and returns `false` on the first contradiction. This pass visits every literal and edge at most once.

Constraint translation inside the per-case loop:

```nim
        if ruleKind == 0:
          if bobA == bobB:
            if roundA != roundB:
              addEdge(litA, litB)
              addEdge(litB, litA)
              addEdge(litA + 1'i32, litB + 1'i32)
              addEdge(litB + 1'i32, litA + 1'i32)
          elif nextItemTable[bobA] == bobB:
            addEdge(litA, litA + 1'i32)
            addEdge(litB + 1'i32, litB)
          else:
            addEdge(litA + 1'i32, litA)
            addEdge(litB, litB + 1'i32)
        else:
          if bobA == bobB:
            if roundA == roundB:
              possible = false
            else:
              addEdge(litA, litB + 1'i32)
              addEdge(litB, litA + 1'i32)
              addEdge(litA + 1'i32, litB)
              addEdge(litB + 1'i32, litA)
          elif nextItemTable[bobA] == bobB:
            addEdge(litA + 1'i32, litB + 1'i32)
            addEdge(litB, litA)
          else:
            addEdge(litA, litB)
            addEdge(litB + 1'i32, litA + 1'i32)
```

`nextItemTable` maps each item to the item that beats it. Equal `bobA` and `bobB` with `roundA == roundB` and `ruleKind == 1` sets `possible = false` immediately. Each rule takes constant time and inserts at most four flat array edges.

Buffered output writer:

```nim
proc appendCaseAnswer(caseIndex: int; possible: bool) {.inline.} =
  outputBuffer.add("Case #")
  outputBuffer.add($caseIndex)
  if possible:
    outputBuffer.add(": yes\n")
  else:
    outputBuffer.add(": no\n")
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

All answers accumulate in `outputBuffer` and flush in 256 KiB blocks or once at program exit. This avoids per-case write syscalls while keeping memory bounded.

## Complexity

The program runs in linear time and linear space per test case. The table below breaks down each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | O(input bytes) | O(input bytes) |
| Graph construction | O(N + M) | O(N + M) |
| Iterative Tarjan SCC | O(N + M) | O(N) |
| Output buffering | O(T) | O(min(output, 256 KiB)) |
| Total | O(input bytes + sum(N + M)) | O(input bytes + max(N + M)) |

Big O per test case is O(N + M) time and O(N + M) space, reusing one set of flat arrays across all T cases. Naive enumeration checks up to 2^N assignments per case, which fails far before N = 10,000.
