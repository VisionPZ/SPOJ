{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const laneMask: uint32 = 7'u32
const packMask: uint32 = 0xFFFFFF'u32

type PackedBoard = array[8, uint32]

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

proc nextBoardLine(data: string, pos: var int, width: int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var lineText = ""
  while pos < data.len and data[pos] > ' ' and lineText.len < width:
    lineText.add data[pos]
    pos += 1
  return lineText

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var compressTable: array[4096, uint32]

proc buildCompressTable() =
  for value in 0 .. 4095:
    var packed = 0'u32
    var kept = 0
    for laneIndex in 0 .. 3:
      let laneValue = (uint32(value) shr (3 * laneIndex)) and laneMask
      if laneValue != 0:
        packed = packed or (laneValue shl (3 * kept))
        kept += 1
    compressTable[value] = packed or (uint32(kept) shl 24)

proc compressColumn(value: uint32): uint32 =
  let lowPart = compressTable[int(value and 0xFFF'u32)]
  let highPart = compressTable[int((value shr 12) and 0xFFF'u32)]
  result = (lowPart and packMask) or ((highPart and packMask) shl (3 * int(lowPart shr 24)))

var hashTable: seq[uint64]
var hashMask = 0'u64
var stateCount = 0

proc boardHash(board: PackedBoard): uint64 =
  var mixed = 0x9E3779B97F4A7C15'u64
  for columnIndex in 0 .. 7:
    var word = uint64(board[columnIndex]) xor (mixed shr 17)
    word = word * 0x2545F4914F6CDD1D'u64
    word = word xor (word shr 29)
    mixed = mixed xor word
  mixed = mixed * 0xBF58476D1CE4E5B9'u64
  mixed = mixed xor (mixed shr 27)
  mixed = mixed * 0x94D049BB133111EB'u64
  mixed = mixed xor (mixed shr 31)
  if mixed == 0'u64:
    mixed = 1'u64
  result = mixed

proc growTable() =
  let newCount = hashTable.len * 2
  var newTable = newSeq[uint64](newCount)
  let newMask = uint64(newCount - 1)
  for slotIndex in 0 .. hashTable.len - 1:
    let stamp = hashTable[slotIndex]
    if stamp != 0'u64:
      var target = int(stamp and newMask)
      while newTable[target] != 0'u64:
        target = (target + 1) and int(newMask)
      newTable[target] = stamp
  hashTable = newTable
  hashMask = newMask

proc insertBoard(board: PackedBoard): bool =
  if stateCount * 2 >= hashTable.len:
    growTable()
  let stamp = boardHash(board)
  var slotIndex = int(stamp and hashMask)
  while true:
    let stored = hashTable[slotIndex]
    if stored == 0'u64:
      hashTable[slotIndex] = stamp
      stateCount += 1
      return true
    if stored == stamp:
      return false
    slotIndex = (slotIndex + 1) and int(hashMask)

var frontier: seq[PackedBoard]
var nextFrontier: seq[PackedBoard]
var grid: array[72, uint8]
var columnHeight: array[8, int]
var floodStack: array[80, int]
var removeMasks: array[8, uint32]

proc mirrorBoard(board: PackedBoard, width: int): PackedBoard =
  for columnIndex in 0 .. width - 1:
    result[columnIndex] = board[width - 1 - columnIndex]
  for columnIndex in width .. 7:
    result[columnIndex] = 0'u32

proc canonicalize(board: var PackedBoard, width: int) =
  var columnIndex = 0
  while columnIndex < width:
    let mirroredIndex = width - 1 - columnIndex
    if board[columnIndex] < board[mirroredIndex]:
      return
    if board[columnIndex] > board[mirroredIndex]:
      board = mirrorBoard(board, width)
      return
    columnIndex += 1

proc solveCase(initial: PackedBoard, initialWidth: int): int =
  frontier.setLen 0
  nextFrontier.setLen 0
  frontier.add initial
  discard insertBoard(initial)
  var depth = 0
  while frontier.len > 0:
    for stateIndex in 0 .. frontier.len - 1:
      let state = frontier[stateIndex]
      var width = initialWidth
      while width > 0 and state[width - 1] == 0'u32:
        width -= 1
      var colorCount: array[8, int]
      for columnIndex in 0 .. 7:
        columnHeight[columnIndex] = 0
      for columnIndex in 0 .. width - 1:
        var columnValue = state[columnIndex]
        var height = 0
        for rowIndex in 0 .. 7:
          let cellColor = int(columnValue and laneMask)
          columnValue = columnValue shr 3
          grid[columnIndex * 8 + rowIndex] = uint8(cellColor)
          if cellColor != 0:
            height = rowIndex + 1
            colorCount[cellColor] += 1
        columnHeight[columnIndex] = height
      var seenMask = 0'u64
      let totalCells = width * 8
      for startCell in 0 .. totalCells - 1:
        if grid[startCell] == 0:
          continue
        if ((seenMask shr startCell) and 1'u64) == 1'u64:
          continue
        let groupColor = grid[startCell]
        var stackTop = 0
        floodStack[0] = startCell
        stackTop = 1
        seenMask = seenMask or (1'u64 shl startCell)
        var groupSize = 0
        for columnIndex in 0 .. 7:
          removeMasks[columnIndex] = 0'u32
        while stackTop > 0:
          stackTop -= 1
          let cellIndex = floodStack[stackTop]
          let columnIndex = cellIndex shr 3
          let rowIndex = cellIndex and 7
          groupSize += 1
          removeMasks[columnIndex] = removeMasks[columnIndex] or (laneMask shl (3 * rowIndex))
          if rowIndex + 1 < columnHeight[columnIndex] and grid[cellIndex + 1] == groupColor and ((seenMask shr (cellIndex + 1)) and 1'u64) == 0'u64:
            seenMask = seenMask or (1'u64 shl (cellIndex + 1))
            floodStack[stackTop] = cellIndex + 1
            stackTop += 1
          if rowIndex > 0 and grid[cellIndex - 1] == groupColor and ((seenMask shr (cellIndex - 1)) and 1'u64) == 0'u64:
            seenMask = seenMask or (1'u64 shl (cellIndex - 1))
            floodStack[stackTop] = cellIndex - 1
            stackTop += 1
          if columnIndex > 0 and grid[cellIndex - 8] == groupColor and ((seenMask shr (cellIndex - 8)) and 1'u64) == 0'u64:
            seenMask = seenMask or (1'u64 shl (cellIndex - 8))
            floodStack[stackTop] = cellIndex - 8
            stackTop += 1
          if columnIndex + 1 < width and grid[cellIndex + 8] == groupColor and ((seenMask shr (cellIndex + 8)) and 1'u64) == 0'u64:
            seenMask = seenMask or (1'u64 shl (cellIndex + 8))
            floodStack[stackTop] = cellIndex + 8
            stackTop += 1
        if groupSize < 2:
          continue
        if colorCount[int(groupColor)] - groupSize == 1:
          continue
        var nextState: PackedBoard
        var nextWidth = 0
        for columnIndex in 0 .. width - 1:
          let reduced = compressColumn(state[columnIndex] and not removeMasks[columnIndex])
          if reduced != 0'u32:
            nextState[nextWidth] = reduced
            nextWidth += 1
        if nextWidth == 0:
          return depth + 1
        for columnIndex in nextWidth .. 7:
          nextState[columnIndex] = 0'u32
        canonicalize(nextState, nextWidth)
        if insertBoard(nextState):
          nextFrontier.add nextState
    swap(frontier, nextFrontier)
    nextFrontier.setLen 0
    depth += 1
  return -1

const tableStartCount = 1 shl 16

proc resetTable() =
  if hashTable.len > tableStartCount:
    hashTable = newSeq[uint64](tableStartCount)
  else:
    for slotIndex in 0 .. hashTable.len - 1:
      hashTable[slotIndex] = 0'u64
  hashMask = uint64(hashTable.len - 1)
  stateCount = 0

buildCompressTable()
hashTable = newSeq[uint64](tableStartCount)
hashMask = uint64(tableStartCount - 1)

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let rowCount = nextInt(inputData, scanPos)
  let columnCount = nextInt(inputData, scanPos)
  var initial: PackedBoard
  var boardRows: seq[string] = @[]
  for rowIndex in 0 .. rowCount - 1:
    boardRows.add nextBoardLine(inputData, scanPos, columnCount)
  var colorMap: array[256, uint8]
  var nextColor = 1'u8
  for rowIndex in 0 .. rowCount - 1:
    for columnIndex in 0 .. columnCount - 1:
      if columnIndex < boardRows[rowIndex].len:
        let symbol = boardRows[rowIndex][columnIndex]
        if symbol == '.':
          continue
        let symbolIndex = int(uint8(symbol))
        if colorMap[symbolIndex] == 0'u8:
          colorMap[symbolIndex] = nextColor
          nextColor += 1'u8
        let cellColor = uint32(colorMap[symbolIndex])
        initial[columnIndex] = initial[columnIndex] or (cellColor shl (3 * (rowCount - 1 - rowIndex)))
  var width = 0
  for columnIndex in 0 .. columnCount - 1:
    if initial[columnIndex] != 0'u32:
      initial[width] = initial[columnIndex]
      width += 1
  for columnIndex in width .. 7:
    initial[columnIndex] = 0'u32
  resetTable()
  canonicalize(initial, width)
  let answer = solveCase(initial, width)
  appendOutput($answer)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
