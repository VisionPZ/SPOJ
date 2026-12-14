# OPBIT — Operation bits (SPOJ)

<https://www.spoj.com/problems/OPBIT/>

## Problem

The task is to combine every gap between adjacent perfect squares inside a range: take the bitwise AND of all gaps, take the bitwise XOR of all gaps, and AND those two numbers together.

The first line holds T, the number of cases. Each of the next T lines holds two perfect squares a and b with 0 < a ≤ b. For each case print the key on its own line.

| item | bound |
|---|---|
| cases T | up to 1000 |
| a, b | perfect squares, a ≤ b ≤ 10^6 |

| limit | value |
|---|---|
| time | 0.1 s |
| memory | 1536 MB |
| source | 40000 bytes |

Sample:

```
2
1 4
25 49
```

Output:

```
3
0
```

## Idea

Adjacent perfect squares are separated by odd gaps, because (r + 1)² − r² = 2r + 1. So the whole problem is a walk over the roots from √a to √b, folding each odd gap into two accumulators. It is like climbing a staircase and keeping a running tally of every step.

The walk replaces each square by its root, so no square is ever multiplied out except while locating the roots. The AND accumulator starts at all ones and the XOR accumulator starts at zero, the identity values of the two operations. When a equals b the walk is empty and the key is 0 without a special case.

Each step costs one AND and one XOR. Testing every integer between a and b for squareness would cost up to 10^6 steps per case, while the walk costs at most 1000.

## Why It Works

1. (r + 1)² − r² = 2r + 1, so a gap depends only on the lower root r.
2. Every r with √a ≤ r < √b contributes exactly one adjacent pair inside [a, b], and no other pair exists.
3. AND over an empty list is all ones and XOR over an empty list is zero, so the key is 0 when a = b.
4. The final AND keeps exactly the bits that are set in every gap and set an odd number of times in the XOR.

| term | meaning |
|---|---|
| `difference` | the odd gap 2r + 1 between r² and (r + 1)² |
| `andResult` | bitwise AND of every gap |
| `xorResult` | bitwise XOR of every gap |

Worked example for a = 1 and b = 16, roots 1 to 4:

| r | gap 2r + 1 |
|---|---|
| 1 | 3 |
| 2 | 5 |
| 3 | 7 |

AND = 3 & 5 & 7 = 1, XOR = 3 ^ 5 ^ 7 = 1, key = 1 & 1 = 1.

## Code

The root walk locates the exact roots of the two bounds; squares appear only here.

```cpp
    long long lowerRoot = 0;
    while (lowerRoot * lowerRoot < lowerSquare) lowerRoot++;
    long long upperRoot = lowerRoot;
    while ((upperRoot + 1) * (upperRoot + 1) <= upperSquare) upperRoot++;
```

The fold visits every adjacent pair once and keeps two scalars.

```cpp
    unsigned int andResult = ~0u;
    unsigned int xorResult = 0;
    for (long long root = lowerRoot; root < upperRoot; root++) {
      unsigned int difference = static_cast<unsigned int>(2 * root + 1);
      andResult &= difference;
      xorResult ^= difference;
    }
```

The key is the AND of the two accumulators.

```cpp
    std::printf("%u\n", andResult & xorResult);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(√b − √a) | O(1) |
| all cases | O(T · √b) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of adjacent square pairs |
| space | O(1) |

With b ≤ 10^6 the walk never exceeds 1000 steps per case, and a per-integer squareness test would be up to a thousand times longer.
