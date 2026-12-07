# NUMTHEO01 — Mad Mod (SPOJ)
<https://www.spoj.com/problems/NUMTHEO01/>

## Problem

Report the remainder of a factorial divided by a given modulus. Each query gives the factorial index `n` and modulus `x`, and expects `n! mod x`.

Input starts with `t`, followed by `t` lines each holding two integers `n` and `x`, in that order. Output holds one remainder per line.

Constraints and limits for the task:

| item | bound |
|---|---|
| queries `t` | 1 to 15 |
| factorial index `n` | `< 8388700` |
| modulus `x` | `< 10^15` |
| judge languages | C, C++, F#, Java, Lean, Python 3, Zig (no Nim) |
| judge limit | 4000 ms, 1536 MB |

Multiplying a 15-digit remainder directly inside signed 64-bit arithmetic overflows before the modulo step.

Sample input and output:

```
3
5 7
10 231
1 1
```

```
1
21
0
```

In the first query, `5! = 120` leaves remainder `1` modulo `7`.

## Idea

Keep only the remainder after every multiplication, like an odometer that rolls back to zero at each modulus, and stop early when the remainder becomes zero.

All integers are read first. The pair layout is then chosen from the token count: exactly `1 + 2t` tokens means the first value is the declared query count; an even count means the pairs start at the first token; otherwise one count token is skipped. Every pair is `n` first, `x` second, as the statement writes it. If `x` is 0 or 1, or `n >= x`, print `0` at once, because `x` is then one of the factors of `n!`. Otherwise multiply `2, 3, ..., n` into a running remainder. Use plain 64-bit arithmetic when the next product fits, and 128-bit arithmetic only when it does not.

The naive way computes the full factorial first, which overflows every machine word; reducing at every step keeps the value below the modulus.

## Why It Works

1. `n! mod x` with `x <= 1` is `0`, because every number leaves remainder `0` modulo `1`.
2. If `n >= x`, then `x` appears among the factors `1..n`, so `x` divides `n!` and the remainder is `0`.
3. Otherwise the running remainder is always below `x`, so each step multiplies two values bounded by `x` and `n`.
4. `productValue * factor` fits in 64 bits exactly when `productValue <= 2^64 / factor`; the 128-bit branch covers the rest without overflow.
5. A zero remainder stays zero under further multiplication, so the loop can stop there.

| term | meaning |
|---|---|
| `factorialIndex` | factorial upper bound `n` |
| `modulusValue` | divisor `x` |
| `productValue` | running value of `k! mod x` |
| `inputData` | the whole input read as one byte string |
| `flushBlockBytes` | 128 KiB output buffer flush threshold |

Worked trace for sample query `10 231`: `6! = 720 -> 27`, `*7 -> 189`, `*8 -> 126`, `*9 -> 210`, `*10 -> 21`.

## Code

**Query loop.** The token layout is detected first, then each pair is read in statement order and the two constant-time shortcuts skip hopeless work.

```cpp
  size_t pairStart = 0;
  if (!values.empty() && values[0] <= (values.size() - 1) / 2 &&
      values.size() == 1 + 2 * values[0]) {
    pairStart = 1;
  } else if (values.size() % 2 == 0) {
    pairStart = 0;
  } else if (!values.empty()) {
    pairStart = 1;
  }
  for (size_t pairPos = pairStart; pairPos + 1 < values.size(); pairPos += 2) {
    uint64_t factorialIndex = values[pairPos];
    uint64_t modulusValue = values[pairPos + 1];
    if (modulusValue <= 1ULL || factorialIndex >= modulusValue) {
      appendUInt64(outputBuffer, 0ULL);
      continue;
    }
```

**Modular factorial.** The product uses 64-bit arithmetic when it fits and 128-bit otherwise.

```cpp
    uint64_t productValue = 1ULL;
    for (uint64_t factor = 2ULL; factor <= factorialIndex; factor++) {
      if (productValue <= UINT64_MAX / factor) {
        productValue = (productValue * factor) % modulusValue;
      } else {
        productValue = static_cast<uint64_t>(
            (static_cast<unsigned __int128>(productValue) * factor) %
            modulusValue);
      }
      if (productValue == 0ULL) {
        break;
      }
    }
    appendUInt64(outputBuffer, productValue);
```

## Complexity

| metric | cost |
|---|---|
| time | O(t * min(n, x)) |
| space | O(1) |

Each query runs at most `min(n, x - 1)` multiplications with constant extra memory. The naive full factorial costs the same time but overflows every fixed-width integer.
