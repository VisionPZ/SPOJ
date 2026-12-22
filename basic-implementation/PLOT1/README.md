# PLOT1 — Plotting functions (variation) (SPOJ)

<https://www.spoj.com/problems/PLOT1/>

## Problem

Each input line gives a function $y = f(x)$ in reverse Polish notation (RPN, operators follow operands). For each function, plot $f(x)$ with `*` and then $f'(x)$ with `+` on a $21 \times 21$ grid ($0 \le x, y \le 20$). Empty cells hold `.`, and real values round half away from zero.

The first line holds the function count $N$, followed by $N$ space-separated RPN lines. Print each 21-line plot directly after the previous one with no blank separator lines.

The bounds from the statement:

| Item | Bound |
|---|---|
| Functions $N$ | not explicitly capped |
| Grid domain | $0 \le x, y \le 20$ with $\Delta x = 1$ |
| Alphabet | `0123456789x.+-*/^` and spaces |
| Judge limit | 100 ms, 50000 B source, 1536 MB |

The tight 100 ms limit drives a single-pass tokenizer, zero-allocation evaluation, and buffered output.

The sample case:

```
1
x 1 -
```

```
.....................
....................*
...................*.
..................*..
.................*...
................*....
...............*.....
..............*......
.............*.......
............*........
...........*.........
..........*..........
.........*...........
........*............
.......*.............
......*..............
.....*...............
....*................
...*.................
+++++++++++++++++++++
.*...................
```

## Idea

Carry each value paired with its slope like an odometer tracking both distance and speed. Each RPN step updates a dual number $(v, d)$ holding both $f$ and $f'$ at the same $x$. Evaluate the parsed token list at $x = 0 \dots 20$ in linear time per token, with no symbolic tree or step-size error.

Naive finite differences lose accuracy on steep curves and need extra evaluations per point. Dual numbers return exact IEEE-754 derivatives in one stack pass per $x$.

## Why It Works

Four rules keep every plot exact and safe:

1. Parse each RPN line into tokens once, then reuse the same token list for all 21 values of $x$.
2. Propagate $(v, d)$ across `+`, `-`, `*`, `/`, and `^` using standard calculus rules at $(x, 1)$.
3. Plot `*` before `+` so a derivative mark overwrites a function mark on the same cell.
4. Check `-0.5 < y < 20.5` before rounding to exclude `NaN`, infinities, `-0.5` (rounds to `-1`), and `20.5` (rounds to `21`).

The dual-number rule for each operator:

| Operator | Value $v$ | Derivative $d$ |
|---|---|---|
| constant $c$ | $c$ | $0$ |
| variable `x` | $x$ | $1$ |
| $u + w$ | $u_v + w_v$ | $u_d + w_d$ |
| $u - w$ | $u_v - w_v$ | $u_d - w_d$ |
| $u \cdot w$ | $u_v w_v$ | $u_d w_v + u_v w_d$ |
| $u / w$ | $u_v / w_v$ | $(u_d w_v - u_v w_d) / w_v^2$ |
| $u ^ w$ ($w_d = 0$) | $u_v^{w_v}$ | $w_v u_v^{w_v - 1} u_d$ |
| $u ^ w$ ($u_v > 0$) | $u_v^{w_v}$ | $u_v^{w_v} (w_d \ln u_v + w_v u_d / u_v)$ |

The constant-exponent branch handles negative bases with integer powers and avoids $\ln(0)$.

A script-traced worked example for `x 1 -` and the rounding rule:

```
x= 0  f(x)= -1.0  round=-1  f'(x)= 1.0  round= 1
x= 1  f(x)=  0.0  round= 0  f'(x)= 1.0  round= 1
x= 2  f(x)=  1.0  round= 1  f'(x)= 1.0  round= 1
x= 3  f(x)=  2.0  round= 2  f'(x)= 1.0  round= 1
x= 4  f(x)=  3.0  round= 3  f'(x)= 1.0  round= 1
---
y=-0.5  round=-1
y=-0.4  round= 0
y= 0.4  round= 0
y= 0.5  round= 1
```

At `x = 2`, both `f(2)` and `f'(2)` equal `1`, so `+` overwrites `*` on row `y = 1`. Comparing `value - floor(value) >= 0.5` avoids the IEEE-754 `0.49999999999999994 + 0.5 == 1.0` rounding bug.

## Code

**Power rule.** Compute $u^w$ and its derivative while handling zero and negative bases safely.

```nim
proc evalPow(left: Dual, right: Dual): Dual {.inline.} =
  if right.der == 0.0:
    if right.val == 0.0:
      return Dual(val: 1.0, der: 0.0)
    if right.val == 1.0:
      return left
    let powered = pow(left.val, right.val)
    if left.val == 0.0:
      if right.val > 1.0 or left.der == 0.0:
        return Dual(val: powered, der: 0.0)
      return Dual(val: powered, der: right.val * pow(left.val, right.val - 1.0) * left.der)
    return Dual(val: powered, der: right.val * pow(left.val, right.val - 1.0) * left.der)
  let powered = pow(left.val, right.val)
  if left.val > 0.0:
    return Dual(val: powered, der: powered * (right.der * ln(left.val) + right.val * left.der / left.val))
  return Dual(val: powered, der: 0.0)
```

Checking `right.der == 0.0` catches constant exponents including zero-derivative subexpressions like `x - x + 2`. It skips `ln(left.val)` so negative bases with integer exponents do not produce `NaN`. Cost is $O(1)$ per `^` token.

**Rounding helper.** Round values strictly inside `(-0.5, 20.5)` half away from zero.

```nim
proc roundHalfAway(value: float64): int {.inline.} =
  if value >= 0.0:
    let base = floor(value)
    if value - base >= 0.5:
      return int(base) + 1
    return int(base)
  return 0
```

Values in `(-0.5, 0.0)` all round to `0`, and callers filter out `-0.5` and `20.5` first. Subtracting `floor(value)` before comparing to `0.5` avoids the double-rounding trap below `0.5`. Cost is $O(1)$ per plotted point.

**Plot loop.** Copy an empty template grid, draw `*` then `+` for each `x`, and flush in 256 KiB blocks.

```nim
  var grid = emptyGrid
  for xInt in 0..<gridSide:
    let res = evalTokens(tokens, float64(xInt), stack)
    if res.val > -0.5 and res.val < 20.5:
      let yInt = roundHalfAway(res.val)
      grid[(20 - yInt) * rowStride + xInt] = '*'
    if res.der > -0.5 and res.der < 20.5:
      let dyInt = roundHalfAway(res.der)
      grid[(20 - dyInt) * rowStride + xInt] = '+'
  let prevLen = outputBuffer.len
  outputBuffer.setLen(prevLen + plotBytes)
  copyMem(addr outputBuffer[prevLen], addr grid[0], plotBytes)
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen(0)
```

The loop runs exactly 21 iterations per function and writes `462` bytes per plot with one `copyMem`. Guarding with `> -0.5` and `< 20.5` drops `NaN`, infinities, and out-of-grid points without raising exceptions.

## Complexity

Let $B$ be the total input byte length and $L_i$ be the token count of function $i$.

| Phase | Time | Space |
|---|---|---|
| Input read | $O(B)$ | $O(B)$ |
| Token parse | $O(B)$ | $O(\max L_i)$ |
| Evaluate and plot | $O(21 \sum L_i)$ | $O(\max L_i)$ |
| Output write | $O(462 N)$ | 256 KiB buffer |

Each function allocates zero heap memory after buffers warm up to the longest line.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | $O(B + N)$ |
| Space | $O(B + \max L_i)$ |

A naive symbolic tree differentiator grows exponentially on repeated products, whereas dual numbers stay linear in token count.
