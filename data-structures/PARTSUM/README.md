# PARTSUM — Partial Sums (SPOJ)

<https://www.spoj.com/problems/PARTSUM/>

## Problem

A sequence of positive integers and two integers `P` and `K` are given. For every contiguous block, take the sum modulo `P`. The task is to find the smallest such residue that is at least `K`.

Input: the number of cases `T`. Each case starts with `N K P`, followed by `N` values, one per line.

Output: one line per case with the smallest qualifying residue.

| Quantity | Bound |
|---|---|
| Sequence length | `1 <= N <= 100000` |
| Modulus | `P <= 2^31 - 1` |
| Time limit | 10000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
1
7 2 17
12
13
15
11
16
26
11
```

Sample output:

```text
2
```

## Idea

Turn every block sum into a difference of two prefix sums, then keep the prefix sums in an ordered set. For each new prefix, search for the largest earlier prefix that is immediately below the forbidden cutoff. That predecessor gives the smallest residue that still reaches `K`.

Let `prefix` be the running sum modulo `P`. A block ending here has residue `(prefix - earlier) mod P`. We want this residue to be at least `K` and as small as possible. Reading residues as positions on a circle, the best earlier value is the largest one not exceeding `(prefix - K) mod P`, wrapping to the largest value when none is smaller. A sorted set answers that predecessor query in `O(log N)`.

The naive way checks every start and end, which is `O(N^2)` per case.

## Why It Works

1. Every block sum is `prefix[j] - prefix[i-1]` before the modulus.
2. Reducing modulo `P` keeps the prefix values in `[0, P-1]`.
3. For a fixed `prefix`, the residue `(prefix - s) mod P` decreases as `s` moves forward around the circle.
4. The smallest residue at least `K` therefore comes from the largest `s` in the allowed arc, which ends immediately below `(prefix - K) mod P`.
5. If the set has no value in that arc, the arc wraps past zero and the largest stored value is the predecessor.

| Symbol | Meaning |
|---|---|
| `prefixSum` | current prefix sum modulo `P` |
| `threshold` | `(prefixSum - K) mod P` |
| `previousSums` | ordered set of earlier prefix sums |
| `difference` | candidate residue for this endpoint |

For the sample, the prefix sums modulo `17` are `0, 12, 8, 6, 0, 16, 8, 2`. At the last prefix `2`, the threshold is `0`. The largest earlier prefix not above `0` is `0`, so the candidate is `2`. No smaller residue reaches `K = 2`, and the answer is `2`.

## Code

The loop keeps one ordered set per case and updates the best answer.

```cpp
        std::set<long long> previousSums;
        previousSums.insert(0);
        long long prefixSum = 0;
        long long bestAnswer = modulus;
        for (long long elementIndex = 0; elementIndex < length; ++elementIndex) {
            long long elementValue;
            nextInteger(elementValue);
            prefixSum = (prefixSum + elementValue) % modulus;
            long long threshold = (prefixSum - (minimumValue % modulus) + modulus) % modulus;
            std::set<long long>::iterator position = previousSums.upper_bound(threshold);
            if (position == previousSums.begin()) {
                position = previousSums.end();
            }
            --position;
            long long difference = (prefixSum - *position + modulus) % modulus;
            if (difference >= minimumValue && difference < bestAnswer) {
                bestAnswer = difference;
            }
            previousSums.insert(prefixSum);
        }
```

The predecessor step wraps correctly when the allowed arc crosses zero.

```cpp
            std::set<long long>::iterator position = previousSums.upper_bound(threshold);
            if (position == previousSums.begin()) {
                position = previousSums.end();
            }
            --position;
```

The writer appends one answer per case and flushes only when its block fills.

```cpp
void writeInteger(long long value) {
    if (outputFilled + 32 > outputBlockBytes) {
        flushOutput();
    }
    if (value < 0) {
        outputBlock[outputFilled++] = '-';
        value = -value;
    }
    char digits[24];
    int digitCount = 0;
    do {
        digits[digitCount++] = static_cast<char>('0' + value % 10);
        value /= 10;
    } while (value > 0);
    while (digitCount > 0) {
        outputBlock[outputFilled++] = digits[--digitCount];
    }
    outputBlock[outputFilled++] = '\n';
}
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| One prefix update | `O(log N)` | `O(N)` |
| One case | `O(N log N)` | `O(N)` |
| All cases | `O(sum(N) log N)` | `O(N)` |

Total time is `O(N log N)` per case and total space is `O(N)`. The quadratic scan compares every start with every end and pays `O(N^2)`.
