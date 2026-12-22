# NSUBSTR2 — Substrings II (SPOJ)

Problem statement: https://www.spoj.com/problems/NSUBSTR2/

## Problem

You start with a lowercase string `T` and answer `Q` online queries in order.
Each query gives a pattern `S_i`, asks how many times `S_i` appears in `T` (overlaps count), and then appends one computed letter to `T`.

Input contains `T` on the first line and integers `Q`, `A`, and `B` on the next line.
The next `Q` lines each hold one lowercase query string `S_i`.

After answering query `i` with `ans`, append one letter to the end of `T`.
Its 1-based alphabet index is `((A * ans + B) mod 26 + 1)`, where `a` is `1` and `z` is `26`.

Output `Q` lines, with the occurrence count for `S_i` on line `i`.

This table lists the stated limits for the problem.

| Item | Limit |
| :--- | :--- |
| Initial text length | at most 40,000 lowercase letters |
| Query count `Q` | `1 <= Q <= 40,000` |
| Parameters `A`, `B` | `0 <= A <= 27`, `0 <= B <= 26` |
| Total input size | at most 600 KB |
| Time limit | 1,000 ms |
| Memory limit | 1,536 MB |
| Source size cap | 44,444 bytes |

Even after 40,000 appends, `T` holds at most 80,000 characters.

Sample input:

```text
aaaaa
2 0 0
a
aa
```

Sample output:

```text
5
5
```

## Idea

Think of a suffix automaton as a live index of every substring, backed by a family tree of shared endings.
Each new letter creates one new ending and adds `1` to every ancestor along the path back to the root.
A Link-Cut Tree (a dynamic forest of splayed paths) applies that path addition and answers any node count in amortized `O(log |T|)` time.

Rescanning `T` for every query costs `O(|T| * Q)`, which times out when both reach 40,000.
Keeping live counts on the suffix link tree avoids both rescanning `T` and rebuilding the tree.

## Why It Works

1. Every substring `S` maps to one unique state in the suffix automaton by walking its letters from `rootState`.
2. A state's occurrence count equals the number of text prefixes whose suffix-link path visits that state.
3. Appending one letter adds one new state `currentState` with initial `nodeValue` `1` and adds `1` to every ancestor of `suffixLink[currentState]`.
4. Splitting an edge with `cloneState` copies `targetState`'s transitions and count because `cloneState` inherits the exact same end-position subtree.
5. Inserting `cloneState` directly between `leftChild[targetState]` and `targetState` preserves every ancestor's count without touching any node above `cloneState`.
6. Lazy tags sit only on splay roots representing a full root-to-node path, so `splayTree(matchState)` flushes every tag affecting `matchState`.
7. The append index `((A * ans + B) mod 26)` stays in `0..25` and uses 64-bit math to avoid overflow.

This table names each term in the state update and query rules.

| Term | Meaning |
| :--- | :--- |
| `nextTransition` | Flat 26-way transition table indexed by `state * 26 + letter` |
| `maxLength[u]` | Length of the longest substring belonging to state `u` |
| `suffixLink[u]` | Parent of state `u` in the suffix-link tree |
| `nodeValue[u]` | Current occurrence count of state `u` after its own `lazyAdd` |
| `lazyAdd[u]` | Pending count addition for strict splay descendants of `u` |
| `leftChild[u]`, `rightChild[u]` | Solid-path splay children ordered by tree depth |
| `splayParent[u]` | Splay parent inside a path, or tree parent across a dashed edge |

Every table array is 1-indexed so `0` cleanly represents a missing state or null link.

Here is a worked example for `T = "ababa"`, `A = 1`, `B = 0`, and four queries.

| Step | Current `T` (length) | Query | Match positions | `ans` | Next letter formula | Appended |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `ababa` (5) | `ab` | 0, 2 | 2 | `(1 * 2 + 0) mod 26 = 2` | `c` |
| 2 | `ababac` (6) | `aba` | 0, 2 | 2 | `(1 * 2 + 0) mod 26 = 2` | `c` |
| 3 | `ababacc` (7) | `baba` | 1 | 1 | `(1 * 1 + 0) mod 26 = 1` | `b` |
| 4 | `ababaccb` (8) | `babac` | 1 | 1 | `(1 * 1 + 0) mod 26 = 1` | `b` |

Notice how step 4 finds `babac` once even though `c` was added dynamically in step 1.

## Code

The program is one single Nim file built for fast bulk input, flat arrays, and buffered output.

**Lazy push and splay rotation** propagate pending path counts down before changing tree links.

```nim
proc pushLazy(node: int32) {.inline.} =
  let delta = lazyAdd[node]
  if delta != 0:
    let leftNode = leftChild[node]
    if leftNode != 0:
      nodeValue[leftNode] += delta
      lazyAdd[leftNode] += delta
    let rightNode = rightChild[node]
    if rightNode != 0:
      nodeValue[rightNode] += delta
      lazyAdd[rightNode] += delta
    lazyAdd[node] = 0

proc rotateNode(node: int32) {.inline.} =
  let parentNode = splayParent[node]
  let grandNode = splayParent[parentNode]
  let isRightChild = rightChild[parentNode] == node
  let movedChild = (if isRightChild: leftChild[node] else: rightChild[node])
  if not isSplayRoot(parentNode):
    if leftChild[grandNode] == parentNode:
      leftChild[grandNode] = node
    else:
      rightChild[grandNode] = node
  splayParent[node] = grandNode
  if isRightChild:
    leftChild[node] = parentNode
    rightChild[parentNode] = movedChild
  else:
    rightChild[node] = parentNode
    leftChild[parentNode] = movedChild
  if movedChild != 0:
    splayParent[movedChild] = parentNode
  splayParent[parentNode] = node
```

Checking `isSplayRoot(parentNode)` keeps dashed path-parent links intact when `parentNode` sits at a splay root.
Each push and rotation runs in `O(1)` time.

**Iterative splay and access** flush lazy tags along the path from the splay root without recursion.

```nim
proc splayTree(node: int32) =
  var stackTop = 0
  var walkNode = node
  splayStack[stackTop] = walkNode
  inc stackTop
  while not isSplayRoot(walkNode):
    walkNode = splayParent[walkNode]
    splayStack[stackTop] = walkNode
    inc stackTop
  while stackTop > 0:
    dec stackTop
    pushLazy(splayStack[stackTop])
  while not isSplayRoot(node):
    let parentNode = splayParent[node]
    if not isSplayRoot(parentNode):
      let grandNode = splayParent[parentNode]
      if (leftChild[grandNode] == parentNode) == (leftChild[parentNode] == node):
        rotateNode(parentNode)
      else:
        rotateNode(node)
    rotateNode(node)

proc accessTree(node: int32) =
  var lastBranch: int32 = 0
  var walkNode = node
  while walkNode != 0:
    splayTree(walkNode)
    rightChild[walkNode] = lastBranch
    lastBranch = walkNode
    walkNode = splayParent[walkNode]
  splayTree(node)
```

Using `splayStack` avoids stack overflow even on an 80,000-node suffix-link chain.
Each `accessTree` call runs in amortized `O(log |T|)` time.

**Online automaton extension** adds one character, splices any clone state into the tree, and increments ancestor counts.

```nim
      accessTree(targetState)
      let oldLeft = leftChild[targetState]
      leftChild[cloneState] = oldLeft
      if oldLeft != 0:
        splayParent[oldLeft] = cloneState
      leftChild[targetState] = cloneState
      splayParent[cloneState] = targetState
      nodeValue[cloneState] = nodeValue[targetState]
```

Splicing `cloneState` right after `accessTree(targetState)` puts it between `oldLeft` (all strict ancestors) and `targetState`.
Because `accessTree` already flushed `targetState`, `nodeValue[targetState]` is exact and `lazyAdd[targetState]` is `0`.

```nim
  nodeValue[currentState] = 1
  let parentLink = suffixLink[currentState]
  accessTree(parentLink)
  nodeValue[parentLink] += 1
  lazyAdd[parentLink] += 1
  splayParent[currentState] = parentLink
  lastState = currentState
```

Calling `accessTree(parentLink)` exposes the full path from `rootState` to `parentLink` as one splay tree.
Adding `1` to `nodeValue[parentLink]` and `lazyAdd[parentLink]` updates every ancestor in `O(1)` after the access.

**Query loop and buffered I/O** scan each pattern directly from `inputData` and flush outputs in 256 KiB blocks.

```nim
for queryIndex in 0 ..< queryCount:
  skipWhitespace(inputData, scanPos)
  var matchState = rootState
  while scanPos < inputLen:
    let charCode = int(inputData[scanPos])
    if charCode < lowerACode or charCode > lowerZCode:
      break
    if matchState != 0:
      matchState = nextTransition[int(matchState) * alphabetSize + (charCode - lowerACode)]
    inc scanPos
  var matchCount: int32 = 0
  if matchState != 0:
    splayTree(matchState)
    matchCount = nodeValue[matchState]
  outputBuffer.add $matchCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if queryIndex + 1 < queryCount:
    let nextLetter = int((multiplierA * int64(matchCount) + offsetB) mod alphabetSize)
    extendAutomaton(nextLetter)
```

Keeping the `scanPos` loop running even when `matchState` hits `0` skips the rest of any missing pattern cleanly.
Skipping the append after the last query avoids one extra unused state update.

## Complexity

Let `L = |T_0| + Q` be the final length of `T` (at most 80,000) and `S` be the total length of all query strings.
Let `alpha = 26` be the alphabet size.

This table breaks down the time and space cost for each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read | `O(L + S)` | `O(L + S)` |
| Automaton tables (`maxStates = 160,005`) | `O(L * alpha)` | `O(L * alpha)` |
| Initial `T_0` and `Q` appends | `O(L log L)` amortized | `O(L)` |
| `Q` pattern queries | `O(S + Q log L)` amortized | `O(1)` extra |
| Buffered output | `O(Q)` | `O(256 KiB)` |
| **Total** | **`O(S + L log L + L * alpha)`** | **`O(L * alpha + S)`** |

Naive scanning costs `O(L * Q + S)` time in the worst case and fails the 1-second limit.
Maintaining live counts in the Link-Cut Tree keeps both time and memory far inside the judge bounds.
