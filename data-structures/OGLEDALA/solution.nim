{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const radixBits = 16
const radixSize = 1 shl radixBits
const radixMask = radixSize - 1
const maxKeyMask = (1'u64 shl 48) - 1'u64

type
  Gap = object
    leftEdge: int64
    gapLength: int64

  Entry = object
    gapLength: int64
    gapCount: int64
    rootIndex: int32

var inputData = readAll(stdin)
var scanPos = 0

proc nextInt64(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - 48)
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var radixCounts: array[radixSize, int]

proc radixSortEntries(a: var seq[Entry]) =
  let n = a.len
  if n <= 1:
    return
  var tmp = newSeq[Entry](n)
  for pass in 0 .. 2:
    let shift = pass * radixBits
    for b in 0 ..< radixSize:
      radixCounts[b] = 0
    for i in 0 ..< n:
      let key = maxKeyMask - uint64(a[i].gapLength)
      let bucket = int((key shr shift) and uint64(radixMask))
      radixCounts[bucket] += 1
    var total = 0
    for b in 0 ..< radixSize:
      let c = radixCounts[b]
      radixCounts[b] = total
      total += c
    for i in 0 ..< n:
      let key = maxKeyMask - uint64(a[i].gapLength)
      let bucket = int((key shr shift) and uint64(radixMask))
      tmp[radixCounts[bucket]] = a[i]
      radixCounts[bucket] += 1
    swap(a, tmp)

proc countGapsIn(gapLength: int64, targetLength: int64): int64 =
  if gapLength < targetLength:
    return 0
  if gapLength == targetLength:
    return 1
  var lo = gapLength
  var cLo: int64 = 1
  var cHi: int64 = 0
  while lo + 1 >= targetLength:
    if lo == 1 and targetLength == 1:
      return cLo + cHi
    if lo == targetLength:
      return cLo
    if lo + 1 == targetLength:
      return cHi
    if lo <= 1:
      break
    if (lo and 1) == 1:
      let k = lo shr 1
      let newCLo = cLo + cLo + cHi
      let newCHi = cHi
      lo = k
      cLo = newCLo
      cHi = newCHi
    else:
      let k = lo shr 1
      let newCLo = cLo
      let newCHi = cLo + cHi + cHi
      lo = k - 1
      cLo = newCLo
      cHi = newCHi
  return 0

proc selectGap(startLeft: int64, startLen: int64, targetLength: int64, startRank: int64): int64 =
  var leftEdge = startLeft
  var gapLength = startLen
  var remaining = startRank
  while true:
    if gapLength == targetLength:
      if remaining == 1:
        return leftEdge
      remaining -= 1
    let firstLength = (gapLength - 1) shr 1
    let secondLength = gapLength - 1 - firstLength
    let midpoint = leftEdge + firstLength
    let firstCount = countGapsIn(firstLength, targetLength)
    if remaining <= firstCount:
      gapLength = firstLength
    else:
      leftEdge = midpoint + 1
      gapLength = secondLength
      remaining -= firstCount

let washbasinCount = nextInt64(inputData, scanPos)
let initialLadyCount = int(nextInt64(inputData, scanPos))
let queryCount = int(nextInt64(inputData, scanPos))

var occupiedLabels = newSeq[int64](initialLadyCount + 1)
for ladyIndex in 1 .. initialLadyCount:
  occupiedLabels[ladyIndex] = nextInt64(inputData, scanPos)

var requestedLadies = newSeq[int64](queryCount)
for queryIndex in 0 ..< queryCount:
  requestedLadies[queryIndex] = nextInt64(inputData, scanPos)

var initialGaps = newSeqOfCap[Gap](initialLadyCount + 1)
if occupiedLabels[1] > 1:
  initialGaps.add Gap(leftEdge: 1, gapLength: occupiedLabels[1] - 1)
for ladyIndex in 1 ..< initialLadyCount:
  let gLen = occupiedLabels[ladyIndex + 1] - occupiedLabels[ladyIndex] - 1
  if gLen > 0:
    initialGaps.add Gap(leftEdge: occupiedLabels[ladyIndex] + 1, gapLength: gLen)
if occupiedLabels[initialLadyCount] < washbasinCount:
  initialGaps.add Gap(leftEdge: occupiedLabels[initialLadyCount] + 1,
                      gapLength: washbasinCount - occupiedLabels[initialLadyCount])

var entries = newSeqOfCap[Entry](initialGaps.len * 48)
for rootIdx in 0 ..< initialGaps.len:
  var lo = initialGaps[rootIdx].gapLength
  var cLo: int64 = 1
  var cHi: int64 = 0
  while true:
    if cHi > 0:
      entries.add Entry(gapLength: lo + 1, gapCount: cHi, rootIndex: int32(rootIdx))
    if lo == 1:
      if cLo + cHi > 0:
        entries.add Entry(gapLength: 1, gapCount: cLo + cHi, rootIndex: int32(rootIdx))
      break
    if lo > 0 and cLo > 0:
      entries.add Entry(gapLength: lo, gapCount: cLo, rootIndex: int32(rootIdx))
    if lo == 0:
      break
    if (lo and 1) == 1:
      let k = lo shr 1
      let newCLo = cLo + cLo + cHi
      let newCHi = cHi
      lo = k
      cLo = newCLo
      cHi = newCHi
    else:
      let k = lo shr 1
      let newCLo = cLo
      let newCHi = cLo + cHi + cHi
      lo = k - 1
      cLo = newCLo
      cHi = newCHi

radixSortEntries(entries)

var qi = 0
let n64 = int64(initialLadyCount)
while qi < queryCount and requestedLadies[qi] <= n64:
  appendOutput($occupiedLabels[int(requestedLadies[qi])])
  outputBuffer.add '\n'
  qi += 1

var runningTotal: int64 = 0
var ei = 0
while qi < queryCount and ei < entries.len:
  let e = entries[ei]
  let nextTotal = runningTotal + e.gapCount
  while qi < queryCount and requestedLadies[qi] - n64 <= nextTotal:
    let localRank = (requestedLadies[qi] - n64) - runningTotal
    let g = initialGaps[int(e.rootIndex)]
    let selectedLeft = selectGap(g.leftEdge, g.gapLength, e.gapLength, localRank)
    let ans = selectedLeft + ((e.gapLength - 1) shr 1)
    appendOutput($ans)
    outputBuffer.add '\n'
    qi += 1
  runningTotal = nextTotal
  ei += 1

stdout.write outputBuffer
outputBuffer.setLen 0
