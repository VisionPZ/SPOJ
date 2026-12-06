# VORONOI — Revenge of Voronoi (SPOJ)

<https://www.spoj.com/problems/VORONOI/>

## Problem

Recover one generator pixel per letter from a discrete Manhattan Voronoi diagram. Ties go to the alphabetically smallest letter, and any valid generator set is accepted.

Each case gives width W and height H, followed by H rows of W lowercase letters. Two zeroes end the input. Print the case number, then each letter with its zero-based x and y, sorted alphabetically. Add a blank line after every case.

| item | bound |
|---|---|
| width W | 1 to 32 |
| height H | 1 to 32 |
| letters | lowercase a to z |
| input cases | until the line `0 0` |
| judge limit | 100 ms, 1536 MB |

A tie at the nearest distance belongs to the smaller letter, so smaller letters need weak wins and larger letters need strict wins.

Sample input:

```
4 3
ooxx
ooxx
ooxx
4 1
null
4 4
aabb
aabb
ccdd
ccdd
0 0
```

Sample output:

```
Case 1:
o 0 0
x 2 0

Case 2:
l 2 0
n 0 0
u 1 0

Case 3:
a 0 0
b 2 0
c 0 2
d 2 2

```

## Idea

Place one flag per letter so every pixel salutes its nearest flag. The first flag is easy to place and the last one is not, because each new flag must respect every pixel already claimed.

The key fact is that a generator must stand on a pixel of its own letter. A pixel at distance zero from its own generator beats every other generator. That turns an infinite plane into at most 1024 candidate cells per letter.

For any pixel p of letter c and any other letter d, the diagram fixes a distance rule. If c < d, then c wins ties, so p must be at least as close to c's generator as to d's. If c > d, then c must win strictly. The program precomputes, for every pixel and every distance, a bitmask of the grid cells farther than that distance. Assigning one generator then filters every other letter's candidate mask with a few 64-bit word operations.

The search assigns the letter with the fewest surviving candidates first. A bad choice empties a later mask and dies early. This is a constraint search with forward checking, not a greedy walk. On a 32 by 32 grid a mask has 16 words, so one filter step touches a small fixed block of memory.

Takeaway: turn each distance rule into a bitmask, then let the smallest domain drive the search.

## Why It Works

1. A generator at its own pixel has distance zero there, so every other generator is farther. The generator must lie on a pixel of its letter.
2. For a pixel p of the smaller letter c, the rule is `dist(p, s_c) <= dist(p, s_d)`.
3. For a pixel p of the larger letter c, the rule is `dist(p, s_c) < dist(p, s_d)`.
4. `lessMasks[p][delta]` is the set of cells closer than delta to p. Its complement is the set at distance delta or more.
5. The complement of `lessMasks[p][delta + 1]` is the set farther than delta.
6. Intersecting the complements over all pixels of a letter gives the sites that satisfy that letter's side of every pair rule.
7. Mask filtering removes only sites that break a rule, so backtracking over the remaining sites still finds a solution when one exists.

| symbol | meaning |
|---|---|
| `W`, `H` | grid width and height |
| `cellCount` | W * H pixels |
| `wordCount` | 64-bit words per mask, `ceil(cellCount / 64)` |
| `maxDistance` | W + H - 2, the largest Manhattan distance |
| `lessMasks` | strict distance masks for every pixel and distance |
| `candidateMasks` | surviving site cells for each letter |
| `siteCell` | one candidate pixel index |

The row `null` shows the tie rule in action. Sites are n at 0, u at 1, and l at 2.

| pixel | x | dist to n | dist to u | dist to l | owner |
|---|---|---|---|---|---|
| n | 0 | 0 | 1 | 2 | n |
| u | 1 | 1 | 0 | 1 | u |
| l | 2 | 2 | 1 | 0 | l |
| l | 3 | 3 | 2 | 1 | l |

The last pixel is closer to l than to any other site, so l keeps it even though its site is at x = 2. The tie at x = 1 goes to u because u is smaller than l.

## Code

**Setup and buffers.** The reader loads the whole stream, and one flush buffer carries all output.

```nim
const flushBlockBytes = 1 shl 17
const maxLetters = 26
const maxWords = 16
const savedStride = maxLetters + 1

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var token = ""
  while pos < data.len and data[pos] > ' ':
    token.add data[pos]
    pos += 1
  return token

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var currentWidth = 0
var currentHeight = 0
var cellCount = 0
var wordCount = 0
var maxDistance = 0
var distanceTable: seq[uint8]
var lessMasks: seq[uint64]
var fullMasks: seq[uint64]
var cellLetters: seq[seq[int]]
var letterOrder: seq[int]
var candidateMasks: seq[seq[uint64]]
var chosenSites: seq[int]
var siteOrder: seq[seq[int]]
var cachedWidth = -1
var cachedHeight = -1
```

Cells are numbered in row-major order, and `cachedWidth` / `cachedHeight` keep the geometry tables between cases of the same size.

**Distance table.** One byte per pair holds every Manhattan distance, and the mask builder sorts cells by distance.

```nim
proc allDistances() =
  distanceTable = newSeq[uint8](cellCount * cellCount)
  for row in 0 .. currentHeight - 1:
    for column in 0 .. currentWidth - 1:
      let firstCell = row * currentWidth + column
      for otherRow in 0 .. currentHeight - 1:
        for otherColumn in 0 .. currentWidth - 1:
          let secondCell = otherRow * currentWidth + otherColumn
          let manhattan = abs(row - otherRow) + abs(column - otherColumn)
          distanceTable[firstCell * cellCount + secondCell] = uint8(manhattan)

proc buildMasks() =
  lessMasks = newSeq[uint64](cellCount * (maxDistance + 2) * wordCount)
  fullMasks = newSeq[uint64](wordCount)
  for wordIndex in 0 .. wordCount - 1:
    fullMasks[wordIndex] = 0xFFFFFFFFFFFFFFFF'u64
  let remainder = cellCount mod 64
  if remainder != 0:
    fullMasks[wordCount - 1] = (uint64(1) shl remainder) - 1'u64
  var distanceCounts = newSeq[int](maxDistance + 2)
  var distanceOffsets = newSeq[int](maxDistance + 2)
  var orderedCells = newSeq[int](cellCount)
  var accumulated = newSeq[uint64](wordCount)
  for firstCell in 0 .. cellCount - 1:
    for distanceValue in 0 .. maxDistance:
      distanceCounts[distanceValue] = 0
    let rowBase = firstCell * cellCount
    for secondCell in 0 .. cellCount - 1:
      distanceCounts[int(distanceTable[rowBase + secondCell])] += 1
    var running = 0
    for distanceValue in 0 .. maxDistance:
      distanceOffsets[distanceValue] = running
      running += distanceCounts[distanceValue]
    for secondCell in 0 .. cellCount - 1:
      let distanceValue = int(distanceTable[rowBase + secondCell])
      orderedCells[distanceOffsets[distanceValue]] = secondCell
      distanceOffsets[distanceValue] += 1
    for wordIndex in 0 .. wordCount - 1:
      accumulated[wordIndex] = 0'u64
    let maskBase = firstCell * (maxDistance + 2) * wordCount
    var cellCursor = 0
    for distanceValue in 0 .. maxDistance:
      let baseIndex = maskBase + distanceValue * wordCount
      for wordIndex in 0 .. wordCount - 1:
        lessMasks[baseIndex + wordIndex] = accumulated[wordIndex]
      let cellEnd = cellCursor + distanceCounts[distanceValue]
      while cellCursor < cellEnd:
        let secondCell = orderedCells[cellCursor]
        accumulated[secondCell div 64] = accumulated[secondCell div 64] or
          (uint64(1) shl (secondCell mod 64))
        cellCursor += 1
    let lastIndex = maskBase + maxDistance * wordCount
    for wordIndex in 0 .. wordCount - 1:
      lessMasks[lastIndex + wordCount + wordIndex] = accumulated[wordIndex]
```

The counting pass avoids per-distance bucket allocations. The last mask layer is the whole grid, so a strict rule at the largest distance has an exact complement.

**Candidate order.** Large cells try their most central pixels first, and small cells keep row-major order.

```nim
proc buildSiteOrder() =
  siteOrder = newSeq[seq[int]](maxLetters)
  for letterIndex in 0 .. maxLetters - 1:
    siteOrder[letterIndex] = newSeq[int](0)
    if cellLetters[letterIndex].len == 0:
      continue
    if cellLetters[letterIndex].len <= 12 or cellLetters[letterIndex].len > 200:
      for pixelCell in cellLetters[letterIndex]:
        siteOrder[letterIndex].add pixelCell
      continue
    var scores = newSeq[int](0)
    for candidateCell in cellLetters[letterIndex]:
      var worstDistance = 0
      for pixelCell in cellLetters[letterIndex]:
        let distanceValue = abs(candidateCell div currentWidth - pixelCell div currentWidth) +
                            abs(candidateCell mod currentWidth - pixelCell mod currentWidth)
        if distanceValue > worstDistance:
          worstDistance = distanceValue
      siteOrder[letterIndex].add candidateCell
      scores.add worstDistance
    var position = 1
    while position < siteOrder[letterIndex].len:
      let currentCell = siteOrder[letterIndex][position]
      let currentScore = scores[position]
      var insertAt = position
      while insertAt > 0 and scores[insertAt - 1] > currentScore:
        siteOrder[letterIndex][insertAt] = siteOrder[letterIndex][insertAt - 1]
        scores[insertAt] = scores[insertAt - 1]
        insertAt -= 1
      siteOrder[letterIndex][insertAt] = currentCell
      scores[insertAt] = currentScore
      position += 1
```

The score is the worst distance from a candidate to its own pixels. A central candidate tends to pass the forward checks, which shortens the search.

**Domain size and letter choice.** A half-byte lookup counts live candidates, and the smallest domain goes next.

```nim
var greaterMask: array[maxWords, uint64]
var lesserMask: array[maxWords, uint64]
var boundaryMask: array[maxWords, uint64]
var savedMasks: seq[array[maxWords, uint64]]
var savedLetters: seq[int]
var assignedLetter: array[maxLetters, bool]
var remainingLetters = 0

proc popcount64(value: uint64): int =
  var bits = value
  bits = bits - ((bits shr 1) and 0x5555555555555555'u64)
  bits = (bits and 0x3333333333333333'u64) + ((bits shr 2) and 0x3333333333333333'u64)
  bits = (bits + (bits shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  return int((bits * 0x0101010101010101'u64) shr 56)

proc candidateCount(letterIndex: int): int =
  var total = 0
  for wordIndex in 0 .. wordCount - 1:
    total += popcount64(candidateMasks[letterIndex][wordIndex])
  return total

proc pickLetter(): int =
  var bestLetter = -1
  var bestCount = 1 shl 30
  for letterIndex in 0 .. maxLetters - 1:
    if assignedLetter[letterIndex] or cellLetters[letterIndex].len == 0:
      continue
    let count = candidateCount(letterIndex)
    if count < bestCount:
      bestCount = count
      bestLetter = letterIndex
      if count <= 1:
        break
  return bestLetter
```

A count of one stops the scan immediately. Assigning a letter with one candidate is the cheapest way to shrink every other domain.

**Search step.** Each candidate builds two masks, filters every open letter, and restores the saved masks on failure.

```nim
proc searchSites(depth: int): bool =
  if remainingLetters == 0:
    return true
  let currentLetter = pickLetter()
  if currentLetter < 0:
    return false
  for orderIndex in 0 .. siteOrder[currentLetter].len - 1:
    let siteCell = siteOrder[currentLetter][orderIndex]
    if (candidateMasks[currentLetter][siteCell div 64] and
        (uint64(1) shl (siteCell mod 64))) == 0'u64:
      continue
    for wordIndex in 0 .. wordCount - 1:
      greaterMask[wordIndex] = fullMasks[wordIndex]
      lesserMask[wordIndex] = fullMasks[wordIndex]
    for pixelCell in cellLetters[currentLetter]:
      let distanceValue = int(distanceTable[pixelCell * cellCount + siteCell])
      let baseIndex = (pixelCell * (maxDistance + 2) + distanceValue) * wordCount
      for wordIndex in 0 .. wordCount - 1:
        greaterMask[wordIndex] = greaterMask[wordIndex] and
          (fullMasks[wordIndex] xor lessMasks[baseIndex + wordIndex])
        lesserMask[wordIndex] = lesserMask[wordIndex] and
          (fullMasks[wordIndex] xor lessMasks[baseIndex + wordCount + wordIndex])
    var feasible = true
    var futureIndex = 0
    for futureLetter in 0 .. maxLetters - 1:
      if futureLetter == currentLetter or assignedLetter[futureLetter] or
          cellLetters[futureLetter].len == 0:
        continue
      if futureLetter > currentLetter:
        for wordIndex in 0 .. wordCount - 1:
          boundaryMask[wordIndex] = greaterMask[wordIndex]
      else:
        for wordIndex in 0 .. wordCount - 1:
          boundaryMask[wordIndex] = lesserMask[wordIndex]
      for pixelCell in cellLetters[futureLetter]:
        let distanceValue = int(distanceTable[pixelCell * cellCount + siteCell])
        let baseIndex = (pixelCell * (maxDistance + 2) + distanceValue) * wordCount
        if currentLetter < futureLetter:
          for wordIndex in 0 .. wordCount - 1:
            boundaryMask[wordIndex] = boundaryMask[wordIndex] and
              lessMasks[baseIndex + wordIndex]
        else:
          for wordIndex in 0 .. wordCount - 1:
            boundaryMask[wordIndex] = boundaryMask[wordIndex] and
              lessMasks[baseIndex + wordCount + wordIndex]
      var hasCandidate = false
      let saveIndex = depth * savedStride + futureIndex
      savedLetters[saveIndex] = futureLetter
      for wordIndex in 0 .. wordCount - 1:
        savedMasks[saveIndex][wordIndex] = candidateMasks[futureLetter][wordIndex]
        candidateMasks[futureLetter][wordIndex] = candidateMasks[futureLetter][wordIndex] and
          boundaryMask[wordIndex]
        if candidateMasks[futureLetter][wordIndex] != 0'u64:
          hasCandidate = true
      futureIndex += 1
      if not hasCandidate:
        feasible = false
        break
    if feasible:
      chosenSites[currentLetter] = siteCell
      assignedLetter[currentLetter] = true
      remainingLetters -= 1
      if searchSites(depth + 1):
        return true
      remainingLetters += 1
      assignedLetter[currentLetter] = false
      chosenSites[currentLetter] = -1
    for undoIndex in 0 .. futureIndex - 1:
      let saveIndex = depth * savedStride + undoIndex
      let undoLetter = savedLetters[saveIndex]
      for wordIndex in 0 .. wordCount - 1:
        candidateMasks[undoLetter][wordIndex] = savedMasks[saveIndex][wordIndex]
  return false
```

`savedMasks` is indexed by depth and future index, so recursive calls never overwrite a parent frame's saved data.

**Case driver.** Each case rebuilds the letter cells, runs the search, and prints the chosen sites.

```nim
savedMasks = newSeq[array[maxWords, uint64]](savedStride * savedStride)
savedLetters = newSeq[int](savedStride * savedStride)

var caseNumber = 0
while true:
  currentWidth = nextInt(inputData, scanPos)
  currentHeight = nextInt(inputData, scanPos)
  if currentWidth == 0 and currentHeight == 0:
    break
  caseNumber += 1
  cellCount = currentWidth * currentHeight
  wordCount = (cellCount + 63) div 64
  maxDistance = currentWidth + currentHeight - 2
  var diagram = newSeq[string](0)
  for row in 0 .. currentHeight - 1:
    diagram.add nextToken(inputData, scanPos)
  cellLetters = newSeq[seq[int]](maxLetters)
  for letterIndex in 0 .. maxLetters - 1:
    cellLetters[letterIndex] = newSeq[int](0)
  for row in 0 .. currentHeight - 1:
    for column in 0 .. currentWidth - 1:
      let letterIndex = int(diagram[row][column]) - 97
      cellLetters[letterIndex].add row * currentWidth + column
  letterOrder = newSeq[int](0)
  for letterIndex in 0 .. maxLetters - 1:
    if cellLetters[letterIndex].len > 0:
      letterOrder.add letterIndex
  candidateMasks = newSeq[seq[uint64]](maxLetters)
  for letterIndex in 0 .. maxLetters - 1:
    candidateMasks[letterIndex] = newSeq[uint64](wordCount)
  for letterIndex in 0 .. maxLetters - 1:
    for pixelCell in cellLetters[letterIndex]:
      candidateMasks[letterIndex][pixelCell div 64] = candidateMasks[letterIndex][pixelCell div 64] or
        (uint64(1) shl (pixelCell mod 64))
  chosenSites = newSeq[int](maxLetters)
  for letterIndex in 0 .. maxLetters - 1:
    chosenSites[letterIndex] = -1
  if cachedWidth != currentWidth or cachedHeight != currentHeight:
    allDistances()
    buildMasks()
    cachedWidth = currentWidth
    cachedHeight = currentHeight
  buildSiteOrder()
  for letterIndex in 0 .. maxLetters - 1:
    assignedLetter[letterIndex] = cellLetters[letterIndex].len == 0
  remainingLetters = letterOrder.len
  discard searchSites(0)
  appendOutput("Case " & $caseNumber & ":\n")
  for letterIndex in 0 .. maxLetters - 1:
    if chosenSites[letterIndex] < 0:
      continue
    let siteCell = chosenSites[letterIndex]
    appendOutput(chr(letterIndex + 97) & " " & $(siteCell mod currentWidth) & " " &
      $(siteCell div currentWidth) & "\n")
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The search runs once per case. The distance tables are reused while the grid size stays the same.

## Complexity

The geometry is built once per grid size, and each case pays only for its own search.

| phase | time | space |
|---|---|---|
| distance table | O((W*H)^2) | O((W*H)^2) bytes |
| mask build | O((W*H)^2 + W*H*D*words) | O(W*H*D*words) |
| case setup | O(W*H + L*C log C) | O(W*H) |
| site search | O(L * C * words) per visited node | O(L * words) saved masks |

| measure | Big O |
|---|---|
| time per grid size | O((W*H)^2 + W*H*D*words) |
| time per case | O(L * C * words) per visited node |
| space | O(W*H*D*words) |

Here D is the largest Manhattan distance, L is the number of letters, and C is the largest cell. A 32 by 32 grid gives D = 62, words = 16, and about 8.4 MB of masks. Trying every site combination instead would multiply the branching factor by the full grid area at every level.

Takeaway: precompute the geometry once, then let small candidate domains end bad branches early.
