# JZPSTA — Stacks of Zippy (SPOJ)

<https://www.spoj.com/problems/JZPSTA/>

## Problem

A permutation of `1..n` waits in stack A, top first. Each element must pass through one buffer stack, B or C, and then enter stack D. D is read from the top at the end, so elements must enter D as `1, 2, ..., n`. Print the lexicographically smallest sequence of `2n` moves, or `0` when none works.

The four moves are `a`: A to B, `b`: B to D, `c`: A to C, `d`: C to D. Letters compare as `a < b < c < d`.

Input starts with the number of test cases. Each case gives `n`, then the `n` elements of A from top to bottom. Output is one line per case: the moves separated by spaces, or `0`.

| Item | Bound |
|---|---|
| Test cases | sum of all `n` at most 200000 |
| One case | `n` at most 100000 |
| Values | a permutation of `1..n` |
| Judge limit | 1 s, 1536 MB |

The sample input:

```
2
4
1 3 4 2
4
2 3 4 1
```

The sample output:

```
a b a c a b b d
0
```

## Idea

The only real choice is which buffer an element enters, and a choice is safe exactly when the rest stays solvable. Think of two piles of plates: a plate may rest only on a bigger plate, and plates must be served in order `1..n`.

The mechanism is a conflict graph. Two elements conflict when they can never share a buffer. An element `y` that arrives before `x` and is smaller than `x` conflicts with `x` when `x` is forced in before `y` leaves: both would need the same buffer. A valid run is exactly a two-coloring of that graph, one color per buffer. So the answer is the greedy order `a, b, c, d`, taking a move only when the coloring can still be extended.

Each case builds the graph once with a segment tree sweep, so one element costs `O(log n)`. The table lists the main terms:

| Term | Meaning |
|---|---|
| `suffixMin[j]` | smallest value at or after position `j` |
| conflict `(i, j)` | `perm[i] < perm[j]` and `suffixMin[j] <= perm[i]` |
| `compId` | connected component of the conflict graph |
| `compParity` | color difference to the component root |
| `baseColor` | chosen color of a component root |

Searching all move sequences is exponential, and even a plain greedy without the extension check gets stuck. The takeaway: "is this prefix safe" is a two-coloring question, and a segment tree answers it in logarithmic time.

## Why It Works

1. Both buffers are decreasing from bottom to top. If a smaller element sat below a larger one, the larger would leave first, and D would receive values out of order.
2. The smallest value not yet in D is always on top of its buffer. A pop never needs a search, only the buffer holding it.
3. Let `t(x)` be the phase where `x` must be pushed. Element `y`, pushed before `x` with `y < x`, conflicts with `x` exactly when `t(x) <= y`.
4. `t(x) <= y` means some value at most `y` still sits at or after `x` in A. That is `suffixMin[position(x)] <= y`.
5. A proper two-coloring of the conflict graph assigns buffers. Each component can be flipped, and any proper coloring extends to a full run, so a move is safe iff the coloring stays consistent.
6. Greedy with that safety test, in `a < b < c < d` order, is the lexicographically smallest answer.

Four input shapes have a closed form, which the reader can check by hand:

| Shape of A | Smallest sequence |
|---|---|
| `n, n-1, ..., 1` | `a^n b^n` |
| `1, 2, ..., n` | `(a b)^n` |
| `n..k+1, 1..k` | `a^(n-k) (a b)^k b^(n-k)` |
| `1..k, n..k+1` | `(a b)^k a^(n-k) b^(n-k)` |

For A = `1 3 4 2` the sample answer `a b a c a b b d` is a script trace of the two buffers:

| Step | Move | B after | C after |
|---|---|---|---|
| 1 | `a` | [1] | [] |
| 2 | `b` | [] | [] |
| 3 | `a` | [3] | [] |
| 4 | `c` | [3] | [4] |
| 5 | `a` | [3, 2] | [4] |
| 6 | `b` | [3] | [4] |
| 7 | `b` | [] | [4] |
| 8 | `d` | [] | [] |

Every push lands under a bigger top, and the pops leave 1, 2, 3, 4.

## Code

**Scanner.** One pass over the whole input, digits only.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

Every non-digit is a separator, so spaces, tabs, CRLF and blank lines all work.

**Disjoint set with parity.** `findRoot` flattens the path and compresses the color difference.

```nim
proc findRoot(x: int): int =
  if dsuParent[x] != x:
    let above = dsuParent[x]
    dsuParent[x] = findRoot(above)
    dsuParity[x] = dsuParity[x] xor dsuParity[above]
  dsuParent[x]
```

`unionPair` links two elements with a demanded color relation and returns false on an odd cycle.

**Range merge.** Every value in a value interval must sit in the opposite buffer from the new element.

```nim
proc rangeMerge(v, tl, tr, ql, qr, element: int): bool =
  if qr <= tl or tr <= ql:
    return true
  if ql <= tl and tr <= qr and segRep[v] != mixedMark:
    if segRep[v] != emptyMark:
      if not unionPair(segRep[v], element, segParity[v] xor 1):
        return false
      segRep[v] = element
      segParity[v] = 1
      segLazy[v] = true
    return true
  if tr - tl == 1:
    return true
  push(v)
  let tm = (tl + tr) div 2
  if not rangeMerge(2 * v, tl, tm, ql, qr, element):
    return false
  if not rangeMerge(2 * v + 1, tm, tr, ql, qr, element):
    return false
  pull(v)
  true
```

A node already merged into one class is handled in one step. Only mixed nodes recurse, and each merge collapses at least one class, so the total work is `O(n log n)`.

**Greedy moves.** Try `a`, then `b`, then `c`, then `d`, and take the first safe one.

```nim
  while ops.len < 2 * n:
    if pushedCount < n and (stackB.len == 0 or stackB[stackB.len - 1] > perm[pushedCount]) and tryPush(pushedCount, 0):
      doPush(pushedCount, 0)
      stackB.add perm[pushedCount]
      inc pushedCount
      ops.add 'a'
    elif stackB.len > 0 and stackB[stackB.len - 1] == nextNeeded:
      doPop(posOfValue[nextNeeded])
      discard stackB.pop()
      inc nextNeeded
      ops.add 'b'
    elif pushedCount < n and (stackC.len == 0 or stackC[stackC.len - 1] > perm[pushedCount]) and tryPush(pushedCount, 1):
      doPush(pushedCount, 1)
      stackC.add perm[pushedCount]
      inc pushedCount
      ops.add 'c'
    elif stackC.len > 0 and stackC[stackC.len - 1] == nextNeeded:
      doPop(posOfValue[nextNeeded])
      discard stackC.pop()
      inc nextNeeded
      ops.add 'd'
    else:
      emitAnswer(false)
      return
```

`tryPush` checks the component color, and `doPop` frees the component when its last fixed element leaves.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Conflict graph | `O(n log n)` | `O(n)` |
| Greedy moves | `O(n)` | `O(n)` |
| Output | `O(n)` | `O(n)` |

| Measure | Big O |
|---|---|
| Time | `O(sum of n log n)` |
| Space | `O(max n)` |

Trying every move sequence is exponential, which is why the extendability test matters.
