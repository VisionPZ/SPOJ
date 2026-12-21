
{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int64 =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value: int64 = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + int64(int(inputData[scanPos]) - 48)
    inc scanPos
  value

let buildingCount = int(nextInt())
var buildingHeight = newSeq[int64](buildingCount)
for index in 0..<buildingCount:
  buildingHeight[index] = nextInt()

var startSum = newSeq[int64](buildingCount)
var endSum = newSeq[int64](buildingCount)
var stack = newSeq[int](buildingCount)

var stackSize = 0
for index in countdown(buildingCount - 1, 0):
  while stackSize > 0 and buildingHeight[stack[stackSize - 1]] >= buildingHeight[index]:
    dec stackSize
  if stackSize == 0:
    startSum[index] = buildingHeight[index] * int64(buildingCount - index)
  else:
    let nextSmaller = stack[stackSize - 1]
    startSum[index] = buildingHeight[index] * int64(nextSmaller - index) + startSum[nextSmaller]
  stack[stackSize] = index
  inc stackSize

stackSize = 0
for index in 0..<buildingCount:
  while stackSize > 0 and buildingHeight[stack[stackSize - 1]] >= buildingHeight[index]:
    dec stackSize
  if stackSize == 0:
    endSum[index] = buildingHeight[index] * int64(index + 1)
  else:
    let previousSmaller = stack[stackSize - 1]
    endSum[index] = buildingHeight[index] * int64(index - previousSmaller) + endSum[previousSmaller]
  stack[stackSize] = index
  inc stackSize

var answer = startSum[0]
var outputBuffer = $answer
for index in 1..<buildingCount:
  answer = answer + startSum[index] - endSum[index - 1]
  outputBuffer.add ' '
  outputBuffer.add $answer
outputBuffer.add '\n'
stdout.write outputBuffer
