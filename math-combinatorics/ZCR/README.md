# ZCR — Zen and the Crush (SPOJ)
https://www.spoj.com/problems/ZCR/

## Problem

N biased coins are tossed at once, and coin i shows heads with probability Pi. The task is the probability that exactly K coins show heads, which Zen calls his luck.

Input: the first line holds T. Each test case starts with a line holding N and K, then a line with N real values Pi. Output: one line per case with the probability, printed to 10 decimal places.

| Quantity | Range |
|---|---|
| Test cases T | 1 ≤ T ≤ 100 |
| Coins N | 1 ≤ N ≤ 1000 |
| Heads K | 0 ≤ K ≤ N |
| Judge time limit | 0.5 s |
| Judge memory limit | 1536 MB |
| Source limit | 50000 B |

The sample, verbatim:

```
Input:
1
3 2
0.0 0.5 1.0

Output:
0.5000000000
```

## Idea

Track the probability of every head count as one small table, and fold in one coin at a time. When a coin with head probability p joins, a state with j heads either stays at j or moves to j+1. Staying means the coin is a tail (factor 1-p); moving means it is a head (factor p). Updating the table from high j down to low j makes each coin count once.

This is the Poisson-binomial DP. A single coin touches at most min(i, K)+1 states, so one case costs O(N·K). The naive route lists all 2^N head and tail patterns, which collapses at N = 1000.

## Why It Works

1. After i coins, the slot for j heads holds the probability of exactly j heads among those i coins. Before any coin, `probabilityByHeads[0]` is 1.
2. Write p for the head probability and q = 1-p for the tail probability. Exactly j heads after the next coin means j heads before and a tail, or j-1 heads before and a head.
3. The update runs downward, so the slots for j heads and j-1 heads still hold their pre-coin values when they are combined.
4. By induction the table after N coins is the complete head-count distribution, so the slot for K heads is the answer.

| Term | Meaning |
|---|---|
| `probabilityByHeads[heads] * tailProbability` | j heads before, new coin is a tail |
| `probabilityByHeads[heads - 1] * headProbability` | j-1 heads before, new coin is a head |
| sum of both | probability of exactly j heads after the coin |

A worked example with N = 3, K = 1 and probabilities 0.2, 0.5, 0.6:

| After coin | P(0 heads) | P(1 head) |
|---|---|---|
| start | 1.000000 | 0.000000 |
| 0.2 | 0.800000 | 0.200000 |
| 0.5 | 0.400000 | 0.500000 |
| 0.6 | 0.160000 | 0.440000 |

Checking the last row by subsets: 0.2·0.5·0.4 + 0.8·0.5·0.4 + 0.8·0.5·0.6 = 0.44, so the program prints 0.4400000000.

## Code

The distribution table holds one double per head count, and every case resets it:

```cpp
    double probabilityByHeads[1001];
```

```cpp
        for (int heads = 0; heads <= headCount; ++heads) {
            probabilityByHeads[heads] = 0.0;
        }
        probabilityByHeads[0] = 1.0;
```

The array bound covers K = 1000, and `probabilityByHeads[0] = 1.0` is the empty set of coins.

One coin updates the table in place, from the highest reachable head count downward:

```cpp
            double tailProbability = 1.0 - headProbability;
            int highestReachable = std::min(coinIndex + 1, headCount);
            for (int heads = highestReachable; heads >= 1; --heads) {
                probabilityByHeads[heads] = probabilityByHeads[heads] * tailProbability
                    + probabilityByHeads[heads - 1] * headProbability;
            }
            probabilityByHeads[0] *= tailProbability;
```

Descending order keeps the two source slots intact, and `std::min(coinIndex + 1, headCount)` skips states above K.

Each case ends by printing the requested slot:

```cpp
        printf("%.10f\n", probabilityByHeads[headCount]);
```

Ten decimals match the sample and stay inside the stated "up to 10 decimal places".

## Complexity

| Phase | Cost |
|---|---|
| Reading one case | O(N) values |
| Updating the table | at most min(i, K)+1 states for coin i, so O(N·K) |
| Printing | O(1) per case |
| Total | O(T·N·K) time, O(K) space |

The worst legal input is 100 cases of 1000 coins with K = 500, about 10^8 table updates. The naive subset enumeration costs O(N·2^N) per case and cannot finish at N = 1000.
