{.push checks: off.}
{.passC: "-O3".}

const
  maxSide = 4005
  chunkBase = maxSide div 2

var
  inputData = ""
  currentArray: array[maxSide, int]
  nextArray: array[maxSide, int]
  recordHigh: array[maxSide, int]
  chunkLow: array[maxSide, int]
  chunkHigh: array[maxSide, int]
  chunkReversed: array[maxSide, int]
  orderIndex: array[maxSide, int]
  peelOrder: array[maxSide, int]
  loop2Prefix: array[maxSide, int64]

proc nextInt(data: string, scanPos: var int): int =
  while scanPos < data.len and (data[scanPos] < '0' or data[scanPos] > '9') and data[scanPos] != '-':
    inc scanPos
  var sign = 1
  if scanPos < data.len and data[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < data.len and data[scanPos] >= '0' and data[scanPos] <= '9':
    value = value * 10 + (int(data[scanPos]) - 48)
    inc scanPos
  result = sign * value

proc main() =
  var line: string
  while stdin.readLine(line):
    inputData.add line
    inputData.add '\n'
  var scanPos = 0
  let elementCount = nextInt(inputData, scanPos)
  for index in 0..<elementCount:
    currentArray[index] = nextInt(inputData, scanPos)

  loop2Prefix[0] = 0'i64
  loop2Prefix[1] = 0'i64
  for suffixLength in 2..elementCount:
    loop2Prefix[suffixLength] = loop2Prefix[suffixLength - 1] + int64((suffixLength - 1) div 2)

  var totalSwaps = 0'i64
  for leftIndex in 0..<elementCount:
    var runningMin = currentArray[leftIndex]
    var recordCount = 0
    for rightIndex in (leftIndex + 1)..<elementCount:
      if runningMin > currentArray[rightIndex]:
        recordHigh[recordCount] = rightIndex
        inc recordCount
        runningMin = currentArray[rightIndex]

    for recordIndex in 0..<recordCount:
      totalSwaps += int64((recordHigh[recordIndex] - leftIndex + 1) div 2)

    var frontPointer = chunkBase
    var backPointer = chunkBase
    chunkLow[chunkBase] = leftIndex
    chunkHigh[chunkBase] = leftIndex
    chunkReversed[chunkBase] = 0
    var flip = false
    for recordIndex in 1..recordCount:
      flip = not flip
      var lowIndex = leftIndex + 1
      if recordIndex >= 2:
        lowIndex = recordHigh[recordIndex - 2] + 1
      let highIndex = recordHigh[recordIndex - 1]
      if not flip:
        inc backPointer
        chunkLow[backPointer] = lowIndex
        chunkHigh[backPointer] = highIndex
        chunkReversed[backPointer] = 0
      else:
        dec frontPointer
        chunkLow[frontPointer] = lowIndex
        chunkHigh[frontPointer] = highIndex
        chunkReversed[frontPointer] = 1
    flip = not flip

    var orderCount = 0
    if not flip:
      for chunkIndex in frontPointer..backPointer:
        if (chunkReversed[chunkIndex] xor (if flip: 1 else: 0)) == 1:
          for valueIndex in countdown(chunkHigh[chunkIndex], chunkLow[chunkIndex]):
            orderIndex[orderCount] = valueIndex
            inc orderCount
        else:
          for valueIndex in chunkLow[chunkIndex]..chunkHigh[chunkIndex]:
            orderIndex[orderCount] = valueIndex
            inc orderCount
    else:
      for chunkIndex in countdown(backPointer, frontPointer):
        if (chunkReversed[chunkIndex] xor (if flip: 1 else: 0)) == 1:
          for valueIndex in countdown(chunkHigh[chunkIndex], chunkLow[chunkIndex]):
            orderIndex[orderCount] = valueIndex
            inc orderCount
        else:
          for valueIndex in chunkLow[chunkIndex]..chunkHigh[chunkIndex]:
            orderIndex[orderCount] = valueIndex
            inc orderCount

    for arrayIndex in 0..<elementCount:
      nextArray[arrayIndex] = currentArray[arrayIndex]
    var placeIndex = leftIndex
    for orderPosition in 0..<orderCount:
      nextArray[placeIndex] = currentArray[orderIndex[orderPosition]]
      inc placeIndex

    let suffixLength = elementCount - 1 - leftIndex
    totalSwaps += loop2Prefix[suffixLength]
    if suffixLength >= 2:
      var lowIndex = 0
      var highIndex = suffixLength - 1
      var position = suffixLength - 1
      var takeHigh = true
      while position >= 2:
        if takeHigh:
          peelOrder[position] = highIndex
          dec highIndex
        else:
          peelOrder[position] = lowIndex
          inc lowIndex
        takeHigh = not takeHigh
        dec position
      if ((suffixLength - 2) mod 2) == 1:
        peelOrder[0] = highIndex
        peelOrder[1] = lowIndex
      else:
        peelOrder[0] = lowIndex
        peelOrder[1] = highIndex
      for offset in 0..<suffixLength:
        orderIndex[offset] = nextArray[leftIndex + 1 + offset]
      for offset in 0..<suffixLength:
        nextArray[leftIndex + 1 + offset] = orderIndex[peelOrder[offset]]

    for arrayIndex in 0..<elementCount:
      currentArray[arrayIndex] = nextArray[arrayIndex]

  var outputBuffer = ""
  outputBuffer.add $totalSwaps
  outputBuffer.add '\n'
  stdout.write outputBuffer

main()
