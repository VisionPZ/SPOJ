# COT4 — Count on a trie (SPOJ)

https://www.spoj.com/problems/COT4/

## Problem

Maintain two sets of strings `S` and `T`. Both start with one empty string at id `1`.

Perform `Q` operations given in order:

- `1 Si c`: append lowercase letter `c` to `Si` and add the result to `S` with the next id.
- `2 0 Ti c`: prepend `c` to `Ti` and add the result to `T` with the next id.
- `2 1 Ti c`: append `c` to `Ti` and add the result to `T` with the next id.
- `3 Ti Tj`: concatenate `Ti` and `Tj` into `TiTj` and add the result to `T` with the next id.
- `4 Ti Si`: print how many times `Ti` occurs as a substring of `Si` (overlapping allowed). Print `0` if `Ti` is empty.

| Parameter | Constraint |
| --- | --- |
| `Q` | `<= 300000` |
| Alphabet | `'a' <= c <= 'z'` |
| Type 1 ops | `<= 100000` |
| Type 3 ops | `<= 30000` |
| Type 4 ops | `<= 100000` |
| Time / Memory / Source | `1 s` / `1536 MB` / `50000 B` |

Sample input:

```text
18
1 1 a
1 2 a
1 3 b
1 2 b
1 5 a
1 5 b
2 1 1 a
3 2 2
2 0 3 b
2 1 2 b
3 2 5
3 5 2
4 7 6
4 5 6
4 3 4
4 2 4
4 2 7
4 2 6
```

Sample output:

```text
1
1
1
2
1
2
```

## Idea

The operations are offline, so build the trie of `S` first.

1. Build the generalized suffix automaton (SAM) of the trie of `S` in BFS order.
   Every non-empty trie node `u` maps to a distinct state `trieSamPos[u]` whose
   longest length equals `trieDepth[u]`.
2. Build a long-path ladder and binary lifting table on the trie for `O(1)` level
   ancestor queries, plus double polynomial hashes of each reversed root-to-node
   string.
3. Sort the SAM link tree's children by the prepended character and take an
   iterative Euler tour. This lists all non-empty trie nodes `u` in exact
   lexicographic order of their reversed strings `u^R` (array `saRev`).
4. Track every alive string `Tk` (one that actually occurs in the trie of `S`)
   as `(state, length)` in the SAM, plus a persistent leaf-oriented AVL rope of
   `Tk^R` storing double hashes whenever `Tk` can feed into a type-3 operation.
   Strings that cannot occur in `S` (or exceed `maxDepth`) are marked dead
   immediately and stay dead under all future operations.
5. Handle type-2 operations in `O(1)`:
   - Append (`2 1`): follow `samTrans[state][c]`.
   - Prepend (`2 0`): if `length < samLen[state]`, check the character
     `length` edges above `samRep[state]`; otherwise follow `linkChild[state][c]`.
6. Handle type-3 concatenation (`TiTj`) by joining the reversed ropes
   (`rope(Tj^R) + rope(Ti^R)`), binary searching `saRev` with a hash-guided
   descent down the AVL rope, and lifting the matching trie node's SAM state to
   the unique state with `samLen[link[v]] < |TiTj| <= samLen[v]`.
7. Answer all type-4 queries in one iterative DFS of the trie of `S` with a
   Fenwick tree indexed by `trieRank[u]`. On entering `u`, add `+1`; answer
   each query `(Ti, u)` as the range sum over `[samTin[v], samTout[v]]`; on
   exiting `u`, add `-1`.

## Why It Works

A non-empty string `P` occurs in `Si` at ending node `u` if and only if `u` is
on the root-to-`Si` path and `P` is a suffix of `u`.

In the BFS generalized SAM of the trie of `S`, every trie node `u` keeps
`samLen[trieSamPos[u]] == trieDepth[u]`. For a string `P` represented by SAM
state `v` (`samLen[samLink[v]] < |P| <= samLen[v]`), `P` is a suffix of `u` if
and only if `trieSamPos[u]` lies in the suffix-link subtree of `v`. Even when
`trieSamPos[u] == v`, `|P| <= samLen[v] == trieDepth[u]`, so `P` is still a
suffix of `u`.

Because the SAM link tree is the suffix tree of the reversed trie strings,
ordering its children by the prepended character (`trieChar[levelAnc(rep,
samLen[parent])]`) produces `saRev` sorted lexicographically by `u^R`. Every
string `P` appearing in `S` therefore forms a contiguous prefix block in
`saRev`. Comparing `P^R` against a candidate `u^R` by walking down the balanced
AVL rope uses `O(1)` hash checks on matched subtrees and stops at the first
mismatch character, so both the match and lexicographic ordering are exact.

## Code

The implementation is in [solution.nim](solution.nim) (Nim 0.19.4, no external
dependencies, zero comments, `23430` bytes).

Key parts:

- `readAllInput`, `nextInt`, `nextLower`, `appendIntLine`, `flushOutput`:
  chunked `readBuffer` input, hand-written scanner, and `256 KiB` buffered
  output with a final flush.
- `preprocessTrie` and `levelAnc`: iterative BFS order, double reverse hashes
  mod `1000000007` and `1000000009`, binary lifting, and ladder decomposition
  for `O(1)` ancestor lookups.
- `buildGeneralizedSam` and `samExtend`: BFS generalized SAM, counting-sorted
  link-tree propagation of `samRep`, `linkChild` table, SAM binary lifting, and
  iterative Euler tour producing `saRev`, `samTin`, and `samTout`.
- `avlLeaf`, `avlMake`, `avlJoin`, `compareRope`: persistent leaf-oriented AVL
  rope of `Tk^R` (height at most `24` for length `<= 100000`). Only strings
  reachable from a type-3 operation build ropes via backward `needRope`
  propagation, and temporary ropes from dead or leaf type-3 operations rewind
  `ropeCount`.
- Iterative trie DFS with Fenwick tree `bitTree` to answer all type-4 queries.

Duplicate `1 Si c` edges reuse the same trie node so each unique prefix of `Si`
is counted once.

## Complexity

Let `N <= 100001` be the trie size, `T <= 300001` the number of strings in `T`,
`M <= 30000` the number of type-3 concatenations, `K <= 100000` the number of
type-4 queries, and `A = 26`.

- Trie preprocessing and generalized SAM: `O(N * (A + log N))` time,
  `O(N * (A + log N))` memory.
- Type-2 operations: `O(1)` for SAM transitions, plus `O(log N)` rope work only
  when `needRope` is set.
- Type-3 operations: `O(log^2 N)` per concatenation (`O(log N)` binary search
  steps times `O(log N)` rope comparison).
- Type-4 queries: `O((N + K) log N)` total.
- Worst-case time on the level-2 suite: `149 ms` best-of-3 against a `1000 ms`
  judge limit (`05_adversarial_near_miss_concat`).
