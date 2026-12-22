# KOLICA — Kolica (SPOJ)

Problem URL: https://www.spoj.com/problems/KOLICA/

## Problem

You receive an integer $N$ ($2 \le N \le 500$) describing the number of explosive shopping carts. Each cart starts at unique integer coordinates $(x_i, y_i)$ with $0 \le x_i, y_i \le 10^8$.

Each cart moves at one unit per second in one of four directions: `gore` (up), `dolje` (down), `lijevo` (left), or `desno` (right). When two or more carts share the same point at the same time, they all explode and disappear.

Print the 1-based indices of all surviving carts in ascending order, one per line. Print `nema` if no cart survives.

## Idea

Opposite-direction carts on the same line can collide at a half-integer time such as $t = 0.5$. Doubling every time value turns every possible collision time $T = 2t$ into an exact positive integer in $[1, 2 \cdot 10^8]$.

Compute $T$ for every pair $(i, j)$ with $0 \le i < j < N$. Pack each collision event `(T, i, j)` into one 64-bit integer with `T` in the high bits.

Sort all events by `T` with a two-pass 14-bit radix sort. Scan events in increasing order of `T` and record the explosion time of each cart in a single `dieTime` array.

## Why It Works

Carts move at speed 1 along grid axes from distinct integer starting points. Two same-direction carts maintain a constant nonzero offset and never collide.

Opposite-direction carts meet only on a shared row or column with $T = |x_j - x_i|$ or $T = |y_j - y_i|$. Perpendicular carts meet only when their positive travel distances to the intersection match, giving $T = 2 t_x$.

Packing `T` into bits `18..45` works because $T \le 2 \cdot 10^8 < 2^{28}$ and each index fits in 9 bits. Two 14-bit radix passes sort all events by `T` in linear time with no floating-point rounding.

During the scan, `dieTime[u]` is either `0` (alive) or the earliest explosion time of cart `u`. When event `(u, v)` arrives at time `curTime`, cart `u` was alive entering `curTime` if and only if `dieTime[u] == 0` or `dieTime[u] == curTime`.

That check handles arbitrary multi-cart collisions without delaying updates or tracking separate position groups. If cart `u` explodes with cart `v` at `curTime`, cart `w` still sees `dieTime[u] == curTime` and explodes with them.

A cart cannot participate in two distinct locations at the same time `curTime`. Any later event involving an already-exploded cart finds `dieTime[u] < curTime` and skips it.

## Code

`collisionTimeTwice` returns the doubled integer collision time $2t$ for a pair of carts, or `0` if they never meet:

```nim
proc collisionTimeTwice(i, j: int): int64 =
  let di = cartDir[i]
  let dj = cartDir[j]
  if di == dj:
    return 0'i64
  let xi = cartX[i]
  let yi = cartY[i]
  let xj = cartX[j]
  let yj = cartY[j]
  if (di xor dj) == 1:
    if di == 0:
      if xi == xj and yj > yi:
        return yj - yi
      return 0'i64
    if di == 1:
      if xi == xj and yi > yj:
        return yi - yj
      return 0'i64
    if di == 2:
      if yi == yj and xi > xj:
        return xi - xj
      return 0'i64
    if yi == yj and xj > xi:
      return xj - xi
    return 0'i64
  var hx = xi
  var hy = yi
  var hDir = di
  var vx = xj
  var vy = yj
  var vDir = dj
  if di < 2:
    hx = xj
    hy = yj
    hDir = dj
    vx = xi
    vy = yi
    vDir = di
  let tH = if hDir == 3: vx - hx else: hx - vx
  let tV = if vDir == 0: hy - vy else: vy - hy
  if tH > 0'i64 and tH == tV:
    return tH * 2'i64
  return 0'i64
```

After sorting the packed events by doubled time, one loop resolves all simultaneous collisions and prints the survivors:

```nim
  for k in 0 ..< eventCount:
    let ev = events[k]
    let curTime = ev shr TimeShift
    let u = int((ev shr IdxShift) and IdxMask)
    let v = int(ev and IdxMask)
    if (dieTime[u] == 0'i64 or dieTime[u] == curTime) and
       (dieTime[v] == 0'i64 or dieTime[v] == curTime):
      dieTime[u] = curTime
      dieTime[v] = curTime
  var survivors = 0
  for i in 0 ..< n:
    if dieTime[i] == 0'i64:
      writeIntLine(i + 1)
      inc survivors
  if survivors == 0:
    writeNema()
```

## Complexity

The table reports the time and space complexity for $N$ carts, $M \le \binom{N}{2}$ collision events, and radix size $B = 2^{14}$.

| Phase | Time | Space |
| --- | --- | --- |
| Pair enumeration | $O(N^2)$ | $O(M)$ |
| Two-pass radix sort | $O(M + B)$ | $O(M + B)$ |
| Collision simulation | $O(M)$ | $O(N)$ |

With $N = 500$, the event array holds at most $124{,}750$ entries and fits in roughly 2 MB of static memory.
