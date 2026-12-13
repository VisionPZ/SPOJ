# QUERYSTR - Query on a string (SPOJ)

<https://www.spoj.com/problems/QUERYSTR/>

## Problem

For a string S of length n and a query x in [1, n], F(x) is the length of the longest common suffix of S and of the prefix S[1..x]. Each test case gives S and N queries; print F(x) for every query.

| item | bound |
|---|---|
| string length | up to 10^6 |
| queries per case | up to 10^5 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
zaaxbaacbaa
11
1
2
3
4
5
6
7
8
9
10
11
```

Output:

```
0
1
2
0
0
1
3
0
0
1
11
```

## Idea

Reverse S into R. A suffix of S of length k becomes a prefix of R, and the suffix of S[1..x] of length k becomes the slice of R starting at n-x. F(x) is therefore the longest common prefix of R and R[n-x..], which is exactly Z[n-x] in the Z-array of R.

## Why It Works

1. Reversal maps equal suffixes of S and S[1..x] to equal prefixes of R and of R[n-x..].
2. The Z-value Z[p] is the length of the longest common prefix of R and R[p..], so Z[n-x] is the largest valid k.
3. The suffix R[n-x..] has length x, so Z[n-x] <= x and the constraint k <= x holds automatically.
4. With Z[0] = n, the query x = n returns n, the whole string.

| term | meaning |
|---|---|
| `text` | reversed string R |
| `z[index]` | longest common prefix of R and R[index..] |
| `length - position` | start index n-x of the query |

## Code

```cpp
      while (index + match < length && text[match] == text[index + match]) match++;
      z[index] = match;
```

```cpp
      std::printf("%d\n", z[length - position]);
```

## Complexity

| phase | time | space |
|---|---|---|
| reverse and Z-array | O(\|S\|) | O(\|S\|) |
| queries | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(\|S\| + N) per test case |
| space | O(\|S\|) |
