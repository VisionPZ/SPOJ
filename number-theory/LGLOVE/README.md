# LGLOVE — LCM GCD Love (SPOJ)

<https://www.spoj.com/problems/LGLOVE/>

## Problem

An array A holds n integers. Each position i becomes B[i] = LCM(1, 2, ..., A[i]), and B[i] is 0 when A[i] is 0. Three operations follow: add a step to a slice of A, take the LCM of a slice of B, or take the GCD of a slice of B. Every LCM or GCD answer is printed modulo 1000000007.

Input starts with n and m. The next line holds the n starting values. Each of the m query lines is one of `0 i j p` (add p to A[i..j]), `1 i j` (LCM of B[i..j]) or `2 i j` (GCD of B[i..j]). Output one line for each query of type 1 or 2.

The bounds from the statement:

| Item | Bound |
|---|---|
| Array length n | 1 <= n <= 100000 |
| Queries m | 1 <= m <= 35000 |
| Values A[i] | 0 <= A[i] <= 300000 after every update |
| Update step p | -300000 <= p <= 300000 |
| Answer | modulo 1000000007 |
| Judge limit | 108 ms time, 1536 MB memory |

The value bound caps the LCM table, and the array length caps the segment tree.

The sample case:

```
5 5
4 1 3 6 2
1 2 4
2 1 3
0 0 3 2
1 1 2
2 2 4
```

```
60
1
60
2
```

The sample uses only positive A values, so it cannot show how zeros combine. The judge evaluates an LCM query as L(window max) and a GCD query as L(window min), with L(0) = 0. That is the convention accepted solutions use, and a comment on the problem page confirms that GCD(1,0,6,60) must print 0. A window holding both a zero and a positive therefore prints 0 for GCD but L(largest) for LCM.

## Idea

Every B value is a rung on one shared ladder of prime powers, so the LCM of a window is the tallest rung and the GCD is the shortest. A segment tree over A with a lazy add keeps the window minimum and the maximum in O(log n) per operation. The naive way rebuilds B and folds the whole window for each query, which costs O(n) per query and times out at n = 100000. The key trick is that no B value is ever needed: min and max of A answer both query types.

## Why It Works

1. L(k) = LCM(1..k) is monotone, and L(a) divides L(b) whenever a <= b. Each L(k) is a prefix of the same prime-power product.
2. LCM(L(a), L(b)) = L(max(a, b)), because the taller value already contains every prime power of the shorter one.
3. GCD(L(a), L(b)) = L(min(a, b)), by the same containment argument in the other direction.
4. B[i] = 0 exactly when A[i] = 0, and L(0) = 0. The judge evaluates an LCM query as L(window max) and a GCD query as L(window min), so a zero forces the GCD to 0 while the LCM still follows the largest value.
5. So no second-smallest value is needed: one segment tree storing min and max answers both query types.
6. A lazy add shifts every stored value of a covered node by the same amount, so min and max move together.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `lcmTable` | L(k) modulo 1000000007 for each k up to 300000 |
| window min | smallest A in the queried slice |
| window max | largest A in the queried slice |
| `summary` | the pair (min, max) returned by one query |

A script-traced worked example:

```
A        = [0, 3, 6, 2]
B        = [0, 6, 60, 2]
1 0 3 -> LCM of B[0..3] -> L(max A) = L(6) = 60
2 0 3 -> GCD of B[0..3] -> L(min A) = L(0) = 0
0 0 0 4 -> A becomes [4, 3, 6, 2]
2 0 1 -> GCD of B[0..1] = 6 = L(min(4,3)) = L(3)
1 1 2 -> LCM of B[1..2] = 60 = L(max(3,6)) = L(6)
```

The trace shows both reductions: GCD follows the window min and LCM follows the window max.

## Code

**Hand scanner over the whole input buffer.** It reads one integer at a time and keeps the position in `scanPos`.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'-', '0'..'9'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  sign * value
```

The sign branch is needed because the update step p can be negative. The scanner allocates nothing per token, unlike a split of the buffer.

**LCM table.** L(k) grows by p exactly when k is a power of the prime p.

```nim
var lcmTable = newSeq[int](valueLimit + 1)
lcmTable[1] = 1
for value in 2..valueLimit:
  var entry = lcmTable[value - 1]
  let basePrime = smallestPrime[value]
  var remainder = value
  while remainder mod basePrime == 0:
    remainder = remainder div basePrime
  if remainder == 1:
    entry = (entry * basePrime) mod answerModulus
  lcmTable[value] = entry
```

The loop strips the smallest prime from `value`. When nothing is left, `value` is a prime power and the entry takes one factor of `basePrime`.

**Node merge.** The parent keeps the smallest and the largest value of its children.

```nim
proc pull(node: int) =
  let left = node * 2
  let right = node * 2 + 1
  treeMax[node] = max(treeMax[left], treeMax[right])
  treeMin[node] = min(treeMin[left], treeMin[right])
```

The minimum and maximum are exact under every lazy add.

**Answer selection.** The query summary decides the printed value.

```nim
    if kind == 1:
      appendAnswer(lcmTable[summary[1]])
    else:
      appendAnswer(lcmTable[summary[0]])
```

The LCM takes the table entry of the window maximum and the GCD takes the entry of the window minimum. Because `lcmTable[0]` is 0, an all-zero window prints 0 for both query types.

## Complexity

The LCM table is built once, and each query touches one root-to-leaf path in the tree.

| Phase | Time | Space |
|---|---|---|
| Prime sieve up to 300000 | O(V log log V) | O(V) |
| LCM table | O(V log V) | O(V) |
| Tree build | O(n) | O(n) |
| Each update or query | O(log n) | O(log n) |
| Output | O(m) | one flush block |

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O((n + m) log n + V log log V) |
| Space | O(n + V) |

Here V is 300000. The naive form rebuilds B and scans the window per query, which is O(n) per query and O(n m) overall; the segment tree turns each query into a logarithmic walk.
