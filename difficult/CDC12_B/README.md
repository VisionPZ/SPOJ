## Problem

Given `T` test cases (`T <= 100`), each with `N` activities (`1 <= N <= 100,000`) and initial energy `E` (`1 <= E <= 1,000,000`), each activity has a name `A` (`1 <= |A| <= 100`) and energy cost `V` (`1 <= V <= 100`). Completing the `k`-th activity (1-indexed) updates energy to `energy - V + k`, and energy must never drop below `0`.

For each case, print `Scenario #i: K` where `K` is the maximum number of activities Ronny can complete. On the next line, print the chosen activity names sorted lexicographically, each followed by a single space. Break ties first by minimizing total energy cost, then by choosing the lexicographically smallest sorted list of names.

Time limit: `0.209s-1s`. Source limit: `50000B`. Memory limit: `1536MB`.

## Idea

1. For any fixed subset of size `K`, running activities in non-decreasing order of cost maximizes every prefix energy while keeping the final energy unchanged.
2. Comparing any subset of size `K` against the `K` globally cheapest activities shows that the greedy cost order is optimal for maximizing `K` and uniquely determines the minimum total energy cost.
3. Because `1 <= V <= 100`, we count frequencies in `cnt[1..100]` instead of sorting all `N` activities by cost.
4. For each cost bucket `v` with count `c`, the energy delta `k + t - v` decreases until `k + t = v - 1` and increases afterward. So we check the bucket minimum in `O(1)` using exact 64-bit arithmetic; only the single failing bucket needs a linear scan of at most `99` steps.
5. Once `threshold` and `need` are known, we keep every activity with `V < threshold`, use 3-way radix quickselect on `V == threshold` to pick the `need` lexicographically smallest names (only when `0 < need < cnt[threshold]`), and sort the `K` chosen indices with iterative 3-way `uint64` word radix quicksort.

## Why It Works

1. Swapping two out-of-order activities so the cheaper one runs first raises intermediate energies and leaves later steps identical. Therefore feasibility depends only on the sorted cost sequence.
2. Replacing an element of a feasible subset with a strictly cheaper unused activity keeps every prefix energy at least as high. Thus the `K` smallest costs always achieve the largest possible `K` and the smallest possible sum of costs.
3. Any subset of size `K` achieving that minimum cost must contain all items with `V < threshold` and exactly `need` items with `V == threshold`. Replacing a selected name in the `threshold` bucket with a strictly smaller unselected name strictly lowers the sorted output sequence at its first mismatch (even when duplicate names exist).
4. Energy uses `int64` because `k * (k + 1) / 2` reaches about `5 * 10^9` when `k = 100,000`, which overflows 32-bit signed integers.
5. Comparing 8-byte big-endian words (`uint64`) handles 100-byte names in at most 13 passes even when all names share a 95-byte prefix. Because input tokens contain only bytes greater than `32`, a trailing zero byte inside an 8-byte word proves all strings in the equal partition have ended and match identically.

## Code

Source: [solution.nim](solution.nim) (Nim 0.19.4 and 2.4.2 compatible, `{.push checks: off, optimization: speed.}`, `{.passC: "-O3".}`, zero comments).

Key pieces:

- `readInt` / `readToken`: chunked `256 KB` `readBuffer` scanner storing all names flat in a single reusable `nameBuf` byte array to avoid per-string allocations.
- `solveCase`: computes `(K, threshold, need)` from `cnt[1..100]` in `O(100)` time using exact 64-bit bucket minimum checks.
- `loadWord`: reads big-endian 8-byte chunks (zero-padded past string length) using `__builtin_bswap64` on little-endian hosts.
- `quickSelectNames` / `sortNames`: iterative 3-way radix quicksort with deterministic randomized median-of-three pivots, `memcmp` insertion-sort cutoff, and explicit stack.
- `writeBytes` / `flushOut`: `256 KB` buffered output writer with a final flush.

## Complexity

- Per test case: `O(N + 100)` to read and count costs, `O(N)` expected time for quickselect on the threshold bucket, and `O(K log K * (L / 8))` time to sort up to `K` names of length `L <= 100` (with `O(N * (L / 8))` linear passes on identical long prefixes).
- Space: `O(sum |A| + N)` bytes in reusable flat buffers (about `12 MB` at `N = 100,000`, `|A| = 100`), well within the `1536MB` limit.
