{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  firstDigitValue = 48
  initialCapacity = 10005
  linkPendant = 1'i32
  linkFalseTwin = 2'i32

proc readAllInput(): string =
  result = newStringOfCap(1 shl 20)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return value

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCases = nextInt(inputData, scanPos)
  var opTypes = newSeq[int32](initialCapacity)
  var helperCities = newSeq[int32](initialCapacity)
  var skipBest = newSeq[int32](initialCapacity)
  var takeBest = newSeq[int32](initialCapacity)
  var outputBuffer = newStringOfCap(flushBlockBytes)

  for caseIdx in 1..testCases:
    let cityCount = nextInt(inputData, scanPos)
    if cityCount >= opTypes.len:
      opTypes.setLen(cityCount + 1)
      helperCities.setLen(cityCount + 1)
      skipBest.setLen(cityCount + 1)
      takeBest.setLen(cityCount + 1)

    skipBest[1] = 0'i32
    takeBest[1] = 1'i32
    for cityIdx in 2..cityCount:
      opTypes[cityIdx] = int32(nextInt(inputData, scanPos))
      helperCities[cityIdx] = int32(nextInt(inputData, scanPos))
      skipBest[cityIdx] = 0'i32
      takeBest[cityIdx] = 1'i32

    for cityIdx in countdown(cityCount, 2):
      let linkType = opTypes[cityIdx]
      let helperIdx = int(helperCities[cityIdx])
      let childSkip = skipBest[cityIdx]
      let childTake = takeBest[cityIdx]
      let helperSkip = skipBest[helperIdx]
      let helperTake = takeBest[helperIdx]
      if linkType == linkPendant:
        let childBest = if childSkip > childTake: childSkip else: childTake
        skipBest[helperIdx] = helperSkip + childBest
        takeBest[helperIdx] = helperTake + childSkip
      elif linkType == linkFalseTwin:
        skipBest[helperIdx] = helperSkip + childSkip
        let childBest = if childSkip > childTake: childSkip else: childTake
        let keepHelper = helperTake + childBest
        let keepChild = helperSkip + childTake
        takeBest[helperIdx] = if keepHelper > keepChild: keepHelper else: keepChild
      else:
        skipBest[helperIdx] = helperSkip + childSkip
        let keepHelper = helperTake + childSkip
        let keepChild = helperSkip + childTake
        takeBest[helperIdx] = if keepHelper > keepChild: keepHelper else: keepChild

    let maxIndependent = if skipBest[1] > takeBest[1]: skipBest[1] else: takeBest[1]
    let bombedCount = cityCount - int(maxIndependent)
    outputBuffer.add($bombedCount)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
