{.push checks: off.}
{.passC: "-O3".}

const
  boardSize = 24
  coreSize = 16
  leafCount = 8
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  asciiSpace = 32
  asciiZero = 48
  asciiNine = 57
  leafIndices: array[leafCount, int] = [0, 1, 2, 7, 16, 21, 22, 23]
  leafNeighbors: array[leafCount, int] = [3, 6, 3, 6, 17, 20, 17, 20]
  coreIndices: array[coreSize, int] = [
    3, 4, 5, 6,
    8, 9, 10, 11,
    12, 13, 14, 15,
    17, 18, 19, 20
  ]

proc readAllStdin(): string =
  var capacity = readChunkBytes
  var buffer = newString(capacity)
  var totalLength = 0
  while true:
    if totalLength == capacity:
      capacity = capacity shl 1
      buffer.setLen(capacity)
    let bytesRead = stdin.readBuffer(addr buffer[totalLength], capacity - totalLength)
    if bytesRead <= 0:
      break
    totalLength += bytesRead
  buffer.setLen(totalLength)
  result = buffer

proc nextInt(inputData: string, scanPos: var int, inputLength: int): int =
  while scanPos < inputLength and int(inputData[scanPos]) <= asciiSpace:
    inc scanPos
  var value = 0
  while scanPos < inputLength:
    let byteVal = int(inputData[scanPos])
    if byteVal < asciiZero or byteVal > asciiNine:
      break
    value = value * 10 + (byteVal - asciiZero)
    inc scanPos
  result = value

proc hasMoreTokens(inputData: string, scanPos: var int, inputLength: int): bool =
  while scanPos < inputLength and int(inputData[scanPos]) <= asciiSpace:
    inc scanPos
  result = scanPos < inputLength

proc normalizeBlank(board: var array[boardSize, int]) =
  for leafPos in 0 ..< leafCount:
    let leafIdx = leafIndices[leafPos]
    if board[leafIdx] == 0:
      let neighborIdx = leafNeighbors[leafPos]
      swap(board[leafIdx], board[neighborIdx])
      break

proc isImpossible(initialBoard: var array[boardSize, int], targetBoard: var array[boardSize, int]): bool =
  normalizeBlank(initialBoard)
  normalizeBlank(targetBoard)
  for leafPos in 0 ..< leafCount:
    let leafIdx = leafIndices[leafPos]
    if initialBoard[leafIdx] != targetBoard[leafIdx]:
      return true
  var initialCorePos: array[boardSize, int]
  var initialBlankCore = 0
  var targetBlankCore = 0
  for coreIdx in 0 ..< coreSize:
    let boardIdx = coreIndices[coreIdx]
    let initialTile = initialBoard[boardIdx]
    initialCorePos[initialTile] = coreIdx
    if initialTile == 0:
      initialBlankCore = coreIdx
    if targetBoard[boardIdx] == 0:
      targetBlankCore = coreIdx
  var visitedMask: uint32 = 0
  var cycleCount = 0
  for startCore in 0 ..< coreSize:
    if (visitedMask and (1'u32 shl startCore)) == 0:
      inc cycleCount
      var cursor = startCore
      while (visitedMask and (1'u32 shl cursor)) == 0:
        visitedMask = visitedMask or (1'u32 shl cursor)
        let targetTile = targetBoard[coreIndices[cursor]]
        cursor = initialCorePos[targetTile]
  let permParity = (coreSize - cycleCount) and 1
  let initialColor = ((initialBlankCore shr 2) xor initialBlankCore) and 1
  let targetColor = ((targetBlankCore shr 2) xor targetBlankCore) and 1
  let colorParity = initialColor xor targetColor
  result = permParity != colorParity

proc main() =
  let inputData = readAllStdin()
  let inputLength = inputData.len
  var scanPos = 0
  if not hasMoreTokens(inputData, scanPos, inputLength):
    return
  let caseCount = nextInt(inputData, scanPos, inputLength)
  var outputBuffer = newStringOfCap(flushBlockBytes + 16)
  var initialBoard: array[boardSize, int]
  var targetBoard: array[boardSize, int]
  for caseIdx in 0 ..< caseCount:
    for cellIdx in 0 ..< boardSize:
      initialBoard[cellIdx] = nextInt(inputData, scanPos, inputLength)
    for cellIdx in 0 ..< boardSize:
      targetBoard[cellIdx] = nextInt(inputData, scanPos, inputLength)
    if isImpossible(initialBoard, targetBoard):
      outputBuffer.add 'Y'
    else:
      outputBuffer.add 'N'
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
