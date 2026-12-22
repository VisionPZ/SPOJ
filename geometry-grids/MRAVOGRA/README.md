# MRAVOGRA — Mravograd (SPOJ)

Problem URL: https://www.spoj.com/problems/MRAVOGRA/

## Problem

A rectangular grid has `H` horizontal streets and `V` vertical streets, with `N` distinct intersections holding umbrellas. Count how many intersections have at least two umbrellas tied for the smallest Manhattan distance (street-grid distance).

### Input and Output

The first line gives integers `H` and `V`, and the second line gives `N`. Each of the next `N` lines gives the row `h` and column `v` of one distinct umbrella. Print one integer: the count of wet intersections.

The table below lists the statement bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Horizontal streets (`H`) | `1 <= H <= 30,000` |
| Vertical streets (`V`) | `1 <= V <= 30,000` |
| Umbrellas (`N`) | `1 <= N <= 10` |
| Umbrella coordinates (`h`, `v`) | `1 <= h <= H`, `1 <= v <= V`, distinct |
| Time limit | `1,000 ms` |
| Source limit | `50,000 B` |

One integer fits in 32 bits even when nearly the whole grid is wet.

### Sample

Input 1:

```text
10 10
4
4 4
4 6
6 4
9 9
```

Output 1:

```text
19
```

Input 2:

```text
9 9
3
2 2
5 5
8 8
```

Output 2:

```text
36
```

Input 3:

```text
100 100
2
50 50
50 51
```

Output 3:

```text
0
```

## Idea

Think of fixing one horizontal street and sliding a spotlight along its intersections from left to right. On that row, umbrellas to the left get farther by 1 step per column. Umbrellas to the right get closer by 1 step per column.

We use a row sweep with prefix and suffix minimums over column groups. First we sort the umbrellas by column and group umbrellas that share the same column. For each row, we find the best vertical distance inside every column group and count ties inside that group.

Then one left-to-right pass computes the best left-side umbrella key and its tie count. One right-to-left pass computes the best right-side umbrella key and its tie count. Checking every umbrella column and every open gap between consecutive umbrella columns counts all wet cells on that row in `O(N)` work.

A naive grid scan checks all `H * V` intersections against all `N` umbrellas, reaching `9 * 10^9` steps. Grouping by column cuts each row from `V` checks down to at most `N` segments.

## Why It Works

1. On a fixed row `r`, umbrella `i` at `(h_i, v_i)` has distance `|r - h_i| + |c - v_i|`.
2. Multiple umbrellas in the same column `u_g` share `|c - u_g|`, so only those with the minimum `|r - h_i|` can win. Call that minimum `groupBestDist[g]` and its tie count `groupBestCount[g]`.
3. For any column `c >= u_g`, the distance to group `g` equals `(groupBestDist[g] - u_g) + c`. Every left group moves with slope `+1`.
4. For any column `c <= u_g`, the distance to group `g` equals `(groupBestDist[g] + u_g) - c`. Every right group moves with slope `-1`.
5. Between consecutive columns `u_g` and `u_{g+1}`, the left key is `prefixMin[g]` and the right key is `suffixMin[g + 1]`. Their distances tie where `2 * c = rightKey - leftKey`.
6. Let `keyDiff = rightKey - leftKey`. Left wins for `2 * c < keyDiff`, and right wins for `2 * c > keyDiff`. Both sides tie at `c = keyDiff / 2` when `keyDiff` is even.
7. Outside the outermost umbrella columns, only one side exists. Every intersection in that tail is wet when that side has at least 2 tied umbrellas.

This table maps each formula term to its meaning in the program.

| Term | Formula | Role |
| :--- | :--- | :--- |
| Left key | `groupBestDist[g] - u_g` | Constant part of distance from a group at or left of `c` |
| Right key | `groupBestDist[g] + u_g` | Constant part of distance from a group at or right of `c` |
| Key difference | `keyDiff = rightKey - leftKey` | Twice the column where left and right distances meet |
| Left strict limit | `(keyDiff - 1) div 2` | Largest integer column where left strictly beats right |
| Right strict start | `(keyDiff div 2) + 1` | Smallest integer column where right strictly beats left |

Because every column `c` is at least `1`, any `keyDiff <= 0` lets the right side win the entire open gap.

### Worked Example

Sample 1 places umbrellas at `(4, 4)`, `(4, 6)`, `(6, 4)`, and `(9, 9)` on a `10 x 10` grid. The picture below marks umbrellas as `U`, wet intersections as `?`, and dry intersections as `.`.

```text
r=10: . . . . ? . . . . .  (wet=1)
r= 9: . . . . ? . . . U .  (wet=1)
r= 8: . . . . . ? . . . .  (wet=1)
r= 7: . . . . . ? ? . . .  (wet=2)
r= 6: . . . U . ? ? ? . .  (wet=3)
r= 5: ? ? ? ? ? . . . ? ?  (wet=7)
r= 4: . . . U ? U . . . .  (wet=1)
r= 3: . . . . ? . . . . .  (wet=1)
r= 2: . . . . ? . . . . .  (wet=1)
r= 1: . . . . ? . . . . .  (wet=1)
```

Adding all ten row counts gives `19` wet intersections.

On row `r = 5`, the sorted column groups are `4`, `6`, and `9`. Group `4` holds two umbrellas `(4, 4)` and `(6, 4)`, both at vertical distance `1`, so `groupBestCount = 2`. Groups `6` and `9` have vertical distances `1` and `4`, each with count `1`.

That produces `prefixMin = [-3, -5, -5]` with `prefixCount = [2, 1, 2]`, and `suffixMin = [5, 7, 13]` with `suffixCount = [2, 1, 1]`. The table below shows every segment on row `5`.

| Segment | Columns | Comparison | Wet count |
| :--- | :--- | :--- | :--- |
| Left tail | `[1, 3]` | Right side only, `suffixCount[0] = 2` | `3` |
| Group 0 | `4` | Left dist `1` (count `2`) beats right dist `3` | `1` |
| Open gap 0 | `[5, 5]` | `keyDiff = 10`, exact tie at `c = 5` | `1` |
| Group 1 | `6` | Left dist `1` (count `1`) beats right dist `7` | `0` |
| Open gap 1 | `[7, 8]` | `keyDiff = 18`, tie at `9` is outside; left count `1` | `0` |
| Group 2 | `9` | Left dist `4` (count `2`), no right group | `1` |
| Right tail | `[10, 10]` | Left side only, `prefixCount[2] = 2` | `1` |

Row `5` contributes `3 + 1 + 1 + 0 + 0 + 1 + 1 = 7` wet intersections.

## Code

Input helper reads stdin into one string buffer and parses non-negative integers by scanning ASCII digits.

```nim
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const maxUmbrellas = 10

proc readAllStdin(): string =
  var inputData = newStringOfCap(1 shl 16)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add ' '
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

Appending a space after each line prevents adjacent lines from merging into one token. The scanner skips blank lines, tabs, and carriage returns safely because every input value is positive. Cost is linear in the input byte count.

Sorting and grouping organize umbrellas by ascending distinct column using fixed arrays of length `maxUmbrellas`.

```nim
  for sortIndex in 1 ..< umbrellaCount:
    let currentCol = umbrellaCols[sortIndex]
    let currentRow = umbrellaRows[sortIndex]
    var insertIndex = sortIndex - 1
    while insertIndex >= 0 and umbrellaCols[insertIndex] > currentCol:
      umbrellaCols[insertIndex + 1] = umbrellaCols[insertIndex]
      umbrellaRows[insertIndex + 1] = umbrellaRows[insertIndex]
      dec insertIndex
    umbrellaCols[insertIndex + 1] = currentCol
    umbrellaRows[insertIndex + 1] = currentRow

  var groupCols: array[maxUmbrellas, int]
  var groupStart: array[maxUmbrellas, int]
  var groupEnd: array[maxUmbrellas, int]
  var groupCount = 0
  var startIndex = 0
  while startIndex < umbrellaCount:
    var endIndex = startIndex + 1
    while endIndex < umbrellaCount and umbrellaCols[endIndex] == umbrellaCols[startIndex]:
      inc endIndex
    groupCols[groupCount] = umbrellaCols[startIndex]
    groupStart[groupCount] = startIndex
    groupEnd[groupCount] = endIndex
    inc groupCount
    startIndex = endIndex
```

Insertion sort moves parallel row and column arrays together without needing any extra import. Each group slice `[groupStart[g], groupEnd[g])` covers all umbrellas sharing one column. This step costs `O(N^2)` once before the row loop.

The per-row pass computes best vertical distances, prefix keys, and suffix keys over the `groupCount` column groups.

```nim
    for groupIndex in 0 ..< groupCount:
      var minRowDist = high(int)
      var minRowCount = 0
      for itemIndex in groupStart[groupIndex] ..< groupEnd[groupIndex]:
        var rowDiff = rowNumber - umbrellaRows[itemIndex]
        if rowDiff < 0:
          rowDiff = -rowDiff
        if rowDiff < minRowDist:
          minRowDist = rowDiff
          minRowCount = 1
        elif rowDiff == minRowDist:
          inc minRowCount
      groupBestDist[groupIndex] = minRowDist
      groupBestCount[groupIndex] = minRowCount

    prefixMin[0] = groupBestDist[0] - groupCols[0]
    prefixCount[0] = groupBestCount[0]
    for groupIndex in 1 ..< groupCount:
      let leftKey = groupBestDist[groupIndex] - groupCols[groupIndex]
      if leftKey < prefixMin[groupIndex - 1]:
        prefixMin[groupIndex] = leftKey
        prefixCount[groupIndex] = groupBestCount[groupIndex]
      elif leftKey == prefixMin[groupIndex - 1]:
        prefixMin[groupIndex] = leftKey
        prefixCount[groupIndex] = prefixCount[groupIndex - 1] + groupBestCount[groupIndex]
      else:
        prefixMin[groupIndex] = prefixMin[groupIndex - 1]
        prefixCount[groupIndex] = prefixCount[groupIndex - 1]

    let lastGroup = groupCount - 1
    suffixMin[lastGroup] = groupBestDist[lastGroup] + groupCols[lastGroup]
    suffixCount[lastGroup] = groupBestCount[lastGroup]
    for groupIndex in countdown(lastGroup - 1, 0):
      let rightKey = groupBestDist[groupIndex] + groupCols[groupIndex]
      if rightKey < suffixMin[groupIndex + 1]:
        suffixMin[groupIndex] = rightKey
        suffixCount[groupIndex] = groupBestCount[groupIndex]
      elif rightKey == suffixMin[groupIndex + 1]:
        suffixMin[groupIndex] = rightKey
        suffixCount[groupIndex] = suffixCount[groupIndex + 1] + groupBestCount[groupIndex]
      else:
        suffixMin[groupIndex] = suffixMin[groupIndex + 1]
        suffixCount[groupIndex] = suffixCount[groupIndex + 1]
```

Every umbrella belongs to exactly one group slice, so the inner loop visits `N` umbrellas per row in total. Equal keys add tie counts rather than overwriting them. Each row builds all arrays in `O(N)` time.

The counting block totals wet cells across the two outer tails, each umbrella column, and each open gap between consecutive columns.

```nim
    if groupCols[0] > 1 and suffixCount[0] >= 2:
      wetCount = wetCount + int64(groupCols[0] - 1)
    if groupCols[lastGroup] < colCount and prefixCount[lastGroup] >= 2:
      wetCount = wetCount + int64(colCount - groupCols[lastGroup])

    for groupIndex in 0 .. lastGroup:
      let colPos = groupCols[groupIndex]
      let leftDist = prefixMin[groupIndex] + colPos
      let leftWinners = prefixCount[groupIndex]
      if groupIndex == lastGroup:
        if leftWinners >= 2:
          inc wetCount
      else:
        let rightDist = suffixMin[groupIndex + 1] - colPos
        let rightWinners = suffixCount[groupIndex + 1]
        if leftDist < rightDist:
          if leftWinners >= 2:
            inc wetCount
        elif rightDist < leftDist:
          if rightWinners >= 2:
            inc wetCount
        else:
          inc wetCount

    for groupIndex in 0 ..< lastGroup:
      let gapStart = groupCols[groupIndex] + 1
      let gapEnd = groupCols[groupIndex + 1] - 1
      if gapStart <= gapEnd:
        let leftWinners = prefixCount[groupIndex]
        let rightWinners = suffixCount[groupIndex + 1]
        let keyDiff = suffixMin[groupIndex + 1] - prefixMin[groupIndex]
        if keyDiff <= 0:
          if rightWinners >= 2:
            wetCount = wetCount + int64(gapEnd - gapStart + 1)
        else:
          let leftLimit = (keyDiff - 1) div 2
          let rightStart = (keyDiff div 2) + 1
          if leftWinners >= 2:
            let leftEnd = if gapEnd < leftLimit: gapEnd else: leftLimit
            if leftEnd >= gapStart:
              wetCount = wetCount + int64(leftEnd - gapStart + 1)
          if rightWinners >= 2:
            let rightBegin = if gapStart > rightStart: gapStart else: rightStart
            if gapEnd >= rightBegin:
              wetCount = wetCount + int64(gapEnd - rightBegin + 1)
          if (keyDiff and 1) == 0:
            let tieCol = keyDiff div 2
            if tieCol >= gapStart and tieCol <= gapEnd:
              inc wetCount
```

The guard `keyDiff <= 0` prevents truncating integer division on negative numbers when the right group beats the left group across the gap. The sets `[1, u_0-1]`, `{u_g}`, `[u_g+1, u_{g+1}-1]`, and `[u_{last}+1, V]` partition `[1, V]` without overlap. Cost per row is `O(groupCount)`, which is at most `O(N)`.

The program finishes by writing the 64-bit answer through a buffered output string.

```nim
  outputBuffer.add $wetCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
```

Using `int64` prevents overflow on any grid up to `30,000 x 30,000`. The final flush guarantees the single answer line is emitted in one write call.

## Complexity

Total runtime is `O(N^2 + H * N)` and extra space is `O(N)`. With `H <= 30,000` and `N <= 10`, the inner work runs roughly `300,000` simple integer steps.

This table breaks down time and space by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Sort and group by column | `O(N^2)` | `O(N)` |
| Row sweep (`H` rows) | `O(H * N)` | `O(N)` |
| Output write | `O(1)` | `O(1)` |
| Total | `O(N^2 + H * N)` | `O(N)` |

By contrast, checking every intersection directly against all umbrellas costs `O(H * V * N)`, about `9 * 10^9` distance checks at maximum bounds. Grouping by column removes the factor of `V` completely.
