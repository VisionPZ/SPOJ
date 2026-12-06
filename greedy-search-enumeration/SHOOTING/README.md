# SHOOTING — Emmons (SPOJ)

<https://www.spoj.com/problems/SHOOTING/>

## Problem

Fire every bullet once and hit every target at least once. A target hit by bullets with values `x1 ... xk` ends with counter `1 * x1 * ... * xk`, and the score is the sum of the `m` counters. Return the largest possible score.

Input starts with the number of test cases. Each case gives `n m`, then the `n` bullet values on the next line. Output one integer per case.

| item | bound |
|---|---|
| bullets n | 1 to 2000 |
| targets m | 1 to n |
| bullet value | absolute value below 10000 |
| test cases | at most 50 |
| judge limit | 10000 ms, 1536 MB |

Sample input:

```
3
10 2
0 -1 -2 0 1 2 3 2 10 1
10 3
0 -1 -2 0 1 2 3 2 10 1
5 3
10 0 0 -1 -1
```

Sample output:

```
240
241
11
```

## Idea

Treat the targets as boxes that multiply their bullets: a box with many large bullets is worth far more than many small boxes. So give one target the valuable bullets and fill the other targets with the cheapest leftovers.

The program sorts the positive bullets and the magnitudes of the negative bullets. It then enumerates two cut points: how many of the smallest positive bullets and how many of the smallest-magnitude negative bullets stay outside the big target. Every such shape is scored exactly, and the best score wins.

The leftovers become single targets, pairs of negatives, and zero targets. A zero target absorbs any number of leftovers at score zero. A pair of negatives makes a positive counter, and a single 1 makes a counter of 1.

A bullet with value 9999 repeated 2000 times gives an answer with 8000 digits, so the program multiplies big integers in base one billion. Fitting the result in 64 bits is impossible, and that is why this solution is C++ with a small big-integer type.

The shape count is quadratic in `n`, and exact big products are computed only for the few shapes that can still win.

## Why It Works

1. Each target contributes the product of its bullets, and the score is the sum over targets.
2. Two positive blocks with products at least 2 can merge without lowering the sum: `p * q >= p + q`.
3. Therefore one block holds the valuable bullets, and every other block is a singleton, a pair of negative bullets, or a zero block.
4. Moving a bullet out of the big target costs its factor. The cheapest bullets to remove are the smallest positive values and the smallest negative magnitudes.
5. The count of negative bullets left in the big target decides its sign, and the program tries both parities.
6. A zero block can swallow leftover bullets at score zero, so zeros are free blocks.
7. Every partition in this family is visited, so the largest score found is the true optimum.

| term | meaning |
|---|---|
| `positivePrefix` | sum of the smallest positive bullets taken out |
| `negativePrefix` | sum of the negative magnitudes used as single targets |
| `pairSum` | sum of products of adjacent negative pairs |
| `positiveCapSuffix` | product of the remaining positives, capped for comparison |
| `positiveLogSuffix` | base-10 logarithm of the same product |
| `Big` | exact big integer used for the final answer |

For the first sample, the big target takes `-1, -2, 1, 2, 3, 2, 10, 1`. Its product is `240`. The other target takes `0, 0` and scores `0`. The total is `240`.

## Code

**Big integer scaling.** Suffix products grow by one small factor at a time.

```cpp
    void multiplySmall(long long factor) {
        if (factor == 0 || digit.empty()) {
            digit.clear();
            return;
        }
        unsigned long long carry = 0;
        for (size_t i = 0; i < digit.size(); i++) {
            unsigned __int128 current = (unsigned __int128)(unsigned int)digit[i] * (unsigned long long)factor + carry;
            digit[i] = (int)(current % (unsigned __int128)BASE);
            carry = (unsigned long long)(current / (unsigned __int128)BASE);
        }
        while (carry) {
            digit.push_back((int)(carry % (unsigned long long)BASE));
            carry /= (unsigned long long)BASE;
        }
        trim();
    }
```

The carry stays inside 128 bits.
Each suffix product is built from the right.
The base is one billion, so printing is easy later.

**Big integer product.** Two large suffix products are multiplied only for candidate shapes that can win.

```cpp
    static Big multiply(const Big &left, const Big &right) {
        Big result;
        if (left.digit.empty() || right.digit.empty()) return result;
        result.digit.assign(left.digit.size() + right.digit.size(), 0);
        for (size_t i = 0; i < left.digit.size(); i++) {
            unsigned long long carry = 0;
            unsigned long long currentLeft = (unsigned long long)(unsigned int)left.digit[i];
            for (size_t j = 0; j < right.digit.size(); j++) {
                unsigned __int128 current = (unsigned __int128)currentLeft * (unsigned int)right.digit[j]
                                          + (unsigned int)result.digit[i + j] + carry;
                result.digit[i + j] = (int)(current % (unsigned __int128)BASE);
                carry = (unsigned long long)(current / (unsigned __int128)BASE);
            }
            size_t position = i + right.digit.size();
            while (carry) {
                unsigned __int128 current = (unsigned __int128)(unsigned int)result.digit[position] + carry;
                result.digit[position] = (int)(current % (unsigned __int128)BASE);
                carry = (unsigned long long)(current / (unsigned __int128)BASE);
                position++;
            }
        }
        result.trim();
        return result;
    }
```

The inner loop multiplies one digit of the left operand by every digit of the right one.
The carry runs to the next digit.
The result length is the sum of the operand lengths.

**Shape enumeration.** Each shape is one big target plus small targets. Zeros give free blocks, and negative pairs give positive blocks.

```cpp
    template <typename Emit>
    void enumerateCandidates(Emit emit) const {
        int extraGroups = targetGroups - 1;
        if (extraGroups == 0) {
            if (zeroCount == 0) {
                bool negativeSign = (negativeCount & 1) != 0;
                emit(0, 0, 0, negativeSign);
            }
            return;
        }
        if (zeroCount == 0) {
            int blockBudget = extraGroups;
            int maxPositives = min(positiveCount, blockBudget);
            for (int takenPositives = 0; takenPositives <= maxPositives; takenPositives++) {
                int low = max(0, blockBudget - takenPositives);
                int high = min(negativeCount, 2 * (blockBudget - takenPositives));
                for (int takenNegatives = low; takenNegatives <= high; takenNegatives++) {
                    if (takenPositives >= positiveCount && takenNegatives >= negativeCount) continue;
                    int singleNegatives = 2 * (blockBudget - takenPositives) - takenNegatives;
                    long long smallScore = positivePrefix[takenPositives] - negativePrefix[singleNegatives]
                                         + pairSum(singleNegatives, takenNegatives);
                    bool negativeSign = ((negativeCount - takenNegatives) & 1) != 0;
                    emit(takenPositives, takenNegatives, smallScore, negativeSign);
                }
            }
        } else {
            int maxPositives = min(positiveCount, extraGroups - 1);
            for (int takenPositives = 0; takenPositives <= maxPositives; takenPositives++) {
                int maxBlockNegatives = min(negativeCount, 2 * (extraGroups - takenPositives));
                for (int blockNegatives = 0; blockNegatives <= maxBlockNegatives; blockNegatives++) {
                    int halfCount = (blockNegatives + 1) / 2;
                    int nonzeroBlocks = max(extraGroups - zeroCount, takenPositives + halfCount);
                    if (nonzeroBlocks > extraGroups - 1) continue;
                    int singleNegatives = 2 * (nonzeroBlocks - takenPositives) - blockNegatives;
                    if (singleNegatives < 0 || singleNegatives > blockNegatives) continue;
                    for (int absorbed = 0; absorbed <= 1; absorbed++) {
                        int takenNegatives = blockNegatives + absorbed;
                        if (takenNegatives > negativeCount) continue;
                        if (takenPositives >= positiveCount && takenNegatives >= negativeCount) continue;
                        long long blockScore;
                        if (absorbed == 0) {
                            blockScore = -negativePrefix[singleNegatives] + pairSum(singleNegatives, takenNegatives);
                        } else {
                            blockScore = -negativePrefix[singleNegatives] + pairSum(singleNegatives + 1, takenNegatives);
                        }
                        long long smallScore = positivePrefix[takenPositives] + blockScore;
                        bool negativeSign = ((negativeCount - takenNegatives) & 1) != 0;
                        emit(takenPositives, takenNegatives, smallScore, negativeSign);
                    }
                }
            }
        }
    }
```

`takenPositives` counts the smallest positives that leave the big target.
`takenNegatives` counts the negative magnitudes that leave, and `singleNegatives` counts the unpaired ones.
The remaining negatives form pairs, and `pairSum` adds their products.

**Final choice.** Shapes with a moderate main product are compared in 128 bits, and huge products use the big integers.

```cpp
        __int128 bestScore = 0;
        bool haveBest = false;
        if (havePositiveExact) { bestScore = positiveBestExact; haveBest = true; }
        if (haveNegativeExact) {
            if (!haveBest || negativeBestExact > bestScore) {
                bestScore = negativeBestExact;
                haveBest = true;
            }
        }
        if (haveSmallCase) {
            __int128 candidate = (__int128)smallCaseScore;
            if (!haveBest || candidate > bestScore) {
                bestScore = candidate;
                haveBest = true;
            }
        }
        if (!haveBest) return "0";
        if (bestScore < 0) {
            unsigned __int128 magnitude = (unsigned __int128)(-(bestScore + 1)) + 1;
            return "-" + Big::fromUnsigned128(magnitude).toText();
        }
        return Big::fromUnsigned128((unsigned __int128)bestScore).toText();
```

`positiveBestExact` and `negativeBestExact` hold the best scores that fit in 128 bits.
Huge positive and huge negative shapes were already resolved with `Big` before this point.
The winner is converted to text once.

## Complexity

| phase | time | space |
|---|---|---|
| reading and sorting | O(n log n) | O(n) |
| shape enumeration | O(n^2) shape checks | O(n) tables |
| exact scoring | K big products of D digits | O(n D) digits |
| output | O(D) per case | O(D) |

The total is O(n^2) shape checks plus K big multiplications on numbers of up to D digits, and the space is O(n D) digits. K counts the near-maximum shapes that still need an exact product.

| measure | Big O |
|---|---|
| time | O(n^2 + K * M(D)) |
| space | O(n D) |

The naive subset dynamic program uses 3 to the power of n transitions and cannot run for n = 2000.
