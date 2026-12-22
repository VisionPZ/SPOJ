{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxPointPercent = 99
  setGamesToWin = 6
  pairCount = 5
  scaleInt = 10000
  scaleFactor = 10000.0
  halfRound = 0.5
  binomialFive: array[6, float64] = [1.0, 5.0, 10.0, 10.0, 5.0, 1.0]

proc gameWinProbability(pointProb: float64): float64 =
  let lossProb = 1.0 - pointProb
  let winSquare = pointProb * pointProb
  let lossSquare = lossProb * lossProb
  let winCube = winSquare * pointProb
  let winFourth = winSquare * winSquare
  let lossCube = lossSquare * lossProb
  let beforeDeuce = winFourth * (1.0 + 4.0 * lossProb + 10.0 * lossSquare)
  let reachDeuce = 20.0 * winCube * lossCube
  let deuceWinProb = winSquare / (winSquare + lossSquare)
  return beforeDeuce + reachDeuce * deuceWinProb

proc setWinProbability(
    serveGameProb: float64,
    serveGameLoss: float64,
    receiveGameProb: float64,
    receiveGameLoss: float64
): float64 =
  var servePowers: array[6, float64]
  var serveLossPowers: array[6, float64]
  var receivePowers: array[6, float64]
  var receiveLossPowers: array[6, float64]
  servePowers[0] = 1.0
  serveLossPowers[0] = 1.0
  receivePowers[0] = 1.0
  receiveLossPowers[0] = 1.0
  for winCount in 1 .. pairCount:
    servePowers[winCount] = servePowers[winCount - 1] * serveGameProb
    serveLossPowers[winCount] = serveLossPowers[winCount - 1] * serveGameLoss
    receivePowers[winCount] = receivePowers[winCount - 1] * receiveGameProb
    receiveLossPowers[winCount] = receiveLossPowers[winCount - 1] * receiveGameLoss
  var winBeforeDeuce = 0.0
  var reachDeuce = 0.0
  for serveWins in 0 .. pairCount:
    let serveTerm =
      binomialFive[serveWins] *
      servePowers[serveWins] *
      serveLossPowers[pairCount - serveWins]
    for receiveWins in 0 .. pairCount:
      let receiveTerm =
        binomialFive[receiveWins] *
        receivePowers[receiveWins] *
        receiveLossPowers[pairCount - receiveWins]
      let totalWins = serveWins + receiveWins
      if totalWins >= setGamesToWin:
        winBeforeDeuce += serveTerm * receiveTerm
      elif totalWins == setGamesToWin - 1:
        reachDeuce += serveTerm * receiveTerm
  let winBoth = serveGameProb * receiveGameProb
  let loseBoth = serveGameLoss * receiveGameLoss
  let deuceSetProb = winBoth / (winBoth + loseBoth)
  return winBeforeDeuce + reachDeuce * deuceSetProb

proc matchWinProbability(setProb: float64): float64 =
  let setCube = setProb * setProb * setProb
  return setCube * (10.0 - 15.0 * setProb + 6.0 * setProb * setProb) * 100.0

proc readAllInput(): string =
  var inputData = ""
  var currentLine = ""
  while readLine(stdin, currentLine):
    inputData.add(currentLine)
    inputData.add('\n')
  return inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var parsedValue = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc(scanPos)
  return parsedValue

proc flushOutput(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len >= flushBlockBytes or (forceFlush and outputBuffer.len > 0):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendFormattedPercent(outputBuffer: var string, percentValue: float64) =
  let scaledValue = int(percentValue * scaleFactor + halfRound)
  let wholePart = scaledValue div scaleInt
  let fracPart = scaledValue mod scaleInt
  outputBuffer.add($wholePart)
  outputBuffer.add('.')
  let thousandDigit = fracPart div 1000
  let hundredDigit = (fracPart div 100) mod 10
  let tenDigit = (fracPart div 10) mod 10
  let oneDigit = fracPart mod 10
  outputBuffer.add(char(thousandDigit + firstDigitValue))
  outputBuffer.add(char(hundredDigit + firstDigitValue))
  outputBuffer.add(char(tenDigit + firstDigitValue))
  outputBuffer.add(char(oneDigit + firstDigitValue))
  outputBuffer.add('%')
  outputBuffer.add('\n')

proc solve() =
  var gameWinTable: array[maxPointPercent + 1, float64]
  var gameLossTable: array[maxPointPercent + 1, float64]
  for pointPercent in 1 .. maxPointPercent:
    let pointProb = float64(pointPercent) / 100.0
    let lossProb = float64(100 - pointPercent) / 100.0
    gameWinTable[pointPercent] = gameWinProbability(pointProb)
    gameLossTable[pointPercent] = gameWinProbability(lossProb)
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = ""
  for caseIndex in 1 .. caseCount:
    let servePercent = nextInt(inputData, scanPos)
    let receivePercent = nextInt(inputData, scanPos)
    let setProb = setWinProbability(
      gameWinTable[servePercent],
      gameLossTable[servePercent],
      gameWinTable[receivePercent],
      gameLossTable[receivePercent]
    )
    let matchPercent = matchWinProbability(setProb)
    outputBuffer.add("Case #")
    outputBuffer.add($caseIndex)
    outputBuffer.add(": ")
    appendFormattedPercent(outputBuffer, matchPercent)
    flushOutput(outputBuffer, false)
  flushOutput(outputBuffer, true)

solve()
