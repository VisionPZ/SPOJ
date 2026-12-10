# GIRLSNBS — Girls and Boys (SPOJ)

<https://www.spoj.com/problems/GIRLSNBS/>

## Problem

Arrange G girls and B boys in one row minimizing the longest run of one gender. Input lines are `G B` pairs terminated by `-1 -1`; output the minimum longest run per pair.

| item | bound |
|---|---|
| G, B | 0 to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
10 10
5 1
0 1000
-1 -1
```

Output:

```
1
3
1000
```

## Idea

Spread the more numerous gender into the gaps around the other one. With `larger` students of one gender and `smaller` of the other, there are `smaller + 1` gaps (before, between and after), so the best longest run is `ceil(larger / (smaller + 1))`, computed as `(larger + smaller) / (smaller + 1)`. If one gender is absent, the answer is the other count.

## Why It Works

1. Any arrangement has at most `smaller + 1` groups of the more numerous gender, so some group has at least the ceiling.
2. That bound is achievable by distributing the majority students as evenly as possible among the gaps.
3. With one gender empty there is nothing to interleave.

| term | meaning |
|---|---|
| `larger` | max of G and B |
| `smaller` | min of G and B |
| `(larger + smaller) / (smaller + 1)` | integer ceiling of the ratio |

## Code

```cpp
    const int larger = std::max(girls, boys);
    const int smaller = std::min(girls, boys);
    const int answer = smaller == 0 ? larger : (larger + smaller) / (smaller + 1);
    std::printf("%d\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one pair | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(input lines) |
| space | O(1) |
