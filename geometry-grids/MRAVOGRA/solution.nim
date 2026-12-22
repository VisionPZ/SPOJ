{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const maxUmbrellas = 10

proc readAllStdin(): string =
  var inputData = newStringOfCap(1 shl 16)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add ' '
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc solve() =
  let inputData = readAllStdin()
  var scanPos = 0
  let rowCount = nextInt(inputData, scanPos)
  let colCount = nextInt(inputData, scanPos)
  let umbrellaCount = nextInt(inputData, scanPos)

  var umbrellaRows: array[maxUmbrellas, int]
  var umbrellaCols: array[maxUmbrellas, int]
  for idx in 0 ..< umbrellaCount:
    umbrellaRows[idx] = nextInt(inputData, scanPos)
    umbrellaCols[idx] = nextInt(inputData, scanPos)

  var outputBuffer = newStringOfCap(flushBlockBytes)
  if umbrellaCount <= 1 or rowCount <= 0 or colCount <= 0:
    outputBuffer.add "0\n"
    stdout.write outputBuffer
    return

  for sortIndex in 1 ..< umbrellaCount:
    let currentCol = umbrellaCols[sortIndex]
    let currentRow = umbrellaRows[sortIndex]
    var insertIndex = sortIndex - 1
    while insertIndex >= 0 and umbrellaCols[insertIndex] > currentCol:
      umbrellaCols[insertIndex + 1] = umbrellaCols[insertIndex]
      umbrellaRows[insertIndex + 1] = umbrellaRows[insertIndex]
      dec insertIndex
    umbrellaCols[insertIndex + 1] = currentCol
    umbrellaRows[insertIndex + 1] = currentRow

  var groupCols: array[maxUmbrellas, int]
  var groupStart: array[maxUmbrellas, int]
  var groupEnd: array[maxUmbrellas, int]
  var groupCount = 0
  var startIndex = 0
  while startIndex < umbrellaCount:
    var endIndex = startIndex + 1
    while endIndex < umbrellaCount and umbrellaCols[endIndex] == umbrellaCols[startIndex]:
      inc endIndex
    groupCols[groupCount] = umbrellaCols[startIndex]
    groupStart[groupCount] = startIndex
    groupEnd[groupCount] = endIndex
    inc groupCount
    startIndex = endIndex

  var groupBestDist: array[maxUmbrellas, int]
  var groupBestCount: array[maxUmbrellas, int]
  var prefixMin: array[maxUmbrellas, int]
  var prefixCount: array[maxUmbrellas, int]
  var suffixMin: array[maxUmbrellas, int]
  var suffixCount: array[maxUmbrellas, int]

  var wetCount: int64 = 0
  for rowNumber in 1 .. rowCount:
    for groupIndex in 0 ..< groupCount:
      var minRowDist = high(int)
      var minRowCount = 0
      for itemIndex in groupStart[groupIndex] ..< groupEnd[groupIndex]:
        var rowDiff = rowNumber - umbrellaRows[itemIndex]
        if rowDiff < 0:
          rowDiff = -rowDiff
        if rowDiff < minRowDist:
          minRowDist = rowDiff
          minRowCount = 1
        elif rowDiff == minRowDist:
          inc minRowCount
      groupBestDist[groupIndex] = minRowDist
      groupBestCount[groupIndex] = minRowCount

    prefixMin[0] = groupBestDist[0] - groupCols[0]
    prefixCount[0] = groupBestCount[0]
    for groupIndex in 1 ..< groupCount:
      let leftKey = groupBestDist[groupIndex] - groupCols[groupIndex]
      if leftKey < prefixMin[groupIndex - 1]:
        prefixMin[groupIndex] = leftKey
        prefixCount[groupIndex] = groupBestCount[groupIndex]
      elif leftKey == prefixMin[groupIndex - 1]:
        prefixMin[groupIndex] = leftKey
        prefixCount[groupIndex] = prefixCount[groupIndex - 1] + groupBestCount[groupIndex]
      else:
        prefixMin[groupIndex] = prefixMin[groupIndex - 1]
        prefixCount[groupIndex] = prefixCount[groupIndex - 1]

    let lastGroup = groupCount - 1
    suffixMin[lastGroup] = groupBestDist[lastGroup] + groupCols[lastGroup]
    suffixCount[lastGroup] = groupBestCount[lastGroup]
    for groupIndex in countdown(lastGroup - 1, 0):
      let rightKey = groupBestDist[groupIndex] + groupCols[groupIndex]
      if rightKey < suffixMin[groupIndex + 1]:
        suffixMin[groupIndex] = rightKey
        suffixCount[groupIndex] = groupBestCount[groupIndex]
      elif rightKey == suffixMin[groupIndex + 1]:
        suffixMin[groupIndex] = rightKey
        suffixCount[groupIndex] = suffixCount[groupIndex + 1] + groupBestCount[groupIndex]
      else:
        suffixMin[groupIndex] = suffixMin[groupIndex + 1]
        suffixCount[groupIndex] = suffixCount[groupIndex + 1]

    if groupCols[0] > 1 and suffixCount[0] >= 2:
      wetCount = wetCount + int64(groupCols[0] - 1)
    if groupCols[lastGroup] < colCount and prefixCount[lastGroup] >= 2:
      wetCount = wetCount + int64(colCount - groupCols[lastGroup])

    for groupIndex in 0 .. lastGroup:
      let colPos = groupCols[groupIndex]
      let leftDist = prefixMin[groupIndex] + colPos
      let leftWinners = prefixCount[groupIndex]
      if groupIndex == lastGroup:
        if leftWinners >= 2:
          inc wetCount
      else:
        let rightDist = suffixMin[groupIndex + 1] - colPos
        let rightWinners = suffixCount[groupIndex + 1]
        if leftDist < rightDist:
          if leftWinners >= 2:
            inc wetCount
        elif rightDist < leftDist:
          if rightWinners >= 2:
            inc wetCount
        else:
          inc wetCount

    for groupIndex in 0 ..< lastGroup:
      let gapStart = groupCols[groupIndex] + 1
      let gapEnd = groupCols[groupIndex + 1] - 1
      if gapStart <= gapEnd:
        let leftWinners = prefixCount[groupIndex]
        let rightWinners = suffixCount[groupIndex + 1]
        let keyDiff = suffixMin[groupIndex + 1] - prefixMin[groupIndex]
        if keyDiff <= 0:
          if rightWinners >= 2:
            wetCount = wetCount + int64(gapEnd - gapStart + 1)
        else:
          let leftLimit = (keyDiff - 1) div 2
          let rightStart = (keyDiff div 2) + 1
          if leftWinners >= 2:
            let leftEnd = if gapEnd < leftLimit: gapEnd else: leftLimit
            if leftEnd >= gapStart:
              wetCount = wetCount + int64(leftEnd - gapStart + 1)
          if rightWinners >= 2:
            let rightBegin = if gapStart > rightStart: gapStart else: rightStart
            if gapEnd >= rightBegin:
              wetCount = wetCount + int64(gapEnd - rightBegin + 1)
          if (keyDiff and 1) == 0:
            let tieCol = keyDiff div 2
            if tieCol >= gapStart and tieCol <= gapEnd:
              inc wetCount

  outputBuffer.add $wetCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

solve()
