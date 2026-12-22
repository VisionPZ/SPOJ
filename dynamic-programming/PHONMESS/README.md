# PHONMESS — Messy Phone List (SPOJ)

<https://www.spoj.com/problems/PHONMESS/>

## Problem

Each test case gives a hometown area code and raw phone entries pairing a number with a name. Normalize all entries and drop every phone number shared by two or more people. Keep each remaining person's latest valid phone number.

Output the final count `k`, then print `k` lines formatted as `[first name] [last name]: [phone number]`. Sort output lines alphabetically by last name, breaking ties by first name.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases `t` | `1 <= t < 50` |
| Entries per case `n` | `1 <= n < 1000` |
| Area and local code length | `3` to `10` digits each |
| First and last name length | `1` to `20` English letters each |
| Judge time limit | `500 ms` |
| Source size cap | `10000 B` |

The small `n` bound allows two `O(n log n)` index sorts per test case without hash tables.

The sample input:

```
2
10 0608
Sastre,Carlos 030/64 736 666
Voigt,Jens 07401-4498
A Winokurow 0289-334405
Jan ULLRICH 089-77 98 00 9
089/779 8009 Ullrich,Jan
LANCE Armstrong 0608 / 220 4 768 86
Jan Ullrich 089/7798 005
02 89 / 33 44 05 Contador,A
ArmStrong,Lance 220476886
Ullrich,JaN 0289 / 334405
5 012
Becker,Franz 1200344
Becker,Boris 034/50005
Boris Becker 012 / 50 005
5000 5 Boris Becker
Franz Beckenbauer 332323
 
```

The sample output:

```
4
Lance Armstrong: 0608-220476886
Carlos Sastre: 030-64736666
Jan Ullrich: 089-7798005
Jens Voigt: 07401-4498
3
Franz Beckenbauer: 012-332323
Boris Becker: 012-50005
Franz Becker: 012-1200344
```

## Idea

Sort the same entry list twice, like indexing a paper directory first by person and then by phone number. First normalize every name and phone number into a reusable byte pool so later passes compare byte slices. Sorting indices by `(last, first)` assigns each distinct person a sequential ID already in final output order.

Sorting indices by phone number groups equal numbers together, which exposes every shared number in one linear scan. A naive quadratic check compares every pair of entries, while sorting handles `n < 1000` in guaranteed `O(n log n)` worst-case time. One final scan in original input order records each person's latest non-conflicting entry.

## Why It Works

Four invariants establish correctness for every test case.

1. Letter characters and digit characters never overlap, so checking the first non-blank character splits name and phone uniquely.
2. Phone numbers stay as digit strings with `-` separating area and local code, preserving leading zeros and split points.
3. Assigning `personId` after sorting by `(last, first)` guarantees ascending `personId` matches the required output sort order.
4. Marking a phone run as conflicted whenever two entries have different `personId` values removes every shared entry before picking the latest valid one.

The main terms used by the solution:

| Term | Meaning |
|---|---|
| `pool` | Reusable per-case string storing all normalized names and phones |
| `personId` | Zero-based ID assigned in sorted `(last, first)` order |
| `conflict` | Boolean flag marking entries whose phone belongs to multiple people |
| `latestForPerson` | Array mapping each `personId` to its last non-conflicting entry index |

These four structures let every pass operate on integer indices without allocating per-entry strings.

A script-traced worked example for sample case 1:

```
testcase 1: n=10, home=0608
   1. Carlos Sastre -> 030-64736666 [ok]
   2. Jens Voigt -> 07401-4498 [ok]
   3. A Winokurow -> 0289-334405 [CONFLICT]
   4. Jan Ullrich -> 089-7798009 [ok]
   5. Jan Ullrich -> 089-7798009 [ok]
   6. Lance Armstrong -> 0608-220476886 [ok]
   7. Jan Ullrich -> 089-7798005 [ok]
   8. A Contador -> 0289-334405 [CONFLICT]
   9. Lance Armstrong -> 0608-220476886 [ok]
  10. Jan Ullrich -> 0289-334405 [CONFLICT]
final sorted:
  Lance Armstrong: 0608-220476886
  Carlos Sastre: 030-64736666
  Jan Ullrich: 089-7798005
  Jens Voigt: 07401-4498
```

The trace drops entries 3, 8, and 10, so Jan Ullrich keeps his latest clean number `089-7798005`.

## Code

**Merge sort on indices.** Sorts entry indices by either name or phone without mutating input order.

```nim
proc mergeSortIndices(order, tmp: var seq[int], entries: seq[Entry], pool: string, count: int, byName: bool) =
  var width = 1
  while width < count:
    var left = 0
    while left < count:
      let mid = min(left + width, count)
      let right = min(left + width + width, count)
      var i = left
      var j = mid
      var k = left
      while i < mid and j < right:
        let ia = order[i]
        let ib = order[j]
        let cmp = if byName: compareByName(pool, entries[ia], entries[ib], ia, ib) else: compareByPhone(pool, entries[ia], entries[ib])
        if cmp <= 0:
          tmp[k] = ia
          i += 1
        else:
          tmp[k] = ib
          j += 1
        k += 1
      while i < mid:
        tmp[k] = order[i]
        i += 1
        k += 1
      while j < right:
        tmp[k] = order[j]
        j += 1
        k += 1
      left += width + width
    for idx in 0..<count: order[idx] = tmp[idx]
    width += width
```

Iterative bottom-up merge sort guarantees `O(n log n)` comparisons and avoids recursion depth issues. It keeps `entries` in input order so the final scan preserves chronology.

**Conflict detection and selection.** Groups equal phone numbers, flags conflicts, and selects each person's latest clean entry.

```nim
  mergeSortIndices(orderIdx, mergeTmp, entries, pool, entryCount, false)
  var runStart = 0
  while runStart < entryCount:
    var runEnd = runStart + 1
    let baseIdx = orderIdx[runStart]
    let basePerson = entries[baseIdx].personId
    var hasConflict = false
    while runEnd < entryCount:
      let curIdx = orderIdx[runEnd]
      if compareByPhone(pool, entries[baseIdx], entries[curIdx]) != 0: break
      if entries[curIdx].personId != basePerson: hasConflict = true
      runEnd += 1
    if hasConflict:
      for pos in runStart..<runEnd: entries[orderIdx[pos]].conflict = true
    runStart = runEnd
  latestForPerson.setLen personCount
  for pid in 0..<personCount: latestForPerson[pid] = -1
  for idx in 0..<entryCount:
    if not entries[idx].conflict: latestForPerson[entries[idx].personId] = idx
```

The inner loop checks every entry sharing the same phone string before setting flags. Duplicate entries from the same person keep `hasConflict` false, while any mismatch removes the entire run.

## Complexity

The cost breaks down across input reading, sorting, scanning, and buffered output.

| Phase | Time | Space |
|---|---|---|
| Input read | One pass over input bytes | Full input buffer |
| Parse and normalize | One pass per line | Reusable `pool` string |
| Name sort and ID assign | `O(n log n)` slice comparisons | Two `n`-element index arrays |
| Phone sort and conflict mark | `O(n log n)` slice comparisons | Reuses index arrays |
| Latest scan and output | `O(n)` plus output bytes | `256 KiB` output buffer |

String lengths stay capped at `20` letters and `21` phone bytes, so each slice comparison takes constant time.

The overall asymptotic bounds per test case:

| Measure | Big O |
|---|---|
| Time | `O(n log n)` per case (`O(t n log n)` total) |
| Space | `O(n)` working memory plus I/O buffers |

A naive pairwise conflict scan costs `O(n^2)` per case, while sorting stays fast and immune to hash collisions.
