# LCKYCONT — Lucky Controller (SPOJ)

<https://www.spoj.com/problems/LCKYCONT/>

## Problem

A ticket is a number written with an even number of digits, leading zeros allowed. It is lucky when the digit sum of its left half equals the digit sum of its right half. A pack holds k consecutive tickets, and its first ticket is equally likely to be any number from a to b. Print the expected number of lucky tickets in the pack as an irreducible fraction.

Input starts with the number of tests n. Each test gives a, b and k. Output one expected value per test, as `numerator/denominator`, or a plain integer when the denominator is one.

| Item | Bound |
|---|---|
| digits d | even, at least 2, at most 12 (`b < 10^12`) |
| a, b | `0 <= a <= b < 10^12` |
| k | `1 <= k <= 100000` |
| a, b, b+k | all written with the same d digits, leading zeros allowed |
| judge limits | 1.562 s, 1536 MB, 50000 B source |

Sample input:

```
3
0123 4567 150
10 10 20
4000 4999 11
```

Sample output:

```
6519/635
2
103/125
```

## Idea

The aha moment: we never enumerate pack starts. The expected number of lucky tickets is a sum over tickets of how many starts would include that ticket, so one pass over the ticket line replaces a trillion windows. The analogy is crossing names off a list: count how often each name is covered instead of checking every window.

A ticket t belongs to the pack for exactly `c(t) = min(t, b) - max(t - k + 1, a) + 1` starts. So the answer is `sum(lucky(t) * c(t)) / (b - a + 1)`. Rewriting the window sum with prefix counts `P(x)` (lucky tickets up to x) and `Q(x) = sum(P(u))` gives `Q(b+k-1) - Q(a+k-2) - Q(b-1) + Q(a-2)`. Each `Q(x)` equals `(x+1)*P(x) - sum(t*lucky(t))`.

A digit scan computes both `P(x)` and the weighted sum. At each position we try every digit smaller than the bound's digit and leave the rest free. Precomputed digit-sum tables count the free completions whose half-sums match, so each choice costs O(1). Cost per test is O(d * 10) with d at most 12. The naive way checks every start and every ticket, up to 10^17 tickets.

Takeaway: a sum over windows becomes a weighted sum over tickets, and digit-sum tables make each weight count in constant time.

## Why It Works

1. Linearity of expectation: the expected count is the sum over tickets of the probability that the ticket is in the pack.
2. The start is uniform on [a, b], so ticket t is included for exactly `c(t)` starts.
3. Summing over lucky tickets, the numerator is `sum(lucky(t) * c(t))` on [a, b+k-1].
4. Summing windows by parts gives `sum_{s=a}^{b} P(s+k-1) = Q(b+k-1) - Q(a+k-2)` and `sum_{s=a}^{b} P(s-1) = Q(b-1) - Q(a-2)`.
5. `P(u)` appears in `Q(x)` exactly `x - u + 1` times, so `Q(x) = (x+1)*P(x) - S(x)` with `S(x) = sum(t * lucky(t))`.
6. In a digit scan, fixing a smaller digit frees the suffix. Luck needs equal half-sums, and `W[remaining][sum]` counts suffixes reaching a given sum.
7. Intermediate prefix products reach 10^23 while the final numerator stays near 10^17, so the code uses 128-bit integers.

| Term | Meaning |
|---|---|
| `c(t)` | starts whose pack contains ticket t |
| `P(x)` | lucky tickets from 0 to x |
| `S(x)` | `sum(t * lucky(t))` from 0 to x |
| `Q(x)` | `(x + 1) * P(x) - S(x)` |
| numerator | `Q(b+k-1) - Q(a+k-2) - Q(b-1) + Q(a-2)` |
| denominator | `b - a + 1` |

Worked example with a=10, b=15, k=3 and d=2. Only ticket 11 is lucky, and two starts cover it, so the numerator is 2 over the denominator 6.

| ticket t | lucky? | starts covering t, c(t) | contribution |
|---|---|---|---|
| 10 | no | 1 | 0 |
| 11 | yes | 2 | 2 |
| 12 | no | 3 | 0 |
| 13 | no | 3 | 0 |
| 14 | no | 3 | 0 |
| 15 | no | 3 | 0 |
| 16 | no | 2 | 0 |
| 17 | no | 1 | 0 |

The table totals 2/6, which reduces to 1/3.

## Code

The 128-bit accumulator, because intermediate prefix products outgrow 64 bits:

```
using i128 = __int128_t;
```

Digit-sum counts for one half, built once per distinct digit count:

```
        ways[0][0] = 1;
        for (int length = 1; length <= halfCount; ++length)
            for (int sum = 0; sum <= 9 * length; ++sum)
                for (int digit = 0; digit <= 9 && digit <= sum; ++digit)
                    ways[length][sum] += ways[length - 1][sum - digit];
```

Free completions and the value sums they contribute:

```
                for (int value = 0; value <= 9 * remain; ++value) {
                    if (ways[remain][value] == 0) continue;
                    int needed = base + value;
                    if (needed > 9 * halfCount) continue;
                    countTotal += (i128)ways[remain][value] * ways[halfCount][needed];
                    firstTotal += (i128)digitWeight[remain][value] * firstGeometric * ways[halfCount][needed];
                    secondTotal += (i128)ways[remain][value] * digitWeight[halfCount][needed] * secondGeometric;
                }
```

The digit scan that counts and totals every lucky number below the bound:

```
            for (int chosen = 0; chosen < current; ++chosen) {
                if (position < halfCount) {
                    int leftRemain = halfCount - 1 - position;
                    int base = firstSum + chosen;
                    if (base > 9 * halfCount) continue;
                    i128 blockCount = completionCount[leftRemain][base];
                    if (blockCount == 0) continue;
                    i128 suffix = completionFirst[leftRemain][base] + completionSecond[leftRemain][base];
                    sumValue += ((i128)prefixValue * 10 + chosen) * pow10[remain] * blockCount + suffix;
                    count += (long long)blockCount;
                } else {
                    int rightRemain = digitCount - 1 - position;
                    int needed = firstSum - (secondSum + chosen);
                    if (needed < 0 || needed > 9 * rightRemain) continue;
                    i128 blockCount = ways[rightRemain][needed];
                    if (blockCount == 0) continue;
                    long long geometric = (pow10[rightRemain] - 1) / 9;
                    i128 suffix = (i128)digitWeight[rightRemain][needed] * geometric;
                    sumValue += ((i128)prefixValue * 10 + chosen) * pow10[rightRemain] * blockCount + suffix;
                    count += (long long)blockCount;
                }
            }
```

The window sum written as four prefix queries:

```
        auto doublePrefix = [&](long long bound) -> i128 {
            if (bound < 0) return 0;
            pair<long long, i128> stats = counter.prefixStats(bound);
            return (i128)(bound + 1) * stats.first - stats.second;
        };
        i128 numerator = (doublePrefix(high + pack - 1) - doublePrefix(low + pack - 2))
                       - (doublePrefix(high - 1) - doublePrefix(low - 2));
        long long denominator = high - low + 1;
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Precompute per distinct d | O(h * (9h)^2), h = d/2 at most 6 | O(h * 9h) |
| One prefix query | O(d * 10) | O(1) |
| One test, four queries | O(d * 10) | O(1) |
| Whole input, n tests | O(n * d * 10) | O(1) |

Big O is O(n * d), linear in the input size because d is at most 12. Naive enumeration is O((b - a + 1) * k), up to 10^17 checks per test.
