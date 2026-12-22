# LUCISORT — Lucifer Sort (SPOJ)

https://www.spoj.com/problems/LUCISORT/

## Problem

A shelf holds distinct numbered books, and one move pulls any book out and drops it back in the center slot. Find the minimum number of moves needed to sort the shelf in increasing order from left to right.

Input begins with the number of shelves, followed by two lines per shelf: the book count and the distinct serial numbers. For each shelf, print the minimum number of moves on one line, or `YOU ARE DOOMED` when sorting is impossible.

The table summarizes the statement bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Shelves per file | At most `100` |
| Serial numbers | Distinct integers in `[0, 10^7]` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source size limit | `15000 B` |

Every shelf in this problem is sortable in at most `N` moves.

Sample input:

```
3
6
1 2 3 4 5 6
6
2 1 3 4 5 6
6
6 5 4 3 2 1
```

Sample output:

```
0
3
6
```

## Idea

Sort the shelf like pushing cards into the middle slot of a deck while two ordered edges stay untouched. Rank-compress the books to `1..N`, find both ordered edges around center, and count middle books plus any tie-break move. The naive breadth-first search explores up to `N!` states and stalls quickly, while this algorithm runs in linear time per shelf.

Two-pass radix sort maps serial numbers to their original positions in `O(N)` time, and one scan finds both ordered edges. Every shelf finishes with linear work and constant extra memory per bucket.

## Why It Works

Both parity rules for replacing a book land at the exact same 1-based slot `C = floor(N / 2) + 1`. When `N - 1` remaining books are even, slot `C` sits right after `(N - 1) / 2` books. When `N - 1` is odd, slot `C` sits right after `N / 2` books.

1. A single move picks a book at position `i` and places it at slot `C`.
2. Picking from `i < C` shifts positions `i + 1 .. C` left by one and leaves all positions above `C` fixed.
3. Picking from `i > C` shifts positions `C .. i - 1` right by one and leaves all positions below `C` fixed.
4. Let `L` be the largest prefix `1..L` with increasing positions all at or left of `C`.
5. Let `R` be the smallest suffix `R..N` with increasing positions all at or right of `C`.
6. Every non-sorted shelf satisfies `L + 1 < R` because `pos[L]` and `pos[R]` cannot both equal `C`.
7. Middle books `L+1..R-1` must cross slot `C` at least once, giving the base count `R-L-1`.
8. One extra move is forced when both boundary directions conflict at slot `C`, because moving one side pushes the other across `C`.
9. Picking either `L+1` or `R-1` lowers the formula by one, and no move lowers it by more.
10. Starting from `L = 0` and `R = N + 1` gives an upper bound of `N` moves, so every distinct shelf is sortable.

The table lists each term in the exact move formula for a non-sorted shelf.

| Term | Definition |
| :--- | :--- |
| `C` | Fixed 1-based insert slot, `floor(N / 2) + 1` |
| `pos[k]` | 1-based shelf position of the `k`-th smallest book |
| `L` | Largest prefix with `pos[1] < ... < pos[L] <= C` |
| `R` | Smallest suffix with `C <= pos[R] < ... < pos[N]` |
| `base` | Middle count `R - L - 1` |
| `extra` | `1` when the active boundary conflict fires, else `0` |

This formula gives the exact minimum for every shelf length and center parity.

The table traces three shelves with visible values of `L`, `R`, `base`, and `extra`.

| Shelf | `N` | `C` | `pos[1..N]` | `L` | `R` | `base` | `extra` | Answer |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| `2 1 3 4 5 6` | `6` | `4` | `[2, 1, 3, 4, 5, 6]` | `1` | `4` | `2` | `1` | `3` |
| `2 1 3 5 4` | `5` | `3` | `[2, 1, 3, 5, 4]` | `1` | `5` | `3` | `1` | `4` |
| `6 5 4 3 2 1` | `6` | `4` | `[6, 5, 4, 3, 2, 1]` | `0` | `7` | `6` | `0` | `6` |

In the second row, `pos[2] = 1 < 3` and `pos[4] = 5 > 3` force one book to move twice, raising `3` to `4`.

## Code

Bulk input reads the full stream into one string buffer so parsing avoids per-token syscalls.

```nim
proc readAllInput(): string =
  result = ""
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)
```

`readChunkBytes` equals `1 MiB`, and `copyMem` appends each slice without splitting lines. The hand digit scanner below parses unsigned integers directly by byte index.

```nim
proc readNextInt(inputData: string, scanPos: var int, hasToken: var bool): uint64 =
  let totalBytes = inputData.len
  while scanPos < totalBytes:
    let code = int(inputData[scanPos])
    if code >= firstDigitCode and code <= lastDigitCode:
      break
    inc scanPos
  if scanPos >= totalBytes:
    hasToken = false
    return 0'u64
  hasToken = true
  var parsedValue = 0'u64
  while scanPos < totalBytes:
    let digit = int(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    parsedValue = parsedValue * 10'u64 + uint64(digit)
    inc scanPos
  return parsedValue
```

It skips blank lines, tabs, carriage returns, and spaces while tracking EOF through `hasToken`. Leading zeros fold naturally into `parsedValue` in linear time.

Each book packs its serial number above its 1-based position inside one `uint64`. `sortEntries` switches to insertion sort for small shelves and 12-bit radix passes for larger ones.

```nim
proc radixPass(
  srcEntries: var seq[uint64],
  dstEntries: var seq[uint64],
  bucketCounts: var array[radixSize, int],
  bookCount: int,
  bitShift: int
) =
  zeroMem(addr bucketCounts[0], radixSize * sizeof(int))
  for i in 0 ..< bookCount:
    let bucket = int((srcEntries[i] shr bitShift) and radixMask)
    inc bucketCounts[bucket]
  var runningOffset = 0
  for bucket in 0 ..< radixSize:
    let countHere = bucketCounts[bucket]
    bucketCounts[bucket] = runningOffset
    runningOffset += countHere
  for i in 0 ..< bookCount:
    let entry = srcEntries[i]
    let bucket = int((entry shr bitShift) and radixMask)
    let destIndex = bucketCounts[bucket]
    dstEntries[destIndex] = entry
    inc bucketCounts[bucket]
```

`bucketCounts` holds `4096` slots and is reused across every pass and shelf. Shifting by `positionBits` (`24`) sorts values up to `10^7` in at most two linear passes.

`countLuciferMoves` reads the sorted positions straight from the low `24` bits and evaluates `L`, `R`, and `extra`.

```nim
proc countLuciferMoves(sortedEntries: seq[uint64], bookCount: int): int =
  let centerPos = (bookCount div 2) + 1
  var leftPrefix = 0
  while leftPrefix < bookCount:
    let bookPos = int(sortedEntries[leftPrefix] and positionMask)
    if bookPos > centerPos:
      break
    if leftPrefix > 0 and bookPos < int(sortedEntries[leftPrefix - 1] and positionMask):
      break
    inc leftPrefix
  var rightSuffix = bookCount + 1
  while rightSuffix > 1:
    let bookPos = int(sortedEntries[rightSuffix - 2] and positionMask)
    if bookPos < centerPos:
      break
    if rightSuffix <= bookCount and bookPos > int(sortedEntries[rightSuffix - 1] and positionMask):
      break
    dec rightSuffix
  let baseMoves = rightSuffix - leftPrefix - 1
  var extraMove = 0
  if leftPrefix >= 1 and int(sortedEntries[leftPrefix - 1] and positionMask) == centerPos:
    if int(sortedEntries[rightSuffix - 2] and positionMask) > centerPos:
      extraMove = 1
  elif rightSuffix <= bookCount and int(sortedEntries[rightSuffix - 1] and positionMask) == centerPos:
    if int(sortedEntries[leftPrefix] and positionMask) < centerPos:
      extraMove = 1
  elif int(sortedEntries[leftPrefix] and positionMask) < centerPos and
       int(sortedEntries[rightSuffix - 2] and positionMask) > centerPos:
    extraMove = 1
  return baseMoves + extraMove
```

`leftPrefix` tracks `L`, `rightSuffix` tracks `R`, and `isSorted` handles zero-move shelves before calling this proc. Because non-sorted shelves guarantee `leftPrefix + 1 < rightSuffix`, every indexed element stays inside `0 .. bookCount - 1`.

`main` allocates `primaryEntries` and `scratchEntries` once per program run, grows them only when needed, and flushes `outputBuffer` every `256 KiB`.

```nim
    var answerMoves = 0
    if not isSorted:
      let inScratch = sortEntries(primaryEntries, scratchEntries, bucketCounts, bookCount, maxSerial)
      if inScratch:
        answerMoves = countLuciferMoves(scratchEntries, bookCount)
      else:
        answerMoves = countLuciferMoves(primaryEntries, bookCount)
    outputBuffer.add($answerMoves)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
```

One final write after the loop flushes any remaining lines before exit.

## Complexity

Let `N` be the shelf length, `B = 4096` the radix base, and `p = 2` the pass count for values in `[0, 10^7]`.

The table breaks down time and space across each phase for one shelf of length `N`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(N)` | `O(total input bytes)` |
| Already-sorted check | `O(N)` | `O(1)` |
| Radix coordinate sort | `O(p * (N + B))` | `O(N + B)` |
| Boundary scan and formula | `O(N)` | `O(1)` |
| Buffered output | `O(1)` per shelf | `O(flushBlockBytes)` |
| Total per shelf | `O(N + B)` | `O(N + B)` |

In contrast, breadth-first search over permutations takes `O(N! * N)` time and fails for even modest shelf sizes.

For total input length `S` across all shelves, runtime is linear in `S` and memory holds two reusable arrays sized to the largest shelf.
