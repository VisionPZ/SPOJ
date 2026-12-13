# TWINSNOW - Twin Snowflakes (SPOJ)

<https://www.spoj.com/problems/TWINSNOW/>

## Problem

A snowflake has six arms, given in order around the flake, clockwise or counterclockwise, starting at any arm. Two snowflakes are possibly identical when one sequence is a rotation of the other, read in either direction. Given n snowflakes, report whether any pair is possibly identical.

| item | bound |
|---|---|
| n | 1 to 100000 |
| arm length | 0 to 9999999 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
2
1 2 3 4 5 6
3 4 5 6 1 2
```

Output:

```
Twin snowflakes found.
```

## Idea

Reduce every snowflake to one canonical key: the lexicographically smallest of the 12 sequences obtained by rotating the six arms in both directions. Two snowflakes are possibly identical exactly when their keys are equal. Sort the n keys and compare neighbors.

## Why It Works

1. Every legal description of a flake is a rotation of the arm cycle, in one of the two directions, so all 12 candidates are generated and the minimum is a representation-independent key.
2. Equal keys mean two descriptions share one rotation and direction, hence describe the same flake.
3. Sorting puts equal keys next to each other, so any twin pair is detected by one adjacent comparison.
4. Keys of length six make each comparison constant work, and n keys need O(n log n) comparisons.

| term | meaning |
|---|---|
| `arms` | six arm lengths of one snowflake |
| `best` | canonical key of one snowflake |
| `keys` | canonical keys of all snowflakes |

## Code

```cpp
      std::array<int, 6> best = arms;
      for (int direction = 0; direction < 2; direction++) {
        std::array<int, 6> sequence = arms;
        if (direction == 1) std::reverse(sequence.begin(), sequence.end());
        for (int shift = 0; shift < 6; shift++) {
          std::array<int, 6> rotated{};
          for (int arm = 0; arm < 6; arm++) {
            rotated[arm] = sequence[(arm + shift) % 6];
          }
          if (rotated < best) best = rotated;
        }
      }
```

```cpp
    std::sort(keys.begin(), keys.end());
    bool twin = false;
    for (std::size_t index = 1; index < keys.size() && !twin; index++) {
      if (keys[index] == keys[index - 1]) twin = true;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one snowflake | O(1) | O(1) |
| all snowflakes | O(n log n) | O(n) |

| measure | Big O |
|---|---|
| time | O(n log n) |
| space | O(n) |
