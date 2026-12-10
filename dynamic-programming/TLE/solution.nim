{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const modulusValue = 1000000000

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

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc zeroMultiples(ways: var seq[int64], divisor: int, stateCount: int) =
  var step = divisor
  if step < 1:
    step = stateCount
  var multiple = 0
  while multiple < stateCount:
    ways[multiple] = 0
    multiple += step

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let sequenceLength = nextInt(inputData, scanPos)
  let bitCount = nextInt(inputData, scanPos)
  var forbiddenDivisors = newSeq[int](sequenceLength)
  for position in 0 .. sequenceLength - 1:
    forbiddenDivisors[position] = nextInt(inputData, scanPos)
  let stateCount = 1 shl bitCount
  let fullMask = stateCount - 1
  var complementOf = newSeq[int](stateCount)
  for value in 0 .. stateCount - 1:
    complementOf[value] = fullMask xor value
  var waysEnding = newSeq[int64](stateCount)
  var nextWays = newSeq[int64](stateCount)
  var subsetTotals = newSeq[int64](stateCount)
  for value in 0 .. stateCount - 1:
    waysEnding[value] = 1
  zeroMultiples(waysEnding, forbiddenDivisors[0], stateCount)
  if sequenceLength > 1:
    for position in 1 .. sequenceLength - 1:
      for value in 0 .. stateCount - 1:
        subsetTotals[value] = waysEnding[value]
      var bitValue = 1
      while bitValue < stateCount:
        var blockStart = 0
        while blockStart < stateCount:
          let upperStart = blockStart + bitValue
          for offset in 0 .. bitValue - 1:
            subsetTotals[upperStart + offset] = subsetTotals[upperStart + offset] + subsetTotals[blockStart + offset]
          blockStart += bitValue * 2
        bitValue *= 2
      for value in 0 .. stateCount - 1:
        nextWays[value] = subsetTotals[complementOf[value]] mod int64(modulusValue)
      zeroMultiples(nextWays, forbiddenDivisors[position], stateCount)
      swap waysEnding, nextWays
  var totalWays: int64 = 0
  for value in 0 .. stateCount - 1:
    totalWays = (totalWays + waysEnding[value]) mod int64(modulusValue)
  appendOutput($totalWays)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
