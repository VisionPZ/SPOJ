{.push checks: off.}
{.passC: "-O3".}

const
  maxCells = 200
  maxTerminals = 7
  maxMasks = 1 shl maxTerminals
  maxHeap = 4096
  stackCap = 64
  infCost = 1000000000'i32
  asciiZero = 48
  flushBlockBytes = 1 shl 18
  kindBase = 0'i8
  kindMove = 1'i8
  kindMerge = 2'i8
  dirRow: array[4, int] = [-1, 1, 0, 0]
  dirCol: array[4, int] = [0, 0, -1, 1]

var
  dp: array[maxMasks, array[maxCells, int32]]
  parentKind: array[maxMasks, array[maxCells, int8]]
  parentPrev: array[maxMasks, array[maxCells, int16]]
  cellWeight: array[maxCells, int32]
  chosen: array[maxCells, bool]
  heapKeys: array[maxHeap, int32]
  heapLen: int
  adjCount: array[maxCells, int8]
  adjList: array[maxCells, array[4, int16]]
  stackMask: array[stackCap, int16]
  stackCell: array[stackCap, int16]

proc readAllBytes(): string =
  const chunkBytes = 1 shl 16
  var chunk: array[chunkBytes, char]
  result = newStringOfCap(chunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], chunkBytes)
    if got <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + got)
    for idx in 0..<got:
      result[prevLen + idx] = chunk[idx]

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (ord(inputData[scanPos]) < asciiZero or ord(inputData[scanPos]) > asciiZero + 9):
    inc(scanPos)
  var value = 0
  while scanPos < dataLen:
    let digitVal = ord(inputData[scanPos]) - asciiZero
    if digitVal < 0 or digitVal > 9:
      break
    value = value * 10 + digitVal
    inc(scanPos)
  result = value

proc heapPush(key: int32) =
  var idx = heapLen
  heapKeys[idx] = key
  inc(heapLen)
  while idx > 0:
    let parentIdx = (idx - 1) shr 1
    if heapKeys[parentIdx] <= heapKeys[idx]:
      break
    let tmp = heapKeys[parentIdx]
    heapKeys[parentIdx] = heapKeys[idx]
    heapKeys[idx] = tmp
    idx = parentIdx

proc heapPop(): int32 =
  result = heapKeys[0]
  dec(heapLen)
  if heapLen > 0:
    heapKeys[0] = heapKeys[heapLen]
    var idx = 0
    while true:
      let leftIdx = (idx shl 1) + 1
      let rightIdx = leftIdx + 1
      var bestIdx = idx
      if leftIdx < heapLen and heapKeys[leftIdx] < heapKeys[bestIdx]:
        bestIdx = leftIdx
      if rightIdx < heapLen and heapKeys[rightIdx] < heapKeys[bestIdx]:
        bestIdx = rightIdx
      if bestIdx == idx:
        break
      let tmp = heapKeys[idx]
      heapKeys[idx] = heapKeys[bestIdx]
      heapKeys[bestIdx] = tmp
      idx = bestIdx

proc runDijkstra(mask: int, totalCells: int) =
  heapLen = 0
  for cell in 0..<totalCells:
    let curDist = dp[mask][cell]
    if curDist < infCost:
      heapPush((curDist shl 8) or int32(cell))
  while heapLen > 0:
    let key = heapPop()
    let curDist = key shr 8
    let cell = int(key and 255'i32)
    if curDist != dp[mask][cell]:
      continue
    let deg = int(adjCount[cell])
    for edgeIdx in 0..<deg:
      let nextCell = int(adjList[cell][edgeIdx])
      let nextDist = curDist + cellWeight[nextCell]
      if nextDist < dp[mask][nextCell]:
        dp[mask][nextCell] = nextDist
        parentKind[mask][nextCell] = kindMove
        parentPrev[mask][nextCell] = int16(cell)
        heapPush((nextDist shl 8) or int32(nextCell))

proc main() =
  let inputData = readAllBytes()
  var scanPos = 0
  let rows = nextInt(inputData, scanPos)
  let cols = nextInt(inputData, scanPos)
  let terminalCount = nextInt(inputData, scanPos)
  let totalCells = rows * cols
  let fullMask = (1 shl terminalCount) - 1

  for row in 0..<rows:
    for col in 0..<cols:
      let cell = row * cols + col
      cellWeight[cell] = int32(nextInt(inputData, scanPos))
      var deg = 0
      for d in 0..<4:
        let nr = row + dirRow[d]
        let nc = col + dirCol[d]
        if nr >= 0 and nr < rows and nc >= 0 and nc < cols:
          adjList[cell][deg] = int16(nr * cols + nc)
          inc(deg)
      adjCount[cell] = int8(deg)

  for mask in 1..fullMask:
    for cell in 0..<totalCells:
      dp[mask][cell] = infCost
      parentKind[mask][cell] = kindBase
      parentPrev[mask][cell] = -1'i16

  for termIdx in 0..<terminalCount:
    let termRow = nextInt(inputData, scanPos) - 1
    let termCol = nextInt(inputData, scanPos) - 1
    let termCell = termRow * cols + termCol
    let bitMask = 1 shl termIdx
    dp[bitMask][termCell] = cellWeight[termCell]
    parentKind[bitMask][termCell] = kindBase

  for mask in 1..fullMask:
    var sub = (mask - 1) and mask
    while sub > 0:
      let other = mask xor sub
      if sub < other:
        for cell in 0..<totalCells:
          let leftCost = dp[sub][cell]
          let rightCost = dp[other][cell]
          if leftCost < infCost and rightCost < infCost:
            let candCost = leftCost + rightCost - cellWeight[cell]
            if candCost < dp[mask][cell]:
              dp[mask][cell] = candCost
              parentKind[mask][cell] = kindMerge
              parentPrev[mask][cell] = int16(sub)
      sub = (sub - 1) and mask
    if mask < fullMask:
      runDijkstra(mask, totalCells)

  var bestCell = 0
  var bestCost = dp[fullMask][0]
  for cell in 1..<totalCells:
    if dp[fullMask][cell] < bestCost:
      bestCost = dp[fullMask][cell]
      bestCell = cell

  for cell in 0..<totalCells:
    chosen[cell] = false

  var stackTop = 0
  stackMask[stackTop] = int16(fullMask)
  stackCell[stackTop] = int16(bestCell)
  inc(stackTop)

  while stackTop > 0:
    dec(stackTop)
    let curMask = int(stackMask[stackTop])
    let curCell = int(stackCell[stackTop])
    chosen[curCell] = true
    let kind = parentKind[curMask][curCell]
    if kind == kindMove:
      stackMask[stackTop] = int16(curMask)
      stackCell[stackTop] = parentPrev[curMask][curCell]
      inc(stackTop)
    elif kind == kindMerge:
      let subMask = int(parentPrev[curMask][curCell])
      stackMask[stackTop] = int16(subMask)
      stackCell[stackTop] = int16(curCell)
      inc(stackTop)
      stackMask[stackTop] = int16(curMask xor subMask)
      stackCell[stackTop] = int16(curCell)
      inc(stackTop)

  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add($bestCost)
  outputBuffer.add('\n')
  for row in 0..<rows:
    for col in 0..<cols:
      if chosen[row * cols + col]:
        outputBuffer.add('X')
      else:
        outputBuffer.add('.')
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
