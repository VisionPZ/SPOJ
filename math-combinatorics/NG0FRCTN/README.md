# NG0FRCTN - Fractions on Tree (SPOJ)

<https://www.spoj.com/problems/NG0FRCTN/>

## Problem

An infinite binary tree holds a fraction at every node: the root is 1/1, and a node i/j has left child i/(i+j) and right child (i+j)/j. Nodes are numbered level by level, left to right, so node 1 is 1/1, node 2 is 1/2, node 3 is 2/1, node 4 is 1/3. For each n, print the fraction at node n in lowest terms, one line per query, until the terminating 0.

| item | bound |
|---|---|
| test cases | up to 30000 |
| N | 1 to 10^10 |

Sample:

```
1
2
3
7
0
```

Output:

```
1/1
1/2
2/1
3/1
```

## Idea

The tree is the Calkin-Wilf tree, and the index n encodes the path: n = 1 is the root, and a node m has children 2m (left) and 2m+1 (right). Writing n in binary, the bits after the leading 1 are the turns from the root. Walk those bits from most significant to least, keeping the fraction as two 64-bit counters: bit 0 takes the left child, so the denominator grows by the numerator; bit 1 takes the right child, so the numerator grows by the denominator.

## Why It Works

1. Child indices are 2m and 2m+1, so the binary expansion of n after the leading 1 lists every turn from the root in order.
2. A left step maps i/j to i/(i+j), which is exactly `denominator += numerator`; a right step maps i/j to (i+j)/j, which is `numerator += denominator`.
3. Every fraction in the Calkin-Wilf tree is in lowest terms, so the pair is already the reduced answer.
4. The walk is checked against a breadth-first enumeration of the tree for every n up to 5000; the deepest legal index 2^33 needs only 33 steps and the largest component stays below 10^7, far inside 64 bits.

| term | meaning |
|---|---|
| `value` | the query n as an unsigned 64-bit integer |
| `top` | index of the highest set bit of `value` |
| `numerator` | current numerator i |
| `denominator` | current denominator j |

## Code

```cpp
        int top = 63;
        while (top > 0 && ((value >> top) & 1ULL) == 0ULL) {
            --top;
        }
        for (int bit = top - 1; bit >= 0; --bit) {
            if (((value >> bit) & 1ULL) != 0ULL) {
                numerator += denominator;
            } else {
                denominator += numerator;
            }
        }
```

```cpp
        std::printf("%llu/%llu\n", numerator, denominator);
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(log N), at most 34 bit steps | O(1) |
| all queries | O(T log N) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in n per query |
| space | O(1) |
