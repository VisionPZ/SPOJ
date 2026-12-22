{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendNumber(value: int) =
  outputBuffer.add $value

proc appendSwitch(firstBody, secondBody: int) =
  appendNumber(firstBody)
  outputBuffer.add ' '
  appendNumber(secondBody)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0..<caseCount:
  let bodyCount = nextInt(inputData, scanPos)
  let switchCount = nextInt(inputData, scanPos)
  var mindInBody = newSeq[int](bodyCount)
  for bodyIndex in 0..<bodyCount:
    mindInBody[bodyIndex] = bodyIndex
  for switchIndex in 0..<switchCount:
    let firstBody = nextInt(inputData, scanPos) - 1
    let secondBody = nextInt(inputData, scanPos) - 1
    let heldMind = mindInBody[firstBody]
    mindInBody[firstBody] = mindInBody[secondBody]
    mindInBody[secondBody] = heldMind

  var visited = newSeq[bool](bodyCount)
  var switchStore = newSeq[int]()
  var bufferX = bodyCount
  var bufferY = bodyCount + 1
  for startBody in 0..<bodyCount:
    if visited[startBody] or mindInBody[startBody] == startBody:
      continue
    var cycleBodies = newSeq[int]()
    var walkBody = startBody
    while not visited[walkBody]:
      visited[walkBody] = true
      cycleBodies.add walkBody
      walkBody = mindInBody[walkBody]
    let cycleLength = cycleBodies.len
    for cycleIndex in 0..<cycleLength - 1:
      switchStore.add cycleBodies[cycleIndex]
      switchStore.add bufferX
    switchStore.add cycleBodies[cycleLength - 1]
    switchStore.add bufferY
    switchStore.add cycleBodies[cycleLength - 1]
    switchStore.add bufferX
    switchStore.add cycleBodies[0]
    switchStore.add bufferY
    let roleHolder = bufferX
    bufferX = bufferY
    bufferY = roleHolder
  if bufferX != bodyCount:
    switchStore.add bodyCount
    switchStore.add bodyCount + 1

  appendNumber(switchStore.len div 2)
  outputBuffer.add '\n'
  var switchIndex = 0
  while switchIndex < switchStore.len:
    appendSwitch(switchStore[switchIndex] + 1, switchStore[switchIndex + 1] + 1)
    switchIndex += 2

stdout.write outputBuffer
outputBuffer.setLen 0
