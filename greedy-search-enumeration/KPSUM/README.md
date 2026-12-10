# KPSUM — The Sum (SPOJ)

<https://www.spoj.com/problems/KPSUM/>

## Problem

Write the numbers 1, 2, 3, ..., N side by side as one long digit string, then place `+` and `-` alternately between adjacent digits and evaluate the expression. For every N in the input, print that value. A line with 0 ends the input.

For N = 12 the string is `123456789101112` and the expression is `+1-2+3-4+5-6+7-8+9-1+0-1+1-1+2 = 5`.

| item | bound |
|---|---|
| N | 1 to 10 to the 15 |
| input lines | at most 40 |
| judge limit | 0.114 s, 1536 MB, 50000 B source |

Sample:

```
12
0
```

Output:

```
5
```

## Idea

Think of the long string as a ledger: every digit is added or subtracted by its position, so the answer is a sum of digit contributions with alternating signs. Numbers with the same digit count form one block, and inside a block the sign pattern repeats with a fixed period.

So I never build the string. For each digit length I count how often every digit appears at every position, using the classic place-value counting formula. One block contributes a signed digit sum, and the sign of the whole block comes from how many digits came before it.

Trying to build the string would need about 10 to the 16 characters at the limit.

## Why It Works

1. The value is `Σ (−1)^j d_j` over the digits `d_j` of the concatenation, in order.
2. Inside a block of L-digit numbers the first digit of each number sits at a fixed offset, so every number of the block has the same sign pattern of length L.
3. For even L the block sign repeats identically for every number, so the block contributes `Σ alt(k)`.
4. For odd L the sign flips per number, so the block contributes `Σ (−1)^k alt(k)`.
5. `alt(k)` is a linear function of the digits, so a range sum of `alt` is a weighted sum of per-position digit totals.
6. The per-position digit total over `[0, X]` follows from the place-value cycle: `higher·45·place + cur(cur−1)/2·place + cur·(lower+1)`.
7. The parity factor `(−1)^k` depends only on the last digit, so it splits the range by last digit.

| term | meaning |
|---|---|
| `digitSumAt` | total of the digit at one position over `[0, limit]` |
| `alternatingSum` | `Σ alt(k)` over a block |
| `parityWeightedSum` | `Σ (−1)^k alt(k)` over a block |
| `digitsBefore` | number of digits printed before the block |

A worked trace for N = 12:

| block | numbers | digits before | contribution |
|---|---|---|---|
| 1 | 1 to 9 | 0 | 1−2+3−4+5−6+7−8+9 = 5 |
| 2 | 10 to 12 | 9 | −1+0−1+1−1+2 = 0 |
| total | | | 5 |

## Code

**Place-value digit totals.** One position of a decimal representation counted over `[0, limit]`.

```cpp
static int64_t digitSumAt(int64_t limit, int length, int position) {
  if (limit < 0) return 0;
  const int64_t place = power10[length - position - 1];
  const int64_t higher = limit / (place * 10);
  const int64_t current = (limit / place) % 10;
  const int64_t lower = limit % place;
  int64_t total = higher * 45 * place;
  total += current * (current - 1) / 2 * place;
  total += current * (lower + 1);
  return total;
}
```

The three terms are the complete cycles above the position, the partial cycle of the current digit, and the running part of that digit.

**Even-length blocks.** The plain alternating digit sum over a range.

```cpp
static int64_t alternatingSum(int64_t low, int64_t high, int length) {
  int64_t total = 0;
  for (int position = 0; position < length; position++) {
    const int64_t count = digitSumAt(high, length, position)
                          - digitSumAt(low - 1, length, position);
    if (position % 2 == 0) total += count;
    else total -= count;
  }
  return total;
}
```

Each position contributes its digit total with the sign of that position.

**Odd-length blocks.** The parity factor depends only on the last digit, so the range is split by it.

```cpp
static int64_t parityWeightedSum(int64_t low, int64_t high, int length) {
  const int64_t lastSign = (length % 2 == 1) ? 1 : -1;
  int64_t total = 0;
  for (int lastDigit = 0; lastDigit <= 9; lastDigit++) {
    int64_t highPrefix = high / 10;
    if (lastDigit > high % 10) highPrefix -= 1;
    int64_t lowPrefix = (low - lastDigit + 9) / 10;
    if (lowPrefix < 0) lowPrefix = 0;
    if (lowPrefix > highPrefix) continue;
    int64_t prefixAlt = 0;
    for (int position = 0; position < length - 1; position++) {
      const int64_t count = digitSumAt(highPrefix, length - 1, position)
                            - digitSumAt(lowPrefix - 1, length - 1, position);
      if (position % 2 == 0) prefixAlt += count;
      else prefixAlt -= count;
    }
    const int64_t count = highPrefix - lowPrefix + 1;
    int64_t contribution = prefixAlt + lastSign * int64_t(lastDigit) * count;
    if (lastDigit % 2 == 0) total += contribution;
    else total -= contribution;
  }
  return total;
}
```

For a fixed last digit the prefix range is a plain interval, and its own alternating sum is computed the same way.

**Block sweep.** Every digit length is handled in turn, with the running digit count deciding its sign.

```cpp
static int64_t solve(int64_t value) {
  int64_t total = 0;
  int64_t digitsBefore = 0;
  for (int length = 1; length <= 16; length++) {
    const int64_t low = power10[length - 1];
    if (value < low) break;
    int64_t high = power10[length] - 1;
    if (high > value) high = value;
    const int64_t parity = digitsBefore % 2;
    int64_t contribution;
    if (length % 2 == 0) {
      contribution = alternatingSum(low, high, length);
    } else {
      contribution = parityWeightedSum(low, high, length);
      if (low % 2 == 1) contribution = -contribution;
    }
    if (parity == 0) total += contribution;
    else total -= contribution;
    digitsBefore += 9 * low * length;
  }
  return total;
}
```

The last block is partial, but the same code handles it because the range is clipped at `value`.

## Complexity

| phase | time | space |
|---|---|---|
| one block | O(L) positions, O(10 L) for odd L | O(1) |
| all blocks | O(L²) with L ≤ 16 | O(1) |
| output | O(1) per line | one buffer |

| measure | Big O |
|---|---|
| time per query | O(L²) |
| space | O(1) |

A direct construction would cost O(N log N) time and memory, which is impossible at N = 10 to the 15.
