{.push checks: off.}
{.passC: "-O3".}

const
  MaxDim = 82
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  ZeroCharCode = 48

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 128)

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - ZeroCharCode)
    inc scanPos
  value = acc
  return true

proc checkInitialFeasible(teamCount, problemCount: int;
                          teamNeed, probNeed: array[MaxDim, int];
                          rowFreq: var array[MaxDim, int]): bool =
  var teamSum = 0
  var probSum = 0
  for val in 0..problemCount:
    rowFreq[val] = 0
  var colFreq: array[MaxDim, int]
  for teamIdx in 0..<teamCount:
    let need = teamNeed[teamIdx]
    if need < 0 or need > problemCount:
      return false
    teamSum += need
    inc rowFreq[need]
  for probIdx in 0..<problemCount:
    let need = probNeed[probIdx]
    if need < 0 or need > teamCount:
      return false
    probSum += need
    inc colFreq[need]
  if teamSum != probSum:
    return false
  var rowPrefix = 0
  var geCols = problemCount
  var colCap = 0
  var rowRank = 0
  for val in countdown(problemCount, 0):
    var cnt = rowFreq[val]
    while cnt > 0:
      inc rowRank
      rowPrefix += val
      geCols -= colFreq[rowRank - 1]
      colCap += geCols
      if rowPrefix > colCap:
        return false
      dec cnt
  return true

proc canPlaceZero(remTeamNeed, remRows, curColNeed, problemCount: int;
                  beforeFreq, afterFreq, rowPrefix: array[MaxDim, int]): bool =
  if afterFreq[remRows + 1] > remTeamNeed:
    return false
  var modFreq: array[MaxDim, int]
  var remLeft = remTeamNeed
  var carryDown = 0
  for val in countdown(remRows + 1, 1):
    let avail = afterFreq[val]
    var take = avail
    if take > remLeft:
      take = remLeft
    remLeft -= take
    modFreq[val] = beforeFreq[val] + (avail - take) + carryDown
    carryDown = take
  if remLeft > 0:
    return false
  modFreq[0] = beforeFreq[0] + afterFreq[0] + carryDown
  inc modFreq[curColNeed]
  var geCols = problemCount
  var colCap = 0
  for rowRank in 1..remRows:
    geCols -= modFreq[rowRank - 1]
    colCap += geCols
    if rowPrefix[rowRank] > colCap:
      return false
  return true

proc solveCase(teamCount, problemCount: int;
               teamNeed: array[MaxDim, int];
               probNeed: var array[MaxDim, int];
               rowFreq: var array[MaxDim, int]) =
  var rowPrefix: array[MaxDim, int]
  var beforeFreq: array[MaxDim, int]
  var afterFreq: array[MaxDim, int]
  for rowIdx in 0..<teamCount:
    let remRows = teamCount - 1 - rowIdx
    var remTeamNeed = teamNeed[rowIdx]
    dec rowFreq[remTeamNeed]
    if remRows == 0:
      for colIdx in 0..<problemCount:
        if probNeed[colIdx] > 0:
          outputBuffer.add('Y')
        else:
          outputBuffer.add('N')
      outputBuffer.add('\n')
    else:
      var prefixIdx = 0
      var runningSum = 0
      rowPrefix[0] = 0
      for val in countdown(problemCount, 0):
        var cnt = rowFreq[val]
        while cnt > 0 and prefixIdx < remRows:
          inc prefixIdx
          runningSum += val
          rowPrefix[prefixIdx] = runningSum
          dec cnt
      for val in 0..(remRows + 1):
        beforeFreq[val] = 0
        afterFreq[val] = 0
      for colIdx in 0..<problemCount:
        inc afterFreq[probNeed[colIdx]]
      for colIdx in 0..<problemCount:
        let curColNeed = probNeed[colIdx]
        let remColsAfter = problemCount - 1 - colIdx
        dec afterFreq[curColNeed]
        var placeZero = false
        if remTeamNeed == 0:
          placeZero = true
        elif remTeamNeed > remColsAfter:
          placeZero = false
        elif curColNeed == 0:
          placeZero = true
        elif curColNeed == remRows + 1:
          placeZero = false
        else:
          placeZero = canPlaceZero(remTeamNeed, remRows, curColNeed,
                                   problemCount, beforeFreq, afterFreq, rowPrefix)
        if placeZero:
          outputBuffer.add('N')
          inc beforeFreq[curColNeed]
        else:
          outputBuffer.add('Y')
          dec remTeamNeed
          dec probNeed[colIdx]
          inc beforeFreq[curColNeed - 1]
      outputBuffer.add('\n')
    if outputBuffer.len >= FlushBlockBytes:
      flushOutput()

proc main() =
  inputData = readAllStdin()
  var firstCase = true
  while true:
    var teamCount = 0
    var problemCount = 0
    if not readNextInt(teamCount):
      break
    if not readNextInt(problemCount):
      break
    if teamCount == 0 and problemCount == 0:
      break
    var teamNeed: array[MaxDim, int]
    var probNeed: array[MaxDim, int]
    for teamIdx in 0..<teamCount:
      discard readNextInt(teamNeed[teamIdx])
    for probIdx in 0..<problemCount:
      discard readNextInt(probNeed[probIdx])
    if not firstCase:
      outputBuffer.add('\n')
    firstCase = false
    var rowFreq: array[MaxDim, int]
    if checkInitialFeasible(teamCount, problemCount, teamNeed, probNeed, rowFreq):
      solveCase(teamCount, problemCount, teamNeed, probNeed, rowFreq)
    else:
      outputBuffer.add("Impossible\n")
      if outputBuffer.len >= FlushBlockBytes:
        flushOutput()
  flushOutput()

main()
