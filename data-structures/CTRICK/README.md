# CTRICK — Card Trick (SPOJ)

<https://www.spoj.com/problems/CTRICK/>

## Problem

A magician arranges `n` cards numbered 1 to `n` in a deck. The procedure is: move the top card to the bottom, then deal the new top card (card 1). Next, move two cards to the bottom one at a time, then deal the new top card (card 2). Continue for all `n` cards. Given `n`, find the initial deck order that makes this procedure produce cards 1 through `n` in order.

Each test case gives `n`. For each, output the initial permutation `a_1 a_2 ... a_n` where `a_1` is the top card.

| item | bound |
|---|---|
| `n` | 1 <= n <= 20 000 |
| test cases `t` | implied small (no explicit bound) |
| judge limit | 11 s, 1536 MB, 50000 B |

Sample input:

```
2
4
5
```

Sample output:

```
2 1 4 3
3 1 4 5 2
```

## Idea

Reconstruct the deck by placing cards in reverse: start with `n` empty slots, then for card k = 1..n, skip k occupied slots (treating placed cards as removed) and put card k into the next empty slot. This is like taking a circular list of free positions and advancing k steps forward for each card.

A Fenwick tree (Binary Indexed Tree) tracks which positions are still free. Each node stores the count of free positions in its range. Finding the k-th free position uses binary search on prefix sums, taking `O(log^2 n)` per card. Total `O(n log^2 n)`. Simulating the card trick directly would require `O(n^2)` per test case, too slow for `n = 20000`.

## Why It Works

1. The reverse construction maps each card to the k-th remaining free slot after advancing past the previous card's position.
2. The Fenwick tree stores each position as 1 (free) or 0 (taken). A prefix sum gives the count of free positions up to any index.
3. Binary search finds the smallest index whose prefix sum equals the target rank k, locating the k-th free position.
4. The advance formula `ahead = (ahead + cardValue) % remaining` tracks the relative offset in the shrinking list of free slots. When it hits 0, it wraps to `remaining`.

This table lists the variables in the per-card loop.

| term | meaning |
|---|---|
| `ahead` | which free slot to fill this round (1-indexed within remaining free slots) |
| `remaining` | how many positions are still free |
| `cardValue` | the card number to place (1 to n) |
| `totalCount` | n, the total number of cards |

Worked example for `n = 4`:

| card value | ahead formula | ahead | remaining | free slots | placed at |
|---|---|---|---|---|---|
| 1 | (1 + 1) % 4 | 2 | 3 | [1,2,3,4] | 2 |
| 2 | (2 + 2) % 3 = 1 | 1 | 2 | [1,3,4] | 1 |
| 3 | (1 + 3) % 2 = 0 → 2 | 2 | 1 | [3,4] | 4 |
| 4 | (2 + 4) % 1 = 0 → 1 | 1 | 0 | [3] | 3 |

Initial deck: `[2, 1, 4, 3]`.

## Code

**Input buffer and digit scanner.** Reads stdin once into a fixed buffer and parses non-negative integers by stepping through characters.

```cpp
  char inputBuffer[1 << 20];
  size_t inputSize = fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
  inputBuffer[inputSize] = 0;
  char* readPos = inputBuffer;
```

A hand-written while loop skips non-digits, then accumulates digit values by multiplying by 10 and subtracting ASCII `'0'`.

**Fenwick tree operations.** The tree lives in a fixed-size global `int bit[maxN]`. Every operation is bounded by `totalCount`, set per test case.

```cpp
void bitUpdate(int idx, int delta) {
  while (idx <= totalCount) {
    bit[idx] += delta;
    idx += idx & -idx;
  }
}

int bitPrefixSum(int idx) {
  int sum = 0;
  while (idx > 0) {
    sum += bit[idx];
    idx -= idx & -idx;
  }
  return sum;
}

int findKthFree(int k) {
  int low = 0, high = totalCount;
  while (high - low > 1) {
    int mid = (low + high) >> 1;
    if (bitPrefixSum(mid) >= k) {
      high = mid;
    } else {
      low = mid;
    }
  }
  return high;
}
```

`bitUpdate` adds 1 during initialization (every position is free) and subtracts 1 after placing a card. `findKthFree` uses binary search with `bitPrefixSum` as the predicate.

**Card placement loop.** One pass per test case, placing cards 1..n into a vector of positions.

```cpp
    totalCount = cardCount;
    memset(bit, 0, sizeof(bit));
    for (int i = 1; i <= totalCount; i++) {
      bitUpdate(i, 1);
    }

    int remaining = totalCount;
    int ahead = 1;
    std::vector<int> answer(totalCount + 1);

    for (int cardValue = 1; cardValue <= totalCount; cardValue++) {
      ahead = (ahead + cardValue) % remaining;
      if (ahead == 0) ahead = remaining;
      remaining--;

      int position = findKthFree(ahead);
      answer[position] = cardValue;
      bitUpdate(position, -1);
    }
```

The BIT is zeroed with `memset` before each test case, then initialized with all ones.

**Output loop.** Converts each integer to decimal digits manually and writes them to a growing output buffer, space-separated per line, followed by a single flush.

```cpp
    for (int i = 1; i <= totalCount; i++) {
      int value = answer[i];
      char digits[6];
      int digitPos = 5;
      digits[digitPos--] = 0;
      while (value > 0) {
        digits[digitPos--] = (value % 10) + '0';
        value /= 10;
      }
      char* digitStart = digits + digitPos + 1;
      while (*digitStart) {
        outputBuffer[outputPos++] = *digitStart;
        digitStart++;
      }
      if (i < totalCount) {
        outputBuffer[outputPos++] = ' ';
      }
    }
    outputBuffer[outputPos++] = '\n';
```

The buffer fits 1 MB, more than enough for 20 000 numbers with spaces (about 189 KB max).

## Complexity

This table describes one test case with `n` cards.

| phase | time | space |
|---|---|---|
| read input | O(n) | O(1) buffer |
| BIT init | O(n log n) | O(n) |
| card placement | O(n log^2 n) | O(n) |
| output | O(n) | O(n) |

Overall time is `O(n log^2 n)`. Space is `O(n)` for the answer vector and the BIT array (40 KB for `maxN = 20001`).

| measure | big O |
|---|---|
| time | O(t * n log^2 n) |
| space | O(n) |

Direct simulation of the deck with a linked list or array shifting would take `O(n^2)` time per test case, which exceeds the limit for `n = 20000`.