# ITRIX_D — Board-Queries (SPOJ)

Problem URL: https://www.spoj.com/problems/ITRIX_D/

## Problem

You receive two $N \times N$ integer arrays $X$ and $Y$ with $N \le 500$ and $0 \le X_{i,j}, Y_{i,j} \le 10^6$. Arrays use $1$-based indexing from $(1,1)$ to $(N,N)$.

Next come $Q \le 10^5$ rectangle queries. Type $0$ swaps the subrectangle $[x_1,x_2] \times [y_1,y_2]$ between $X$ and $Y$. Types $1$ and $2$ print that subrectangle sum in $X$ or $Y$.

## Idea

Every cell keeps its sum $S_{i,j} = X_{i,j} + Y_{i,j}$ unchanged across swaps. Store $S$ in a static $2$D prefix-sum table to answer rectangle totals in $O(1)$.

Define $D_{i,j} = X_{i,j} - Y_{i,j}$. Swapping a cell negates its $D_{i,j}$, so each rectangle sum follows from $S$ and $D$:

$$\sum X = \frac{\sum S + \sum D}{2}, \qquad \sum Y = \frac{\sum S - \sum D}{2}$$

Pad the grid to $512 \times 512$ with zeros and build a quadtree over $D$ down to $16 \times 16$ leaves. Each node holds a sum and a lazy flip bit without pushing tags downward.

## Why It Works

Let $L(u) \in \{0,1\}$ be the lazy flip bit at node $u$. Keep `qVal[u]` equal to the sum of $D$ inside $u$, applying $L(u)$ and descendant flips only.

When a swap covers node $u$, flip $L(u)$ and negate `qVal[u]`. On a partial internal node, update overlapping children and set `qVal[u]` to their sum, negated if $L(u)=1$.

Queries pass the ancestor flip parity down without writing to any node. At a full overlap, return `qVal[u]` negated when ancestor parity is $1$. On a partial leaf covering over half the rows or columns, flip or sum the complement strip instead.

Padding rows and columns past $N$ with zeros lets queries reaching $N$ extend to index $511$. Full-board swaps and queries stop at the root in $O(1)$.

## Code

The partial-leaf update branch flips the shorter complement strip when a query covers over half of a full-width leaf slice:

```nim
    if ry0 == y0 and ry1 == y1 and rows * 2 > side:
      qLazy[node] = qLazy[node] xor 1
      qVal[node] = -qVal[node]
      var comp: int64 = 0
      if rx0 > x0:
        comp += flipRect(x0, rx0 - 1, y0, y1)
      if rx1 < x1:
        comp += flipRect(rx1 + 1, x1, y0, y1)
      if qLazy[node] == 0:
        qVal[node] += comp
      else:
        qVal[node] -= comp
      return
```

The query procedure folds ancestor parity into `nextParity` and reads covered nodes without modifying tags:

```nim
proc queryTree(node, x0, x1, y0, y1, qx0, qx1, qy0, qy1, parity: int): int64 =
  if qx0 <= x0 and x1 <= qx1 and qy0 <= y0 and y1 <= qy1:
    return if parity == 0: qVal[node] else: -qVal[node]
  let side = x1 - x0 + 1
  let nextParity = parity xor int(qLazy[node])
  if side <= LeafSide:
    let rx0 = if qx0 > x0: qx0 else: x0
    let rx1 = if qx1 < x1: qx1 else: x1
    let ry0 = if qy0 > y0: qy0 else: y0
    let ry1 = if qy1 < y1: qy1 else: y1
    let rows = rx1 - rx0 + 1
    let cols = ry1 - ry0 + 1
    if ry0 == y0 and ry1 == y1 and rows * 2 > side:
      var comp: int64 = 0
      if rx0 > x0:
        comp += sumRect(x0, rx0 - 1, y0, y1)
      if rx1 < x1:
        comp += sumRect(rx1 + 1, x1, y0, y1)
      let base = if parity == 0: qVal[node] else: -qVal[node]
      let sub = if nextParity == 0: comp else: -comp
      return base - sub
    if rx0 == x0 and rx1 == x1 and cols * 2 > side:
      var comp: int64 = 0
      if ry0 > y0:
        comp += sumRect(x0, x1, y0, ry0 - 1)
      if ry1 < y1:
        comp += sumRect(x0, x1, ry1 + 1, y1)
      let base = if parity == 0: qVal[node] else: -qVal[node]
      let sub = if nextParity == 0: comp else: -comp
      return base - sub
    let total = sumRect(rx0, rx1, ry0, ry1)
    return if nextParity == 0: total else: -total
  let mx = (x0 + x1) shr 1
  let my = (y0 + y1) shr 1
  let child = node * 4 + 1
  var total: int64 = 0
  if qx0 <= mx:
    if qy0 <= my:
      total += queryTree(child, x0, mx, y0, my, qx0, qx1, qy0, qy1, nextParity)
    if qy1 > my:
      total += queryTree(child + 1, x0, mx, my + 1, y1, qx0, qx1, qy0, qy1, nextParity)
  if qx1 > mx:
    if qy0 <= my:
      total += queryTree(child + 2, mx + 1, x1, y0, my, qx0, qx1, qy0, qy1, nextParity)
    if qy1 > my:
      total += queryTree(child + 3, mx + 1, x1, my + 1, y1, qx0, qx1, qy0, qy1, nextParity)
  return total
```

## Complexity

The table lists time and space costs for grid size $N$, padded side $G=512$, leaf side $B=16$, and query count $Q$.

| Phase | Time | Space |
| --- | --- | --- |
| Input read and prefix-sum build | $O(N^2)$ | $O(N^2)$ |
| Quadtree build | $O(G^2)$ | $O((G/B)^2)$ |
| Each swap or sum query | $O(N \cdot B)$ | $O(1)$ |
| Total over $Q$ queries | $O(N^2 + Q \cdot N \cdot B)$ | $O(G^2)$ |

Complement flipping bounds every non-corner leaf edge strip to $B/2 = 8$ rows or columns. Total memory stays near $3$ MB, well under the $1536$ MB limit.
