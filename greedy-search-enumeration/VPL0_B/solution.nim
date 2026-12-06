{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const readBlockBytes = 1 shl 20
const maximumValue = 1000
const digitBase = 48

var inputData = ""
var inputChunk = newString(readBlockBytes)
while true:
  let readCount = readBuffer(stdin, addr inputChunk[0], readBlockBytes)
  if readCount <= 0:
    break
  let oldLength = inputData.len
  inputData.setLen(oldLength + readCount)
  copyMem(addr inputData[oldLength], addr inputChunk[0], readCount)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - digitBase
    pos += 1
  return value

var outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var numberText = newSeq[string](maximumValue + 1)
for value in 0 .. maximumValue:
  numberText[value] = $value

var valueCounts = newSeq[int](maximumValue + 1)

let testCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. testCount:
  let valueTotal = nextInt(inputData, scanPos)
  let stemUnit = nextInt(inputData, scanPos)
  for value in 0 .. maximumValue:
    valueCounts[value] = 0
  var largestValue = 0
  for valueIndex in 1 .. valueTotal:
    let value = nextInt(inputData, scanPos)
    valueCounts[value] += 1
    if value > largestValue:
      largestValue = value
  let largestStem = largestValue div stemUnit
  let stemWidth = numberText[largestStem].len
  outputBuffer.add "Scenario #"
  outputBuffer.add numberText[caseIndex]
  outputBuffer.add ":\n"
  for stem in 0 .. largestStem:
    let firstValue = stem * stemUnit
    var lastValue = firstValue + stemUnit - 1
    if lastValue > maximumValue:
      lastValue = maximumValue
    var leafTotal = 0
    for value in firstValue .. lastValue:
      leafTotal += valueCounts[value]
    if leafTotal == 0:
      continue
    for padIndex in 1 .. stemWidth - numberText[stem].len:
      outputBuffer.add ' '
    outputBuffer.add numberText[stem]
    outputBuffer.add " | "
    var firstLeaf = true
    for value in firstValue .. lastValue:
      for copyIndex in 1 .. valueCounts[value]:
        if not firstLeaf:
          outputBuffer.add ' '
        firstLeaf = false
        outputBuffer.add numberText[value - firstValue]
    outputBuffer.add '\n'
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

flushOutput()
