{.push checks: off.}
{.passC: "-O3".}

const
  boardCells = 70
  chipCount = 4
  firstBase = 1
  secondBase = boardCells
  thirdBase = boardCells * boardCells
  fourthBase = boardCells * boardCells * boardCells
  stateSpace = boardCells * boardCells * boardCells * boardCells
  stateCeiling = 1000000

var distanceTable: seq[uint8]
var stateQueue: seq[int32]

proc encodeState(sortedCells: array[chipCount, int]): int =
  result = sortedCells[0] + sortedCells[1] * secondBase +
           sortedCells[2] * thirdBase + sortedCells[3] * fourthBase

proc buildDistanceTable() =
  distanceTable = newSeq[uint8](stateSpace)
  stateQueue = newSeq[int32](stateCeiling)
  let startState = encodeState([0, 1, 2, 3])
  distanceTable[startState] = 1
  stateQueue[0] = int32(startState)
  var head = 0
  var tail = 1
  while head < tail:
    let currentState = int(stateQueue[head])
    inc head
    let currentDistance = distanceTable[currentState]
    var remaining = currentState
    var cellOfChip: array[chipCount, int]
    for chipIndex in 0 ..< chipCount:
      cellOfChip[chipIndex] = remaining mod boardCells
      remaining = remaining div boardCells
    for chipIndex in 0 ..< chipCount:
      let ownCell = cellOfChip[chipIndex]
      for step in -1 .. 1:
        if step == 0:
          continue
        let neighbourCell = ownCell + step
        if neighbourCell < 0 or neighbourCell >= boardCells:
          continue
        var occupied = false
        for otherIndex in 0 ..< chipCount:
          if otherIndex != chipIndex and cellOfChip[otherIndex] == neighbourCell:
            occupied = true
        if occupied:
          continue
        var nextCells: array[chipCount, int]
        var fillIndex = 0
        for otherIndex in 0 ..< chipCount:
          if otherIndex != chipIndex:
            nextCells[fillIndex] = cellOfChip[otherIndex]
            inc fillIndex
        nextCells[chipCount - 1] = neighbourCell
        for sortIndex in 1 ..< chipCount:
          let key = nextCells[sortIndex]
          var scanIndex = sortIndex - 1
          while scanIndex >= 0 and nextCells[scanIndex] > key:
            nextCells[scanIndex + 1] = nextCells[scanIndex]
            dec scanIndex
          nextCells[scanIndex + 1] = key
        let nextState = encodeState(nextCells)
        if distanceTable[nextState] == 0:
          distanceTable[nextState] = currentDistance + 1
          stateQueue[tail] = int32(nextState)
          inc tail
      for mirrorIndex in 0 ..< chipCount:
        if mirrorIndex == chipIndex:
          continue
        let mirrorCell = 2 * cellOfChip[mirrorIndex] - ownCell
        if mirrorCell < 0 or mirrorCell >= boardCells:
          continue
        var occupied = false
        for otherIndex in 0 ..< chipCount:
          if otherIndex != chipIndex and cellOfChip[otherIndex] == mirrorCell:
            occupied = true
        if occupied:
          continue
        var nextCells: array[chipCount, int]
        var fillIndex = 0
        for otherIndex in 0 ..< chipCount:
          if otherIndex != chipIndex:
            nextCells[fillIndex] = cellOfChip[otherIndex]
            inc fillIndex
        nextCells[chipCount - 1] = mirrorCell
        for sortIndex in 1 ..< chipCount:
          let key = nextCells[sortIndex]
          var scanIndex = sortIndex - 1
          while scanIndex >= 0 and nextCells[scanIndex] > key:
            nextCells[scanIndex + 1] = nextCells[scanIndex]
            dec scanIndex
          nextCells[scanIndex + 1] = key
        let nextState = encodeState(nextCells)
        if distanceTable[nextState] == 0:
          distanceTable[nextState] = currentDistance + 1
          stateQueue[tail] = int32(nextState)
          inc tail

proc nextInteger(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

proc main() =
  buildDistanceTable()
  var inputData = ""
  var line: string
  while readLine(stdin, line):
    inputData.add line
    inputData.add '\n'
  var scanPos = 0
  let caseCount = nextInteger(inputData, scanPos)
  var outputBuffer = ""
  const flushBlockBytes = 1 shl 16
  for _ in 0 ..< caseCount:
    var queryCells: array[chipCount, int]
    for chipIndex in 0 ..< chipCount:
      queryCells[chipIndex] = nextInteger(inputData, scanPos) - firstBase
    let queryState = encodeState(queryCells)
    outputBuffer.add $(int(distanceTable[queryState]) - 1)
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
