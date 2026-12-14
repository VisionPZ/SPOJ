# PATHEADS - Party Heads (SPOJ)

<https://www.spoj.com/problems/PATHEADS/>

## Problem

N cows (N up to 100000) sit in a circle, each carrying a number Ai (1 to 1000000). Cow i walks around and pats every other cow j whose number Aj divides Ai. For each cow, count the other cows she pats.

| item | bound |
|---|---|
| N | 1 to 100000 |
| Ai | 1 to 1000000 |

Sample:

```
5
2
1
2
3
4
```

Output:

```
2
0
2
1
3
```

## Idea

Count how often each value occurs. For every value d that occurs, add its frequency to every multiple of d. The accumulated total at a value v is then the number of cows whose value divides v, including cow i herself, so the answer is that total minus one.

## Why It Works

1. Cow j is patted by cow i exactly when Aj divides Ai.
2. The sieve visits each occurring value d and adds `frequency[d]` to exactly the multiples of d, so `pats[v]` equals the sum of `frequency[d]` over all d dividing v.
3. Every cow whose value divides Ai contributes once, and cow i always contributes because Ai divides Ai.
4. Subtracting that single self count leaves the number of other cows patted.

| term | meaning |
|---|---|
| `frequency` | cows carrying each value |
| `pats` | cows whose value divides each value |

## Code

```cpp
  for (int divisor = 1; divisor <= largest; divisor++) {
    int many = frequency[divisor];
    if (many == 0) continue;
    for (int multiple = divisor; multiple <= largest; multiple += divisor) {
      pats[multiple] += many;
    }
  }
```

```cpp
  for (int index = 0; index < cowCount; index++) {
    std::printf("%d\n", pats[values[index]] - 1);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(M log M) | O(M) |
| total | O(N + M log M) | O(M) |

M is the largest Ai, at most 1000000.
