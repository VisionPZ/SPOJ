{.push checks: off.}
{.passC: "-O3".}

import tables

const countModulus = 1000000000
const maxTotal = 40
const maxPart = 5
const baseEncoding = 41

var memoTable = initTable[int, int]()

proc encodeShape(counts: array[5, int]): int =
  return counts[0] + baseEncoding * (counts[1] + baseEncoding *
    (counts[2] + baseEncoding * (counts[3] + baseEncoding * counts[4])))

proc decodeShape(shapeCode: int, counts: var array[5, int]) =
  var remainderCode = shapeCode
  for sizeIndex in 0 .. 4:
    counts[sizeIndex] = remainderCode mod baseEncoding
    remainderCode = remainderCode div baseEncoding

proc tableauCount(shapeCode: int): int =
  if shapeCode == 0: return 1
  if memoTable.hasKey(shapeCode): return memoTable[shapeCode]
  var counts: array[5, int]
  decodeShape(shapeCode, counts)
  var cornerSum = 0
  for sizeIndex in 0 .. 4:
    if counts[sizeIndex] > 0:
      var smallerShape = counts
      smallerShape[sizeIndex] = smallerShape[sizeIndex] - 1
      if sizeIndex > 0:
        smallerShape[sizeIndex - 1] = smallerShape[sizeIndex - 1] + 1
      cornerSum = cornerSum + tableauCount(encodeShape(smallerShape))
  cornerSum = cornerSum mod countModulus
  memoTable[shapeCode] = cornerSum
  return cornerSum

proc accumulateShapes(largestPartIndex, sizeIndex, remaining: int,
                      counts: var array[5, int], accumulator: var int) =
  if sizeIndex == 0:
    counts[0] = remaining
    let ways = tableauCount(encodeShape(counts))
    accumulator = (accumulator + ways * ways) mod countModulus
    return
  let partSize = sizeIndex + 1
  var amount = 0
  if sizeIndex == largestPartIndex: amount = 1
  while partSize * amount <= remaining:
    counts[sizeIndex] = amount
    accumulateShapes(largestPartIndex, sizeIndex - 1,
                     remaining - partSize * amount, counts, accumulator)
    amount = amount + 1

var answerTable: array[maxTotal + 1, array[maxPart + 1, int]]
for totalSize in 1 .. maxTotal:
  for largestPart in 1 .. maxPart:
    var counts: array[5, int]
    var accumulator = 0
    accumulateShapes(largestPart - 1, largestPart - 1, totalSize,
                     counts, accumulator)
    answerTable[totalSize][largestPart] = accumulator

const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos = pos + 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos = pos + 1
  return value

var outputBuffer = ""
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. caseCount:
  let permutationSize = nextInt(inputData, scanPos)
  let degree = nextInt(inputData, scanPos)
  outputBuffer.add $answerTable[permutationSize][degree]
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
