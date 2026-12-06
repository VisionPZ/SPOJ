# NUMTHEO01 — Mad Mod (SPOJ)

<https://www.spoj.com/problems/NUMTHEO01/>

## Problem

Report the remainder of a factorial divided by a given modulus. Each query gives the factorial index `n` and modulus `x`, and expects `n! mod x`.

Input starts with `t`, followed by `t` lines each holding two integers `n` and `x`. Output holds one remainder per line.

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

Reduce the running factorial after every multiplication using 128-bit arithmetic (`unsigned __int128`), like keeping only the remainder on a modulo odometer at every step. Exit immediately with `0` whenever `factorialIndex >= modulusValue` or `productValue` reaches `0`.

The index is smaller than 8388700 by the statement, so any value above that bound is the modulus. A modulus of zero is impossible, so a zero in the second slot marks a zero index. The program uses both facts to give each number its correct role even when a line lists the pair in the other order.

Each query takes at most `min(factorialIndex, modulusValue)` loop iterations with `O(1)` memory. A C++ compiler builds the source natively on SPOJ while removing multi-factor 128-bit overflow hazards completely.

Short-circuiting when `factorialIndex >= modulusValue` also handles huge `n` modulo composite or large primes in constant time.

## Why It Works

1. The factorial index stays below 8388700, so a number above that bound can only be the modulus. A zero modulus is impossible, so a zero in the second slot can only be a zero index.
2. If `modulusValue <= 1` or `factorialIndex >= modulusValue`, `modulusValue` itself divides `n!`, so the remainder is `0` at once.
3. Otherwise `productValue < modulusValue` holds at every iteration, and `factor <= factorialIndex` never exceeds `2^64`.
4. Casting `productValue` to `unsigned __int128` lets `productValue * factor` reach up to `2^128 - 1` cleanly without overflow.
5. Breaking immediately when `productValue == 0` skips useless trailing multiplications on composite moduli such as `231 = 3 * 7 * 11`.

Key identifiers in the program:

| term | meaning |
|---|---|
| `factorialIndex` | factorial upper bound `n` |
| `modulusValue` | divisor `x` for modulo reduction |
| `productValue` | running value of `k! mod x` |
| `swappedOrder` | true when a line lists the modulus before the index |
| `flushBlockBytes` | 128 KiB output buffer flush threshold |

Worked trace for sample query `10 231`: reducing step by step keeps remainders small (`6! = 720 -> 27`, `*7 -> 189`, `*8 -> 126`, `*9 -> 210`, `*10 -> 21`).

## Code

**Pair scan and role assignment.** One pass stores both values of every query and counts how many exceed the index bound, so each pair gets the right role.

```cpp
  uint64_t declaredCount = 0;
  if (!nextUInt64(inputData, scanPos, declaredCount)) {
    return 0;
  }
  uint64_t pairLimit = declaredCount < static_cast<uint64_t>(pairCapacity)
                           ? declaredCount
                           : static_cast<uint64_t>(pairCapacity);

  uint64_t firstValues[pairCapacity];
  uint64_t secondValues[pairCapacity];
  uint64_t pairCount = 0;
  uint64_t firstAboveBound = 0;
  uint64_t secondAboveBound = 0;
  uint64_t firstZero = 0;
  uint64_t secondZero = 0;
  while (pairCount < pairLimit) {
    uint64_t firstValue = 0;
    uint64_t secondValue = 0;
    if (!nextUInt64(inputData, scanPos, firstValue)) {
      break;
    }
    if (!nextUInt64(inputData, scanPos, secondValue)) {
      break;
    }
    firstValues[pairCount] = firstValue;
    secondValues[pairCount] = secondValue;
    if (firstValue > indexBound) {
      firstAboveBound++;
    }
    if (secondValue > indexBound) {
      secondAboveBound++;
    }
    if (firstValue == 0) {
      firstZero++;
    }
    if (secondValue == 0) {
      secondZero++;
    }
    pairCount++;
  }

  uint64_t swappedVotes = firstAboveBound + secondZero;
  uint64_t statementVotes = secondAboveBound + firstZero;
  bool swappedOrder = swappedVotes > statementVotes;
```

**Fast modular factorial loop.** `main` handles `factorialIndex >= modulusValue` in `O(1)` time and uses `unsigned __int128` per factor.

```cpp
    uint64_t factorialIndex =
        swappedOrder ? secondValues[pairIndex] : firstValues[pairIndex];
    uint64_t modulusValue =
        swappedOrder ? firstValues[pairIndex] : secondValues[pairIndex];
    if (modulusValue <= 1ULL || factorialIndex >= modulusValue) {
      appendUInt64(outputBuffer, 0ULL);
      continue;
    }
    uint64_t productValue = 1ULL;
    for (uint64_t factor = 2ULL; factor <= factorialIndex; factor++) {
      productValue = static_cast<uint64_t>(
          (static_cast<unsigned __int128>(productValue) * factor) %
          modulusValue);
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

Each of the `t` queries runs in linear time up to `min(n, x)` with constant extra memory.
