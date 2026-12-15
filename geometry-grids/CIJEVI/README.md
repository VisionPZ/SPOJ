# CIJEVI - Pipes (SPOJ)

<https://www.spoj.com/problems/CIJEVI/>

## Problem

A grid of pipeline blocks carries gas from Moscow (`M`) to Zagreb (`Z`). One block was erased and replaced by `.`; the rest of the plan is sound, every remaining block is used, and the answer is unique. Report the erased block's row, column and type.

| item | bound |
|---|---|
| rows, columns | 1 to 25 |
| block types | `\|`, `-`, `+`, `1`, `2`, `3`, `4` |
| judge limit | 1 s, 1536 MB, 50000 B source |

## Idea

Following the gas from `M` is deterministic: a block is left through its only other opening, and `+` is a crossing that keeps the direction. The walk stops exactly at the erased cell, so its position and the two openings it must join are known. Each of the seven block types is then tried at that cell, and the plan is accepted only when the complete walk from `M` reaches `Z` after spending every opening of every block.

## Why It Works

1. Before the erased cell the plan is untouched, so the walk from `M` reproduces the true route up to the gap; the gap is the first cell with no block.
2. A block is valid at the gap only if the walk from `M`, starting over with it in place, ends at `Z` and consumes all openings: consuming all openings also means no block is left unused.
3. The statement guarantees a unique consistent plan, so exactly one type survives that check.

| term | meaning |
|---|---|
| `entry` | opening of the current block pointing back to the previous cell |
| `exit` | opening the gas leaves through |
| `count == total` | every opening used, so every block is on the route |

## Code

```cpp
        int mask = maskOf(grid[r][c]);
        if (!(mask & (1 << entry))) return false;
        int exit;
        if (mask == 15) {
            exit = entry ^ 2;
        } else {
            int other = mask & ~(1 << entry);
            if (other == 0 || (other & (other - 1)) != 0) return false;
            exit = 0;
            while (!(other & (1 << exit))) exit++;
        }
```

```cpp
        if (nr == zr && nc == zc) return count == total;
```

```cpp
    for (int t = 0; t < 7; t++) {
        char type = "|-+1234"[t];
        grid[pr][pc] = type;
        if (completes(mr, mc, zr, zc)) {
            printf("%d %d %c\n", pr + 1, pc + 1, type);
            break;
        }
    }
```

## Complexity

| measure | Big O |
|---|---|
| time | O(R C) per candidate type, O(R C) overall |
| space | O(R C) |
