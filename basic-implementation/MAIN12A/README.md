# MAIN12A - Self Describing Sequence (SPOJ)

<https://www.spoj.com/problems/MAIN12A/>

## Problem

The sequence starts with `1`. Every term says how many copies the next block holds, and each block uses the next integer: `1`, `2`, `33`, `444`, `555`, `6666`, and so on. Given N, print the N-th term as `Case #X: S`.

Input: T, then T lines with one N each. Output: one line per case.

| item | bound |
|---|---|
| cases T | up to 10000 |
| N | 1 to 1000000 |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample input:

```
4
1
2
3
4
```

Sample output:

```
Case #1: 1
Case #2: 2
Case #3: 3
Case #4: 3
```

## Idea

The sequence writes itself: each term is an instruction for the next block. Think of a to-do queue that reads its own output. Keep one array of terms. A read pointer walks it: the value there is the length of the next block. A counter names the block symbol, starting at 2. Write that many copies of the symbol, then advance the pointer and the symbol. A single pass fills all 10^6 terms, and each query becomes one array lookup.

## Why It Works

1. The first block is the single term `1`.
2. If the term at read position r is v, the next block is v copies of the next symbol.
3. Every block length is at least 1, so the written length grows at least as fast as the read pointer. The pointer always reads inside written data.
4. Blocks are appended in order, so the array is exactly the sequence the statement describes.
5. One precomputation serves all queries.

| step | array after the step |
|---|---|
| start | `1` |
| read 1 | `1 2` |
| read 2 | `1 2 3 3` |
| read 3 | `1 2 3 3 4 4 4` |
| read 3 | `1 2 3 3 4 4 4 5 5 5` |

After these steps N=4 gives 3 and N=10 gives 5.

## Code

Read every query first, then size one array to the largest N:

```cpp
  std::vector<int> queries(caseCount);
  int largestQuery = 0;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%d", &queries[index]) != 1) return 0;
    if (queries[index] > largestQuery) largestQuery = queries[index];
  }
```

Fill block after block; the read pointer and the symbol advance together:

```cpp
  while (generated < largestQuery) {
    int blockLength = sequence[blockIndex];
    for (int repeat = 0; repeat < blockLength && generated < largestQuery; repeat++) {
      sequence[generated] = blockSymbol;
      generated++;
    }
    blockIndex++;
    blockSymbol++;
  }
```

Answer each case with one indexed lookup:

```cpp
    std::printf("Case #%d: %d\n", index + 1, sequence[queries[index] - 1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| generate terms | O(max N) | O(max N) |
| answer T queries | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(max N + T) |
| space | O(max N) |

The naive way regenerates the sequence for every query, which costs O(T * N) in the worst case.
