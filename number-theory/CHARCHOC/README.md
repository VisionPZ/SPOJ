# CHARCHOC — Charlie and the Chocolate Factory (SPOJ)

<https://www.spoj.com/problems/CHARCHOC/>

## Problem

You start with `n` empty boxes and run `s` steps numbered `1` through `s`. Each step applies either a fixed ordinary list of box operations or a fixed special list of box operations. A step is special when its index appears in the recursively self-indexed list built from Kuddus primes (primes equal to the sum of two distinct positive squares).

Input holds at most 15 test cases separated by blank lines. Each case gives `n`, `d`, `op1` ordinary operations, `op2` special operations, and `s`. An operation is `1 a b` (add `b` to box `a`), `2 a b` (multiply box `a` by `b`), `3 a b` (swap boxes `a` and `b`), or `4 a` (clear box `a`). Output one line per case with the sum of all boxes modulo `2^64`.

This table lists the stated constraints and judge limits.

| item | bound |
|---|---|
| test cases | at most 15 (equal count per `d`) |
| recursion depth `d` | `1 <= d <= 5` |
| box count `n` | `2 <= n <= 2 * d^2` (at most 50) |
| operations `op1`, `op2` | `0 <= op1, op2 <= 1000` |
| steps `s` | `1 <= s <= 10^8` |
| non-negative inputs | at most 1000 unless stated otherwise |
| judge limits | 10 s, 1536 MB, 50000 B source |

Every parameter stays small except `s`, which reaches `10^8`.

Sample:

```
2 1
5
1 1 1
1 2 1
2 1 2
2 2 3
3 1 2
3
1 1 1
1 2 1
3 1 2
4

2 1
5
1 1 1
1 2 1
2 1 2
2 2 3
3 1 2
3
1 1 1
1 2 1
3 1 2
5
```

Output:

```
119
121
```

## Idea

Think of each whole step as one stamped rubber block that turns the current box list into the next box list. Compile the ordinary list into one affine map `A` and the special list into one affine map `B`, then fast-forward across every ordinary gap between special steps with precomputed powers of `A`.

Walking one step at a time performs up to `10^8` steps and `10^11` operations. Jump-powered affine maps cut the work to `O(S_d * n^2)` per case, where `S_d` is the count of special steps at most `s`.

The problem shrinks from `10^8` simulation steps to a few milliseconds of matrix leaps.

## Why It Works

1. Fermat's two-squares theorem says an odd prime equals `a^2 + b^2` if and only if `p mod 4 == 1`, and the two squares cannot match.
2. The prime `2` equals `1^2 + 1^2`, which uses equal squares, so Kuddus primes are exactly the primes `p == 1 (mod 4)`.
3. Each layer `Special_d` takes `Special_{d-1}[Special_{d-1}[i]]` (1-indexed), so values grow super-exponentially and stay strictly increasing.
4. Up to `10^8`, `Special_1` has `2,880,504` entries (`n = 2`), `Special_2` has `104,342` entries (`n <= 8`), and `Special_3` has `326` entries (`n <= 18`).
5. Since `Special_3[1] = 6229 > 326`, both `Special_4` and `Special_5` have zero entries at most `10^8`, leaving a single power `A^s`.
6. Every operation is affine (linear plus a constant) modulo `2^64`, so an entire step list collapses into an `n x (n + 1)` table.
7. Two `32`-bit limbs give exact `2^64` arithmetic without `long long` extensions on 32-bit targets, while 64-bit targets use native `unsigned long`.

This table maps each key symbol to its role.

| term | meaning |
|---|---|
| `specialLayer1..3` | sorted special step indices up to `maxSieveLimit` |
| `AffineMap` | flat `n x (n + 1)` matrix holding linear part and bias |
| `Affine2` | six-word specialization for `n = 2` and `d = 1` |
| `smallPowers` | precomputed `A^0..A^512` for single-step `d = 1` gaps |
| `lowPowers`, `highPowers` | base-256 power tables for fast `d = 2` gaps |
| `bitPowers` | binary powers `A^(2^k)` for general and fallback gaps |

Tracing the two sample cases with `d = 1` gives `Special_1 = [5, 13, 17, ...]` and ordinary map `v0' = 3*v1 + 3`, `v1' = 2*v0 + 2`.

| step | kind | boxes `(v0, v1)` | sum |
|---|---|---|---|
| 0 | start | `(0, 0)` | `0` |
| 1 | ordinary | `(3, 2)` | `5` |
| 2 | ordinary | `(9, 8)` | `17` |
| 3 | ordinary | `(27, 20)` | `47` |
| 4 | ordinary | `(63, 56)` | `119` |
| 5 | special | `(57, 64)` | `121` |

Sample 1 stops at step 4 with `119`, and sample 2 applies the special map at step 5 to reach `121`.

## Code

The odd-only bitset sieve marks odd composites and collects all primes equal to `1 (mod 4)` up to `limit`.

```cpp
void buildKuddusPrimes(unsigned long limit, std::vector<unsigned long>& kuddusPrimes) {
    kuddusPrimes.clear();
    if (limit < 5UL) {
        return;
    }
    std::size_t halfLimit = static_cast<std::size_t>(limit / 2UL);
    std::vector<unsigned char> isComposite((halfLimit >> 3) + 1, 0);
    for (unsigned long factor = 3UL; factor * factor <= limit; factor += 2UL) {
        std::size_t factorIndex = static_cast<std::size_t>(factor >> 1);
        if ((isComposite[factorIndex >> 3] & (1U << (factorIndex & 7))) == 0) {
            unsigned long start = factor * factor;
            unsigned long step = factor << 1;
            for (unsigned long multiple = start; multiple <= limit; multiple += step) {
                std::size_t multIndex = static_cast<std::size_t>(multiple >> 1);
                isComposite[multIndex >> 3] |= static_cast<unsigned char>(1U << (multIndex & 7));
            }
        }
    }
    for (unsigned long candidate = 5UL; candidate <= limit; candidate += 4UL) {
        std::size_t candIndex = static_cast<std::size_t>(candidate >> 1);
        if ((isComposite[candIndex >> 3] & (1U << (candIndex & 7))) == 0) {
            kuddusPrimes.push_back(candidate);
        }
    }
}
```

It skips even numbers and stores one bit per odd integer, keeping the `10^8` sieve near `6.25 MB`.

This helper builds `Special_d` from `Special_{d-1}` by following 1-based self-indices until an index leaves the array.

```cpp
void buildNextSpecialLayer(const std::vector<unsigned long>& previousLayer,
                           std::vector<unsigned long>& nextLayer) {
    nextLayer.clear();
    std::size_t count = previousLayer.size();
    for (std::size_t idx = 0; idx < count; ++idx) {
        unsigned long oneBasedPos = previousLayer[idx];
        if (oneBasedPos >= 1UL && static_cast<std::size_t>(oneBasedPos - 1UL) < count) {
            nextLayer.push_back(previousLayer[static_cast<std::size_t>(oneBasedPos - 1UL)]);
        } else {
            break;
        }
    }
}
```

Because `previousLayer` is strictly increasing, stopping at the first out-of-range index keeps every entry at most `limit`.

Each input operation updates one row (or swaps two rows) of the affine table directly in place.

```cpp
void applyOp(AffineMap& map, unsigned long opCode, unsigned long firstArg, unsigned long secondArg) {
    int dimension = map.size;
    int firstRow = static_cast<int>(firstArg) - 1;
    if (opCode == 1UL) {
        Word* targetRow = map.rowPtr(firstRow);
        targetRow[dimension] = W64::add(targetRow[dimension], W64::fromUL(secondArg));
    } else if (opCode == 2UL) {
        Word* targetRow = map.rowPtr(firstRow);
        Word factor = W64::fromUL(secondArg);
        for (int col = 0; col <= dimension; ++col) {
            targetRow[col] = W64::mul(targetRow[col], factor);
        }
    } else if (opCode == 3UL) {
        int secondRow = static_cast<int>(secondArg) - 1;
        if (firstRow != secondRow) {
            Word* rowA = map.rowPtr(firstRow);
            Word* rowB = map.rowPtr(secondRow);
            for (int col = 0; col <= dimension; ++col) {
                Word saved = rowA[col];
                rowA[col] = rowB[col];
                rowB[col] = saved;
            }
        }
    } else if (opCode == 4UL) {
        Word* targetRow = map.rowPtr(firstRow);
        for (int col = 0; col <= dimension; ++col) {
            targetRow[col] = W64::zero();
        }
    }
}
```

The guard `firstRow != secondRow` keeps self-swaps safe, and clearing zeros both linear weights and the bias entry.

For `n = 2` and `d = 1`, each gap between consecutive Kuddus primes applies one precomputed `Affine2` block.

```cpp
    for (std::size_t idx = 0; idx < totalSpecial; ++idx) {
        unsigned long currentSpecial = specialSteps[idx];
        if (currentSpecial > testCase.stepCount) {
            break;
        }
        unsigned long gap = currentSpecial - prevStep - 1UL;
        applyGapAffine2(gap, smallPowers, bitPowers, firstBox, secondBox);
        applyAffine2(special, firstBox, secondBox);
        prevStep = currentSpecial;
    }
    unsigned long tailGap = testCase.stepCount - prevStep;
    applyGapAffine2(tailGap, smallPowers, bitPowers, firstBox, secondBox);
    return W64::add(firstBox, secondBox);
```

Ordinary gaps stay under 420 up to `10^8`, so `smallPowers` handles every gap in one four-multiply lookup.

## Complexity

The sieve runs once for the whole input file, and each test case builds its affine maps once before jumping between special steps.

| phase | time | space |
|---|---|---|
| Kuddus sieve up to `S_max` | `O(S_max log log S_max)` | `O(S_max / 16)` bits plus prime list |
| building `A` and `B` | `O((op1 + op2) * n)` | `O(n^2)` |
| `d = 1` (`n = 2`) | `O(S_1)` | `O(1)` |
| `d = 2` (`n <= 8`) | `O(S_2 * n^2)` with base-256 jumps | `O(n^2)` |
| `d = 3` (`n <= 18`) | `O(n^3 log s + S_3 * n^2 log gap)` | `O(n^2 log s)` |
| `d = 4, 5` (`n <= 50`) | `O(n^3 log s)` | `O(n^2 log s)` |

The total cost is `O(S_max log log S_max + sum(n^3 log s + S_d * n^2))` time and `O(S_max / log S_max)` space. Direct simulation would take `O(s * (op1 + op2))`, which reaches `10^11` steps per test case and misses the time limit by orders of magnitude.

Compiling each step into a reusable affine jump keeps worst-case work tiny across every depth `d`.
