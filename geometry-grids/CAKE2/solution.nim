{.push checks: off.}
{.push stackTrace: off.}
{.push lineTrace: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const maxLines = 3005

type Crossing = object
  key: float64
  numerator: int32
  denominator: int32

var inputData = ""
var readChunk = newString(1 shl 17)
while true:
  let got = readBuffer(stdin, addr readChunk[0], readChunk.len)
  if got <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen(oldLen + got)
  copyMem(addr inputData[oldLen], addr readChunk[0], got)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var signValue = 1
  if pos < data.len and data[pos] == '-':
    signValue = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return signValue * value

var crossings: array[0 .. maxLines, Crossing]

proc sortCrossings(leftBound, rightBound: int) =
  var stackL: array[0 .. 63, int]
  var stackR: array[0 .. 63, int]
  var top = 0
  stackL[0] = leftBound
  stackR[0] = rightBound
  while top >= 0:
    let lo = stackL[top]
    let hi = stackR[top]
    top -= 1
    if hi - lo <= 16:
      for i in lo + 1 .. hi:
        let cur = crossings[i]
        var j = i - 1
        while j >= lo and crossings[j].key > cur.key:
          crossings[j + 1] = crossings[j]
          j -= 1
        crossings[j + 1] = cur
      continue
    let mid = (lo + hi) shr 1
    if crossings[mid].key < crossings[lo].key:
      swap(crossings[mid], crossings[lo])
    if crossings[hi].key < crossings[lo].key:
      swap(crossings[hi], crossings[lo])
    if crossings[mid].key < crossings[hi].key:
      swap(crossings[mid], crossings[hi])
    let pivot = crossings[hi].key
    var i = lo
    var j = hi
    while true:
      while crossings[i].key < pivot:
        i += 1
      j -= 1
      while j > lo and crossings[j].key > pivot:
        j -= 1
      if i >= j:
        break
      swap(crossings[i], crossings[j])
      i += 1
    swap(crossings[i], crossings[hi])
    if i - 1 - lo > hi - (i + 1):
      if lo < i - 1:
        top += 1
        stackL[top] = lo
        stackR[top] = i - 1
      if i + 1 < hi:
        top += 1
        stackL[top] = i + 1
        stackR[top] = hi
    else:
      if i + 1 < hi:
        top += 1
        stackL[top] = i + 1
        stackR[top] = hi
      if lo < i - 1:
        top += 1
        stackL[top] = lo
        stackR[top] = i - 1

var lineA: array[0 .. maxLines, int32]
var lineB: array[0 .. maxLines, int32]
var lineC: array[0 .. maxLines, int32]
var lineDirX: array[0 .. maxLines, int32]
var lineDirY: array[0 .. maxLines, int32]
var lineX1: array[0 .. maxLines, int32]
var lineY1: array[0 .. maxLines, int32]

let lineCount = nextInt(inputData, scanPos)
for lineIndex in 0 ..< lineCount:
  let firstX = int32(nextInt(inputData, scanPos))
  let firstY = int32(nextInt(inputData, scanPos))
  let secondX = int32(nextInt(inputData, scanPos))
  let secondY = int32(nextInt(inputData, scanPos))
  let directionX = secondX - firstX
  let directionY = secondY - firstY
  lineDirX[lineIndex] = directionX
  lineDirY[lineIndex] = directionY
  lineX1[lineIndex] = firstX
  lineY1[lineIndex] = firstY
  lineA[lineIndex] = directionY
  lineB[lineIndex] = -directionX
  lineC[lineIndex] = directionX * firstY - directionY * firstX

var regionCount: int64 = 1
for lineIndex in 0 ..< lineCount:
  var parameterCount = 0
  let curDirX = lineDirX[lineIndex]
  let curDirY = lineDirY[lineIndex]
  let curX1 = lineX1[lineIndex]
  let curY1 = lineY1[lineIndex]
  for previousLine in 0 ..< lineIndex:
    let denominatorValue = lineA[previousLine] * curDirX + lineB[previousLine] * curDirY
    if denominatorValue == 0:
      continue
    let numeratorValue = -(lineA[previousLine] * curX1 + lineB[previousLine] * curY1 + lineC[previousLine])
    crossings[parameterCount].key = float64(numeratorValue) / float64(denominatorValue)
    crossings[parameterCount].numerator = numeratorValue
    crossings[parameterCount].denominator = denominatorValue
    parameterCount += 1
  if parameterCount > 1:
    sortCrossings(0, parameterCount - 1)
  var distinctPoints = 0
  var scanIndex = 0
  while scanIndex < parameterCount:
    var runEnd = scanIndex
    let keyVal = crossings[scanIndex].key
    while runEnd + 1 < parameterCount and crossings[runEnd + 1].key == keyVal:
      runEnd += 1
    if runEnd == scanIndex:
      distinctPoints += 1
    else:
      var uniqueCount = 0
      for idx in scanIndex .. runEnd:
        var seen = false
        let numI = int64(crossings[idx].numerator)
        let denI = int64(crossings[idx].denominator)
        for prev in scanIndex ..< scanIndex + uniqueCount:
          if numI * int64(crossings[prev].denominator) == int64(crossings[prev].numerator) * denI:
            seen = true
            break
        if not seen:
          crossings[scanIndex + uniqueCount] = crossings[idx]
          uniqueCount += 1
      distinctPoints += uniqueCount
    scanIndex = runEnd + 1
  regionCount = regionCount + int64(distinctPoints + 1)

var outputBuffer = $regionCount & "\n"
stdout.write outputBuffer
