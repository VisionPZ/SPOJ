{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maxCards = 2005
const maxWindow = 12

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextWord(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  result = ""
  while pos < data.len and data[pos] > ' ':
    result.add data[pos]
    pos += 1

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc hasMoreData(data: string, pos: int): bool =
  var scanIndex = pos
  while scanIndex < data.len and data[scanIndex] <= ' ':
    scanIndex += 1
  return scanIndex < data.len

proc cardValue(cardToken: string): int =
  let symbol = cardToken[0]
  if symbol == 'A':
    return 1
  if symbol >= '2' and symbol <= '9':
    return int(symbol) - 48
  return 10

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var windowCards: array[maxWindow, int]

proc simulateRound(): tuple[wins: int, used: int] =
  var playerTotal = windowCards[0] + windowCards[2]
  var dealerTotal = windowCards[1] + windowCards[3]
  var usedCards = 4
  var playerHits = 0
  while playerHits < 3 and playerTotal <= 15:
    playerTotal = playerTotal + windowCards[usedCards]
    usedCards += 1
    playerHits += 1
    if playerTotal > 21:
      result[0] = 0
      result[1] = usedCards
      return
    if playerHits == 3:
      break
  if playerHits == 3:
    result[0] = 1
    result[1] = usedCards
    return
  var dealerHits = 0
  while dealerHits < 3 and dealerTotal <= 15:
    dealerTotal = dealerTotal + windowCards[usedCards]
    usedCards += 1
    dealerHits += 1
    if dealerTotal > 21:
      result[0] = 1
      result[1] = usedCards
      return
    if dealerHits == 3:
      break
  if dealerHits == 3:
    result[0] = 0
    result[1] = usedCards
    return
  if playerTotal > dealerTotal:
    result[0] = 1
  else:
    result[0] = 0
  result[1] = usedCards

var deckSize = 0
var keepLimit = 0
var cardValues: array[maxCards, int]
var roundWins: array[maxCards, int]
var roundUsed: array[maxCards, int]
var rangeWins: seq[int16]
var rangeEnd: seq[int16]

proc buildPrefixRound(startIndex: int) =
  for offsetIndex in 0 .. 9:
    windowCards[offsetIndex] = cardValues[startIndex + offsetIndex]
  for windowIndex in 10 .. maxWindow - 1:
    windowCards[windowIndex] = 0

proc buildRangeTables() =
  let cellCount = deckSize * deckSize
  if rangeWins.len < cellCount:
    rangeWins = newSeq[int16](cellCount)
    rangeEnd = newSeq[int16](cellCount)
  for startIndex in 0 .. deckSize - 1:
    roundUsed[startIndex] = deckSize + 1
    roundWins[startIndex] = 0
  for startIndex in 0 .. deckSize - 10:
    buildPrefixRound(startIndex)
    let roundResult = simulateRound()
    roundWins[startIndex] = roundResult[0]
    roundUsed[startIndex] = roundResult[1]
  for startIndex in 0 .. deckSize - 1:
    var currentIndex = startIndex
    var totalWins = 0
    let rowStart = startIndex * deckSize
    for stopIndex in startIndex .. deckSize - 1:
      while currentIndex <= stopIndex and currentIndex <= deckSize - 10:
        let usedCards = roundUsed[currentIndex]
        if currentIndex + usedCards - 1 > stopIndex:
          break
        totalWins = totalWins + roundWins[currentIndex]
        currentIndex = currentIndex + usedCards
      rangeWins[rowStart + stopIndex] = int16(totalWins)
      rangeEnd[rowStart + stopIndex] = int16(currentIndex)

proc winsInRange(startIndex: int, stopIndex: int): tuple[wins: int, used: int] =
  if startIndex > stopIndex:
    result[0] = 0
    result[1] = startIndex
    return
  let cellIndex = startIndex * deckSize + stopIndex
  result[0] = int(rangeWins[cellIndex])
  result[1] = int(rangeEnd[cellIndex])

proc buildCrossWindow(cutPosition: int, blockStart: int, blockStop: int) =
  for windowIndex in 0 .. maxWindow - 1:
    windowCards[windowIndex] = 0
  let firstLength = blockStop - blockStart + 1
  let secondLength = blockStart
  var taken = 0
  if cutPosition < firstLength:
    var sourceIndex = blockStart + cutPosition
    while sourceIndex <= blockStop and taken < 10:
      windowCards[taken] = cardValues[sourceIndex]
      taken += 1
      sourceIndex += 1
  if taken < 10 and cutPosition < firstLength + secondLength:
    var sourceIndex = cutPosition - firstLength
    if sourceIndex < 0:
      sourceIndex = 0
    while sourceIndex <= blockStart - 1 and taken < 10:
      windowCards[taken] = cardValues[sourceIndex]
      taken += 1
      sourceIndex += 1
  if taken < 10:
    var sourceIndex = cutPosition - firstLength - secondLength
    if sourceIndex < 0:
      sourceIndex = 0
    sourceIndex = blockStop + 1 + sourceIndex
    while sourceIndex <= deckSize - 1 and taken < 10:
      windowCards[taken] = cardValues[sourceIndex]
      taken += 1
      sourceIndex += 1

proc bestWins(): int =
  var bestTotal = 0
  var blockStart = 1
  while blockStart <= deckSize - 2:
    var blockStop = blockStart
    while blockStop <= deckSize - 2:
      let firstLength = blockStop - blockStart + 1
      let secondLength = blockStart
      var cutPosition = 0
      var earnedWins = 0
      while cutPosition + keepLimit <= deckSize:
        var sourceIndex = 0
        var segmentStop = 0
        var segmentCutStop = 0
        var offsetValue = 0
        if cutPosition < firstLength:
          sourceIndex = blockStart + cutPosition
          segmentStop = blockStop
          segmentCutStop = firstLength - 1
          offsetValue = -blockStart
        elif cutPosition < firstLength + secondLength:
          sourceIndex = cutPosition - firstLength
          segmentStop = blockStart - 1
          segmentCutStop = firstLength + secondLength - 1
          offsetValue = firstLength
        else:
          sourceIndex = cutPosition
          segmentStop = deckSize - 1
          segmentCutStop = deckSize - 1
          offsetValue = 0
        var playStop = deckSize - keepLimit - offsetValue
        if playStop > segmentStop:
          playStop = segmentStop
        let rangeResult = winsInRange(sourceIndex, playStop)
        earnedWins = earnedWins + rangeResult[0]
        cutPosition = cutPosition + (rangeResult[1] - sourceIndex)
        if cutPosition + keepLimit > deckSize:
          break
        if rangeResult[1] <= segmentStop:
          var straightIndex = -1
          if cutPosition < firstLength:
            let insideIndex = blockStart + cutPosition
            if blockStop - insideIndex >= 9:
              straightIndex = insideIndex
          elif cutPosition < firstLength + secondLength:
            let insideIndex = cutPosition - firstLength
            if secondLength - insideIndex >= 10:
              straightIndex = insideIndex
          elif deckSize - cutPosition >= 10:
            straightIndex = cutPosition
          if straightIndex >= 0:
            earnedWins = earnedWins + roundWins[straightIndex]
            cutPosition = cutPosition + roundUsed[straightIndex]
          else:
            buildCrossWindow(cutPosition, blockStart, blockStop)
            let crossingResult = simulateRound()
            earnedWins = earnedWins + crossingResult[0]
            cutPosition = cutPosition + crossingResult[1]
        else:
          cutPosition = segmentCutStop + 1
      if earnedWins > bestTotal:
        bestTotal = earnedWins
      blockStop += 1
    blockStart += 1
  return bestTotal

var caseIndex = 0
while hasMoreData(inputData, scanPos):
  deckSize = nextInt(inputData, scanPos)
  keepLimit = nextInt(inputData, scanPos)
  for cardIndex in 0 .. deckSize - 1:
    cardValues[cardIndex] = cardValue(nextWord(inputData, scanPos))
  buildRangeTables()
  caseIndex += 1
  appendOutput("Case " & $caseIndex & ": " & $bestWins())
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
