# CZ_PROB1 — Summing to a Square Prime (SPOJ)

<https://www.spoj.com/problems/CZ_PROB1/>

## Problem

This problem counts partitions of one special prime. For each query, the rank `n` picks the `n`-th prime that is a sum of two squares, and `k` caps the largest part.

Input: the first line holds `T`, then `T` lines each hold `n` and `k`.

Output: one line per query with `p(S_P2(n), k)` and a trailing newline.

| Quantity | Bound |
|---|---|
| `T` | `0 < T < 501` |
| `n` | `0 < n < 501` |
| `k` | `0 < k < 4`, so `k` is 1, 2, or 3 |
| `S_P2(n)` | `1 < S_P2(n) < 7994` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source limit | 3000 bytes |

Sample input:

```
3
2 2
3 2
5 3
```

Sample output:

```
3
7
85
```

## Idea

A prime splits into two squares exactly when it is 2 or leaves remainder 1 after division by 4. That fact turns the first half of the job into a filter: walk the primes in order and keep the 500 allowed ones.

Counting partitions then works like making change with coins of value 1, 2, and 3. Each coin size adds one layer to a running table, and a query reads a single cell.

The program sieves once, builds the three partition rows once, and answers every query in constant time. The naive way recounts the partitions of each selected prime, which repeats work and costs a factor of the total per query.

## Why It Works

1. Fermat's two-square theorem: an odd prime `p` equals `x^2 + y^2` exactly when `p mod 4 = 1`. The prime `2 = 1^2 + 1^2` adds the first member.
2. The sieve lists primes upward, so the allowed primes land in rank order. `S_P2(1) = 2` and `S_P2(500) = 7993`, which stays below the stated bound 7994.
3. Partitions with largest part at most `k` either avoid `k` or use at least one `k`. This gives `p(a, k) = p(a, k - 1) + p(a - k, k)`, with `p(0, k) = 1`.
4. For `k = 2` the recurrence collapses to `p(a, 2) = a / 2 + 1`. For `k = 3`, each row entry uses the row above and the entry three places back.

| Symbol | Meaning | Value or recurrence |
|---|---|---|
| `S_P2(n)` | `n`-th prime that is 2 or 1 mod 4 | `2, 5, 13, 17, 29, ...` |
| `p(a, 1)` | partitions into ones only | `1` |
| `p(a, 2)` | partitions into ones and twos | `a / 2 + 1` |
| `p(a, 3)` | partitions into ones, twos, and threes | `p(a, 2) + p(a - 3, 3)` |

The table below is script-generated and shows the first eight ranks with all three part limits.

| `n` | `S_P2(n)` | `p(., 1)` | `p(., 2)` | `p(., 3)` |
|---|---|---|---|---|
| 1 | 2 | 1 | 2 | 2 |
| 2 | 5 | 1 | 3 | 5 |
| 3 | 13 | 1 | 7 | 21 |
| 4 | 17 | 1 | 9 | 33 |
| 5 | 29 | 1 | 15 | 85 |
| 6 | 37 | 1 | 19 | 133 |
| 7 | 41 | 1 | 21 | 161 |
| 8 | 53 | 1 | 27 | 261 |

The sample follows the same rows. Rank 2 gives 5 and `p(5, 2) = 3`. Rank 3 gives 13 and `p(13, 2) = 7`. Rank 5 gives 29 and `p(29, 3) = 85`, where `29 = 5^2 + 2^2` and `29 mod 4 = 1`.

## Code

The sieve marks composites up to the constant 8000 and records only the allowed primes, one-based by rank.

```cpp
static void buildSquarePrimes() {
  for (int value = 2; value * value <= MAX_VALUE; ++value)
    if (!composite[value])
      for (int multiple = value * value; multiple <= MAX_VALUE; multiple += value)
        composite[multiple] = 1;
  int primeRank = 0;
  for (int value = 2; value <= MAX_VALUE && primeRank < MAX_PRIME_RANK; ++value)
    if (!composite[value] && (value == 2 || value % 4 == 1))
      squarePrime[++primeRank] = value;
}
```

The partition table fills two rows in one upward pass, so every entry it reads is already final.

```cpp
static void buildPartitions() {
  for (int total = 0; total <= MAX_VALUE; ++total) {
    partitionTwo[total] = total / 2 + 1;
    partitionThree[total] = partitionTwo[total] + (total >= 3 ? partitionThree[total - 3] : 0);
  }
}
```

The hand scanner walks the whole input buffer by index and allocates nothing per number.

```cpp
static int readInt() {
  while (scanPos < inputLength && (inputBuffer[scanPos] < '0' || inputBuffer[scanPos] > '9')) ++scanPos;
  int value = 0;
  while (scanPos < inputLength && inputBuffer[scanPos] >= '0' && inputBuffer[scanPos] <= '9') {
    value = value * 10 + (inputBuffer[scanPos] - '0');
    ++scanPos;
  }
  return value;
}
```

The writer builds digits backwards into a small array, flushes only when the block is full, and appends one newline per answer.

```cpp
static void writeInt(int value) {
  char digits[16];
  int digitCount = 0;
  do {
    digits[digitCount++] = char('0' + value % 10);
    value /= 10;
  } while (value > 0);
  if (outputLength + digitCount + 1 > OUTPUT_BLOCK) flushOutput();
  while (digitCount > 0) outputBuffer[outputLength++] = digits[--digitCount];
  outputBuffer[outputLength++] = '\n';
}
```

The main loop reads each pair, picks the row once, and writes one answer without any search.

```cpp
  int queryCount = readInt();
  for (int query = 0; query < queryCount; ++query) {
    int primeRank = readInt();
    int largestPart = readInt();
    int total = squarePrime[primeRank];
    int answer = largestPart == 1 ? 1 : largestPart == 2 ? partitionTwo[total] : partitionThree[total];
    writeInt(answer);
  }
  flushOutput();
```

## Complexity

Let `M = 8000` be the constant sieve bound and `T` the number of queries.

| Phase | Time | Space |
|---|---|---|
| Sieve and rank filter | `O(M log log M)` | `O(M)` |
| Partition table for `k = 2, 3` | `O(M)` | `O(M)` |
| One query | `O(1)` | `O(1)` |
| All queries | `O(M + T)` | `O(M)` |

Total time is `O(M log log M + T)` and total space is `O(M)`. The buffers add a fixed 128 KiB, and every table is tiny against the 1536 MB limit.

A naive program rebuilds a partition count for each query in `O(a * k)` or worse. It pays `O(T * M)` and repeats work the tables already hold.
