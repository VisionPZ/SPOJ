# PPATH — Prime Path (SPOJ)

<https://www.spoj.com/problems/PPATH/>

## Problem

Find the minimum number of one-digit changes that turn a four-digit prime into another four-digit prime, where every intermediate number is prime and the first digit stays nonzero. Print `Impossible` when no path exists.

Input is T pairs of four-digit primes. Output one line per pair.

| item | bound |
|---|---|
| cases | at most 100 |
| numbers | four-digit primes |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
1033 8179
1373 8017
1033 1033
```

Output:

```
6
7
0
```

## Idea

The four-digit primes are the nodes of a graph, and two primes are adjacent when they differ in exactly one digit. Breadth-first search from the start prime finds the shortest path to the target, with a distance array indexed by the number itself.

## Why It Works

1. Each legal digit change is one edge, so path length equals the number of pasted digits.
2. Breadth-first search visits nodes in nondecreasing distance, so the first time the target is reached is optimal.
3. The distance array indexed by the prime avoids hashing and detects repeats.
4. Waiting primes are queued, so every reachable prime is explored once.

| term | meaning |
|---|---|
| `isPrime` | sieve flags for 1000 to 9999 |
| `distance` | shortest cost from the start |
| `pending` | breadth-first queue |

## Code

```cpp
    for (int position = 0; position < 4; position++) {
      const int digit = (current / powers[position]) % 10;
      const int base = current - digit * powers[position];
      for (int replacement = 0; replacement <= 9; replacement++) {
        if (position == 0 && replacement == 0) continue;
        if (replacement == digit) continue;
        const int next = base + replacement * powers[position];
        if (!isPrime[next] || distance[next] >= 0) continue;
        distance[next] = distance[current] + 1;
        if (next == goal) return distance[next];
        pending.push(next);
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(primes times 40) | O(10000) |
| all queries | O(T times 10000) | O(10000) |

| measure | Big O |
|---|---|
| time | O(T times 4 times 10 times P), P = 1061 primes |
| space | O(10000) |
