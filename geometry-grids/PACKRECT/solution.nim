{.push checks: off.}
{.passC: "-O3".}

const rectCount = 4
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const initialBestArea = 1000000000
const maxSolutionSlots = 64

const permTable: array[24, array[4, int]] = [
  [0, 1, 2, 3], [0, 1, 3, 2], [0, 2, 1, 3], [0, 2, 3, 1], [0, 3, 1, 2], [0, 3, 2, 1],
  [1, 0, 2, 3], [1, 0, 3, 2], [1, 2, 0, 3], [1, 2, 3, 0], [1, 3, 0, 2], [1, 3, 2, 0],
  [2, 0, 1, 3], [2, 0, 3, 1], [2, 1, 0, 3], [2, 1, 3, 0], [2, 3, 0, 1], [2, 3, 1, 0],
  [3, 0, 1, 2], [3, 0, 2, 1], [3, 1, 0, 2], [3, 1, 2, 0], [3, 2, 0, 1], [3, 2, 1, 0]
]

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < dataLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = parsedValue

proc readAllInput(): string =
  var inputData = newStringOfCap(64)
  var lineBuf = ""
  while readLine(stdin, lineBuf):
    inputData.add lineBuf
    inputData.add ' '
  result = inputData

proc recordBox(boxWidth: int, boxHeight: int, minArea: var int,
               bestWidths: var array[maxSolutionSlots, int], bestCount: var int) =
  var shortSide = boxWidth
  var longSide = boxHeight
  if shortSide > longSide:
    swap(shortSide, longSide)
  let boxArea = shortSide * longSide
  if boxArea < minArea:
    minArea = boxArea
    bestWidths[0] = shortSide
    bestCount = 1
  elif boxArea == minArea:
    var seen = false
    for idx in 0 ..< bestCount:
      if bestWidths[idx] == shortSide:
        seen = true
        break
    if not seen:
      bestWidths[bestCount] = shortSide
      inc bestCount

proc sortWidths(bestWidths: var array[maxSolutionSlots, int], bestCount: int) =
  for pos in 1 ..< bestCount:
    let currentWidth = bestWidths[pos]
    var shiftPos = pos - 1
    while shiftPos >= 0 and bestWidths[shiftPos] > currentWidth:
      bestWidths[shiftPos + 1] = bestWidths[shiftPos]
      dec shiftPos
    bestWidths[shiftPos + 1] = currentWidth

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  var baseWidths: array[rectCount, int]
  var baseHeights: array[rectCount, int]
  for idx in 0 ..< rectCount:
    baseWidths[idx] = nextInt(inputData, scanPos)
    baseHeights[idx] = nextInt(inputData, scanPos)

  var minArea = initialBestArea
  var bestWidths: array[maxSolutionSlots, int]
  var bestCount = 0

  var widths: array[rectCount, int]
  var heights: array[rectCount, int]

  for permIdx in 0 ..< 24:
    let perm = permTable[permIdx]
    for rotMask in 0 ..< 16:
      for slot in 0 ..< rectCount:
        let rectIdx = perm[slot]
        if ((rotMask shr slot) and 1) == 0:
          widths[slot] = baseWidths[rectIdx]
          heights[slot] = baseHeights[rectIdx]
        else:
          widths[slot] = baseHeights[rectIdx]
          heights[slot] = baseWidths[rectIdx]

      let w0 = widths[0]
      let h0 = heights[0]
      let w1 = widths[1]
      let h1 = heights[1]
      let w2 = widths[2]
      let h2 = heights[2]
      let w3 = widths[3]
      let h3 = heights[3]

      recordBox(w0 + w1 + w2 + w3, max(max(h0, h1), max(h2, h3)),
                minArea, bestWidths, bestCount)
      recordBox(max(w0 + w1 + w2, w3), max(max(h0, h1), h2) + h3,
                minArea, bestWidths, bestCount)
      recordBox(max(w0 + w1, w2) + w3, max(max(h0, h1) + h2, h3),
                minArea, bestWidths, bestCount)
      recordBox(w0 + max(w1, w2) + w3, max(max(h0, h1 + h2), h3),
                minArea, bestWidths, bestCount)

      let cornerHeight = max(h0 + h2, h1 + h3)
      var cornerWidth = max(w0 + w1, w2 + w3)
      if h0 + h3 > cornerHeight and w0 + w3 > cornerWidth:
        cornerWidth = w0 + w3
      if h1 + h2 > cornerHeight and w1 + w2 > cornerWidth:
        cornerWidth = w1 + w2
      recordBox(cornerWidth, cornerHeight, minArea, bestWidths, bestCount)

  sortWidths(bestWidths, bestCount)

  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add $minArea
  outputBuffer.add '\n'
  for idx in 0 ..< bestCount:
    let shortSide = bestWidths[idx]
    let longSide = minArea div shortSide
    outputBuffer.add $shortSide
    outputBuffer.add ' '
    outputBuffer.add $longSide
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      flushBuffer(outputBuffer)
  flushBuffer(outputBuffer)

solve()
