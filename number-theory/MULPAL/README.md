# MULPAL — Multiplicative Palindrome (SPOJ)

<https://www.spoj.com/problems/MULPAL/>

## Problem

You receive a sequence of $N$ integers ($1 \le N \le 10^6$), each in $[0, 2 \times 10^9]$.
Choose two disjoint contiguous palindromic subarrays $X$ and $Y$.
Print the maximum possible product $|X| \times |Y|$.

If $N < 2$, no two disjoint non-empty subarrays exist, so the answer is `0`.
Because $N$ reaches $10^6$, the maximum product reaches $500{,}000^2 = 2.5 \times 10^{11}$ and requires 64-bit integers.

## Idea

Two disjoint subarrays always lie on opposite sides of some split index $i$ between $0$ and $N - 2$.
One subarray stays inside the prefix $[0, i]$, and the other stays inside the suffix $[i + 1, N - 1]$.

To maximize the product for a fixed split $i$, pick the longest palindrome inside $[0, i]$ and the longest palindrome inside $[i + 1, N - 1]$.
Call those two lengths `bestEnd[i]` and `bestStart[i + 1]` after prefix and suffix maximization.
The answer equals the maximum of `bestEnd[i] * bestStart[i + 1]` over all $0 \le i < N - 1$.

Manacher's algorithm finds the maximal odd-length and even-length palindrome centered at every position in $O(N)$ time.
For each maximal palindrome $[l, r]$ of length $L$, we update `bestEnd[r]` and `bestStart[l]` with `max(..., L)`.
We then shrink lengths inward by 2 per step to cover every non-maximal palindrome ending at each index or starting at each index.

The table below summarizes the four linear passes after reading the input sequence.

| Pass | Direction | Formula | Meaning |
| :--- | :--- | :--- | :--- |
| Manacher odd and even | $0 \to N - 1$ | update `bestEnd[rightEnd]` and `bestStart[leftStart]` | Record maximal palindrome endpoints |
| Shrink endings | $N - 1 \to 1$ | `bestEnd[i - 1] = max(bestEnd[i - 1], bestEnd[i] - 2)` | Cover inner palindromes ending at `i - 1` |
| Shrink starts | $0 \to N - 2$ | `bestStart[i + 1] = max(bestStart[i + 1], bestStart[i] - 2)` | Cover inner palindromes starting at `i + 1` |
| Prefix and suffix max | both | `bestEnd[i]` prefix max, `bestStart[i]` suffix max | Best palindrome on each side of a split |

Each pass visits every array element once and writes only adjacent cells or palindrome endpoints.

## Why It Works

For soundness, stripping both outer elements from any palindrome of length $L \ge 3$ ending at $r$ yields a palindrome of length $L - 2$ ending at $r - 1$.
Induction over the downward pass guarantees every value written to `bestEnd[i]` corresponds to a real palindrome ending at $i$.

For completeness, take any longest palindrome $[l, r]$ ending at $r$, with length $L$.
Expand it outward symmetrically until it reaches the maximal palindrome $[l - k, r + k]$ of length $L + 2k$ for some $k \ge 0$.
Manacher records at least $L + 2k$ at `bestEnd[r + k]`.
The downward shrink subtracts $2$ at each of the $k$ steps back to $r$, so `bestEnd[r]` ends up at least $(L + 2k) - 2k = L$.

Because subtracting $2$ preserves parity, odd and even palindromes propagate cleanly without creating invalid lengths.
Symmetric reasoning proves `bestStart[i]` equals the exact maximum length of a palindrome starting at $i$.
Taking the prefix maximum of `bestEnd` and suffix maximum of `bestStart` then evaluates every valid disjoint pair at its rightmost left-subarray boundary.

## Code

The Nim implementation uses chunked byte I/O, reuses a single radius array for odd and even Manacher passes, and accumulates the final product in `int64`.

```nim
  var leftBound = 0
  var rightBound = -1
  for i in 0 ..< count:
    var radius = 1
    if i <= rightBound:
      let mirrorRadius = int(radii[leftBound + rightBound - i])
      let limitRadius = rightBound - i + 1
      radius = if mirrorRadius < limitRadius: mirrorRadius else: limitRadius
    while i - radius >= 0 and i + radius < count and values[i - radius] == values[i + radius]:
      inc radius
    radii[i] = int32(radius)
    if i + radius - 1 > rightBound:
      leftBound = i - radius + 1
      rightBound = i + radius - 1
    let rightEnd = i + radius - 1
    let leftStart = i - radius + 1
    let palLen = int32(radius + radius - 1)
    if palLen > bestEnd[rightEnd]:
      bestEnd[rightEnd] = palLen
    if palLen > bestStart[leftStart]:
      bestStart[leftStart] = palLen
```

The even Manacher pass mirrors across adjacent positions and records every non-empty even palindrome.

```nim
  leftBound = 0
  rightBound = -1
  for i in 0 ..< count:
    var radius = 0
    if i <= rightBound:
      let mirrorRadius = int(radii[leftBound + rightBound - i + 1])
      let limitRadius = rightBound - i + 1
      radius = if mirrorRadius < limitRadius: mirrorRadius else: limitRadius
    while i - radius - 1 >= 0 and i + radius < count and values[i - radius - 1] == values[i + radius]:
      inc radius
    radii[i] = int32(radius)
    if i + radius - 1 > rightBound:
      leftBound = i - radius
      rightBound = i + radius - 1
    if radius > 0:
      let rightEnd = i + radius - 1
      let leftStart = i - radius
      let palLen = int32(radius + radius)
      if palLen > bestEnd[rightEnd]:
        bestEnd[rightEnd] = palLen
      if palLen > bestStart[leftStart]:
        bestStart[leftStart] = palLen
```

After both Manacher passes finish, four linear sweeps shrink lengths inward, build prefix and suffix maxima, and find the best split product.

```nim
  for i in countdown(count - 1, 1):
    let shrunken = bestEnd[i] - 2
    if shrunken > bestEnd[i - 1]:
      bestEnd[i - 1] = shrunken

  for i in 0 ..< count - 1:
    let shrunken = bestStart[i] - 2
    if shrunken > bestStart[i + 1]:
      bestStart[i + 1] = shrunken

  for i in 1 ..< count:
    if bestEnd[i - 1] > bestEnd[i]:
      bestEnd[i] = bestEnd[i - 1]

  for i in countdown(count - 2, 0):
    if bestStart[i + 1] > bestStart[i]:
      bestStart[i] = bestStart[i + 1]

  var bestProduct: int64 = 0
  for i in 0 ..< count - 1:
    let candidate = int64(bestEnd[i]) * int64(bestStart[i + 1])
    if candidate > bestProduct:
      bestProduct = candidate
```

## Complexity

Each Manacher pass advances `rightBound` monotonically from $-1$ to $N - 1$, so the total number of element comparisons stays $O(N)$.
The four propagation and split sweeps each scan the sequence once in $O(N)$ time.

The program stores four `int32` sequences of length $N$ (`values`, `radii`, `bestEnd`, `bestStart`), using $16N$ bytes of array memory plus two 256 KiB I/O buffers.
Overall complexity is $O(N)$ time and $O(N)$ space.
