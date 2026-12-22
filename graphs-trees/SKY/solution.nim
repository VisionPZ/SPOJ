{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const radixBits = 10
const radixSize = 1 shl radixBits
const radixMask = int64(radixSize - 1)
const indexBits = 20
const indexMask = int64((1 shl indexBits) - 1)
const firstDigitValue = int('0')
const lastDigitValue = int('9')

proc nextInt(inputText: string, scanPos: var int): int64 =
  let textLength = inputText.len
  while scanPos < textLength:
    let charCode = int(inputText[scanPos])
    if charCode >= firstDigitValue and charCode <= lastDigitValue:
      break
    scanPos = scanPos + 1
  var parsedValue = 0'i64
  while scanPos < textLength:
    let charCode = int(inputText[scanPos])
    if charCode < firstDigitValue or charCode > lastDigitValue:
      break
    parsedValue = parsedValue * 10'i64 + int64(charCode - firstDigitValue)
    scanPos = scanPos + 1
  return parsedValue

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc findRoot(parent: var seq[int32], nodeIndex: int32): int32 =
  var current = nodeIndex
  while parent[current] > 0'i32:
    let grand = parent[parent[current]]
    if grand > 0'i32:
      parent[current] = grand
      current = grand
    else:
      return parent[current]
  return current

proc uniteCells(parent: var seq[int32], firstIndex: int32, secondIndex: int32) =
  var firstRoot = findRoot(parent, firstIndex)
  var secondRoot = findRoot(parent, secondIndex)
  if firstRoot == secondRoot:
    return
  if parent[firstRoot] > parent[secondRoot]:
    swap(firstRoot, secondRoot)
  parent[firstRoot] = parent[firstRoot] + parent[secondRoot]
  parent[secondRoot] = firstRoot

proc solve() =
  var inputData = ""
  var lineText = ""
  while readLine(stdin, lineText):
    inputData.add lineText
    inputData.add '\n'

  var scanPos = 0
  let gridSize = int(nextInt(inputData, scanPos))
  let startRow = int(nextInt(inputData, scanPos))
  let startCol = int(nextInt(inputData, scanPos))
  let targetRow = int(nextInt(inputData, scanPos))
  let targetCol = int(nextInt(inputData, scanPos))
  let multiplierA = nextInt(inputData, scanPos)
  let offsetB = nextInt(inputData, scanPos)
  let modulusC = nextInt(inputData, scanPos)

  var outputBuffer = ""
  if startRow == targetRow and startCol == targetCol:
    outputBuffer.add "0\n"
    flushOutput(outputBuffer)
    return

  let startLinear = int64(startRow - 1) * int64(gridSize) + int64(startCol - 1)
  let targetLinear = int64(targetRow - 1) * int64(gridSize) + int64(targetCol - 1)
  let startHeight = (startLinear * multiplierA + offsetB) mod modulusC
  let targetHeight = (targetLinear * multiplierA + offsetB) mod modulusC
  let minEndpointHeight = if startHeight < targetHeight: startHeight else: targetHeight

  let paddedStride = int32(gridSize + 2)
  let totalPadded = (gridSize + 2) * (gridSize + 2)
  var parent = newSeq[int32](totalPadded)
  var packedCells = newSeq[int64](gridSize * gridSize)
  var lowCount = 0
  var maxLowHeight = 0'i64

  let stepA = multiplierA mod modulusC
  var currentHeight = offsetB mod modulusC

  for row in 1 .. gridSize:
    let rowOffset = int32(row) * paddedStride
    for col in 1 .. gridSize:
      let cellIndex = rowOffset + int32(col)
      if currentHeight >= minEndpointHeight:
        parent[cellIndex] = -1'i32
        let upIndex = cellIndex - paddedStride
        if parent[upIndex] != 0'i32:
          uniteCells(parent, cellIndex, upIndex)
        let leftIndex = cellIndex - 1'i32
        if parent[leftIndex] != 0'i32:
          uniteCells(parent, cellIndex, leftIndex)
      else:
        packedCells[lowCount] = (currentHeight shl indexBits) or int64(cellIndex)
        lowCount = lowCount + 1
        if currentHeight > maxLowHeight:
          maxLowHeight = currentHeight
      currentHeight = currentHeight + stepA
      if currentHeight >= modulusC:
        currentHeight = currentHeight - modulusC

  let startIndex = int32(startRow) * paddedStride + int32(startCol)
  let targetIndex = int32(targetRow) * paddedStride + int32(targetCol)
  var meetHeight = minEndpointHeight

  if findRoot(parent, startIndex) != findRoot(parent, targetIndex):
    if maxLowHeight > 0'i64:
      var scratchCells = newSeq[int64](lowCount)
      var bucketCounts = newSeq[int32](radixSize)
      var shiftBits = 0
      while shiftBits < 30:
        if (maxLowHeight shr shiftBits) == 0'i64:
          break
        for i in 0 ..< radixSize:
          bucketCounts[i] = 0'i32
        let totalShift = shiftBits + indexBits
        for i in 0 ..< lowCount:
          let bucket = int((packedCells[i] shr totalShift) and radixMask)
          bucketCounts[bucket] = bucketCounts[bucket] + 1'i32
        var prefixOffset = 0'i32
        for i in 0 ..< radixSize:
          let countHere = bucketCounts[i]
          bucketCounts[i] = prefixOffset
          prefixOffset = prefixOffset + countHere
        for i in 0 ..< lowCount:
          let packedItem = packedCells[i]
          let bucket = int((packedItem shr totalShift) and radixMask)
          let destPos = bucketCounts[bucket]
          scratchCells[destPos] = packedItem
          bucketCounts[bucket] = destPos + 1'i32
        swap(packedCells, scratchCells)
        shiftBits = shiftBits + radixBits

    meetHeight = 0'i64
    for i in countdown(lowCount - 1, 0):
      let packedItem = packedCells[i]
      let cellIndex = int32(packedItem and indexMask)
      parent[cellIndex] = -1'i32
      let upIndex = cellIndex - paddedStride
      if parent[upIndex] != 0'i32:
        uniteCells(parent, cellIndex, upIndex)
      let downIndex = cellIndex + paddedStride
      if parent[downIndex] != 0'i32:
        uniteCells(parent, cellIndex, downIndex)
      let leftIndex = cellIndex - 1'i32
      if parent[leftIndex] != 0'i32:
        uniteCells(parent, cellIndex, leftIndex)
      let rightIndex = cellIndex + 1'i32
      if parent[rightIndex] != 0'i32:
        uniteCells(parent, cellIndex, rightIndex)
      if findRoot(parent, startIndex) == findRoot(parent, targetIndex):
        meetHeight = packedItem shr indexBits
        break

  let totalCost = (startHeight - meetHeight) + (targetHeight - meetHeight)
  outputBuffer.add $totalCost
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)
  flushOutput(outputBuffer)

solve()
