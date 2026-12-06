{.push checks: off.}
{.passC: "-O3".}

import algorithm

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc compareIntervals(left: tuple[leftEnd: int, rightEnd: int], right: tuple[leftEnd: int, rightEnd: int]): int =
  if left.rightEnd < right.rightEnd: return -1
  if left.rightEnd > right.rightEnd: return 1
  if left.leftEnd < right.leftEnd: return -1
  if left.leftEnd > right.leftEnd: return 1
  return 0

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let tableCount = nextInt(inputData, scanPos)
var outputBuffer = ""

for tableIndex in 0..<tableCount:
  let plankCount = nextInt(inputData, scanPos)
  var intervals = newSeq[tuple[leftEnd: int, rightEnd: int]](plankCount)
  for plankIndex in 0..<plankCount:
    intervals[plankIndex].leftEnd = nextInt(inputData, scanPos)
    intervals[plankIndex].rightEnd = nextInt(inputData, scanPos)
  sort(intervals, compareIntervals)
  var nailCount = 0
  var lastNail = -1
  for plankIndex in 0..<plankCount:
    if intervals[plankIndex].leftEnd > lastNail:
      nailCount += 1
      lastNail = intervals[plankIndex].rightEnd
  outputBuffer.add $nailCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0
