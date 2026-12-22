# BRICKGM — Color Brick Game (SPOJ)

<https://www.spoj.com/problems/BRICKGM/>

## Problem

Bricks of three vertically stacked digits fall onto a 10-column by 20-row grid. For each brick, pick a column and a cyclic rotation to maximize the total line-clear score.

Each brick has digits from `1` to `k`. Rotation `0` leaves top-to-bottom order `(A, B, C)`, rotation `1` gives `(C, A, B)`, and rotation `2` gives `(B, C, A)`.

After landing, the game finds all horizontal, vertical, and diagonal lines of length `3` or more sharing one digit. All marked cells vanish together, upper cells drop straight down, and scanning repeats until no line remains.

One cleanup step scores the sum of squared line lengths, multiplied by the cleared line count, multiplied by the step index. The program stops if a brick would leave the grid or if no column can fit three cells.

Input starts with `n` and `k`, followed by `n` three-digit strings. Output prints one `x r` line per placed brick, with `1 <= x <= 10` and `0 <= r <= 2`.

The statement gives these bounds:

| Item | Bound |
|---|---|
| Board size | 10 columns by 20 rows |
| Digits per game (`k`) | `3 <= k <= 9` |
| Brick count (`n`) | `1 <= n * k <= 10^6` |
| Judge limits | 10 s, 50,000 B source, 1,536 MB memory |

With `k = 3`, `n` can reach `333,333` bricks, so each move evaluation needs constant board work.

The sample case:

```
11 5
211
321
232
233
345
245
451
332
451
332
312
```

```
1 1
2 0
3 0
3 2
4 0
5 0
6 0
6 0
7 0
7 0
8 1
```

## Idea

The program plays like stacking kindling before lighting a bonfire: it builds matching pairs instead of popping tiny singles. It scores each legal column and rotation by immediate points plus remaining matching pairs minus a height curve. When `k >= 6`, a shallow two-brick beam search (looking one brick ahead at the top candidates) protects survival.

A naive greedy player clears every three-cell line for 9 points, losing multi-line and cascade multipliers. A padded flat grid lets the solver skip full-board cleanup whenever the three new cells form no line. Tuning the pair weight by `k` turns small-`k` boards into chains and keeps high-`k` boards alive.

## Why It Works

Five facts shape the solver.

1. Before a brick lands, no line of length 3 or more exists on the board.
2. Step 1 of cleanup can only create lines passing through one of the three newly placed cells.
3. Three identical digits have one distinct rotation, so the solver evaluates 10 placements instead of 30.
4. Padding the grid with two zero cells on every side removes boundary checks inside neighbor and line scans.
5. One 32-bit bitmask per column stores cleared rows, so gravity skips untouched columns in one branch.

The evaluation terms balance chain building against survival:

| Term | Meaning |
|---|---|
| `pairs` | adjacent equal digits in all four directions |
| `gaps` | pairs split by one empty cell (used when `k >= 6`) |
| `sumH2` | sum of squared column heights favoring flat stacks |
| `over` | sharp penalty starting at row 14 or 15 |
| `bump` | sum of adjacent column height differences |

Higher `pairW` delays small clears for big chains, while `over` forces clears before columns reach row 18.

A script-traced worked example from `gen.py` on the statement sample:

```
brick 11 step 1: lines=[3] -> (3^2)*1*1 = 9
brick 11 step 2: lines=[3, 4, 4] -> (3^2+4^2+4^2)*3*2 = 246
brick 11 step 3: lines=[3, 3] -> (3^2+3^2)*2*3 = 108
brick 11 step 4: lines=[3, 3] -> (3^2+3^2)*2*4 = 144
total score = 507
```

Later steps multiply both line count and step index, so cascades outscore single clears by a wide margin.

## Code

**Fast trigger check.** This block tests whether the three newly placed cells start any line of length 3.

```cpp
static inline bool hasLineAt(const unsigned char *g, int r0, int c) {
    int base = r0 * S + c;
    unsigned char v0 = g[base];
    unsigned char v1 = g[base + S];
    unsigned char v2 = g[base + 2 * S];
    if (v0 == v1 && v1 == v2) return true;
    if (g[base - S] == v0 && (g[base - 2 * S] == v0 || v1 == v0)) return true;
    unsigned char vs[3];
    vs[0] = v0;
    vs[1] = v1;
    vs[2] = v2;
    for (int i = 0; i < 3; ++i) {
        int pos = base + i * S;
        unsigned char v = vs[i];
        int p = pos + 1;
        int cnt = 1;
        while (g[p] == v) { ++cnt; ++p; }
        p = pos - 1;
        while (g[p] == v) { ++cnt; --p; }
        if (cnt >= 3) return true;

        p = pos + (S + 1);
        cnt = 1;
        while (g[p] == v) { ++cnt; p += (S + 1); }
        p = pos - (S + 1);
        while (g[p] == v) { ++cnt; p -= (S + 1); }
        if (cnt >= 3) return true;

        p = pos + (S - 1);
        cnt = 1;
        while (g[p] == v) { ++cnt; p += (S - 1); }
        p = pos - (S - 1);
        while (g[p] == v) { ++cnt; p -= (S - 1); }
        if (cnt >= 3) return true;
    }
    return false;
}
```

The loop checks at most three cells across three non-vertical directions, while two lines handle the column. Padding stops each `while` loop at zero borders with no index guards. Non-clearing moves skip board copies and full-grid cleanup.

**Height danger curve.** This helper penalizes tall columns quadratically and adds a cliff at row 17.

```cpp
static inline int heightPenalty(int hc, const Params &pr) {
    int pen = 0;
    if (hc >= pr.dangerStart) {
        int d = hc - (pr.dangerStart - 1);
        pen += d * d * pr.overW;
    }
    if (hc == 17) pen += pr.overW * 12;
    return pen;
}
```

Row 17 is the tallest legal height before the next brick overflows row 20. Subtracting the old column penalty and adding the new one updates `over` in constant time.

**Color-adaptive tuning.** This function selects weights and lookahead width from `k` and `n`.

```cpp
static Params chooseParams(int k, int n) {
    Params p;
    if (k <= 3) {
        p.pairW = 48; p.gapW = 0; p.mscW = 1; p.h2W = 1; p.bumpW = 4;
        p.dangerStart = 14; p.overW = 110; p.beam = 1; p.useGaps = 0;
    } else if (k == 4) {
        p.pairW = 45; p.gapW = 0; p.mscW = 1; p.h2W = 1; p.bumpW = 4;
        p.dangerStart = 14; p.overW = 110; p.beam = 1; p.useGaps = 0;
    } else if (k == 5) {
        p.pairW = 35; p.gapW = 0; p.mscW = 2; p.h2W = 1; p.bumpW = 4;
        p.dangerStart = 14; p.overW = 100; p.beam = 1; p.useGaps = 0;
    } else if (k == 6) {
        p.pairW = 35; p.gapW = 12; p.mscW = 2; p.h2W = 1; p.bumpW = 4;
        p.dangerStart = 14; p.overW = 100; p.beam = (n <= 50000 ? 5 : 3); p.useGaps = 1;
    } else if (k == 7) {
        p.pairW = 35; p.gapW = 12; p.mscW = 2; p.h2W = 1; p.bumpW = 4;
        p.dangerStart = 14; p.overW = 100; p.beam = (n <= 50000 ? 5 : 3); p.useGaps = 1;
    } else if (k == 8) {
        p.pairW = 22; p.gapW = 8; p.mscW = 4; p.h2W = 1; p.bumpW = 2;
        p.dangerStart = 15; p.overW = 80; p.beam = 5; p.useGaps = 1;
    } else {
        p.pairW = 18; p.gapW = 6; p.mscW = 4; p.h2W = 1; p.bumpW = 2;
        p.dangerStart = 15; p.overW = 80; p.beam = (n <= 20000 ? 8 : 5); p.useGaps = 1;
    }
    return p;
}
```

Small `k` values run single-ply evaluation with high pair weights for fast chain building. Large `k` values enable gap scoring and two-ply lookahead to survive sparse color streams.

## Complexity

The board has fixed area `A = 20 * 10 = 200`, and each brick has at most `30` moves.

| Phase | Time | Space |
|---|---|---|
| Input read | one buffered pass over `n` bricks | 64 KB buffer |
| Candidate scan | up to `30 * beam` moves per brick | fixed 336 B grid copies |
| Cleanup cascade | at most `A / 3` steps per clear | 14 row-bitmasks |
| Output write | one buffered line per placed brick | 64 KB buffer |

Every data structure has a fixed compile-time size with zero heap allocation.

The overall asymptotic bounds, with `A = 200` and `B = beam <= 8`:

| Measure | Big O |
|---|---|
| Time | `O(n * B * A)` (constant work per brick) |
| Space | `O(1)` (fixed buffers and board) |

A deeper `d`-ply search costs `O(30^d)` moves per brick, which exceeds the time limit for `n = 333,333`. Keeping `B <= 8` on a padded grid stays linear in `n` and fast under the judge limit.
