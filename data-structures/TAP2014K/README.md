# TAP2014K — Encryption kit (SPOJ)

Problem URL: https://www.spoj.com/problems/TAP2014K/

## Problem

You receive a lowercase string and a list of four-index commands `I J K L` with `1 <= I <= J < K <= L <= |S|`.
Each command swaps substrings `[I, J]` and `[K, L]`, reverses both substrings, and shifts their letters forward by one modulo 26.
Print the final string after every command runs in order.

Input starts with an integer `T`.
Each test case gives the initial string `S`, an integer `N`, and `N` lines holding `I J K L`.
Output prints one resulting string per line.

These constraints bound every valid input and judge run.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 100` |
| String length `\|S\|` | `2 <= \|S\| <= 10^5` |
| Operations `N` | `1 <= N <= 10^5` |
| Indices | `1 <= I <= J < K <= L <= \|S\|` |
| Alphabet | lowercase English letters `'a'..'z'` |
| Time limit | `10 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input gives four test cases.

```text
4
alazareselfacil 1
3 5 8 15
alazareselfacil 2
3 5 8 15
3 5 8 15
aa 1
1 1 2 2
zabcdefghi 5
1 1 10 10
1 5 6 10
2 4 7 9
1 1 2 10
1 8 9 10
```

The sample output prints one final string per test case.

```text
almjdbgmftrebab
alcbcfsugnbgekn
bb
defghgjklm
```

## Idea

Treat the string like a row of labeled index-card stacks with flip and shift notes stuck on top.
Instead of moving characters one by one, the program splits at most four stacks per command, reorders the stack list, and toggles each stack's lazy tags (`revFlag` and `shiftVal`).

This is chunked lazy block splitting with periodic rebuilds (flattening the stacks back into one fresh string once `blockCount` reaches `rebuildLimit = 400`).
Each command scans at most `400` lightweight descriptors instead of touching up to `100000` characters.
A direct simulation moves and rewrites whole substrings on every command and wastes time when ranges stay long.

Periodic rebuilds bound the stack list length and keep every operation fast and deterministic.

## Why It Works

1. Split the string into five disjoint ranges: `A = [1, I-1]`, `B = [I, J]`, `C = [J+1, K-1]`, `D = [K, L]`, and `E = [L+1, |S|]`.
   One command replaces `A B C D E` with `A D' C B' E`, where `X'` means `X` reversed and shifted by `+1 mod 26`.
2. Reversing a range and shifting its letters modulo 26 commute (order does not change the result).
   Applying both updates to a block toggles `revFlag` with XOR `1` and increments `shiftVal` modulo `26`.
3. Splitting a forward block (`revFlag = 0`) at offset `leftLen` keeps `startPos` for the left piece and moves the right piece to `startPos + leftLen`.
   Splitting a reversed block (`revFlag = 1`) reverses the memory order: the logical left piece starts at `startPos + rightLen`, and the logical right piece starts at `startPos`.
4. Adjacent endpoints (`J + 1 = K`) leave `C` empty (`middleCount = 0`), so the swap places `D'` right before `B'`.
   Endpoint cuts (`I = 1` or `L = |S|`) leave `A` or `E` empty with no extra branches.
5. Rebuilding every time `blockCount >= 400` guarantees `blockCount` never exceeds `rebuildLimit + 3`.
   A final rebuild runs when the list has more than one block or carries a nonzero `revFlag` or `shiftVal`.

This table maps each field of `SegmentBlock` to its role.

| Field | Meaning |
| --- | --- |
| `startPos` | Zero-based start index inside `sourceBuf` |
| `length` | Number of characters in the slice |
| `shiftVal` | Pending letter shift in `0..25` |
| `revFlag` | `1` when characters read right to left, else `0` |

This descriptor keeps each block compact at 12 bytes inside a flat array.

This worked example traces the fourth sample case (`zabcdefghi` with five commands).

| Step | Command | `D'` | `C` | `B'` | Resulting string |
| --- | --- | --- | --- | --- | --- |
| Init | — | — | — | — | `zabcdefghi` |
| 1 | `1 1 10 10` | `j` | `abcdefgh` | `a` | `jabcdefgha` |
| 2 | `1 5 6 10` | `bihgf` | *(empty)* | `edcbk` | `bihgfedcbk` |
| 3 | `2 4 7 9` | `cde` | `fe` | `hij` | `bcdefehijk` |
| 4 | `1 1 2 10` | `lkjifgfed` | *(empty)* | `c` | `lkjifgfedc` |
| 5 | `1 8 9 10` | `de` | *(empty)* | `fghgjklm` | `defghgjklm` |

The final row matches the sample output `defghgjklm`, including the `'z'` to `'a'` wrap in step 1.

## Code

Each block stores its slice inside `sourceBuf` together with pending reversal and shift tags.

```nim
type SegmentBlock = object
  startPos: int32
  length: int32
  shiftVal: uint8
  revFlag: uint8
  padZero: uint8
  padOne: uint8
```

Padding bytes align each descriptor cleanly in memory.
Storing `shiftVal` in `0..25` avoids repeated modulo work inside the inner loop.
Each descriptor takes `O(1)` space and zero heap allocations.

Updating one swapped block flips its direction bit and increments its shift modulo 26.

```nim
proc transformBlock(seg: SegmentBlock): SegmentBlock {.inline.} =
  var updated = seg
  updated.revFlag = updated.revFlag xor 1'u8
  inc updated.shiftVal
  if updated.shiftVal == alphabetSize:
    updated.shiftVal = 0'u8
  result = updated
```

The single equality check wraps `26` back to `0` without division.
Reversing twice cancels via XOR, matching the exact rule on repeated commands.
Each call finishes in `O(1)` time.

Splitting a block divides reversed and forward slices with opposite memory offsets.

```nim
          if oldSeg.revFlag == 0'u8:
            blocks[scanBlock] = SegmentBlock(
              startPos: oldSeg.startPos, length: leftLen,
              shiftVal: oldSeg.shiftVal, revFlag: 0'u8)
            blocks[scanBlock + 1] = SegmentBlock(
              startPos: oldSeg.startPos + leftLen, length: rightLen,
              shiftVal: oldSeg.shiftVal, revFlag: 0'u8)
          else:
            blocks[scanBlock] = SegmentBlock(
              startPos: oldSeg.startPos + rightLen, length: leftLen,
              shiftVal: oldSeg.shiftVal, revFlag: 1'u8)
            blocks[scanBlock + 1] = SegmentBlock(
              startPos: oldSeg.startPos, length: rightLen,
              shiftVal: oldSeg.shiftVal, revFlag: 1'u8)
```

For a reversed block, the left half in logical order sits at the high end of its source slice.
Swapping those offsets keeps lazy tags intact without touching `sourceBuf`.
Shifting the tail of `blocks` runs in `O(blockCount)` time with `moveMem`.

Flattening materializes every block into `destBuf` and swaps the two buffers.

```nim
      if shiftVal == 0'u8:
        copyMem(addr destBuf[dstStart], addr sourceBuf[srcStart], spanLen)
      else:
        for offset in 0..<spanLen:
          var shifted = sourceBuf[srcStart + offset] + shiftVal
          if shifted >= alphabetSize:
            shifted -= alphabetSize
          destBuf[dstStart + offset] = shifted
```

Unshifted forward runs copy in bulk through `copyMem`.
Shifted bytes wrap with one branch instead of integer division modulo 26.
One rebuild processes exactly `|S|` bytes in `O(|S|)` time.

## Complexity

Let `L = |S|` be the string length, `N` the command count, and `B = 400` the rebuild limit.

This table breaks down time and space across each phase of one test case.

| Phase | Time | Space |
| --- | --- | --- |
| Read input word | `O(L)` | `O(L)` |
| Single command scan, split, and reorder | `O(B)` | `O(B)` |
| All rebuilds across `N` commands | `O((N / B) * L)` | `O(L)` |
| Final rebuild and buffered output | `O(L)` | `O(L)` |
| Total per test case | `O(L + N * (B + L / B))` | `O(L + B)` |

Choosing `B` near `sqrt(L)` balances scan cost against rebuild cost at `O(N * sqrt(L))` time per test case.
Direct simulation takes `O(N * L)` time per test case, which grows hundreds of times slower at `L = N = 10^5`.
With fixed `B = 400`, every `10^5` command run uses at most `250` to `1000` lightweight rebuilds and minimal memory.
