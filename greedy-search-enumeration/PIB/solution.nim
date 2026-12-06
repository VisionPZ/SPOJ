{.push checks: off.}
{.passC: "-O3".}

import algorithm
import math

const flushBlockBytes = 1 shl 17
const maxLimbs = 2048
const piValue = 3.14159265358979323846
const digitBase = 1000000000'u64
const clusterGap = 64

type BigInt = object
  limbs: array[maxLimbs, uint32]
  length: int

proc addAssign(target: var BigInt, source: var BigInt) =
  let sourceLength = source.length
  let targetLength = target.length
  if targetLength < sourceLength:
    for index in targetLength ..< sourceLength:
      target.limbs[index] = 0
    target.length = sourceLength
  var carry = 0'u64
  var index = 0
  while index < sourceLength:
    let total = uint64(target.limbs[index]) + uint64(source.limbs[index]) + carry
    target.limbs[index] = uint32(total)
    carry = total shr 32
    index += 1
  while carry != 0'u64 and index < target.length:
    let total = uint64(target.limbs[index]) + carry
    target.limbs[index] = uint32(total)
    carry = total shr 32
    index += 1
  if carry != 0'u64:
    target.limbs[target.length] = uint32(carry)
    target.length += 1

proc multiplySmall(value: var BigInt, factor: uint32) =
  var carry = 0'u64
  let factorValue = uint64(factor)
  for index in 0 ..< value.length:
    let product = uint64(value.limbs[index]) * factorValue + carry
    value.limbs[index] = uint32(product)
    carry = product shr 32
  while carry != 0'u64:
    value.limbs[value.length] = uint32(carry)
    value.length += 1
    carry = carry shr 32

proc divideSmall(value: var BigInt, divisor: uint32) =
  var remainder = 0'u64
  let divisorValue = uint64(divisor)
  var index = value.length - 1
  while index >= 0:
    let current = (remainder shl 32) or uint64(value.limbs[index])
    value.limbs[index] = uint32(current div divisorValue)
    remainder = current mod divisorValue
    index -= 1
  while value.length > 0 and value.limbs[value.length - 1] == 0:
    value.length -= 1

proc decimalText(value: BigInt): string =
  if value.length == 0:
    return "0"
  var copy = value
  var chunks = newSeq[uint32](0)
  while copy.length > 0:
    var remainder = 0'u64
    var index = copy.length - 1
    while index >= 0:
      let current = (remainder shl 32) or uint64(copy.limbs[index])
      copy.limbs[index] = uint32(current div digitBase)
      remainder = current mod digitBase
      index -= 1
    while copy.length > 0 and copy.limbs[copy.length - 1] == 0:
      copy.length -= 1
    chunks.add uint32(remainder)
  result = $chunks[chunks.len - 1]
  var index = chunks.len - 2
  while index >= 0:
    var chunk = $chunks[index]
    while chunk.len < 9:
      chunk = "0" & chunk
    result.add chunk
    index -= 1

proc moveRight(binomial: var BigInt, j, k: int) =
  multiplySmall(binomial, uint32(j + k + 1))
  divideSmall(binomial, uint32(j + 1))

proc moveLeft(binomial: var BigInt, j, k: int) =
  multiplySmall(binomial, uint32(j))
  divideSmall(binomial, uint32(j + k))

proc moveUp(binomial: var BigInt, j, k: int) =
  multiplySmall(binomial, uint32(j + k + 1))
  divideSmall(binomial, uint32(k + 1))

proc moveTo(binomial: var BigInt, fromJ, fromK, toJ, toK: int) =
  var j = fromJ
  var k = fromK
  while j < toJ:
    moveRight(binomial, j, k)
    j += 1
  while j > toJ:
    moveLeft(binomial, j, k)
    j -= 1
  while k < toK:
    moveUp(binomial, j, k)
    k += 1

proc compareInts(left, right: int): int =
  if left < right:
    return -1
  if left > right:
    return 1
  return 0

proc lowerBound(values: seq[int], target: int): int =
  var low = 0
  var high = values.len
  while low < high:
    let middle = (low + high) shr 1
    if values[middle] < target:
      low = middle + 1
    else:
      high = middle
  return low

proc solveCluster(thresholds: seq[int], startIndex, endIndex: int,
                  answers: var seq[BigInt]) =
  let lowestThreshold = thresholds[startIndex]
  let highestThreshold = thresholds[endIndex]
  var binomial: BigInt
  binomial.length = 1
  binomial.limbs[0] = 1
  var previousJ = 0
  var previousK = 0
  var firstRow = true
  var k = 0
  while true:
    var base = 0
    var width = 4
    if k > 0:
      let scaled = float(k) * piValue
      base = int(floor(scaled))
      if base > highestThreshold:
        break
      width = int(floor((scaled - float(base)) + piValue))
    var firstJ: int
    var lastJ: int
    var lowOffset: int
    var highOffset: int
    if k == 0:
      firstJ = max(0, lowestThreshold - 3)
      lastJ = highestThreshold
      lowOffset = 0
      highOffset = 3
    else:
      firstJ = max(0, lowestThreshold - base - width)
      lastJ = highestThreshold - base - 1
      lowOffset = base + 1
      highOffset = base + width
    if firstJ <= lastJ:
      if not firstRow:
        let targetJ = if (k and 1) == 0: firstJ else: lastJ
        moveTo(binomial, previousJ, previousK, targetJ, k)
      firstRow = false
      var j = if (k and 1) == 0: firstJ else: lastJ
      let step = if (k and 1) == 0: 1 else: -1
      while true:
        let lowT = j + lowOffset
        let highT = j + highOffset
        var index = lowerBound(thresholds, lowT)
        if index < startIndex:
          index = startIndex
        while index <= endIndex and thresholds[index] <= highT:
          addAssign(answers[index], binomial)
          if thresholds[index] == lowT:
            addAssign(answers[index], binomial)
          index += 1
        if j == (if (k and 1) == 0: lastJ else: firstJ):
          break
        if step > 0:
          moveRight(binomial, j, k)
        else:
          moveLeft(binomial, j, k)
        j += step
      previousJ = j
      previousK = k
    k += 1

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var sign = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return sign * value

var queries = newSeq[int](0)
while true:
  let query = nextInt(inputData, scanPos)
  if query < 0:
    break
  queries.add query

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var thresholdList = newSeq[int](0)
for query in queries:
  if query >= 4:
    thresholdList.add query - 4
thresholdList.sort(compareInts)
var distinctThresholds = newSeq[int](0)
for value in thresholdList:
  if distinctThresholds.len == 0 or distinctThresholds[distinctThresholds.len - 1] != value:
    distinctThresholds.add value

var answerTexts = newSeq[string](distinctThresholds.len)
if distinctThresholds.len > 0:
  var answers = newSeq[BigInt](distinctThresholds.len)
  var clusterStart = 0
  var index = 1
  while index <= distinctThresholds.len:
    if index == distinctThresholds.len or
       distinctThresholds[index] - distinctThresholds[index - 1] > clusterGap:
      solveCluster(distinctThresholds, clusterStart, index - 1, answers)
      clusterStart = index
    index += 1
  for answerIndex in 0 .. answers.high:
    answerTexts[answerIndex] = decimalText(answers[answerIndex])

for query in queries:
  var answerText = "1"
  if query >= 4:
    let threshold = query - 4
    let answerIndex = lowerBound(distinctThresholds, threshold)
    answerText = answerTexts[answerIndex]
  var digitPos = 0
  while digitPos < answerText.len:
    let chunkLength = min(50, answerText.len - digitPos)
    appendOutput(answerText.substr(digitPos, digitPos + chunkLength - 1))
    outputBuffer.add '\n'
    digitPos += chunkLength

stdout.write outputBuffer
outputBuffer.setLen 0
