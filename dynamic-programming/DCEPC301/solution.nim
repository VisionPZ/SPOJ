{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const lastDigitValue = 57
const moduloValue = 1000000007'i64
const maxStalls = 3000

proc readAllInput(): string =
  var line = ""
  var buffer = ""
  while readLine(stdin, line):
    buffer.add(line)
    buffer.add(' ')
  buffer

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    inc(scanPos)
  var value = 0
  while scanPos < dataLength:
    let code = int(inputData[scanPos])
    if code < firstDigitValue or code > lastDigitValue:
      break
    value = value * 10 + (code - firstDigitValue)
    inc(scanPos)
  value

proc solveCase(
  stallValues: seq[int64],
  stallCount: int,
  lengthSlot: var seq[int],
  queueLengths: var seq[int],
  sortedLengths: var seq[int],
  rowOffsets: var seq[int],
  tableValues: var seq[int64]
): int64 =
  if lengthSlot.len <= stallCount:
    lengthSlot.setLen(stallCount + 1)
  for length in 0 .. stallCount:
    lengthSlot[length] = -1

  queueLengths.setLen(0)
  sortedLengths.setLen(0)
  queueLengths.add(stallCount)
  lengthSlot[stallCount] = 0
  var headIndex = 0
  while headIndex < queueLengths.len:
    let currentLength = queueLengths[headIndex]
    inc(headIndex)
    sortedLengths.add(currentLength)
    if currentLength > 2:
      let firstOffset = currentLength shr 1
      let secondOffset = firstOffset + 1
      let childLengths = [
        firstOffset,
        currentLength - 1 - firstOffset,
        secondOffset,
        currentLength - 1 - secondOffset
      ]
      for childIndex in 0 .. 3:
        let childLength = childLengths[childIndex]
        if childLength > 0 and lengthSlot[childLength] == -1:
          lengthSlot[childLength] = 0
          queueLengths.add(childLength)

  for outerIndex in 1 ..< sortedLengths.len:
    let keyLength = sortedLengths[outerIndex]
    var innerIndex = outerIndex - 1
    while innerIndex >= 0 and sortedLengths[innerIndex] > keyLength:
      sortedLengths[innerIndex + 1] = sortedLengths[innerIndex]
      dec(innerIndex)
    sortedLengths[innerIndex + 1] = keyLength

  let lengthCount = sortedLengths.len
  rowOffsets.setLen(lengthCount)
  var totalCells = 0
  for slotIndex in 0 ..< lengthCount:
    let currentLength = sortedLengths[slotIndex]
    lengthSlot[currentLength] = slotIndex
    rowOffsets[slotIndex] = totalCells
    totalCells = totalCells + (stallCount - currentLength + 1)

  if tableValues.len < totalCells:
    tableValues.setLen(totalCells)

  for slotIndex in 0 ..< lengthCount:
    let currentLength = sortedLengths[slotIndex]
    let rowBase = rowOffsets[slotIndex]
    let maxLeft = stallCount - currentLength
    if currentLength == 1:
      for leftIndex in 0 .. maxLeft:
        tableValues[rowBase + leftIndex] = stallValues[leftIndex]
    elif currentLength == 2:
      for leftIndex in 0 .. maxLeft:
        let leftValue = stallValues[leftIndex]
        let rightValue = stallValues[leftIndex + 1]
        if leftValue >= rightValue:
          tableValues[rowBase + leftIndex] = leftValue
        else:
          tableValues[rowBase + leftIndex] = rightValue
    else:
      let firstOffset = currentLength shr 1
      let secondOffset = firstOffset + 1
      let firstLeftLength = firstOffset
      let firstRightLength = currentLength - 1 - firstOffset
      let secondLeftLength = secondOffset
      let secondRightLength = currentLength - 1 - secondOffset
      let firstLeftBase = rowOffsets[lengthSlot[firstLeftLength]]
      let firstRightBase = if firstRightLength > 0: rowOffsets[lengthSlot[firstRightLength]] else: -1
      let secondLeftBase = rowOffsets[lengthSlot[secondLeftLength]]
      let secondRightBase = if secondRightLength > 0: rowOffsets[lengthSlot[secondRightLength]] else: -1

      for leftIndex in 0 .. maxLeft:
        var firstBest = tableValues[firstLeftBase + leftIndex]
        if firstRightLength > 0:
          let firstRightVal = tableValues[firstRightBase + leftIndex + firstOffset + 1]
          if firstRightVal > firstBest:
            firstBest = firstRightVal
        let firstScore = stallValues[leftIndex + firstOffset] + 2'i64 * firstBest

        var secondBest = tableValues[secondLeftBase + leftIndex]
        if secondRightLength > 0:
          let secondRightVal = tableValues[secondRightBase + leftIndex + secondOffset + 1]
          if secondRightVal > secondBest:
            secondBest = secondRightVal
        let secondScore = stallValues[leftIndex + secondOffset] + 2'i64 * secondBest

        if firstScore >= secondScore:
          tableValues[rowBase + leftIndex] = firstScore
        else:
          tableValues[rowBase + leftIndex] = secondScore

  tableValues[rowOffsets[lengthSlot[stallCount]]] mod moduloValue

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  if inputData.len == 0:
    return
  let caseCount = nextInt(inputData, scanPos)
  var stallValues = newSeq[int64](maxStalls)
  var lengthSlot = newSeq[int](maxStalls + 1)
  var queueLengths = newSeq[int](0)
  var sortedLengths = newSeq[int](0)
  var rowOffsets = newSeq[int](0)
  var tableValues = newSeq[int64](0)
  var outputBuffer = ""

  for caseIndex in 0 ..< caseCount:
    let stallCount = nextInt(inputData, scanPos)
    if stallValues.len < stallCount:
      stallValues.setLen(stallCount)
    for stallIndex in 0 ..< stallCount:
      stallValues[stallIndex] = int64(nextInt(inputData, scanPos))
    let answer = solveCase(
      stallValues,
      stallCount,
      lengthSlot,
      queueLengths,
      sortedLengths,
      rowOffsets,
      tableValues
    )
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

main()
