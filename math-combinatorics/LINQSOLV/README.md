# LINQSOLV — Linear Equation Solver (SPOJ)

https://www.spoj.com/problems/LINQSOLV/

## Problem

You receive `t` systems of linear equations written in schoolbook notation.
Each system has `n` equations and `n` variables, where each variable is a single lowercase English letter.
Print every variable in alphabetical order with its exact value as an integer or reduced fraction.

Separate consecutive test cases with a single blank line.
Do not print a blank line after the last test case.

This table lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases `t` | `1 <= t < 100` |
| Equations and variables `n` | `1 <= n < 21` |
| Coefficients | Integers with `abs(coeff) < 100` |
| Line length | At most `100` characters |
| Interim results | Fit in signed 64-bit integer |
| Solution | Unique per system |
| Time limit | `500 ms` |
| Source limit | `10000 B` |
| Memory limit | `1536 MB` |

A variable or constant can appear zero or more times on either side of the equals sign.

Sample input:

```text
2
2
a+b=5
b-a=1
3
5u-5z+4=0
8k-3z=-2
9k-u=u
```

Sample output:

```text
a=2
b=3

k=-4/55
u=-18/55
z=26/55
```

## Idea

Parse each equation into a row of `26` integer coefficients and one constant term.
Mark every letter with a nonzero coefficient in at least one equation, then collect those `n` columns in alphabetical order.
Run fraction-free Gauss-Jordan elimination (the Bareiss algorithm) with fixed-capacity base-`10^9` integers.

Standard floating-point elimination introduces rounding drift and cannot recover exact fractions reliably.
Naive 64-bit Bareiss overflows when multiplying two 64-bit entries before dividing by the previous pivot.
A compact `24`-limb base-`10^9` integer holds up to `10^216 - 1` with zero heap allocations.

## Why It Works

1. Moving all variable terms to the left side and all constants to the right side yields `Ax = b`.
2. Any letter that cancels completely in every equation has an all-zero column and drops out of the unique-solution system.
3. Collecting nonzero columns in index order `0..25` places all `n` variables in alphabetical order automatically.
4. At elimination step `c`, Bareiss selects a nonzero pivot `piv = mat[c][c]` and swaps row `c` with `pr` if needed.
5. For every other row `r != c` and every column `j > c`, the update computes `(mat[r][j] * piv - mat[r][c] * mat[c][j]) / prev`.
6. By Sylvester's determinant identity, `prev` divides the numerator evenly at every step, even for rows `r < c`.
7. Row swaps multiply both the numerators and the final denominator `prev` by `-1`, so each ratio keeps the true sign.
8. After step `n - 1`, row `r` gives `x_r = mat[r][n] / prev`.
9. Dividing `abs(mat[r][n])` and `abs(prev)` by their greatest common divisor prints an integer or lowest-terms fraction with the sign on the numerator.

This table maps each elimination term to its mathematical role.

| Term | Meaning | Role |
| :--- | :--- | :--- |
| `raw[r][v]` | Net coefficient of letter `v` in row `r` | Builds matrix `A` |
| `rhs[r]` | Net constant on the right side of row `r` | Builds vector `b` |
| `prev` | Pivot from the previous step (`1` initially) | Exact divisor for Bareiss |
| `piv` | Current pivot `mat[c][c]` | Eliminates column `c` |
| `mat[r][n]` | Scaled determinant with column `r` replaced by `b` | Numerator of `x_r` |
| `g` | `gcd(abs(mat[r][n]), abs(prev))` | Reduces final fraction |

Each row of a 100-character equation has L1 norm at most `3267`, so Hadamard's inequality caps every minor below `10^71`.

## Code

`parseEq` scans one equation token into left-side coefficients and a right-side constant.

```nim
proc parseEq(data: string, s, e: int, coef: var array[alphaCount, int64], rhs: var int64) =
  for i in 0..<alphaCount: coef[i] = 0'i64
  rhs = 0'i64
  var side = 1'i64
  var sgn = 1'i64
  var p = s
  while p < e:
    let ch = data[p]
    if ch == '=':
      side = -1'i64; sgn = 1'i64; inc(p)
    elif ch == '+':
      sgn = 1'i64; inc(p)
    elif ch == '-':
      sgn = -1'i64; inc(p)
    elif ch >= '0' and ch <= '9':
      var mag = 0'i64
      while p < e and data[p] >= '0' and data[p] <= '9':
        mag = mag * 10'i64 + int64(ord(data[p]) - 48); inc(p)
      if p < e and data[p] >= 'a' and data[p] <= 'z':
        coef[ord(data[p]) - 97] += side * sgn * mag; inc(p)
      else:
        rhs -= side * sgn * mag
      sgn = 1'i64
    elif ch >= 'a' and ch <= 'z':
      coef[ord(ch) - 97] += side * sgn; inc(p); sgn = 1'i64
    else: inc(p)
```

`side` flips from `1` to `-1` at `=`, and missing numeric factors default to `1`.

`solveCase` runs fraction-free Gauss-Jordan elimination and outputs each reduced value.

```nim
  var prev = fromInt(1'i64)
  for c in 0..<n:
    var pr = c
    while pr < eqCount and mat[pr][c].isZero: inc(pr)
    if pr != c: swap(mat[pr], mat[c])
    let piv = mat[c][c]
    for r in 0..<eqCount:
      if r == c: continue
      let fac = mat[r][c]
      for j in (c + 1)..n:
        if fac.isZero and mat[r][j].isZero: continue
        let lt = mulBig(mat[r][j], piv)
        let num = if fac.isZero: lt else: subBig(lt, mulBig(fac, mat[c][j]))
        mat[r][j] = divExact(num, prev)
    prev = piv
```

Skipping entries where both `fac` and `mat[r][j]` are zero avoids needless multiplication and division on sparse systems.

## Complexity

Let `L` be the maximum limb count of a `Big` integer (`L <= 17` for any valid input and `L <= 3` for 64-bit minors).

- Time: `O(n^3 * L^2)` per system for Gauss-Jordan Bareiss, plus `O(n * L^2)` for final `gcd` reductions.
- Space: `O(n^2 * L)` for the fixed global augmented matrix, plus `O(input)` for the buffered input string.
- I/O: One bulk `readBuffer` pass reads stdin, and buffered `writeBuffer` flushes every `262144` bytes.
