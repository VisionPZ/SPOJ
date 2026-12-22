{.push checks: off.}
{.passC: "-O3".}

const
  maxBits = 13
  maxComputers = 1 shl maxBits
  maxHalf = maxComputers shr 1
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  spaceCeiling = 32

var
  inputData: string
  scanPos: int
  outputBuffer: string
  permBuf: array[2, array[maxComputers, int32]]
  invPerm: array[maxComputers, int32]
  topMark: array[maxHalf, int]
  botSwitch: array[maxHalf, int8]
  markStamp: int

proc loadAllInput() =
  inputData = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let gotBytes = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let prevLen = inputData.len
    inputData.setLen(prevLen + gotBytes)
    copyMem(addr inputData[prevLen], addr chunk[0], gotBytes)
  scanPos = 0

proc readNextInt(): int {.inline.} =
  let limit = inputData.len
  while scanPos < limit and int(inputData[scanPos]) <= spaceCeiling:
    inc scanPos
  if scanPos >= limit:
    return 0
  var value = 0
  while scanPos < limit:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  result = value

proc flushOutput() {.inline.} =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc solveCase(bitCount: int; hasPrevCase: bool) =
  let computerCount = 1 shl bitCount
  let halfSwitches = computerCount shr 1
  let totalRows = (bitCount shl 1) - 1
  let rowStride = halfSwitches + 1
  let gridBytes = totalRows * rowStride
  let sepBytes = if hasPrevCase: 1 else: 0
  if outputBuffer.len > 0 and outputBuffer.len + sepBytes + gridBytes > flushBlockBytes:
    flushOutput()
  for botIdx in 0 ..< computerCount:
    permBuf[0][botIdx] = int32(readNextInt())
  var basePos = outputBuffer.len
  outputBuffer.setLen(basePos + sepBytes + gridBytes)
  if hasPrevCase:
    outputBuffer[basePos] = '\n'
    inc basePos
  for depth in 0 ..< bitCount - 1:
    let curBuf = depth and 1
    let nxtBuf = curBuf xor 1
    let subSize = computerCount shr depth
    let subHalf = subSize shr 1
    let subCount = 1 shl depth
    let topRowStart = basePos + depth * rowStride
    let botRowStart = basePos + (totalRows - 1 - depth) * rowStride
    outputBuffer[topRowStart + halfSwitches] = '\n'
    outputBuffer[botRowStart + halfSwitches] = '\n'
    for subIdx in 0 ..< subCount:
      let offset = subIdx * subSize
      let colOffset = subIdx * subHalf
      inc markStamp
      for botPos in 0 ..< subSize:
        invPerm[int(permBuf[curBuf][offset + botPos])] = int32(botPos)
      for startSwitch in 0 ..< subHalf:
        if topMark[startSwitch] == markStamp:
          continue
        var topNode = startSwitch shl 1
        while true:
          let topIdx = topNode shr 1
          if topMark[topIdx] == markStamp:
            break
          topMark[topIdx] = markStamp
          let topBit = topNode and 1
          outputBuffer[topRowStart + colOffset + topIdx] = char(firstDigitValue + topBit)
          let botNode = int(invPerm[topNode])
          let botIdx = botNode shr 1
          let botBit = botNode and 1
          botSwitch[botIdx] = int8(botBit)
          let partnerBot = botNode xor 1
          topNode = int(permBuf[curBuf][offset + partnerBot]) xor 1
      for botIdx in 0 ..< subHalf:
        let swBit = int(botSwitch[botIdx])
        outputBuffer[botRowStart + colOffset + botIdx] = char(firstDigitValue + swBit)
        let pairBase = offset + (botIdx shl 1)
        let evenTop = permBuf[curBuf][pairBase] shr 1
        let oddTop = permBuf[curBuf][pairBase + 1] shr 1
        if swBit == 0:
          permBuf[nxtBuf][offset + botIdx] = evenTop
          permBuf[nxtBuf][offset + subHalf + botIdx] = oddTop
        else:
          permBuf[nxtBuf][offset + botIdx] = oddTop
          permBuf[nxtBuf][offset + subHalf + botIdx] = evenTop
  let midBuf = (bitCount - 1) and 1
  let midRowStart = basePos + (bitCount - 1) * rowStride
  for colIdx in 0 ..< halfSwitches:
    let midBit = int(permBuf[midBuf][colIdx shl 1])
    outputBuffer[midRowStart + colIdx] = char(firstDigitValue + midBit)
  outputBuffer[midRowStart + halfSwitches] = '\n'

proc runMain() =
  outputBuffer = newStringOfCap(flushBlockBytes)
  loadAllInput()
  var hasPrevCase = false
  while true:
    let bitCount = readNextInt()
    if bitCount == 0:
      break
    solveCase(bitCount, hasPrevCase)
    hasPrevCase = true
  flushOutput()

runMain()
