# CMG - Collecting Mango (SPOJ)

<https://www.spoj.com/problems/CMG/>

## Problem

A basket behaves like a stack of mango sizes. There are T cases; each case has N operations: `A x` puts a mango of size x on top, `R` throws out the last mango (ignored when the basket is empty), and `Q` asks for the biggest mango in the basket, answered with `Empty` when there is none. Before each case's answers print `Case k:`.

| item | bound |
|---|---|
| cases T | up to 25 |
| operations N per case | up to 100000 |
| mango size x | 1 to 100000 |
| time limit | 0.5 s |

Sample input:

```
2
6
A 10
A 5
Q
A 100
R
Q
6
A 5
Q
R
Q
R
R
```

Sample output:

```
Case 1:
10
10
Case 2:
5
Empty
```

## Idea

Keep only a depth counter and a parallel stack of prefix maxima: `maxima[d]` is the maximum of the bottom `d+1` mangoes. A push stores `max(x, maxima[depth-1])`, a pop decrements the depth, and a query reads `maxima[depth-1]` in O(1). A pop removes exactly the top entry, so the prefix maximum underneath it is already the correct answer for the remaining basket.

## Why It Works

1. Invariant: after each operation, with depth d, `maxima[d-1]` is the maximum of the mangoes in the basket, and `maxima` is non-decreasing.
2. Push: the new top maximum is `max(x, max of the previous d mangoes)` = `max(x, maxima[d-1])`, which preserves the invariant at depth d+1.
3. Pop: discarding the top entry leaves the bottom d-1 mangoes, whose maximum is the stored `maxima[d-2]`.
4. Query: depth 0 means the basket is empty, so the answer is `Empty`; otherwise it is `maxima[depth-1]`.
5. `R` on an empty basket is a no-op, exactly as in the sample where the two final `R` operations follow an empty basket.

## Code

```cpp
      if (kind == 'A') {
        int size = readInt();
        maxima[depth] = (depth == 0 || size > maxima[depth - 1]) ? size : maxima[depth - 1];
        ++depth;
      } else if (kind == 'R') {
        if (depth > 0) --depth;
      } else if (kind == 'Q') {
        if (depth == 0) {
          writeText("Empty\n");
        } else {
          writeInt(maxima[depth - 1]);
          writeByte('\n');
        }
      }
```

Input is read through a 1 MiB `fread` buffer:

```cpp
int readByte() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, kBufferSize, stdin));
    inputPosition = 0;
    if (inputLength <= 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |
| all cases | O(sum of N) | O(max N) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(N) for the prefix-maximum stack |
