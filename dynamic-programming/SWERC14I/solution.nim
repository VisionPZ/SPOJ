{.push checks: off.}
{.passC: "-O3".}

const maxRingSize = 200
const strideSize = maxRingSize + 1
const tableSize = maxRingSize * strideSize
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

var minFromStart: array[tableSize, int64]
var maxFromStart: array[tableSize, int64]
var minFromEnd: array[tableSize, int64]
var maxFromEnd: array[tableSize, int64]
var numbers: array[maxRingSize, int64]
var symbols: array[maxRingSize * 2, char]

proc readAllInput(): string =
  result = newStringOfCap(readChunkBytes)
  var chunk: array[readChunkBytes, char]
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc(scanPos)
  var isNegative = false
  if scanPos < dataLen and inputData[scanPos] == '-':
    isNegative = true
    inc(scanPos)
  elif scanPos < dataLen and inputData[scanPos] == '+':
    inc(scanPos)
  var value = 0
  while scanPos < dataLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc(scanPos)
  if isNegative:
    result = -value
  else:
    result = value

proc nextOp(inputData: string, scanPos: var int): char =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc(scanPos)
  result = inputData[scanPos]
  inc(scanPos)

proc magnitude(val: int64): uint64 =
  if val < 0'i64:
    result = 0'u64 - cast[uint64](val)
  else:
    result = cast[uint64](val)

proc solveRing(ringSize: int) =
  for startIdx in 0 ..< ringSize:
    let baseIdx = startIdx * strideSize + 1
    let val = numbers[startIdx]
    minFromStart[baseIdx] = val
    maxFromStart[baseIdx] = val
    minFromEnd[baseIdx] = val
    maxFromEnd[baseIdx] = val

  for segLen in 2 .. ringSize:
    for startIdx in 0 ..< ringSize:
      var endIdx = startIdx + segLen - 1
      if endIdx >= ringSize:
        endIdx = endIdx - ringSize
      let leftRow = startIdx * strideSize
      let rightRow = endIdx * strideSize
      var bestMin = high(int64)
      var bestMax = low(int64)
      for leftLen in 1 ..< segLen:
        let rightLen = segLen - leftLen
        let leftMin = minFromStart[leftRow + leftLen]
        let leftMax = maxFromStart[leftRow + leftLen]
        let rightMin = minFromEnd[rightRow + rightLen]
        let rightMax = maxFromEnd[rightRow + rightLen]
        let sym = symbols[startIdx + leftLen - 1]
        case sym
        of '+':
          let addMin = leftMin + rightMin
          let addMax = leftMax + rightMax
          if addMin < bestMin: bestMin = addMin
          if addMax > bestMax: bestMax = addMax
        of '-':
          let subMin = leftMin - rightMax
          let subMax = leftMax - rightMin
          if subMin < bestMin: bestMin = subMin
          if subMax > bestMax: bestMax = subMax
        of '*':
          let prodMinMin = leftMin * rightMin
          let prodMinMax = leftMin * rightMax
          let prodMaxMin = leftMax * rightMin
          let prodMaxMax = leftMax * rightMax
          if prodMinMin < bestMin: bestMin = prodMinMin
          if prodMinMax < bestMin: bestMin = prodMinMax
          if prodMaxMin < bestMin: bestMin = prodMaxMin
          if prodMaxMax < bestMin: bestMin = prodMaxMax
          if prodMinMin > bestMax: bestMax = prodMinMin
          if prodMinMax > bestMax: bestMax = prodMinMax
          if prodMaxMin > bestMax: bestMax = prodMaxMin
          if prodMaxMax > bestMax: bestMax = prodMaxMax
        else:
          let addMin = leftMin + rightMin
          let addMax = leftMax + rightMax
          let subMin = leftMin - rightMax
          let subMax = leftMax - rightMin
          let prodMinMin = leftMin * rightMin
          let prodMinMax = leftMin * rightMax
          let prodMaxMin = leftMax * rightMin
          let prodMaxMax = leftMax * rightMax
          if addMin < bestMin: bestMin = addMin
          if subMin < bestMin: bestMin = subMin
          if prodMinMin < bestMin: bestMin = prodMinMin
          if prodMinMax < bestMin: bestMin = prodMinMax
          if prodMaxMin < bestMin: bestMin = prodMaxMin
          if prodMaxMax < bestMin: bestMin = prodMaxMax
          if addMax > bestMax: bestMax = addMax
          if subMax > bestMax: bestMax = subMax
          if prodMinMin > bestMax: bestMax = prodMinMin
          if prodMinMax > bestMax: bestMax = prodMinMax
          if prodMaxMin > bestMax: bestMax = prodMaxMin
          if prodMaxMax > bestMax: bestMax = prodMaxMax
      let leftTarget = leftRow + segLen
      let rightTarget = rightRow + segLen
      minFromStart[leftTarget] = bestMin
      maxFromStart[leftTarget] = bestMax
      minFromEnd[rightTarget] = bestMin
      maxFromEnd[rightTarget] = bestMax

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let ringSize = nextInt(inputData, scanPos)
  for ringIdx in 0 ..< ringSize:
    numbers[ringIdx] = int64(nextInt(inputData, scanPos))
    let sym = nextOp(inputData, scanPos)
    symbols[ringIdx] = sym
    symbols[ringIdx + ringSize] = sym

  solveRing(ringSize)

  var outputBuffer = newStringOfCap(flushBlockBytes)
  for startIdx in 0 ..< ringSize:
    let finalIdx = startIdx * strideSize + ringSize
    outputBuffer.add($magnitude(minFromStart[finalIdx]))
    outputBuffer.add($magnitude(maxFromStart[finalIdx]))
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  outputBuffer.add('\n')
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
