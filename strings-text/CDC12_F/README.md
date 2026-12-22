## Problem

Given `T` test cases (`1 <= T <= 100`), simulate a nondeterministic finite automaton (NFA) without epsilon transitions. Each case gives `N` states (`1 <= N <= 100`), `M` transitions, `F` final states, and initial state `Q`. After listing the `F` final states `E` and `M` directed transitions `(I, J, C)`, the input gives `S` strings `A` (`1 <= S <= 100`, `1 <= |A| <= 1000`).

Print `Scenario #i:` (1-based) followed by one line per string: `<A> Accepted` if starting from `Q` and consuming every character of `A` can end in a final state, or `<A> Rejected` otherwise.

Note: although the constraints write `1 <= F, Q, I, J, E <= N`, the statement sample uses 0-based state IDs (`0..N-1`). Supporting raw state IDs in `0..127` handles both 0-based and 1-based numbering without shifting.

Time limit: `5s`. Source limit: `50000B`. Memory limit: `1536MB`.

## Idea

Track the current set of reachable states as a 128-bit bitmask `(curLo, curHi)` using two `uint64` words. This avoids both exponential subset-construction blowup and recursive backtracking.

To stay well below the time limit even when `T = 100`, `N = 100`, `S = 100`, and `|A| = 1000` (10 million characters with all 100 states active), use lazy 8-bit chunking (Method of Four Russians):

1. Group the 128 state bits into 16 byte chunks (`bi = 0..15`), each covering 8 states.
2. While reading transitions for a test case, record each outgoing mask in `transLo/transHi` indexed by `(char, state)`, and set bit `bi` in `charByteMask[char]` whenever state `src` in byte chunk `bi` has an outgoing edge on `char`.
3. On the first simulation step that sees a nonzero byte `bi` for character `ch`, lazily fill the 256-entry subset-union table `chunkTab[ch][bi][0..255]` in 255 bitwise OR operations.
4. Each character step splits `curLo` and `curHi` into nonzero bytes whose `charByteMask` bit is set, ORs at most 13 table entries together for `N <= 100`, and stops simulating immediately if the active mask becomes empty.

All tables use a `uint32` epoch counter (`curEpoch`), so resetting between test cases is `O(1)` with no leftover state.

## Why It Works

1. NFA reachability depends only on the set of currently reachable states, not on the path taken to reach them. A 128-bit mask represents every subset of `0..127` exactly, covering both `0..99` and `1..100`.
2. Bitwise OR when inserting transitions handles parallel edges, duplicate edges, and duplicate final states naturally.
3. For any character `c` and state set `S`, the union over `s in S` of `delta(s, c)` equals the union across byte chunks `bi` of `union over s in (S intersect chunk bi) of delta(s, c)`. `buildChunk` fills `chunkTab[c][bi][mask]` by adding one bit at a time: for `half = 1 shl bit` and `0 <= m < half`, `tab[half + m] = tab[m] or base[bit]`. By induction on `bit`, every 8-bit subset maps to the exact union of its outgoing transition masks.
4. Skipping empty bytes and chunks with `charByteMask[c]` bit clear never changes the union because those entries contribute `0`.
5. Each string is streamed directly from `inputBuf` to `outputBuf` character by character. Even if the automaton reaches the dead state early, the rest of the string is still read and echoed before printing ` Rejected\n`, and arbitrary string lengths work without a fixed per-word buffer.
6. Comparing `curEpoch` against `charEpoch`, `transEpoch`, and `chunkEpoch` guarantees no transition, final state, or precomputed chunk from an earlier scenario can affect a later one.

## Code

Source: [solution.nim](solution.nim) (Nim 0.19.4 and Nim 2.4.2 compatible, `{.push checks: off.}`, `{.passC: "-O3".}`, zero comments).

Key parts:

- `readNextNonSpace` / `readNextInt`: `256 KB` buffered `readBuffer` scanner handling spaces, tabs, CRLF, blank lines, and EOF cleanly.
- `buildChunk`: lazily computes the 256 subset-union masks for one `(char, byteIdx)` pair.
- `solveCase`: increments `curEpoch`, reads finals and transitions into epoch-stamped arrays, and streams each query string directly to `outputBuf` while stepping the 128-bit NFA state.
- `flushOutput`: `256 KB` buffered `writeBuffer` writer with a final flush after the last scenario.

## Complexity

- Per test case setup: `O(F + M)` time with `O(1)` reset via epochs.
- Lazy chunk build: at most `255` OR operations per `(char, byteIdx)` pair actually queried (`<= 13` chunks per character for `N <= 100`).
- Per string character: `O(ceil(N / 8))` worst-case table lookups (`<= 13` for `N <= 100`), plus `O(1)` byte copy to `outputBuf`.
- Space: about `17 MB` static BSS arrays (the OS only faults touched pages; well under the `1536MB` limit).
