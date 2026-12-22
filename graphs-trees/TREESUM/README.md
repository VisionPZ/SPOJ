# TREESUM — Tree Sum (SPOJ)

<https://www.spoj.com/problems/TREESUM/>

## Problem

An undirected tree gets a level for every node once a root is chosen. The root has level 1, and every other node has one more than its parent. For each node as the root, report the sum of level^K over all nodes, modulo 1000000007.

The input starts with the number of test cases T. Each case gives N and K, then N-1 lines with the two endpoints of an edge, labeled 0 to N-1. A blank line may follow each case. For every case, print N lines: the answer for root 0, root 1, up to root N-1. Print a blank line after each case.

| Item | Bound |
|---|---|
| Test cases T | 1 ≤ T ≤ 10 |
| Nodes N | 1 ≤ N ≤ 20000 |
| Exponent K | 1 ≤ K ≤ 200 |
| Node labels | 0 ≤ ai, bi < N |
| Time limit | 1.570 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

The product N·K drives the design, because every root needs its own answer.

Sample input:

```
2
3 2
0 1
1 2

3 3
0 1
0 2
```

Sample output:

```
14
9
14

17
36
36
```

## Idea

Move the root across one edge and every distance shifts by one. Nodes on the far side get closer; all other nodes get farther. Think of moving a post office one street over; houses behind it lose a block and the rest gain one.

This is a rerooting DP. For each node, store the binomial moments B_t = sum over nodes of C(distance, t), where C is the choose function. Pascal's rule C(d+1, t) = C(d, t) + C(d, t-1) makes a one-step shift cost O(K) per edge. A first pass builds moments for each subtree, and a second pass reroots them onto every node, so one case costs O(N·K). Re-running a breadth-first search from every root costs O(N²) per case, which is far past the limit at N = 20000.

The trick is cheap because a shift is one addition of neighboring entries in this basis, not a full polynomial expansion. That gives the whole solution its O(N·K) shape.

## Why It Works

1. A node's level is its distance from the root plus one, so summing (d+1)^K is enough.
2. Down[u]_t = sum of C(dist(u, x), t) over x in the subtree of u. A child c contributes C(dist(c, x)+1, t), which equals Down[c]_t + Down[c]_{t-1}.
3. The up pass removes the child's contribution from the parent's full moments, then shifts the rest toward the child.
4. The falling-factorial identity (d+1)^K = sum of S(K,t)·t!·C(d+1, t) turns moments into the answer, with S the Stirling numbers of the second kind.
5. C(d+1, t) = C(d, t) + C(d, t-1), so the answer is sum of c_t·(B_t + B_{t-1}) with c_t = S(K,t)·t!.

| Term | Meaning |
|---|---|
| `dist(root, x)` | number of edges between the root and node x |
| `B_t` | sum over all nodes of C(distance, t) |
| `S(K, t)` | Stirling number of the second kind |
| `c_t` | S(K, t) · t!, the weight of moment t |
| `Down[u]` | moments inside the subtree of u, measured from u |
| `Full[u]` | moments of the whole tree, measured from u |

A shift is one addition of neighboring entries, so every edge costs O(K).

Script-traced worked example:

```
path 0 - 1 - 2, K = 2
coefficients c_t = S(K,t) * t!: [1, 2]
root 0: distances [0, 1, 2] -> B = [3, 3, 1]
  c1*(B1+B0) = 1*(3+3) = 6
  c2*(B2+B1) = 2*(1+3) = 8
  total = 14
root 1: distances [1, 0, 1] -> B = [3, 2, 0]
  c1*(B1+B0) = 1*(2+3) = 5
  c2*(B2+B1) = 2*(0+2) = 4
  total = 9
root 2: distances [2, 1, 0] -> B = [3, 3, 1]
  c1*(B1+B0) = 1*(3+3) = 6
  c2*(B2+B1) = 2*(1+3) = 8
  total = 14
```

The three totals 14, 9, 14 are the first three sample answers.

## Code

**Bulk input and the hand scanner.** Read stdin once, then parse integers by index.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value
```

The loop reads every line into one buffer, and the scanner skips any non-digit byte, so blank lines and tabs are harmless.

**Traversal order.** A queue records each node once with its parent.

```nim
  var parent = newSeq[int](nodeCount)
  for nodeIndex in 0..<nodeCount:
    parent[nodeIndex] = -2
  var order = newSeq[int](nodeCount)
  parent[0] = -1
  order[0] = 0
  var orderLength = 1
  var headPos = 0
  while headPos < orderLength:
    let current = order[headPos]
    inc headPos
    for neighborIndex in offset[current]..<offset[current + 1]:
      let neighbor = neighbors[neighborIndex]
      if parent[neighbor] == -2:
        parent[neighbor] = current
        order[orderLength] = neighbor
        inc orderLength
```

Reverse order processes children before parents, and forward order processes parents before children.

**Down pass.** Subtree moments in the binomial basis.

```nim
  var down = newSeq[int64](nodeCount * width)
  var reversePos = orderLength - 1
  while reversePos >= 0:
    let current = order[reversePos]
    let currentBase = current * width
    down[currentBase] = 1
    for neighborIndex in offset[current]..<offset[current + 1]:
      let child = neighbors[neighborIndex]
      if parent[child] == current:
        let childBase = child * width
        var previousChild: int64 = 0
        for term in 0..power:
          let childValue = down[childBase + term]
          down[currentBase + term] =
            (down[currentBase + term] + childValue + previousChild) mod modulus
          previousChild = childValue
    dec reversePos
```

The inner loop applies C(d+1, t) = C(d, t) + C(d, t-1), so a child costs O(K).

**Up pass.** Reroot the moments from parent to child.

```nim
  for orderPos in 0..<orderLength:
    let current = order[orderPos]
    let currentBase = current * width
    for neighborIndex in offset[current]..<offset[current + 1]:
      let child = neighbors[neighborIndex]
      if parent[child] != current:
        continue
      let childBase = child * width
      var previousDown: int64 = 0
      var previousOutside: int64 = 0
      for term in 0..power:
        let childValue = down[childBase + term]
        let insideValue = (childValue + previousDown) mod modulus
        var outsideValue = (full[currentBase + term] - insideValue) mod modulus
        if outsideValue < 0:
          outsideValue = outsideValue + modulus
        full[childBase + term] =
          (childValue + outsideValue + previousOutside) mod modulus
        previousDown = childValue
        previousOutside = outsideValue
```

`insideValue` is the child's subtree seen from the parent; subtracting it leaves the outside, which is then shifted toward the child.

**Moments to answer.** Stirling weights for the given K.

```nim
  var stirlingRow = newSeq[int64](width)
  stirlingRow[0] = 1
  for step in 1..power:
    var term = step
    while term >= 1:
      stirlingRow[term] =
        (stirlingRow[term - 1] + int64(term) * stirlingRow[term]) mod modulus
      dec term
    stirlingRow[0] = 0

  var coefficient = newSeq[int64](width)
  var factorial: int64 = 1
  for term in 0..power:
    if term > 0:
      factorial = (factorial * int64(term)) mod modulus
    coefficient[term] = (stirlingRow[term] * factorial) mod modulus
```

The row is built in place with S(i, t) = S(i-1, t-1) + t·S(i-1, t).

**Final sum per root.** Combine each moment pair with its weight.

```nim
  for nodeIndex in 0..<nodeCount:
    let nodeBase = nodeIndex * width
    var total: int64 = 0
    var previous: int64 = 0
    for term in 0..power:
      let momentValue = full[nodeBase + term]
      let combined = (momentValue + previous) mod modulus
      total = (total + coefficient[term] * combined) mod modulus
      previous = momentValue
    appendValue(total)
```

The product `coefficient[term] * combined` is exactly c_t·(B_t + B_{t-1}).

## Complexity

Per test case, with N nodes and exponent K:

| Phase | Time | Space |
|---|---|---|
| Input read | O(input bytes) | input buffer |
| Build adjacency | O(N) | O(N) |
| Traversal | O(N) | O(N) |
| Down pass | O(N·K) | O(N·K) |
| Up pass | O(N·K) | O(N·K) |
| Answers | O(N·K) | output buffer |

| Measure | Big O |
|---|---|
| Time | O(N·K) per test case |
| Space | O(N·K) |

A search from every root is O(N²) per case and dies at N = 20000; rerooting pays O(K) per edge instead.
