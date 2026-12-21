{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const
  directionCount = 4
  deltaX: array[directionCount, int] = [0, 1, 0, -1]
  deltaY: array[directionCount, int] = [1, 0, -1, 0]

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

proc nextLetter(): char =
  while scanPos < inputData.len and inputData[scanPos] notin {'A'..'Z', 'a'..'z'}:
    inc scanPos
  result = inputData[scanPos]
  inc scanPos

let testCount = nextInt()
var outputBuffer = ""
for _ in 0..<testCount:
  let warehouseWidth = nextInt()
  let warehouseHeight = nextInt()
  let robotCount = nextInt()
  let instructionCount = nextInt()
  let strideWidth = warehouseWidth + 2
  var robotX = newSeq[int](robotCount + 1)
  var robotY = newSeq[int](robotCount + 1)
  var robotDirection = newSeq[int](robotCount + 1)
  var occupancy = newSeq[int](strideWidth * (warehouseHeight + 2))
  for robot in 1..robotCount:
    robotX[robot] = nextInt()
    robotY[robot] = nextInt()
    let directionLetter = nextLetter()
    if directionLetter == 'N':
      robotDirection[robot] = 0
    elif directionLetter == 'E':
      robotDirection[robot] = 1
    elif directionLetter == 'S':
      robotDirection[robot] = 2
    else:
      robotDirection[robot] = 3
    occupancy[robotY[robot] * strideWidth + robotX[robot]] = robot
  var crashReport = ""
  for _ in 0..<instructionCount:
    let robot = nextInt()
    let action = nextLetter()
    let repeatCount = nextInt()
    if crashReport.len > 0:
      continue
    if action == 'L':
      robotDirection[robot] = (robotDirection[robot] + 3 * repeatCount) mod 4
    elif action == 'R':
      robotDirection[robot] = (robotDirection[robot] + repeatCount) mod 4
    else:
      for _ in 0..<repeatCount:
        let newX = robotX[robot] + deltaX[robotDirection[robot]]
        let newY = robotY[robot] + deltaY[robotDirection[robot]]
        if newX < 1 or newX > warehouseWidth or newY < 1 or newY > warehouseHeight:
          crashReport = "Robot " & $robot & " crashes into the wall"
          break
        let otherRobot = occupancy[newY * strideWidth + newX]
        if otherRobot != 0:
          crashReport = "Robot " & $robot & " crashes into robot " & $otherRobot
          break
        occupancy[robotY[robot] * strideWidth + robotX[robot]] = 0
        robotX[robot] = newX
        robotY[robot] = newY
        occupancy[newY * strideWidth + newX] = robot
  if crashReport.len == 0:
    crashReport = "OK"
  outputBuffer.add crashReport
  outputBuffer.add '\n'
stdout.write outputBuffer
