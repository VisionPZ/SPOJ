# REVSEQ — Reverse the Sequence (SPOJ)

Problem URL: https://www.spoj.com/problems/REVSEQ/

## Problem

You receive one integer $N$ with $1 < N < 100$. Start from the descending sequence $(N, N - 1, \dots, 2, 1)$.

One operation chooses three integers $A, B, C$ with $1 \le A \le B < C \le N$. It swaps the adjacent blocks at positions $A \dots B$ and $B + 1 \dots C$ without reversing either block.

Output at most $50$ operations, one per line, that turn the sequence into $(1, 2, \dots, N)$.

## Idea

Reversing $(N, N - 1, \dots, 1)$ by adjacent block swaps takes $\lfloor N / 2 \rfloor + 1$ moves for $N \ge 3$. That reaches exactly $50$ moves at $N = 98$ and $N = 99$.

For $N = 2$, one move `(1, 1, 2)` swaps the two values. For even $N \ge 4$, move `(1, 1, N)` shifts $N$ to the end. That reduces the problem to the odd length $N - 1$.

For odd length $M = 2k + 1$ with $k \ge 1$, two setup moves position $1$, $2$, and $3$ into their anchors. Then $k - 1$ sliding moves each place two more values into their final ascending blocks.

## Why It Works

Start from $S_0 = [2k+1,\dots,k+3] \mathbin{\Vert} [k+2,\dots,3] \mathbin{\Vert} [2,1]$. Move `(k, 2k-1, 2k+1)` swaps the last two blocks, yielding $[2k+1,\dots,k+3,2] \mathbin{\Vert} [1,k+2,\dots,4] \mathbin{\Vert} [3]$.

Move `(1, k, 2k)` then swaps the first two blocks. It gives $S_2 = [1] \mathbin{\Vert} [k+2,\dots,4] \mathbin{\Vert} [2k+1,\dots,k+3] \mathbin{\Vert} [2,3]$, already sorted when $k = 1$.

For $k \ge 2$, let $p$ run from $k$ down to $2$ with $m = k - p$. Before step $p$, the array holds five blocks:

- $[1]$ at position $1$.
- $[k + 2, \dots, 4 + m]$ at positions $2 \dots p$.
- $[2k + 1 - m, \dots, k + 3]$ at positions $p + 1 \dots 2p - 1$.
- $[2, \dots, 3 + m]$ at positions $2p \dots p + k + 1$.
- $[2k + 2 - m, \dots, 2k + 1]$ at positions $p + k + 2 \dots 2k + 1$.

Move `(p, p+1, p+k+1)` swaps $[4+m, 2k+1-m]$ with $[2k-m,\dots,k+3] \mathbin{\Vert} [2,\dots,3+m]$. It appends $4+m$ to block four and prepends $2k+1-m$ to block five.

After $p = 2$, both middle descending blocks are empty. The remaining blocks concatenate directly into $[1, 2, \dots, 2k + 1]$.

All indices obey $1 \le A \le B < C \le N$ for every $N \in [2, 99]$. For $N = 98$, the count is $1 + 49 = 50$, and for $N = 99$, the count is $2 + 48 = 50$.

## Code

The solver handles $N = 2$, reduces even $N \ge 4$ to $N - 1$, emits the two setup moves, and runs the sliding loop:

```nim
proc solveSequence(length: int) =
  if length == 2:
    emitOp(1, 1, 2)
    return
  var oddLen = length
  if (length and 1) == 0:
    emitOp(1, 1, length)
    oddLen = length - 1
  let half = oddLen shr 1
  emitOp(half, 2 * half - 1, oddLen)
  emitOp(1, half, oddLen - 1)
  var pos = half
  while pos >= 2:
    emitOp(pos, pos + 1, pos + half + 1)
    dec pos
```

## Complexity

The table summarizes the runtime and memory bounds for input length $N$.

| Phase | Time | Space |
| --- | --- | --- |
| Input parsing | $O(\log N)$ | $O(1)$ |
| Operation generation | $O(N)$ | $O(1)$ |
| Output buffering | $O(N)$ | $O(1)$ |

The program emits at most $50$ lines directly into a fixed-size buffer without building the array.
