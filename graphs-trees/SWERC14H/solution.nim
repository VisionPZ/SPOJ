{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const lastDigitValue = 57
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const infinityCost = 1'i64 shl 60
const infinityFee = 1'i64 shl 60
const evenMask = not 1'i64

proc readAllInput(): string =
  result = ""
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], readChunkBytes)
    if bytesRead == 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + bytesRead)
    copyMem(addr result[oldLen], addr readChunk[0], bytesRead)

proc nextInt(inputData: string, scanPos: var int): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    inc scanPos
  var value = 0'i64
  while scanPos < dataLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10'i64 + int64(digit)
    inc scanPos
  result = value

proc flushBuffer(outputBuffer: var string, force: bool) =
  if outputBuffer.len >= flushBlockBytes or (force and outputBuffer.len > 0):
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let bankCount = int(nextInt(inputData, scanPos))
  let edgeCount = int(nextInt(inputData, scanPos))
  let startBank = int(nextInt(inputData, scanPos))
  let destBank = int(nextInt(inputData, scanPos))

  var rawFrom = newSeq[int](edgeCount)
  var rawTo = newSeq[int](edgeCount)
  var rawDoubleCost = newSeq[int64](edgeCount)
  for edgeIdx in 0 ..< edgeCount:
    let firstBank = int(nextInt(inputData, scanPos))
    let secondBank = int(nextInt(inputData, scanPos))
    let transferFee = nextInt(inputData, scanPos)
    rawFrom[edgeIdx] = firstBank
    rawTo[edgeIdx] = secondBank
    rawDoubleCost[edgeIdx] = transferFee shl 1

  let swercCount = int(nextInt(inputData, scanPos))
  var isSwerc = newSeq[bool](bankCount + 1)
  for itemIdx in 0 ..< swercCount:
    let bankId = int(nextInt(inputData, scanPos))
    isSwerc[bankId] = true

  var bothSwercFrom = newSeq[int](0)
  var bothSwercTo = newSeq[int](0)
  var bothSwercCost = newSeq[int64](0)
  var crossSwercNode = newSeq[int](0)
  var crossCompNode = newSeq[int](0)
  var crossCost = newSeq[int64](0)
  var bothCompFrom = newSeq[int](0)
  var bothCompTo = newSeq[int](0)
  var bothCompCost = newSeq[int64](0)

  for edgeIdx in 0 ..< edgeCount:
    let firstBank = rawFrom[edgeIdx]
    let secondBank = rawTo[edgeIdx]
    let doubleCost = rawDoubleCost[edgeIdx]
    let firstSwerc = isSwerc[firstBank]
    let secondSwerc = isSwerc[secondBank]
    if firstSwerc and secondSwerc:
      bothSwercFrom.add(firstBank)
      bothSwercTo.add(secondBank)
      bothSwercCost.add(doubleCost)
    elif firstSwerc:
      crossSwercNode.add(firstBank)
      crossCompNode.add(secondBank)
      crossCost.add(doubleCost)
    elif secondSwerc:
      crossSwercNode.add(secondBank)
      crossCompNode.add(firstBank)
      crossCost.add(doubleCost)
    else:
      bothCompFrom.add(firstBank)
      bothCompTo.add(secondBank)
      bothCompCost.add(doubleCost)

  var curDist = newSeq[int64](bankCount + 1)
  var nextDist = newSeq[int64](bankCount + 1)
  var bestSoFar = newSeq[int64](bankCount + 1)
  for bankId in 0 .. bankCount:
    curDist[bankId] = infinityCost
    nextDist[bankId] = infinityCost
    bestSoFar[bankId] = infinityCost
  curDist[startBank] = 1'i64
  bestSoFar[startBank] = 1'i64

  var swercEdgesList = newSeq[int64](0)
  var swercCostsList = newSeq[int64](0)
  var compEdgesList = newSeq[int64](0)
  var compCostsList = newSeq[int64](0)

  let bothSwercLen = bothSwercFrom.len
  let crossLen = crossSwercNode.len
  let bothCompLen = bothCompFrom.len

  for steps in 1 ..< bankCount:
    for bankId in 1 .. bankCount:
      nextDist[bankId] = infinityCost

    for edgeIdx in 0 ..< bothSwercLen:
      let firstBank = bothSwercFrom[edgeIdx]
      let secondBank = bothSwercTo[edgeIdx]
      let doubleCost = bothSwercCost[edgeIdx]
      let candToSecond = curDist[firstBank] + doubleCost
      if candToSecond < nextDist[secondBank]:
        nextDist[secondBank] = candToSecond
      let candToFirst = curDist[secondBank] + doubleCost
      if candToFirst < nextDist[firstBank]:
        nextDist[firstBank] = candToFirst

    for edgeIdx in 0 ..< crossLen:
      let swercNode = crossSwercNode[edgeIdx]
      let compNode = crossCompNode[edgeIdx]
      let doubleCost = crossCost[edgeIdx]
      let candToComp = (curDist[swercNode] and evenMask) + doubleCost
      if candToComp < nextDist[compNode]:
        nextDist[compNode] = candToComp
      let candToSwerc = curDist[compNode] + doubleCost
      if candToSwerc < nextDist[swercNode]:
        nextDist[swercNode] = candToSwerc

    for edgeIdx in 0 ..< bothCompLen:
      let firstBank = bothCompFrom[edgeIdx]
      let secondBank = bothCompTo[edgeIdx]
      let doubleCost = bothCompCost[edgeIdx]
      let candToSecond = curDist[firstBank] + doubleCost
      if candToSecond < nextDist[secondBank]:
        nextDist[secondBank] = candToSecond
      let candToFirst = curDist[secondBank] + doubleCost
      if candToFirst < nextDist[firstBank]:
        nextDist[firstBank] = candToFirst

    var anyUpdated = false
    for bankId in 1 .. bankCount:
      let cand = nextDist[bankId]
      if cand < bestSoFar[bankId]:
        bestSoFar[bankId] = cand
        anyUpdated = true
      else:
        nextDist[bankId] = infinityCost

    let destState = nextDist[destBank]
    if destState < infinityCost:
      if (destState and 1'i64) == 1'i64:
        swercEdgesList.add(int64(steps))
        swercCostsList.add(destState shr 1)
      else:
        compEdgesList.add(int64(steps))
        compCostsList.add(destState shr 1)

    swap(curDist, nextDist)
    if not anyUpdated:
      break

  var outputBuffer = ""
  if swercEdgesList.len == 0:
    outputBuffer.add("Impossible\n")
  elif compEdgesList.len == 0:
    outputBuffer.add("Infinity\n")
  else:
    var isInfinite = false
    var bestFee = 0'i64
    for swercIdx in 0 ..< swercEdgesList.len:
      let swercSteps = swercEdgesList[swercIdx]
      let swercCost = swercCostsList[swercIdx]
      var lowFee = 1'i64
      var highFee = infinityFee
      for compIdx in 0 ..< compEdgesList.len:
        let compSteps = compEdgesList[compIdx]
        let compCost = compCostsList[compIdx]
        if compSteps > swercSteps:
          if swercCost > compCost:
            let minNeeded = ((swercCost - compCost) div (compSteps - swercSteps)) + 1'i64
            if minNeeded > lowFee:
              lowFee = minNeeded
        elif compSteps < swercSteps:
          if compCost <= swercCost:
            highFee = 0'i64
            break
          let maxAllowed = (compCost - swercCost - 1'i64) div (swercSteps - compSteps)
          if maxAllowed < highFee:
            highFee = maxAllowed
        else:
          if compCost <= swercCost:
            highFee = 0'i64
            break
      if lowFee <= highFee:
        if highFee == infinityFee:
          isInfinite = true
          break
        if highFee > bestFee:
          bestFee = highFee
    if isInfinite:
      outputBuffer.add("Infinity\n")
    elif bestFee > 0'i64:
      outputBuffer.add($bestFee)
      outputBuffer.add('\n')
    else:
      outputBuffer.add("Impossible\n")

  flushBuffer(outputBuffer, true)

main()
