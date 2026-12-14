# NCLNE - Naruto and the cloning jutsu (SPOJ)

<https://www.spoj.com/problems/NCLNE/>

## Problem

Naruto arrives alone at t = 1. At every second t = 1..n some of the Narutos leave to fight and each of the rest produces one clone, doubling. The commander records a[t], the number who left at second t. Decide whether the record is possible: at t = n every remaining Naruto must leave, so no cloning happens at or after n.

| item | bound |
|---|---|
| test cases T | up to 20 |
| n | up to 10^6 |
| a[t] | 0 to 2^30 |

Sample:

```
3
3
0 0 4
2
0 5
3
0 1 2
```

Output:

```
Yes
No
Yes
```

## Idea

Keep the population `population`, starting at 1. At second t the observed `leaving` must not exceed it. Before the last second the stayers double, so `population = 2 * (population - leaving)`; at the last second no cloning happens and `leaving` must equal `population`. A population past 2^31 can never shrink back to a legal final value (all observations are at most 2^30), so it is capped at 2^40 instead of using big integers.

## Why It Works

1. The observations determine the population exactly: p(1) = 1 and p(t+1) = 2(p(t) - a[t]).
2. If a[t] > p(t) more Narutos fight than exist, so the record is wrong.
3. At t = n every Naruto fights, so the record is right only when a[n] = p(n).
4. Once p >= 2^31, p(t+1) = 2(p(t) - a[t]) >= 2(p(t) - 2^30) >= p(t) > 2^30 >= a[n], so the answer is already No; the cap at 2^40 preserves that verdict and prevents overflow.

| term | meaning |
|---|---|
| `population` | Narutos alive at the start of a second |
| `leaving` | a[t], the fighters recorded for that second |
| `kCap` | saturation value for a population that can no longer finish validly |

## Code

Core validation:

```cpp
      if (leaving > population) {
        valid = false;
      } else if (index + 1 == count) {
        valid = leaving == population;
      } else {
        population = 2 * (population - leaving);
        if (population > kCap) population = kCap;
      }
```

Checked buffered input:

```cpp
bool readUInt(std::uint32_t &value) {
  char current = 0;
  do {
    if (!nextChar(current)) return false;
  } while (current <= ' ');
  std::uint64_t result = 0;
  while (current > ' ') {
    result = result * 10 + static_cast<std::uint64_t>(current - '0');
    if (!nextChar(current)) break;
  }
  value = static_cast<std::uint32_t>(result);
  return true;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n) | O(1) |
| whole input | O(sum of n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of observations |
| space | O(1), one population counter |
