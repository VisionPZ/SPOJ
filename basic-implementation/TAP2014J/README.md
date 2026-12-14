# TAP2014J - Distracted judges (SPOJ)

<https://www.spoj.com/problems/TAP2014J/>

## Problem

A file held L integer lists: a line with the count N1, then N1 numbers, a line
with N2, then N2 numbers, and so on. The first line was erased. Given the T
remaining lines Ri, print every positive N1 that makes the restored file a
valid input, in increasing order.

| item | bound |
|---|---|
| T | 1 to 100000 |
| Ri | 1 to 100000 |

Sample:

```
5
3
1
2
4
5
```

Output:

```
2
5
```

## Idea

Prepending N1 makes the first list swallow `R[0 .. N1-1]`, so the next count
sits at position `p = N1`. There the parser reads `c = R[p]` and jumps to
`p + 1 + c`; N1 is valid exactly when that walk ends at T. Every jump moves
right, so mark the positions that reach T while scanning from T down to 0.

## Why It Works

1. The file format is a chain of (count, that many numbers) blocks; the only
   freedom is the erased first count.
2. With N1 prepended, the first block is fixed: N1 numbers, then the count of
   the second block is `R[N1]`.
3. A block starting at p consumes `R[p] + 1` lines, hence the next block starts
   at `p + 1 + R[p]`; a file is valid iff some chain of jumps lands on T.
4. Jumps strictly increase the position, so `reachable[T] = true` and
   `reachable[p] = reachable[p + 1 + R[p]]` whenever that index is at most T.
   Processing p from T-1 down to 0 needs each entry only once.
5. N1 must be positive, so answers are the reachable positions 1 to T; T itself
   is always reachable (one list holds every line).

| term | meaning |
|---|---|
| `values[p]` | R at position p, the count stored on that line |
| `reachable[p]` | the parse starting at p ends exactly at T |

## Code

```cpp
  std::vector<char> reachable(lineCount + 1, 0);
  reachable[lineCount] = 1;
```

```cpp
    int next = position + 1 + values[position];
    if (next <= lineCount && reachable[next]) reachable[position] = 1;
```

```cpp
  for (int first = 1; first <= lineCount; first++) {
    if (reachable[first]) std::printf("%d\n", first);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| read T values | O(T) | O(T) |
| backward scan | O(T) | O(T) |
| print answers | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(T) |
