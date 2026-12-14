# IITKWPCJ - Feluda and strings (SPOJ)

<https://www.spoj.com/problems/IITKWPCJ/>

## Problem

For two non-empty lowercase strings A and B, decide whether there are positive integers n and m with A^n = B^m, where A^n is n copies of A concatenated. Print YES or NO per test case.

| item | bound |
|---|---|
| test cases T | 1 to 100 |
| length of A and of B | 1 to 10^5 |

Sample:

```
3
a a
ab ba
praveen praveen
```

Output:

```
YES
NO
YES
```

## Idea

A and B have a common power exactly when they commute, that is when A + B = B + A. So build both concatenations and compare them byte by byte; no repetition of any string is ever needed.

## Why It Works

1. If A = C^p and B = C^q for one string C, then A^q = C^(pq) = B^p, so some common power exists.
2. Conversely, A^n = B^m makes A and B prefixes of the same infinite periodic word, so A + B and B + A are the same prefix of length |A| + |B| of that word and are equal.
3. If A + B = B + A, A and B are powers of a common word (the standard commutation theorem of Lyndon and Schutzenberger), and step 1 supplies the exponents.
4. Therefore the single test A + B = B + A is both necessary and sufficient, with no case analysis on lengths or divisibility.
5. Comparing the two concatenations by bytes is exact: the alphabet is lowercase letters only, so there is no case or encoding ambiguity.
6. Each test case is read into fixed 10^5 buffers with a width limit, so the maximum legal string never overflows, and the comparison is a single linear scan.

## Code

```cpp
        if (scanf("%100000s %100000s", a, b) != 2) {
            return 0;
        }
```

```cpp
        strcpy(ab, a);
        strcat(ab, b);
        strcpy(ba, b);
        strcat(ba, a);
```

```cpp
        puts(strcmp(ab, ba) == 0 ? "YES" : "NO");
```

## Complexity

Per test case, with L = |A| + |B|: O(L) time for the two concatenations and the comparison, and O(L) space for the four fixed buffers. Over T test cases: O(sum of L) time, with the buffers reused between cases.
