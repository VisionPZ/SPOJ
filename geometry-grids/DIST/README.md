# DIST — Distance (SPOJ)

https://www.spoj.com/problems/DIST/

## Problem

Each test case gives $N$ integer points $(x_i, y_i)$ with integer powers $p_i \in \{0, 1, 2, 3\}$.
You choose one real point $(x, y)$ that minimizes $\sum_{i=1}^N (|x_i - x|^{p_i} + |y_i - y|^{p_i})$.
Print the minimum sum with three digits after the decimal point.

Constraints bound $T \le 10$, $N \le 10^5$, $|x_i|, |y_i| \le 1000$, and $0 \le p_i \le 3$.
Under the standard convention $0^0 = 1$, every point with $p_i = 0$ adds $1$ on each axis.

## Idea

The objective separates into two independent one-dimensional sums, one on $x$ and one on $y$.
Shift coordinates by $+1000$ so every point lies in $\{0, 1, \dots, 2000\}$.
Count the points at each integer coordinate separately for $p = 1$, $p = 2$, and $p = 3$.

Sweep an integer index $k$ from $0$ to $2000$ and maintain exact `int64` left and right moments.
On each unit interval $[k, k + 1]$, the axis cost is a cubic polynomial $f_0 + f_1 u + f_2 u^2 + f_3 u^3$ for $u \in [0, 1]$.
Check whether the derivative crosses zero inside $(0, 1)$ and track the smallest integer endpoint value $f_0$.

The total cost can reach $2 \times 10^{14}$, where IEEE 754 `float64` loses precision past the decimal point.
Store $f_0$ as an exact `int64` and compute the interior decrease $\Delta(u^*)$ with 256-bit unsigned integer arithmetic.
Combine both axes before applying one round-half-to-even step to three decimal places.

## Why It Works

Every term $|t - j|^p$ for $p \in \{0, 1, 2, 3\}$ is convex on $\mathbb{R}$, so the axis sum is convex.
No point lies outside $[0, 2000]$, so the global minimum lies in $[0, 2000]$.
On an open interval $(k, k + 1)$, no absolute-value term changes sign, so the derivative $g(u) = f_1 + 2 f_2 u + 3 f_3 u^2$ is continuous and non-decreasing.

If $g(0) < 0 < g(1)$ on some interval, the unique root $u^* \in (0, 1)$ gives the global minimum for that axis.
Otherwise, the minimum sits at an integer coordinate $k$ and equals the smallest $f_0$.

When $f_3 = 0$, the exact decrease is $-f_1^2 / (4 f_2)$.
When $f_3 \ne 0$, let $D = f_2^2 - 3 f_3 f_1$ and $P = 2 f_2^3 - 9 f_1 f_2 f_3$.
If $D$ is a perfect square, $u^* = (-f_2 + \sqrt{D}) / (3 f_3)$ is rational and $\Delta(u^*)$ evaluates as an exact fraction.

For non-square $D$, polynomial reduction yields two algebraically identical forms:

- If $P \ge 0$, compute $-\Delta(u^*) = f_1^2 (D - f_3 f_1) / (P + 2 D \sqrt{D})$.
- If $P < 0$, compute $-\Delta(u^*) = (-P + 2 D \sqrt{D}) / (27 f_3^2)$.

Both forms add two positive terms, so cancellation never happens.
Scaling $D$ by $2^{128}$ before integer square root gives $\sqrt{D}$ to $2^{-64}$ accuracy inside 256-bit unsigned integers.
When both axes are exact rationals, the code adds them over a common denominator and rounds exactly.

## Code

The sweep maintains exact integer moments across the shifted coordinate range and finds either an integer minimum or the unique interior cubic polynomial.

```nim
  for idx in 0 ..< CoordCount:
    let w1 = cnt1[idx]
    let w2 = cnt2[idx]
    let w3 = cnt3[idx]
    right1 -= w1
    left1 += w1
    right2 -= w2
    left2 += w2
    right3 -= w3
    left3 += w3
    if val0 < bestF0:
      bestF0 = val0
    let f1 = (left1 - right1) + 2'i64 * (left2d - right2d) + 3'i64 * (left3d2 - right3d2)
    let f2 = (left2 + right2) + 3'i64 * (left3d + right3d)
    let f3 = left3 - right3
    if idx < CoordCount - 1:
      let g1 = f1 + 2'i64 * f2 + 3'i64 * f3
      if f1 < 0'i64 and g1 > 0'i64:
        hasInterior = true
        bestPoly0 = val0
        bestPoly1 = f1
        bestPoly2 = f2
        bestPoly3 = f3
      val0 += f1 + f2 + f3
      left2d += left2
      right2d -= right2
      left3d2 += 2'i64 * left3d + left3
      left3d += left3
      right3d2 += -2'i64 * right3d + right3
      right3d -= right3
```

The solver computes the interior decrease in 256-bit integer arithmetic without cancellation.

```nim
  let f2Cube = mulS(f2S, mulS(f2S, f2S))
  let pS = addS(mulS(toBigS(2'i64), f2Cube), negS(mulS(toBigS(9'i64), mulS(f1S, mulS(f2S, f3S)))))
  let discShifted = shl128(discU)
  let sqrtShifted = isqrtU(discShifted)
  let qScaled = mulU(mulU64(discU, 2'u64), sqrtShifted)
  let pScaled = shl64(pS.mag)
  result.isExact = false
  if not pS.neg:
    let f1Sq = mulU(f1S.mag, f1S.mag)
    let factorS = addS(discS, negS(mulS(f3S, f1S)))
    result.num = shl64(mulU(f1Sq, factorS.mag))
    result.den = addU(pScaled, qScaled)
  else:
    result.num = addU(pScaled, qScaled)
    result.den = shl64(mulU64(mulU(f3S.mag, f3S.mag), 27'u64))
```

## Complexity

The table lists time and space bounds per test case, where $C = 2001$ is the coordinate span.

| Metric | Bound |
| :--- | :--- |
| Time | $O(N + C)$ |
| Space | $O(C)$ |

The 256-bit root step runs at most twice per test case, so fixed-size arithmetic takes constant time.
Buffered reading and writing keep I/O overhead low across the 14 MB maximum input.
