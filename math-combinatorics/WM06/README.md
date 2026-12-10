# WM06 — Soccer Choreography (SPOJ)

<https://www.spoj.com/problems/WM06/>

## Problem

A row of players, each wearing a unique shirt number and facing forward or backward, has to be rearranged into a wanted formation. One move picks a block of side-by-side players and turns it 180 degrees: the block reverses its order and every player in it flips direction. Print the smallest number of moves, then the line-up after every move.

The input holds several test cases. Each one starts with `n`, the number of players, followed by two lines of `n` signed integers: the current formation and the wanted one. A positive number means the player faces forward, a negative one backward. A final line with `0` ends the input.

For each case the output is `m Steps`, where `m` is the minimum, then `m + 1` lines: the starting formation and one formation per move. Forward players are printed with a `+` sign, backward players with a `-` sign.

| Limit | Value |
|---|---|
| n | 0 ≤ n < 2200; a line `0` ends the input |
| Time | 8 s |
| Memory | 1536 MB |
| Source | 50000 bytes |

Sample:

```
Input:
11
-5 -4 -3 -8 -7 -6 1 -11 -10 -9 -2
1 2 3 4 5 6 7 8 9 10 11
11
1 2 3 -4 -5 -6 -7 -8 -9 10 11
11 9 8 7 6 5 4 3 2 10 1
0

Output:
3 Steps
-5 -4 -3 -8 -7 -6 +1 -11 -10 -9 -2
-5 -4 -3 -8 -7 -6 +1 +2 +9 +10 +11
-5 -4 -3 -2 -1 +6 +7 +8 +9 +10 +11
+1 +2 +3 +4 +5 +6 +7 +8 +9 +10 +11
5 Steps
+1 +2 +3 -4 -5 -6 -7 -8 -9 +10 +11
+1 +2 -3 -4 -5 -6 -7 -8 -9 +10 +11
+1 -2 -3 -4 -5 -6 -7 -8 -9 +10 +11
+1 -2 -3 -4 -5 -6 -7 -8 -9 -11 -10
+11 +9 +8 +7 +6 +5 +4 +3 +2 -1 -10
+11 +9 +8 +7 +6 +5 +4 +3 +2 +10 +1
```

## Idea

Picture the players as cards in a row, some face up and some face down. A move picks a run of cards and turns the whole run over as one piece. Turning a run over reverses its order and flips every card, which is exactly a signed reversal of a signed permutation.

The trick is to forget the wanted formation. Relabel every player by its position in the target, keeping the sign. The target becomes `+1 +2 ... +n`, and each move is still the same signed reversal. The task is now the classic problem of sorting a signed permutation by reversals.

Draw the breakpoint graph on the doubled numbers. Each player contributes two ends. Black edges join players standing side by side; gray edges join numbers that should stand side by side. Every end has one black and one gray edge, so the edges split into alternating cycles. A reversal can split at most one cycle, so the distance is at least `n + 1` minus the number of cycles.

A gray edge is oriented when its two ends are an odd number of positions apart. Reversing the stretch between them splits its cycle. Reversing an oriented pair with the largest score never creates a new obstacle, a theorem of Hannenhalli and Pevzner. When no oriented pair is left, every player faces forward and the remaining obstacles are hurdles: closed blocks of consecutive numbers that sit in the wrong place. Cutting or merging hurdles handles them, and a fortress needs one extra move.

Takeaway: relabel, split cycles greedily, then clear the few hurdles that the greedy cannot split.

## Why It Works

1. Relabeling by target position is a bijection that commutes with signed reversals, so the minimum is unchanged.
2. A reversal changes the cycle count by at most one, so at least `n + 1 - c` moves are needed.
3. An oriented reversal always increases the cycle count by one, and the max-score choice among them is safe.
4. Hurdles are the only configurations where the lower bound cannot be met; cutting or merging one fixes it, and a fortress adds exactly one.
5. The implementation checks every hurdle move against the distance formula and keeps it only when the distance drops by one.

| Term | Meaning |
|---|---|
| `d = n + 1 - c + h + f` | reversal distance |
| `n + 1` | number of wanted adjacencies, counting both borders |
| `c` | cycles in the breakpoint graph |
| `h` | hurdles |
| `f` | 1 for a fortress, 0 otherwise |

Worked example, first sample case: each row is a line-up, with its cycle count, hurdle count and distance.

| Line-up | c | h | f | d |
|---|---|---|---|---|
| `-5 -4 -3 -8 -7 -6 +1 -11 -10 -9 -2` | 9 | 0 | 0 | 3 |
| `-5 -4 -3 -8 -7 -6 +1 +2 +9 +10 +11` | 10 | 0 | 0 | 2 |
| `-5 -4 -3 -2 -1 +6 +7 +8 +9 +10 +11` | 11 | 0 | 0 | 1 |
| `+1 +2 +3 +4 +5 +6 +7 +8 +9 +10 +11` | 12 | 0 | 0 | 0 |

Each move adds one cycle, and the distance falls by one until the line-up is sorted.

## Code

The move itself: reverse a block and flip every sign in it.

```cpp
static void turnBlock(int left, int right) {
    if (left > right) return;
    for (int i = left; i <= right; ++i) perm[i] = -perm[i];
    reverse(perm + left, perm + right + 1);
    for (int i = left; i <= right; ++i) {
        int v = perm[i], x = abs(v);
        slotOf[x] = i;
        facingOf[x] = v > 0 ? 1 : -1;
    }
    moves.push_back(make_pair(left, right));
}
```

The reversal an oriented pair induces: the block sits between the two numbers, excluding the one at the far end.

```cpp
static void inducedBlock(int k, int &left, int &right) {
    int p = slotOf[k], q = slotOf[k + 1];
    int lo = min(p, q), hi = max(p, q);
    if (perm[lo] + perm[hi] == 1) {
        left = lo;
        right = hi - 1;
    } else {
        left = lo + 1;
        right = hi;
    }
}
```

The score of a candidate counts the oriented pairs it leaves behind. The best-scoring pair is chosen.

```cpp
static int scoreOf(int k) {
    int left, right;
    inducedBlock(k, left, right);
    int score = 0;
    for (int v = 0; v <= n; ++v) {
        int a = facingOf[v], b = facingOf[v + 1];
        if (slotOf[v] >= left && slotOf[v] <= right) a = -a;
        if (slotOf[v + 1] >= left && slotOf[v + 1] <= right) b = -b;
        if (a != b) ++score;
    }
    return score;
}
```

Cycles come from walking black then gray edges until every vertex is visited.

```cpp
    vector<char> seen(total, 0);
    int cycles = 0;
    for (int s = 0; s < total; ++s) {
        if (seen[s]) continue;
        ++cycles;
        int v = s;
        while (!seen[v]) {
            seen[v] = 1;
            int black = v ^ 1;
            seen[black] = 1;
            v = sortingPos[sortingU[black] ^ 1];
        }
    }
```

The main loop: sort the oriented part, and when it stops, reduce the permutation to its blocks and handle one hurdle.

```cpp
static void sortOriented() {
    while (true) {
        int bestK = -1, bestScore = -1;
        for (int k = 0; k <= n; ++k) {
            if (!orientedPair(k)) continue;
            int sc = scoreOf(k);
            if (sc > bestScore) {
                bestScore = sc;
                bestK = k;
            }
        }
        if (bestK < 0) return;
        int left, right;
        inducedBlock(bestK, left, right);
        turnBlock(left, right);
    }
}
```

## Complexity

| Phase | Cost |
|---|---|
| Score every oriented pair for one move | O(n) pairs, O(n) per score, O(n²) |
| Full oriented phase | O(n²) per move, O(n³) worst case |
| Hurdle analysis on the reduced permutation | O(n²) per hurdle phase |
| Space | O(n) |

Big O: O(n³) time in the worst case and O(n) space.

The naive way tries every reversal of every step, which is exponential in `n`. The breakpoint graph narrows each step to the oriented pairs, and the hurdle analysis covers the rare cases where no oriented pair exists.
