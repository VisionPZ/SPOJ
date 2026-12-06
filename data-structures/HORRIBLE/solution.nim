{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 17

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos = scanPos + 1
  return value

proc addTree(tree: var seq[int64], limit, startPos: int, delta: int64) =
  var pos = startPos
  while pos <= limit:
    tree[pos] = tree[pos] + delta
    pos = pos + (pos and (-pos))

proc prefixTree(tree: seq[int64], startPos: int): int64 =
  var pos = startPos
  var total = 0'i64
  while pos > 0:
    total = total + tree[pos]
    pos = pos - (pos and (-pos))
  return total

proc rangeAdd(treeSlope, treeConst: var seq[int64], limit, leftIdx, rightIdx: int, delta: int64) =
  addTree(treeSlope, limit, leftIdx, delta)
  addTree(treeSlope, limit, rightIdx + 1, -delta)
  addTree(treeConst, limit, leftIdx, delta * int64(leftIdx - 1))
  addTree(treeConst, limit, rightIdx + 1, -delta * int64(rightIdx))

proc prefixSum(treeSlope, treeConst: seq[int64], pos: int): int64 =
  return prefixTree(treeSlope, pos) * int64(pos) - prefixTree(treeConst, pos)

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var treeSlope: seq[int64]
var treeConst: seq[int64]
var outputBuffer = ""

for _ in 1 .. caseCount:
  let arraySize = nextInt(inputData, scanPos)
  let commandCount = nextInt(inputData, scanPos)
  treeSlope.setLen(arraySize + 2)
  treeConst.setLen(arraySize + 2)
  for idx in 0 .. arraySize + 1:
    treeSlope[idx] = 0'i64
    treeConst[idx] = 0'i64
  for _ in 1 .. commandCount:
    let kind = nextInt(inputData, scanPos)
    let leftIdx = nextInt(inputData, scanPos)
    let rightIdx = nextInt(inputData, scanPos)
    if kind == 0:
      let delta = int64(nextInt(inputData, scanPos))
      rangeAdd(treeSlope, treeConst, arraySize, leftIdx, rightIdx, delta)
    else:
      let answer = prefixSum(treeSlope, treeConst, rightIdx) - prefixSum(treeSlope, treeConst, leftIdx - 1)
      outputBuffer.add $answer
      outputBuffer.add "\n"
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
