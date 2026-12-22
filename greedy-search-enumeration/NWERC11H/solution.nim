{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  rankCountTotal = 13
  handSize = 13
  straightTotal = 45
  rankChars = "23456789TJQKA"

var
  straightLeft: array[straightTotal, int]
  straightRight: array[straightTotal, int]
  inputData: string
  lineBuffer: string
  outputBuffer: string
  scanPos: int

proc initStraights() =
  var straightIdx = 0
  for leftRank in 0..(rankCountTotal - 5):
    for rightRank in (leftRank + 4)..(rankCountTotal - 1):
      straightLeft[straightIdx] = leftRank
      straightRight[straightIdx] = rightRank
      straightIdx = straightIdx + 1

proc readAllInput() =
  inputData = ""
  lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add '\n'

proc skipWhitespace() =
  let inputLen = inputData.len
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1

proc nextInt(): int =
  skipWhitespace()
  var value = 0
  let inputLen = inputData.len
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (int(ch) - firstDigitValue)
    scanPos = scanPos + 1
  result = value

proc rankIndexFromChar(rankChar: char): int =
  if rankChar >= '2' and rankChar <= '9':
    return int(rankChar) - firstDigitValue - 2
  if rankChar == 'T':
    return 8
  if rankChar == 'J':
    return 9
  if rankChar == 'Q':
    return 10
  if rankChar == 'K':
    return 11
  return 12

proc nextCard(rankOut: var int, suitOut: var char) =
  skipWhitespace()
  let rankChar = inputData[scanPos]
  let suitChar = inputData[scanPos + 1]
  scanPos = scanPos + 2
  rankOut = rankIndexFromChar(rankChar)
  suitOut = suitChar

proc flushIfFull() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendCard(rankIdx: int, suitsByRank: var array[rankCountTotal, array[4, char]], suitTop: var array[rankCountTotal, int]) =
  let topPos = suitTop[rankIdx] - 1
  suitTop[rankIdx] = topPos
  outputBuffer.add rankChars[rankIdx]
  outputBuffer.add suitsByRank[rankIdx][topPos]

proc appendRankGroup(rankIdx: int, cardCount: int, suitsByRank: var array[rankCountTotal, array[4, char]], suitTop: var array[rankCountTotal, int]) =
  for copyIdx in 0..(cardCount - 1):
    if copyIdx > 0:
      outputBuffer.add ' '
    appendCard(rankIdx, suitsByRank, suitTop)
  outputBuffer.add '\n'

proc appendFullHouse(tripleRank: int, pairRank: int, suitsByRank: var array[rankCountTotal, array[4, char]], suitTop: var array[rankCountTotal, int]) =
  for copyIdx in 0..2:
    if copyIdx > 0:
      outputBuffer.add ' '
    appendCard(tripleRank, suitsByRank, suitTop)
  for copyIdx in 0..1:
    outputBuffer.add ' '
    appendCard(pairRank, suitsByRank, suitTop)
  outputBuffer.add '\n'

proc appendStraight(leftRank: int, rightRank: int, suitsByRank: var array[rankCountTotal, array[4, char]], suitTop: var array[rankCountTotal, int]) =
  for rankIdx in leftRank..rightRank:
    if rankIdx > leftRank:
      outputBuffer.add ' '
    appendCard(rankIdx, suitsByRank, suitTop)
  outputBuffer.add '\n'

proc noStraightCost(counts: array[rankCountTotal, int]): int =
  var singleCount = 0
  var pairCount = 0
  var tripleCount = 0
  var quadCount = 0
  for rankIdx in 0..(rankCountTotal - 1):
    let countValue = counts[rankIdx]
    if countValue == 1:
      singleCount = singleCount + 1
    elif countValue == 2:
      pairCount = pairCount + 1
    elif countValue == 3:
      tripleCount = tripleCount + 1
    elif countValue == 4:
      quadCount = quadCount + 1
  let matchedCount = if pairCount < tripleCount: pairCount else: tripleCount
  let freeTripleCount = tripleCount - matchedCount
  let splitQuadLimit = freeTripleCount div 2
  let splitQuadCount = if quadCount < splitQuadLimit: quadCount else: splitQuadLimit
  result = singleCount + pairCount + tripleCount + quadCount - matchedCount - splitQuadCount

proc canTakeStraight(counts: array[rankCountTotal, int], leftRank: int, rightRank: int): bool =
  for rankIdx in leftRank..rightRank:
    if counts[rankIdx] == 0:
      return false
  return true

proc emitNoStraightGroups(counts: array[rankCountTotal, int], suitsByRank: var array[rankCountTotal, array[4, char]], suitTop: var array[rankCountTotal, int]) =
  var singleRanks: array[rankCountTotal, int]
  var pairRanks: array[rankCountTotal, int]
  var tripleRanks: array[rankCountTotal, int]
  var quadRanks: array[rankCountTotal, int]
  var singleCount = 0
  var pairCount = 0
  var tripleCount = 0
  var quadCount = 0
  for rankIdx in 0..(rankCountTotal - 1):
    let countValue = counts[rankIdx]
    if countValue == 1:
      singleRanks[singleCount] = rankIdx
      singleCount = singleCount + 1
    elif countValue == 2:
      pairRanks[pairCount] = rankIdx
      pairCount = pairCount + 1
    elif countValue == 3:
      tripleRanks[tripleCount] = rankIdx
      tripleCount = tripleCount + 1
    elif countValue == 4:
      quadRanks[quadCount] = rankIdx
      quadCount = quadCount + 1
  let matchedCount = if pairCount < tripleCount: pairCount else: tripleCount
  for matchIdx in 0..(matchedCount - 1):
    appendFullHouse(tripleRanks[matchIdx], pairRanks[matchIdx], suitsByRank, suitTop)
  var nextTripleIdx = matchedCount
  let freeTripleCount = tripleCount - nextTripleIdx
  let splitQuadLimit = freeTripleCount div 2
  let splitQuadCount = if quadCount < splitQuadLimit: quadCount else: splitQuadLimit
  for quadIdx in 0..(splitQuadCount - 1):
    let quadRank = quadRanks[quadIdx]
    appendFullHouse(tripleRanks[nextTripleIdx], quadRank, suitsByRank, suitTop)
    appendFullHouse(tripleRanks[nextTripleIdx + 1], quadRank, suitsByRank, suitTop)
    nextTripleIdx = nextTripleIdx + 2
  for quadIdx in splitQuadCount..(quadCount - 1):
    appendRankGroup(quadRanks[quadIdx], 4, suitsByRank, suitTop)
  for tripleIdx in nextTripleIdx..(tripleCount - 1):
    appendRankGroup(tripleRanks[tripleIdx], 3, suitsByRank, suitTop)
  for pairIdx in matchedCount..(pairCount - 1):
    appendRankGroup(pairRanks[pairIdx], 2, suitsByRank, suitTop)
  for singleIdx in 0..(singleCount - 1):
    appendRankGroup(singleRanks[singleIdx], 1, suitsByRank, suitTop)

proc solveHand() =
  var rankCounts: array[rankCountTotal, int]
  var suitTop: array[rankCountTotal, int]
  var suitsByRank: array[rankCountTotal, array[4, char]]
  for cardIdx in 0..(handSize - 1):
    var rankVal = 0
    var suitVal = ' '
    nextCard(rankVal, suitVal)
    let pos = rankCounts[rankVal]
    suitsByRank[rankVal][pos] = suitVal
    rankCounts[rankVal] = pos + 1
    suitTop[rankVal] = pos + 1
  var workCounts = rankCounts
  var bestCost = noStraightCost(workCounts)
  var bestStraightCount = 0
  var bestLeftOne = 0
  var bestRightOne = 0
  var bestLeftTwo = 0
  var bestRightTwo = 0
  for firstIdx in 0..(straightTotal - 1):
    let leftOne = straightLeft[firstIdx]
    let rightOne = straightRight[firstIdx]
    if canTakeStraight(workCounts, leftOne, rightOne):
      for rankIdx in leftOne..rightOne:
        workCounts[rankIdx] = workCounts[rankIdx] - 1
      let costOne = 1 + noStraightCost(workCounts)
      if costOne < bestCost:
        bestCost = costOne
        bestStraightCount = 1
        bestLeftOne = leftOne
        bestRightOne = rightOne
      if bestCost > 2:
        for secondIdx in firstIdx..(straightTotal - 1):
          let leftTwo = straightLeft[secondIdx]
          let rightTwo = straightRight[secondIdx]
          if canTakeStraight(workCounts, leftTwo, rightTwo):
            for rankIdx in leftTwo..rightTwo:
              workCounts[rankIdx] = workCounts[rankIdx] - 1
            let costTwo = 2 + noStraightCost(workCounts)
            if costTwo < bestCost:
              bestCost = costTwo
              bestStraightCount = 2
              bestLeftOne = leftOne
              bestRightOne = rightOne
              bestLeftTwo = leftTwo
              bestRightTwo = rightTwo
            for rankIdx in leftTwo..rightTwo:
              workCounts[rankIdx] = workCounts[rankIdx] + 1
      for rankIdx in leftOne..rightOne:
        workCounts[rankIdx] = workCounts[rankIdx] + 1
  outputBuffer.add $bestCost
  outputBuffer.add '\n'
  var remainCounts = rankCounts
  if bestStraightCount >= 1:
    appendStraight(bestLeftOne, bestRightOne, suitsByRank, suitTop)
    for rankIdx in bestLeftOne..bestRightOne:
      remainCounts[rankIdx] = remainCounts[rankIdx] - 1
  if bestStraightCount == 2:
    appendStraight(bestLeftTwo, bestRightTwo, suitsByRank, suitTop)
    for rankIdx in bestLeftTwo..bestRightTwo:
      remainCounts[rankIdx] = remainCounts[rankIdx] - 1
  emitNoStraightGroups(remainCounts, suitsByRank, suitTop)
  flushIfFull()

proc main() =
  initStraights()
  readAllInput()
  outputBuffer = newStringOfCap(flushBlockBytes)
  scanPos = 0
  let caseCount = nextInt()
  for caseIdx in 0..(caseCount - 1):
    solveHand()
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
