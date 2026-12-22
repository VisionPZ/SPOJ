{.push checks: off.}
{.passC: "-O3".}

const wallCharacter = '#'
const directionCount = 4

var directionRow = [-1, 1, 0, 0]
var directionColumn = [0, 0, -1, 1]

var inputData = ""
var inputLine = ""
while stdin.readLine(inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc skipSpace(text: string) =
  while scanPos < text.len and int(text[scanPos]) <= 32:
    inc scanPos

proc nextInt(text: string): int =
  skipSpace(text)
  var value = 0
  while scanPos < text.len and text[scanPos] >= '0' and text[scanPos] <= '9':
    value = value * 10 + (int(text[scanPos]) - 48)
    inc scanPos
  value

proc nextToken(text: string): string =
  skipSpace(text)
  let start = scanPos
  while scanPos < text.len and int(text[scanPos]) > 32:
    inc scanPos
  result = text[start ..< scanPos]

var visitedStamp: seq[int32] = @[]
var stateDistance: seq[int32] = @[]
var currentStamp: int32 = 0
var outputBuffer = ""

let testCount = nextInt(inputData)
for caseIndex in 0 ..< testCount:
  let height = nextInt(inputData)
  let width = nextInt(inputData)
  var gridRows = newSeq[string](height)
  for row in 0 ..< height:
    gridRows[row] = nextToken(inputData)

  var cellId = newSeq[int](height * width)
  for index in 0 ..< height * width:
    cellId[index] = -1
  var cellCount = 0
  var playerCell = -1
  var exitCell = -1
  var boxCells: seq[int] = @[]
  var buttonCells: seq[int] = @[]
  for row in 0 ..< height:
    for column in 0 ..< width:
      let ch = gridRows[row][column]
      if ch != wallCharacter:
        cellId[row * width + column] = cellCount
        if ch == 'S':
          playerCell = cellCount
        elif ch == 'E':
          exitCell = cellCount
        elif ch == 'X':
          boxCells.add cellCount
        elif ch == 'B':
          buttonCells.add cellCount
        inc cellCount

  let boxCount = boxCells.len
  if buttonCells.len > boxCount:
    outputBuffer.add "impossible\n"
    continue

  for left in 0 ..< boxCount:
    for right in left + 1 ..< boxCount:
      if boxCells[right] < boxCells[left]:
        let swap = boxCells[left]
        boxCells[left] = boxCells[right]
        boxCells[right] = swap

  var neighborCell = newSeq[array[directionCount, int]](cellCount)
  for row in 0 ..< height:
    for column in 0 ..< width:
      let id = cellId[row * width + column]
      if id < 0:
        continue
      for direction in 0 ..< directionCount:
        let nextRow = row + directionRow[direction]
        let nextColumn = column + directionColumn[direction]
        if nextRow >= 0 and nextRow < height and nextColumn >= 0 and nextColumn < width:
          neighborCell[id][direction] = cellId[nextRow * width + nextColumn]
        else:
          neighborCell[id][direction] = -1

  let sentinel = cellCount
  let slotBase = cellCount + 1
  var firstBox = sentinel
  var secondBox = sentinel
  if boxCount > 0:
    firstBox = boxCells[0]
  if boxCount > 1:
    secondBox = boxCells[1]

  let stateSpace = slotBase * slotBase * slotBase
  if visitedStamp.len < stateSpace:
    visitedStamp = newSeq[int32](stateSpace)
    stateDistance = newSeq[int32](stateSpace)
  inc currentStamp

  var queue: seq[int32] = @[]
  let startState = (playerCell * slotBase + firstBox) * slotBase + secondBox
  visitedStamp[startState] = currentStamp
  stateDistance[startState] = 0
  queue.add int32(startState)
  var head = 0
  var answer = -1
  while head < queue.len:
    let state = int(queue[head])
    inc head
    let distance = int(stateDistance[state])
    let boxHigh = state mod slotBase
    let remainder = state div slotBase
    let boxLow = remainder mod slotBase
    let player = remainder div slotBase
    var allPressed = player == exitCell
    if allPressed:
      for button in buttonCells:
        if button != boxLow and button != boxHigh:
          allPressed = false
    if allPressed:
      answer = distance
      break
    for direction in 0 ..< directionCount:
      let next = neighborCell[player][direction]
      if next < 0:
        continue
      if next == boxLow or next == boxHigh:
        let beyond = neighborCell[next][direction]
        if beyond < 0 or beyond == boxLow or beyond == boxHigh:
          continue
        var newLow = boxLow
        var newHigh = boxHigh
        if next == boxLow:
          newLow = beyond
        else:
          newHigh = beyond
        if newLow > newHigh:
          let swap = newLow
          newLow = newHigh
          newHigh = swap
        let newState = (next * slotBase + newLow) * slotBase + newHigh
        if visitedStamp[newState] != currentStamp:
          visitedStamp[newState] = currentStamp
          stateDistance[newState] = int32(distance + 1)
          queue.add int32(newState)
      else:
        let newState = (next * slotBase + boxLow) * slotBase + boxHigh
        if visitedStamp[newState] != currentStamp:
          visitedStamp[newState] = currentStamp
          stateDistance[newState] = int32(distance + 1)
          queue.add int32(newState)

  if answer >= 0:
    outputBuffer.add $answer
    outputBuffer.add '\n'
  else:
    outputBuffer.add "impossible\n"

stdout.write outputBuffer
