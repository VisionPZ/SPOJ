# SQUA_REV — Revenge of the squares (SPOJ)

Problem URL: https://www.spoj.com/problems/SQUA_REV/

## Problem

You receive twenty positive integers, each strictly smaller than $10^{20}$. For each integer, compute the product $N$ of its nonzero digits.

Count the unordered pairs $(A, B)$ of non-negative integers ($0 \le A \le B$) satisfying $A^2 + B^2 = N$. Print that count $R$ on its own line for each test.

## Idea

Every nonzero decimal digit lies in $\{1, 2, \dots, 9\}$, so $N$ factors exclusively over the primes $2$, $3$, $5$, and $7$. Write $N = 2^{e_2} \cdot 3^{e_3} \cdot 5^{e_5} \cdot 7^{e_7}$.

Check the parity of $e_3$ and $e_7$ directly while scanning the input digits. If either exponent is odd, print $0$; otherwise print $\lfloor e_5 / 2 \rfloor + 1$.

## Why It Works

Jacobi's two-square theorem counts ordered signed integer pairs $(a, b)$ with $a^2 + b^2 = N$ as $r_2(N) = 4 (d_1(N) - d_3(N))$. Here $d_1(N)$ and $d_3(N)$ count positive divisors of $N$ congruent to $1$ and $3$ modulo $4$.

Among $\{2, 3, 5, 7\}$, only $5 \equiv 1 \pmod 4$. Primes $3$ and $7$ satisfy $3 \equiv 7 \equiv 3 \pmod 4$. Thus:

- If $e_3$ or $e_7$ is odd, every factor of $3^{e_3} 7^{e_7}$ cancels out in $d_1(N) - d_3(N)$, giving $r_2(N) = 0$ and $R = 0$.
- If both $e_3$ and $e_7$ are even, $d_1(N) - d_3(N) = e_5 + 1$, giving $r_2(N) = 4(e_5 + 1)$.

Each unordered pair $(A, B)$ with $0 < A < B$ contributes $8$ signed ordered pairs. A pair of the form $(0, B)$ or $(A, A)$ contributes $4$ signed ordered pairs.

| Exponent parity | Degenerate pair | Unordered count $R$ |
| --- | --- | --- |
| $e_5$ odd | None | $(e_5 + 1) / 2$ |
| $e_5$ even, $e_2$ even | One $(0, B)$ pair | $1 + e_5 / 2$ |
| $e_5$ even, $e_2$ odd | One $(A, A)$ pair | $1 + e_5 / 2$ |

All three valid cases equal $\lfloor e_5 / 2 \rfloor + 1$, independent of $e_2$. Only digits `3`, `6` (flip $e_3$ parity), `7` (flip $e_7$ parity), and `5` (increment $e_5$) affect the output.

## Code

The solver streams input bytes in fixed chunks and tracks only the parity of $e_3$ and $e_7$ plus the count of `5` digits:

```nim
proc solve() =
  var inToken = false
  var odd3 = false
  var odd7 = false
  var count5 = 0'i64
  while true:
    let got = stdin.readBuffer(addr inBuf[0], InChunk)
    if got <= 0:
      break
    var idx = 0
    while idx < got:
      let ch = inBuf[idx]
      if ch >= '0' and ch <= '9':
        inToken = true
        case ch
        of '3', '6':
          odd3 = not odd3
        of '5':
          inc count5
        of '7':
          odd7 = not odd7
        else:
          discard
      elif inToken:
        emitAnswer(odd3, odd7, count5)
        inToken = false
        odd3 = false
        odd7 = false
        count5 = 0'i64
      inc idx
  if inToken:
    emitAnswer(odd3, odd7, count5)
  flushOut()
```

At the end of each token, `emitAnswer` applies the closed-form count without multiplying the digits:

```nim
proc emitAnswer(odd3, odd7: bool; count5: int64) {.inline.} =
  if odd3 or odd7:
    writeResult(0'i64)
  else:
    writeResult((count5 shr 1) + 1'i64)
```

Because `99999999999999999999` and its digit product $9^{20}$ both exceed signed 64-bit integers, scanning digits avoids overflow completely.

## Complexity

Let $L$ be the total number of input bytes across all tests.

| Phase | Time | Space |
| --- | --- | --- |
| Streaming scan and output | $O(L)$ | $O(1)$ |

The fixed input and output buffers use constant memory regardless of test count or digit length.
