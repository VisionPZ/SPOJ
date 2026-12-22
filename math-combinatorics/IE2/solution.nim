{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const maxCities = 20
const modValue = 1000000009'i64
const modSquare = modValue * modValue
const reduceLimit = modSquare * 8'i64

type Matrix = array[maxCities, array[maxCities, int64]]
type Vector = array[maxCities, int64]

var outputBuffer = newStringOfCap(flushBlockBytes)

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendLine(value: int64) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc squareSymmetric(source: Matrix, dest: var Matrix, size: int) =
  for rowIdx in 0..<size:
    for colIdx in rowIdx..<size:
      var acc = 0'i64
      for midIdx in 0..<size:
        acc += source[rowIdx][midIdx] * source[colIdx][midIdx]
        if acc >= reduceLimit:
          acc -= reduceLimit
      let reduced = acc mod modValue
      dest[rowIdx][colIdx] = reduced
      dest[colIdx][rowIdx] = reduced

proc applyMatrix(power: Matrix, vec: Vector, dest: var Vector, size: int) =
  for rowIdx in 0..<size:
    var acc = 0'i64
    for colIdx in 0..<size:
      acc += power[rowIdx][colIdx] * vec[colIdx]
      if acc >= reduceLimit:
        acc -= reduceLimit
    dest[rowIdx] = acc mod modValue

proc countWalksAvoiding(fullAdj: Matrix, cityCount, specialCount, forbiddenMask, steps: int): int64 =
  var keptCities: array[maxCities, int]
  var keptCount = 0
  for cityIdx in 0..<cityCount:
    if cityIdx < specialCount and ((forbiddenMask shr cityIdx) and 1) != 0:
      continue
    keptCities[keptCount] = cityIdx
    inc keptCount
  if keptCount == 0:
    return 0'i64
  if steps == 0:
    return int64(keptCount)
  var power: Matrix
  var nextPower: Matrix
  for rowIdx in 0..<keptCount:
    let origRow = keptCities[rowIdx]
    for colIdx in 0..<keptCount:
      power[rowIdx][colIdx] = fullAdj[origRow][keptCities[colIdx]]
  var walkCounts: Vector
  var nextCounts: Vector
  for idx in 0..<keptCount:
    walkCounts[idx] = 1'i64
  var remaining = steps
  while true:
    if (remaining and 1) != 0:
      applyMatrix(power, walkCounts, nextCounts, keptCount)
      walkCounts = nextCounts
    remaining = remaining shr 1
    if remaining == 0:
      break
    squareSymmetric(power, nextPower, keptCount)
    power = nextPower
  var total = 0'i64
  for idx in 0..<keptCount:
    total += walkCounts[idx]
    if total >= modValue:
      total -= modValue
  result = total

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  var cityCount = 0
  var roadCount = 0
  var specialCount = 0
  var journeyLength = 0
  if not readNextInt(inputData, scanPos, cityCount):
    return
  discard readNextInt(inputData, scanPos, roadCount)
  discard readNextInt(inputData, scanPos, specialCount)
  discard readNextInt(inputData, scanPos, journeyLength)
  var fullAdj: Matrix
  for edgeIdx in 0..<roadCount:
    var fromCity = 0
    var toCity = 0
    discard readNextInt(inputData, scanPos, fromCity)
    discard readNextInt(inputData, scanPos, toCity)
    dec fromCity
    dec toCity
    fullAdj[fromCity][toCity] = 1'i64
    fullAdj[toCity][fromCity] = 1'i64
  let steps = journeyLength - 1
  let maskLimit = 1 shl specialCount
  var answer = 0'i64
  for forbiddenMask in 0..<maskLimit:
    let subsetWays = countWalksAvoiding(fullAdj, cityCount, specialCount, forbiddenMask, steps)
    var parity = 0
    var bits = forbiddenMask
    while bits > 0:
      parity = parity xor (bits and 1)
      bits = bits shr 1
    if parity == 1:
      answer -= subsetWays
      if answer < 0'i64:
        answer += modValue
    else:
      answer += subsetWays
      if answer >= modValue:
        answer -= modValue
  appendLine(answer)
  flushOutput()

solve()
