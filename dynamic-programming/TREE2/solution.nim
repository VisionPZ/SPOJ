{.push checks: off.}
{.passC: "-O3".}

const maxBitPosition = 60
const flushBlockBytes = 1 shl 17

proc nextIdentifier(identifier: int64): int64 =
  if identifier == 0:
    return 0
  var nodeCount = 0
  var probe = identifier
  while probe > 0:
    nodeCount = nodeCount + 1
    probe = probe shr 1
  var slotHeights: array[0 .. maxBitPosition, int]
  var slots = 1
  for i in countdown(nodeCount - 1, 0):
    if ((identifier shr i) and 1) == 1:
      slots = slots + 1
    else:
      slots = slots - 1
    slotHeights[i] = slots
  for j in 0 .. nodeCount - 2:
    if ((identifier shr j) and 1) == 0:
      let currentHeight = slotHeights[j + 1] + 1
      if j >= currentHeight and (j - currentHeight) mod 2 == 0:
        var resultCode = (identifier shr (j + 1)) shl (j + 1)
        resultCode = resultCode or (int64(1) shl j)
        var height = currentHeight
        var remainingDownSteps = (j + currentHeight - 2) div 2
        for i in countdown(j - 1, 1):
          if height >= 2 and remainingDownSteps > 0:
            height = height - 1
            remainingDownSteps = remainingDownSteps - 1
          else:
            resultCode = resultCode or (int64(1) shl i)
            height = height + 1
        return resultCode
  var smallestCode: int64 = 0
  var powerOfTwo: int64 = 4
  var exponent = 2
  while exponent <= nodeCount - 1:
    smallestCode = smallestCode or powerOfTwo
    powerOfTwo = powerOfTwo shl 2
    exponent = exponent + 2
  return smallestCode

proc nextInt(inputData: string, i: var int): int =
  while i < inputData.len and inputData[i] <= ' ':
    i = i + 1
  var value = 0
  while i < inputData.len and inputData[i] >= '0' and inputData[i] <= '9':
    value = value * 10 + int(inputData[i]) - 48
    i = i + 1
  return value

var inputData: string
var line: string
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var i = 0
let caseCount = nextInt(inputData, i)
var outputBuffer: string
for _ in 1 .. caseCount:
  let identifier = int64(nextInt(inputData, i))
  let successorCode = nextIdentifier(identifier)
  outputBuffer.add $successorCode
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
