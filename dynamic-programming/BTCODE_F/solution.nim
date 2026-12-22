{.push checks: off.}
{.passC: "-O3".}

const
  MaxGridSize = 25
  MaxAbsPotion = 25
  MaxAbsHealth = MaxGridSize * MaxAbsPotion
  HealthOffset = MaxAbsHealth
  WordCount = (2 * MaxAbsHealth + 64) div 64
  InputChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  AsciiZero = 48

type
  BitSet = array[WordCount, uint64]

var
  rowStates: array[2, array[MaxGridSize, BitSet]]
  mergedState: BitSet
  finalState: BitSet
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)

proc clearBitSet(bits: var BitSet) {.inline.} =
  for wordIdx in 0 ..< WordCount:
    bits[wordIdx] = 0'u64

proc setHealth(bits: var BitSet; health: int) {.inline.} =
  let shifted = health + HealthOffset
  let wordIdx = shifted shr 6
  let bitIdx = shifted and 63
  bits[wordIdx] = 1'u64 shl bitIdx

proc hasHealth(bits: BitSet; health: int): bool {.inline.} =
  let shifted = health + HealthOffset
  let wordIdx = shifted shr 6
  let bitIdx = shifted and 63
  return (bits[wordIdx] and (1'u64 shl bitIdx)) != 0'u64

proc orInto(dst: var BitSet; src: BitSet) {.inline.} =
  for wordIdx in 0 ..< WordCount:
    dst[wordIdx] = dst[wordIdx] or src[wordIdx]

proc shiftBitSet(src: BitSet; delta: int; dst: var BitSet) {.inline.} =
  if delta == 0:
    for wordIdx in 0 ..< WordCount:
      dst[wordIdx] = src[wordIdx]
  elif delta > 0:
    let invShift = 64 - delta
    dst[0] = src[0] shl delta
    for wordIdx in 1 ..< WordCount:
      dst[wordIdx] = (src[wordIdx] shl delta) or (src[wordIdx - 1] shr invShift)
  else:
    let shift = -delta
    let invShift = 64 - shift
    for wordIdx in 0 ..< WordCount - 1:
      dst[wordIdx] = (src[wordIdx] shr shift) or (src[wordIdx + 1] shl invShift)
    dst[WordCount - 1] = src[WordCount - 1] shr shift

proc readAllInput(): string =
  var data = newString(InputChunkBytes)
  var totalLen = 0
  while true:
    if totalLen + InputChunkBytes > data.len:
      data.setLen(data.len * 2)
    let got = stdin.readBuffer(addr data[totalLen], InputChunkBytes)
    if got <= 0:
      break
    totalLen += got
  data.setLen(totalLen)
  return data

proc nextInt(inputData: string; scanPos: var int; value: var int): bool =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= totalLen:
    return false
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var resultVal = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    resultVal = resultVal * 10 + (ord(inputData[scanPos]) - AsciiZero)
    inc scanPos
  if isNegative:
    resultVal = -resultVal
  value = resultVal
  return true

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc writeResult(found: bool; minHealth: int; maxHealth: int) =
  if found:
    outputBuffer.add($minHealth)
    outputBuffer.add(' ')
    outputBuffer.add($maxHealth)
    outputBuffer.add('\n')
  else:
    outputBuffer.add("NO NO\n")
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var testCaseCount = 0
  if not nextInt(inputData, scanPos, testCaseCount):
    return
  for caseIdx in 0 ..< testCaseCount:
    var rowCount = 0
    var colCount = 0
    var lowBound = 0
    var highBound = 0
    if not nextInt(inputData, scanPos, rowCount):
      break
    if not nextInt(inputData, scanPos, colCount):
      break
    if not nextInt(inputData, scanPos, lowBound):
      break
    if not nextInt(inputData, scanPos, highBound):
      break
    var prevBank = 0
    var currBank = 1
    for colIdx in 0 ..< colCount:
      var cellValue = 0
      discard nextInt(inputData, scanPos, cellValue)
      clearBitSet(rowStates[prevBank][colIdx])
      setHealth(rowStates[prevBank][colIdx], cellValue)
    for rowIdx in 1 ..< rowCount:
      for colIdx in 0 ..< colCount:
        var cellValue = 0
        discard nextInt(inputData, scanPos, cellValue)
        for wordIdx in 0 ..< WordCount:
          mergedState[wordIdx] = rowStates[prevBank][colIdx][wordIdx]
        if colIdx > 0:
          orInto(mergedState, rowStates[prevBank][colIdx - 1])
        if colIdx + 1 < colCount:
          orInto(mergedState, rowStates[prevBank][colIdx + 1])
        shiftBitSet(mergedState, cellValue, rowStates[currBank][colIdx])
      let swapBank = prevBank
      prevBank = currBank
      currBank = swapBank
    clearBitSet(finalState)
    for colIdx in 0 ..< colCount:
      orInto(finalState, rowStates[prevBank][colIdx])
    let scanLow = if lowBound > -MaxAbsHealth: lowBound else: -MaxAbsHealth
    let scanHigh = if highBound < MaxAbsHealth: highBound else: MaxAbsHealth
    var found = false
    var minHealth = 0
    var maxHealth = 0
    var health = scanLow
    while health <= scanHigh:
      if hasHealth(finalState, health):
        minHealth = health
        found = true
        break
      inc health
    if found:
      health = scanHigh
      while health >= minHealth:
        if hasHealth(finalState, health):
          maxHealth = health
          break
        dec health
    writeResult(found, minHealth, maxHealth)
  flushOutput()

main()
{.pop.}
