{.push checks: off.}
{.passC: "-O3".}

const
  maxNodes = 100
  chunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  unsetValue = -1
  lowerWordLimit = 64
  wordAllOnes = not 0'u64
  winLine = "I win\n"
  loseLine = "I lose\n"
  drawLine = "Deadlock\n"

proc ctz64(bits: uint64): cint {.importc: "__builtin_ctzll", nodecl.}
proc popcount64(bits: uint64): cint {.importc: "__builtin_popcountll", nodecl.}

var
  outAdjLo1, outAdjHi1: array[maxNodes, uint64]
  revAdjLo1, revAdjHi1: array[maxNodes, uint64]
  outAdjLo2, outAdjHi2: array[maxNodes, uint64]
  revAdjLo2, revAdjHi2: array[maxNodes, uint64]
  values1, values2: array[maxNodes, int]
  badDegree: array[maxNodes, int]
  readyQueue: array[maxNodes, int]

proc readInput(): string =
  result = newString(chunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes + chunkBytes > result.len:
      result.setLen(result.len * 2)
    let gotBytes = stdin.readBuffer(addr result[totalBytes], chunkBytes)
    if gotBytes <= 0:
      break
    totalBytes += gotBytes
  result.setLen(totalBytes)

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let digitCode = int(inputData[scanPos])
    if digitCode >= firstDigitCode and digitCode <= lastDigitCode:
      break
    inc scanPos
  var value = 0
  while scanPos < totalLen:
    let digitCode = int(inputData[scanPos])
    if digitCode < firstDigitCode or digitCode > lastDigitCode:
      break
    value = value * 10 + (digitCode - firstDigitCode)
    inc scanPos
  value

proc readField(
  inputData: string,
  scanPos: var int,
  nodeCount: var int,
  outAdjLo: var array[maxNodes, uint64],
  outAdjHi: var array[maxNodes, uint64],
  revAdjLo: var array[maxNodes, uint64],
  revAdjHi: var array[maxNodes, uint64]
) =
  nodeCount = nextInt(inputData, scanPos)
  let edgeCount = nextInt(inputData, scanPos)
  for nodeIdx in 0 ..< nodeCount:
    outAdjLo[nodeIdx] = 0'u64
    outAdjHi[nodeIdx] = 0'u64
    revAdjLo[nodeIdx] = 0'u64
    revAdjHi[nodeIdx] = 0'u64
  for edgeIdx in 0 ..< edgeCount:
    let srcNode = nextInt(inputData, scanPos) - 1
    let dstNode = nextInt(inputData, scanPos) - 1
    if dstNode < lowerWordLimit:
      outAdjLo[srcNode] = outAdjLo[srcNode] or (1'u64 shl dstNode)
    else:
      outAdjHi[srcNode] = outAdjHi[srcNode] or (1'u64 shl (dstNode - lowerWordLimit))
    if srcNode < lowerWordLimit:
      revAdjLo[dstNode] = revAdjLo[dstNode] or (1'u64 shl srcNode)
    else:
      revAdjHi[dstNode] = revAdjHi[dstNode] or (1'u64 shl (srcNode - lowerWordLimit))

proc computeSmithValues(
  nodeCount: int,
  outAdjLo: array[maxNodes, uint64],
  outAdjHi: array[maxNodes, uint64],
  revAdjLo: array[maxNodes, uint64],
  revAdjHi: array[maxNodes, uint64],
  values: var array[maxNodes, int],
  roundLimit: int
) =
  for nodeIdx in 0 ..< nodeCount:
    values[nodeIdx] = unsetValue
  var remLo = 0'u64
  var remHi = 0'u64
  if nodeCount >= lowerWordLimit:
    remLo = wordAllOnes
    let hiCount = nodeCount - lowerWordLimit
    if hiCount > 0:
      remHi = (1'u64 shl hiCount) - 1'u64
  else:
    remLo = (1'u64 shl nodeCount) - 1'u64
  var hasAllLessLo = remLo
  var hasAllLessHi = remHi
  var groundValue = 0
  while groundValue <= roundLimit and (remLo or remHi) != 0'u64:
    var candLo = hasAllLessLo and remLo
    var candHi = hasAllLessHi and remHi
    if (candLo or candHi) == 0'u64:
      break
    var badLo = remLo
    var badHi = remHi
    var queueHead = 0
    var queueTail = 0
    var scanLo = candLo
    while scanLo != 0'u64:
      let nodeIdx = int(ctz64(scanLo))
      scanLo = scanLo and (scanLo - 1'u64)
      let deg = int(popcount64(outAdjLo[nodeIdx] and badLo)) +
                int(popcount64(outAdjHi[nodeIdx] and badHi))
      badDegree[nodeIdx] = deg
      if deg == 0:
        readyQueue[queueTail] = nodeIdx
        inc queueTail
    var scanHi = candHi
    while scanHi != 0'u64:
      let nodeIdx = lowerWordLimit + int(ctz64(scanHi))
      scanHi = scanHi and (scanHi - 1'u64)
      let deg = int(popcount64(outAdjLo[nodeIdx] and badLo)) +
                int(popcount64(outAdjHi[nodeIdx] and badHi))
      badDegree[nodeIdx] = deg
      if deg == 0:
        readyQueue[queueTail] = nodeIdx
        inc queueTail
    var curKLo = 0'u64
    var curKHi = 0'u64
    while queueHead < queueTail:
      let chosen = readyQueue[queueHead]
      inc queueHead
      if chosen < lowerWordLimit:
        let bit = 1'u64 shl chosen
        if (candLo and bit) == 0'u64:
          continue
        candLo = candLo and (not bit)
        remLo = remLo and (not bit)
        badLo = badLo and (not bit)
        curKLo = curKLo or bit
      else:
        let bit = 1'u64 shl (chosen - lowerWordLimit)
        if (candHi and bit) == 0'u64:
          continue
        candHi = candHi and (not bit)
        remHi = remHi and (not bit)
        badHi = badHi and (not bit)
        curKHi = curKHi or bit
      values[chosen] = groundValue
      let predLo = revAdjLo[chosen]
      let predHi = revAdjHi[chosen]
      candLo = candLo and (not predLo)
      candHi = candHi and (not predHi)
      var newOkLo = predLo and badLo
      var newOkHi = predHi and badHi
      badLo = badLo and (not newOkLo)
      badHi = badHi and (not newOkHi)
      while newOkLo != 0'u64:
        let okNode = int(ctz64(newOkLo))
        newOkLo = newOkLo and (newOkLo - 1'u64)
        var backLo = revAdjLo[okNode] and candLo
        while backLo != 0'u64:
          let predNode = int(ctz64(backLo))
          backLo = backLo and (backLo - 1'u64)
          dec badDegree[predNode]
          if badDegree[predNode] == 0:
            readyQueue[queueTail] = predNode
            inc queueTail
        var backHi = revAdjHi[okNode] and candHi
        while backHi != 0'u64:
          let predNode = lowerWordLimit + int(ctz64(backHi))
          backHi = backHi and (backHi - 1'u64)
          dec badDegree[predNode]
          if badDegree[predNode] == 0:
            readyQueue[queueTail] = predNode
            inc queueTail
      while newOkHi != 0'u64:
        let okNode = lowerWordLimit + int(ctz64(newOkHi))
        newOkHi = newOkHi and (newOkHi - 1'u64)
        var backLo = revAdjLo[okNode] and candLo
        while backLo != 0'u64:
          let predNode = int(ctz64(backLo))
          backLo = backLo and (backLo - 1'u64)
          dec badDegree[predNode]
          if badDegree[predNode] == 0:
            readyQueue[queueTail] = predNode
            inc queueTail
        var backHi = revAdjHi[okNode] and candHi
        while backHi != 0'u64:
          let predNode = lowerWordLimit + int(ctz64(backHi))
          backHi = backHi and (backHi - 1'u64)
          dec badDegree[predNode]
          if badDegree[predNode] == 0:
            readyQueue[queueTail] = predNode
            inc queueTail
    if (curKLo or curKHi) == 0'u64:
      break
    if values[0] != unsetValue:
      break
    var nextAllLo = 0'u64
    var nextAllHi = 0'u64
    var doneLo = curKLo
    while doneLo != 0'u64:
      let nodeIdx = int(ctz64(doneLo))
      doneLo = doneLo and (doneLo - 1'u64)
      nextAllLo = nextAllLo or revAdjLo[nodeIdx]
      nextAllHi = nextAllHi or revAdjHi[nodeIdx]
    var doneHi = curKHi
    while doneHi != 0'u64:
      let nodeIdx = lowerWordLimit + int(ctz64(doneHi))
      doneHi = doneHi and (doneHi - 1'u64)
      nextAllLo = nextAllLo or revAdjLo[nodeIdx]
      nextAllHi = nextAllHi or revAdjHi[nodeIdx]
    hasAllLessLo = hasAllLessLo and nextAllLo
    hasAllLessHi = hasAllLessHi and nextAllHi
    inc groundValue

proc startHasNeighborValue(
  outAdjLo: array[maxNodes, uint64],
  outAdjHi: array[maxNodes, uint64],
  values: array[maxNodes, int],
  targetValue: int
): bool =
  var scanLo = outAdjLo[0]
  while scanLo != 0'u64:
    let neighbor = int(ctz64(scanLo))
    scanLo = scanLo and (scanLo - 1'u64)
    if values[neighbor] == targetValue:
      return true
  var scanHi = outAdjHi[0]
  while scanHi != 0'u64:
    let neighbor = lowerWordLimit + int(ctz64(scanHi))
    scanHi = scanHi and (scanHi - 1'u64)
    if values[neighbor] == targetValue:
      return true
  false

proc main() =
  let inputData = readInput()
  if inputData.len == 0:
    return
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = ""
  for caseIdx in 0 ..< caseCount:
    var count1 = 0
    var count2 = 0
    readField(inputData, scanPos, count1, outAdjLo1, outAdjHi1, revAdjLo1, revAdjHi1)
    readField(inputData, scanPos, count2, outAdjLo2, outAdjHi2, revAdjLo2, revAdjHi2)
    computeSmithValues(count1, outAdjLo1, outAdjHi1, revAdjLo1, revAdjHi1, values1, count1 - 1)
    let firstVal = values1[0]
    if firstVal != unsetValue:
      let secondLimit = if firstVal < count2: firstVal else: count2 - 1
      computeSmithValues(count2, outAdjLo2, outAdjHi2, revAdjLo2, revAdjHi2, values2, secondLimit)
      let secondVal = values2[0]
      if secondVal == firstVal:
        outputBuffer.add(loseLine)
      elif secondVal != unsetValue:
        outputBuffer.add(winLine)
      elif startHasNeighborValue(outAdjLo2, outAdjHi2, values2, firstVal):
        outputBuffer.add(winLine)
      else:
        outputBuffer.add(drawLine)
    else:
      computeSmithValues(count2, outAdjLo2, outAdjHi2, revAdjLo2, revAdjHi2, values2, count2 - 1)
      let secondVal = values2[0]
      if secondVal == unsetValue:
        outputBuffer.add(drawLine)
      elif startHasNeighborValue(outAdjLo1, outAdjHi1, values1, secondVal):
        outputBuffer.add(winLine)
      else:
        outputBuffer.add(drawLine)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
