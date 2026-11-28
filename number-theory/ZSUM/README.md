# ZSUM — Just Add It (SPOJ)

<https://www.spoj.com/problems/ZSUM/>

## Problem

Given `n` and `k`, compute `(Z_n + Z_{n-1} - 2 * Z_{n-2}) mod 10 000 007`, where `Z_n = sum_{i=1..n} (i^k + i^i)`.

Input lists pairs `n k` per line and ends at `0 0` (not processed). Output prints one integer modulo `10 000 007` per test case.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| test cases | up to `10 000` |
| `n` | `1 < n < 2 * 10^8` |
| `k` | `0 < k < 10^6` |
| modulus | `10 000 007` |
| judge limits | 1 s, 1536 MB |

Algebraic cancellation leaves four fast modular powers per case.

Sample in, sample out:

```
10 3
9 31
83 17
5 2
0 0
```

```
4835897
2118762
2285275
3694
```

## Idea

Cancel matching prefix terms before computing any powers, like subtracting two overlapping receipts so only the last two items remain.

The algorithm is algebraic telescoping followed by binary modular exponentiation. Each test case costs four `O(log n)` power calls.

Evaluating `S_n` and `P_n` term by term costs `O(n)` powers per case and times out at `n = 2 * 10^8`.

## Why It Works

Two facts collapse the expression.

1. Grouping `(Z_n - Z_{n-2}) + (Z_{n-1} - Z_{n-2})` cancels every term `1 .. n - 2` in both `S` and `P`.
2. Only `n^k + (n - 1)^k` and `(n - 1)^k` remain from `S`, and `n^n + (n - 1)^(n - 1)` and `(n - 1)^(n - 1)` remain from `P`.

This table lists the four surviving terms.

| term | origin |
|---|---|
| `n^k` | top term of `S_n - S_{n-2}` |
| `2 * (n - 1)^k` | shared `(n - 1)^k` from `S_n` and `S_{n-1}` |
| `n^n` | top term of `P_n - P_{n-2}` |
| `2 * (n - 1)^(n - 1)` | shared `(n - 1)^(n - 1)` from `P_n` and `P_{n-1}` |

Check the sample `n = 5, k = 2`:

```
5^2 + 2 * 4^2 + 5^5 + 2 * 4^4
= 25 + 32 + 3125 + 512
= 3694
```

Reducing `baseVal mod 10000007` first keeps `base * base` below `10^14`, safely inside signed 64-bit integers.

## Code

**Modular power.** Repeated squaring handles exponents up to `2 * 10^8` in at most 28 steps.

```nim
proc modPow(baseVal, expVal: int64): int64 =
  var base = baseVal mod modValue
  var exp = expVal
  var res = 1'i64
  while exp > 0'i64:
    if (exp and 1'i64) != 0'i64:
      res = (res * base) mod modValue
    base = (base * base) mod modValue
    exp = exp shr 1
  return res
```

Because `modValue = 10 000 007` is composite, exponents must not be reduced modulo `modValue - 1`.

**Driver.** Each `n k` pair triggers four `modPow` calls and writes in 128 KiB blocks.

```nim
while true:
  let nVal = nextInt64(inputData, scanPos)
  let kVal = nextInt64(inputData, scanPos)
  if nVal == 0'i64 and kVal == 0'i64:
    break
  let prev = nVal - 1'i64
  let total = (modPow(nVal, kVal) + 2'i64 * modPow(prev, kVal) + modPow(nVal, nVal) + 2'i64 * modPow(prev, prev)) mod modValue
  outputBuffer.add $total
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

All four terms are non-negative, so no extra `+ modValue` adjustment is needed.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| each case | four `O(log n)` squaring loops | constant |
| output write | one write per 128 KiB block | 128 KiB |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(T log n)` for `T` cases |
| space | `O(input bytes)` |

Computing the full series `Z_n` directly takes `O(T * n log n)` time, whereas cancellation cuts every case to four short powers.
