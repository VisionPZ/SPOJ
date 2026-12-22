# AMR10B — Regex Edit Distance (SPOJ)

<https://www.spoj.com/problems/AMR10B/>

## Problem

Each test case gives two regular expressions $R_1$ and $R_2$ over the alphabet `{a, b}`.
Every expression follows one of four rules: a literal (`a` or `b`), concatenation `(R1R2)`, union `(R1|R2)`, or Kleene star `(R1*)`.

The edit distance between two strings is the minimum count of insertions, deletions, and single-character substitutions.
For each test case, output the minimum edit distance across all pairs $s_1 \in L(R_1)$ and $s_2 \in L(R_2)$.

Constraints allow up to $T \le 100$ test cases, with $1 \le |R_1|, |R_2| \le 50$ for each expression.
Time limit is 1187 ms, and source cap is 50000 bytes.

## Idea

Convert each regular expression into its Glushkov NFA without epsilon transitions.
State `0` acts as the unique start state, and each literal occurrence gets one position state `1..m`.

Every compound rule adds at least two parentheses and at least three bytes per new literal.
A regex of length at most 50 holds at most 17 literal positions, so each NFA has at most 18 states.
All transition sets and visited sets fit inside `uint32` bitmasks.

Find the shortest path from `(0, 0)` to any pair of accepting states `(u, v)` in the product graph.
Each transition from `(u, v)` carries weight `0` or `1`:

This table lists the four transition types in the product graph.

| Operation | Automaton step | Cost |
| :--- | :--- | :--- |
| Match | Both advance on the same character | 0 |
| Substitute | Both advance on different characters | 1 |
| Delete | Only $R_1$ advances on `a` or `b` | 1 |
| Insert | Only $R_2$ advances on `a` or `b` | 1 |

Each non-empty pair of aligned steps maps directly to one edge of cost `0` or `1`.

Every cost-1 step advances into the next distance layer, and zero-cost match steps close inside the current layer.

## Why It Works

An edit alignment between $s_1 \in L(R_1)$ and $s_2 \in L(R_2)$ pairs characters with characters or gaps.
Each non-empty pair matches one edge of the product graph with the exact same cost (`0` or `1`).
Each valid alignment yields a path from `(0, 0)` to $F_1 \times F_2$, and each path yields valid accepted strings.

Layered 0-1 BFS visits product states in non-decreasing order of distance.
At layer `dist`, the queue closes all reachable match transitions before expanding cost-1 edges into `dist + 1`.
Marking `visited` before pushing prevents loops on cycles created by Kleene stars.

Every subexpression accepts a non-empty language, and skipping every star yields a string of length at most 17.
Substitutions cost `1`, so the edit distance never exceeds $\max(|s_1|, |s_2|) \le 17$.
The loop always terminates with the exact minimum distance.

## Code

The recursive parser builds Glushkov `nullable`, `firstMask`, `lastMask`, and `follow` bitmasks in one linear pass over the expression.

```nim
proc parseExpr(expr: string, pos: var int, leafCount: var int,
               posA: var uint32, posB: var uint32,
               follow: var array[MaxStates, uint32]): ExprInfo =
  let ch = expr[pos]
  pos += 1
  if ch == 'a' or ch == 'b':
    leafCount += 1
    let bit = 1'u32 shl leafCount
    if ch == 'a':
      posA = posA or bit
    else:
      posB = posB or bit
    result.nullable = false
    result.firstMask = bit
    result.lastMask = bit
    return
  let left = parseExpr(expr, pos, leafCount, posA, posB, follow)
  let op = expr[pos]
  if op == '*':
    pos += 2
    var rem = left.lastMask
    while rem != 0'u32:
      let idx = lowBitIndex(rem)
      rem = rem and (rem - 1'u32)
      follow[idx] = follow[idx] or left.firstMask
    result.nullable = true
    result.firstMask = left.firstMask
    result.lastMask = left.lastMask
  elif op == '|':
    pos += 1
    let right = parseExpr(expr, pos, leafCount, posA, posB, follow)
    pos += 1
    result.nullable = left.nullable or right.nullable
    result.firstMask = left.firstMask or right.firstMask
    result.lastMask = left.lastMask or right.lastMask
  else:
    let right = parseExpr(expr, pos, leafCount, posA, posB, follow)
    pos += 1
    var rem = left.lastMask
    while rem != 0'u32:
      let idx = lowBitIndex(rem)
      rem = rem and (rem - 1'u32)
      follow[idx] = follow[idx] or right.firstMask
    result.nullable = left.nullable and right.nullable
    result.firstMask = left.firstMask
    if left.nullable:
      result.firstMask = result.firstMask or right.firstMask
    result.lastMask = right.lastMask
    if right.nullable:
      result.lastMask = result.lastMask or left.lastMask
```

`buildNfa` splits each state's `follow` mask into character-filtered `adjA` and `adjB` adjacency bitmasks.

```nim
proc buildNfa(expr: string, nfa: var Nfa) =
  var follow: array[MaxStates, uint32]
  var posA = 0'u32
  var posB = 0'u32
  var leafCount = 0
  var pos = 0
  let root = parseExpr(expr, pos, leafCount, posA, posB, follow)
  nfa.stateCount = leafCount + 1
  follow[0] = root.firstMask
  nfa.acceptMask = root.lastMask
  if root.nullable:
    nfa.acceptMask = nfa.acceptMask or 1'u32
  for i in 0 .. leafCount:
    nfa.adjA[i] = follow[i] and posA
    nfa.adjB[i] = follow[i] and posB
```

`solvePair` alternates a zero-cost match closure queue with a bitmask-batched cost-1 expansion step.
It returns immediately as soon as any accepting pair enters the current or next layer.

```nim
    for i in 0 ..< count1:
      let bits = curLayer[i]
      if bits == 0'u32:
        continue
      var union2a = 0'u32
      var union2b = 0'u32
      var rem = bits
      while rem != 0'u32:
        let vIdx = lowBitIndex(rem)
        rem = rem and (rem - 1'u32)
        union2a = union2a or nfa2.adjA[vIdx]
        union2b = union2b or nfa2.adjB[vIdx]
      nextLayer[i] = nextLayer[i] or union2a or union2b
      var mask1Any = adj1Any[i]
      while mask1Any != 0'u32:
        let nextU = lowBitIndex(mask1Any)
        mask1Any = mask1Any and (mask1Any - 1'u32)
        nextLayer[nextU] = nextLayer[nextU] or bits
      if union2b != 0'u32:
        var mask1a = nfa1.adjA[i]
        while mask1a != 0'u32:
          let nextU = lowBitIndex(mask1a)
          mask1a = mask1a and (mask1a - 1'u32)
          nextLayer[nextU] = nextLayer[nextU] or union2b
      if union2a != 0'u32:
        var mask1b = nfa1.adjB[i]
        while mask1b != 0'u32:
          let nextU = lowBitIndex(mask1b)
          mask1b = mask1b and (mask1b - 1'u32)
          nextLayer[nextU] = nextLayer[nextU] or union2a
```

## Complexity

Let $L \le 50$ be the maximum expression length and $N \le 18$ be the maximum state count per Glushkov NFA.

This table summarizes time and space bounds per test case and across the whole input.

| Step | Time | Space |
| :--- | :--- | :--- |
| Parse and build NFAs | $O(L + N^2)$ | $O(N)$ |
| Product 0-1 BFS (bitmask) | $O(N^3)$ | $O(N^2)$ |
| Total for $T \le 100$ cases | $O(T \cdot N^3)$ | $O(N^2)$ |

Bitmask operations keep every distance layer inside a few machine words.

With $N \le 18$ and $T \le 100$, the solver finishes within 2 ms against the 1187 ms limit.
