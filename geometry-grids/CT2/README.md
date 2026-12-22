# CT2 — Counting triangles 2 (SPOJ)

<https://www.spoj.com/problems/CT2/>

## Problem

Given a 2D integer grid from `(0, 0)` to `(X, Y)`, count all isosceles right triangles whose three corners lie on grid points. Each test case prints that count on its own line.

The first line holds `T`, the number of test cases. Each of the next `T` lines holds two integers `X` and `Y`.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases `T` | `1 <= T <= 10^4` |
| Grid width `X` | `0 <= X <= 10^4` |
| Grid height `Y` | `0 <= Y <= 10^4` |
| Time limit | `5 s` |
| Source limit | `512 B` |

The tight source limit pushes the program toward a compact closed-form formula.

The sample input:

```
2
0 3
1 1
```

The sample output:

```
0
4
```

## Idea

Imagine stamping every L-shaped leg pair across a tiled floor and counting placements that fit. A closed-form polynomial counts all valid placements in constant time per query. Checking every triple of grid points would grow as the sixth power of the side length and time out.

## Why It Works

Each triangle has a unique right-angle corner `P` and two equal perpendicular legs. One leg is the `+90` degree rotation of the other, so every triangle maps to one ordered pair `(P, u)` with `u = (a, b)`.

1. Order the grid sides so `x >= y >= 0`, which leaves the triangle count unchanged.
2. Group each leg `u = (p, q)` with its three `90` degree rotations. Two fit a `(p+q) x max(p,q)` box. Two fit the swapped box.
3. Fix `k = max(p, q)` and sum over `s = p + q`. Symmetric weights give `k(2x + 2 - 3k)` placements whenever `x >= 2k`.
4. When `x < 2k`, clipped terms add `2 * sum (y+1-k)(2k-x-1)^2`. That correction depends only on `over = max(0, 2y - x)`.
5. Summing both orientations gives a degree-4 polynomial whose divisions by `8` and `24` are always exact for integers.

The terms used in the closed-form sum:

| Term | Meaning |
|---|---|
| `x`, `y` | Grid dimensions after swapping so `x >= y` |
| `over` | Excess `max(0, 2y - x)` past the `x = 2y` threshold |
| `span` | Product `over * (over + 2)` used in the correction term |
| `div 8` part | Degree-4 polynomial in `y` plus parity adjustment `y and 1` |
| `div 24` part | Excess correction `span * (span - 2) - 3 * (over and 1)` |

These five terms capture every axis-aligned and slanted orientation without branching beyond the swap and `max`.

A script-traced worked example from `gen.py --trace`:

```
(0, 3):
  total=0
(1, 1):
  k=1: wide_term=2 tall_term=2 subtotal=4
  total=4
(1, 2):
  k=1: wide_term=6 tall_term=4 subtotal=10
  total=10
(2, 2):
  k=1: wide_term=12 tall_term=12 subtotal=24
  k=2: wide_term=2 tall_term=2 subtotal=28
  total=28
(3, 2):
  k=1: wide_term=20 tall_term=18 subtotal=38
  k=2: wide_term=8 tall_term=4 subtotal=50
  total=50
```

Both sample cases `(0, 3)` and `(1, 1)` match `0` and `4` directly.

## Code

**Fast-path pragmas.** Disable runtime checks and pass an optimization flag to the C backend.

```nim
{.push checks:off.}
{.passC:"-O3".}
```

These two lines remove bounds and overflow checks inside the loop. Because `x, y <= 10^4`, every intermediate product stays below `2.5 * 10^17`, far inside signed 64-bit range. Both lines take constant compile time and add zero runtime cost.

**Integer scanner.** Read one non-negative 64-bit integer from standard input while skipping whitespace.

```nim
proc scan():int64=
  var ch=stdin.readChar
  while ch<'0':ch=stdin.readChar
  while ch>='0':
    result=result*10+int64(ch)-48
    if stdin.endOfFile:break
    ch=stdin.readChar
```

The first loop skips spaces, tabs, carriage returns, newlines, and blank lines. The second loop stops on whitespace or end-of-file so a missing trailing newline cannot break the last value. Each input byte is read once.

**Case loop and formula.** Read each grid pair, evaluate the exact count, and append the line to one buffer.

```nim
var buf=""
for i in 1..scan():
  var x,y=scan()
  if x<y:swap(x,y)
  let over=max(0,2*y-x)
  let span=over*(over+2)
  buf.add $(x*y*(y+1)*(y+2)-(y*(y*(y*(5*y+12)+2)-4)+(y and 1))div 8+(span*(span-2)-3*(over and 1))div 24)
  buf.add '\n'
stdout.write buf
```

The loop runs `T` times with constant work per pair. All subtraction terms stay non-negative for `x >= y >= 0`, and `over` drops to `0` whenever `x >= 2y`. Collecting results in `buf` avoids a flush per line and writes all output in one call.

## Complexity

The cost breaks down across three phases:

| Phase | Time | Space |
|---|---|---|
| Input scan | One pass over input bytes | Constant |
| Counting formula | `O(1)` per test case | Constant |
| Output buffer | One write at the end | Total output bytes |

Input and output dominate total work because each query executes a fixed count of arithmetic steps.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(T)` arithmetic plus input and output bytes |
| Space | `O(T)` for the buffered output lines |

Checking every triple of grid points costs `O((XY)^3)` per case, while the closed-form formula finishes each pair in `O(1)` time.
