{.push checks: off.}
{.passC: "-O3".}

const stateMask = (1 shl 27) - 1
const forwardDepth = 21
const backwardDepth = 9
const forwardSlots = 1 shl 20
const slotMask = forwardSlots - 1
const hashMultiplier = 1540483477
const maxDatasets = 16
const cubeAdj = [[2, 5, 2, 5], [4, 3, 4, 3], [0, 4, 0, 4],
                 [5, 1, 5, 1], [1, 2, 1, 2], [3, 0, 3, 0]]
const rowStep = [-1, 0, 1, 0]
const columnStep = [0, 1, 0, -1]

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc skipSpace(data: string, pos: var int) =
  while pos < data.len and (data[pos] == ' ' or data[pos] == '\n' or
                           data[pos] == '\t' or data[pos] == '\r'):
    pos += 1

proc nextInt(data: string, pos: var int): int =
  skipSpace(data, pos)
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  value

proc nextGoalColor(data: string, pos: var int): int =
  skipSpace(data, pos)
  let letter = data[pos]
  pos += 1
  case letter
  of 'W': result = 0
  of 'R': result = 1
  of 'B': result = 2
  else: result = 3

var emptyStart = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
var datasetGoal: array[maxDatasets, array[9, int]]
var datasetCount = 0

while true:
  let x = nextInt(inputData, scanPos)
  let y = nextInt(inputData, scanPos)
  if x == 0 and y == 0:
    break
  emptyStart[datasetCount] = (y - 1) * 3 + (x - 1)
  for cell in 0..8:
    datasetGoal[datasetCount][cell] = nextGoalColor(inputData, scanPos)
  inc datasetCount

var forwardKeys: seq[int32]
var forwardDists: seq[int8]
var forwardTouched: seq[int]
forwardKeys = newSeq[int32](forwardSlots)
forwardDists = newSeq[int8](forwardSlots)
for slot in 0..<forwardSlots:
  forwardKeys[slot] = -1

proc forwardLookup(state: int32): int =
  var slot = (int(state) * hashMultiplier) and slotMask
  while forwardKeys[slot] != -1:
    if forwardKeys[slot] == state:
      return int(forwardDists[slot])
    slot = (slot + 1) and slotMask
  -1

proc forwardInsert(state: int32, distance: int8) =
  var slot = (int(state) * hashMultiplier) and slotMask
  while forwardKeys[slot] != -1:
    if forwardKeys[slot] == state:
      return
    slot = (slot + 1) and slotMask
  forwardKeys[slot] = state
  forwardDists[slot] = distance
  forwardTouched.add slot

var frontier: seq[int32]
var nextFrontier: seq[int32]

proc buildForward(startEmpty: int) =
  for slot in forwardTouched:
    forwardKeys[slot] = -1
  forwardTouched.setLen 0
  frontier.setLen 0
  nextFrontier.setLen 0
  let startState = int32(6 shl (3 * startEmpty))
  forwardInsert(startState, 0'i8)
  frontier.add (startState or int32(startEmpty shl 27))
  var depth = 0
  while depth < forwardDepth and frontier.len > 0:
    inc depth
    nextFrontier.setLen 0
    for packed in frontier:
      let state = int(packed) and stateMask
      let empty = int(packed) shr 27
      let emptyX = empty mod 3
      let emptyY = empty div 3
      for direction in 0..3:
        let targetX = emptyX + columnStep[direction]
        let targetY = emptyY + rowStep[direction]
        if targetX < 0 or targetX > 2 or targetY < 0 or targetY > 2:
          continue
        let neighbor = targetY * 3 + targetX
        let orientation = (state shr (3 * neighbor)) and 7
        let newOrientation = cubeAdj[orientation][direction]
        let newState = (state and not (7 shl (3 * empty)) and
                        not (7 shl (3 * neighbor))) or
                       (newOrientation shl (3 * empty)) or
                       (6 shl (3 * neighbor))
        if forwardLookup(int32(newState)) >= 0:
          continue
        forwardInsert(int32(newState), int8(depth))
        nextFrontier.add (int32(newState) or int32(neighbor shl 27))
    swap(frontier, nextFrontier)

var backwardVis: seq[uint32]
backwardVis = newSeq[uint32]((1 shl 27) div 32)
var backwardTouched: seq[int]

proc backwardSeen(state: int): bool =
  (backwardVis[state shr 5] and (1'u32 shl (state and 31))) != 0'u32

proc markBackward(state: int) =
  backwardVis[state shr 5] = backwardVis[state shr 5] or (1'u32 shl (state and 31))
  backwardTouched.add (state shr 5)

var cubeCells: array[8, int]

proc solveDataset(startEmpty: int, goal: array[9, int]): int =
  var goalEmpty = 0
  var cubeCount = 0
  for cell in 0..8:
    if goal[cell] == 3:
      goalEmpty = cell
    else:
      cubeCells[cubeCount] = cell
      inc cubeCount
  frontier.setLen 0
  nextFrontier.setLen 0
  for mask in 0..255:
    var state = 6 shl (3 * goalEmpty)
    for index in 0..7:
      let cell = cubeCells[index]
      let orientation = goal[cell] * 2 + ((mask shr index) and 1)
      state = state or (orientation shl (3 * cell))
    if not backwardSeen(state):
      markBackward(state)
      frontier.add (int32(state) or int32(goalEmpty shl 27))
  var best = 99
  var depth = 0
  while depth <= backwardDepth and depth < best and frontier.len > 0:
    nextFrontier.setLen 0
    for packed in frontier:
      let state = int(packed) and stateMask
      let forwardDist = forwardLookup(int32(state))
      if forwardDist >= 0:
        let candidate = forwardDist + depth
        if candidate < best:
          best = candidate
      let empty = int(packed) shr 27
      let emptyX = empty mod 3
      let emptyY = empty div 3
      for direction in 0..3:
        let targetX = emptyX + columnStep[direction]
        let targetY = emptyY + rowStep[direction]
        if targetX < 0 or targetX > 2 or targetY < 0 or targetY > 2:
          continue
        let neighbor = targetY * 3 + targetX
        let orientation = (state shr (3 * neighbor)) and 7
        let newOrientation = cubeAdj[orientation][direction]
        let newState = (state and not (7 shl (3 * empty)) and
                        not (7 shl (3 * neighbor))) or
                       (newOrientation shl (3 * empty)) or
                       (6 shl (3 * neighbor))
        if backwardSeen(newState):
          continue
        markBackward(newState)
        nextFrontier.add (int32(newState) or int32(neighbor shl 27))
    swap(frontier, nextFrontier)
    inc depth
  for word in backwardTouched:
    backwardVis[word] = 0
  backwardTouched.setLen 0
  if best <= 30: best else: -1

var answers: array[maxDatasets, int]
var answered = [false, false, false, false, false, false, false, false,
                false, false, false, false, false, false, false, false]

for dataset in 0..<datasetCount:
  if answered[dataset]:
    continue
  let start = emptyStart[dataset]
  buildForward(start)
  for other in dataset..<datasetCount:
    if not answered[other] and emptyStart[other] == start:
      answers[other] = solveDataset(start, datasetGoal[other])
      answered[other] = true

var outputBuffer = ""
for dataset in 0..<datasetCount:
  outputBuffer.add $answers[dataset]
  outputBuffer.add '\n'
stdout.write outputBuffer
