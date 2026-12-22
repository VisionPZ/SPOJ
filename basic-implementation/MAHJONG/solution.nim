{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitCode = 48
const totalSuits = 3
const totalRanks = 9
const suitLabels = ['D', 'B', 'M']
const maxCopiesPerTile = 4
const maxAllowedSuits = 2

const maskAny = 1
const maskChunkious = 2
const maskSkyGround = 4
const maskBoth = 8

proc readAllInput(): string =
  result = newStringOfCap(4096)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    result.add lineBuffer
    result.add '\n'

proc skipSpaces(inputData: string, scanPos: var int) =
  while scanPos < inputData.len and ord(inputData[scanPos]) <= 32:
    scanPos += 1

proc nextInt(inputData: string, scanPos: var int): int =
  skipSpaces(inputData, scanPos)
  var parsedValue = 0
  while scanPos < inputData.len:
    let digitValue = ord(inputData[scanPos]) - firstDigitCode
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    scanPos += 1
  return parsedValue

proc nextToken(inputData: string, scanPos: var int, tokenStart: var int, tokenEnd: var int) =
  skipSpaces(inputData, scanPos)
  tokenStart = scanPos
  while scanPos < inputData.len and ord(inputData[scanPos]) > 32:
    scanPos += 1
  tokenEnd = scanPos

proc suitIndexFromChar(suitChar: char): int =
  if suitChar == 'D':
    return 0
  if suitChar == 'B':
    return 1
  return 2

proc isTerminalRank(rankIndex: int): bool =
  return rankIndex == 0 or rankIndex == totalRanks - 1

proc isRoyalRank(rankIndex: int): bool =
  return rankIndex == 1 or rankIndex == 4 or rankIndex == 7

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc maybeFlush(outputBuffer: var string) =
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer(outputBuffer)

proc canFormRegularMelds(rankCounts: array[totalRanks, int]): bool =
  var workingCounts = rankCounts
  for rankIndex in 0 ..< totalRanks:
    let remainder = workingCounts[rankIndex] mod 3
    if remainder > 0:
      if rankIndex > totalRanks - 3:
        return false
      if workingCounts[rankIndex + 1] < remainder or workingCounts[rankIndex + 2] < remainder:
        return false
      workingCounts[rankIndex + 1] -= remainder
      workingCounts[rankIndex + 2] -= remainder
  return true

proc canFormChunkiousMelds(rankCounts: array[totalRanks, int]): bool =
  for rankIndex in 0 ..< totalRanks:
    if (rankCounts[rankIndex] mod 3) != 0:
      return false
  return true

proc canFormSkyGroundMelds(rankCounts: array[totalRanks, int]): bool =
  if rankCounts[3] != 0 or rankCounts[4] != 0 or rankCounts[5] != 0:
    return false
  if rankCounts[1] != rankCounts[2] or rankCounts[6] != rankCounts[7]:
    return false
  let lowSeqCount = rankCounts[1]
  let highSeqCount = rankCounts[6]
  if rankCounts[0] < lowSeqCount or ((rankCounts[0] - lowSeqCount) mod 3) != 0:
    return false
  if rankCounts[8] < highSeqCount or ((rankCounts[8] - highSeqCount) mod 3) != 0:
    return false
  return true

proc canFormBothMelds(rankCounts: array[totalRanks, int]): bool =
  if (rankCounts[0] mod 3) != 0 or (rankCounts[8] mod 3) != 0:
    return false
  for rankIndex in 1 ..< totalRanks - 1:
    if rankCounts[rankIndex] != 0:
      return false
  return true

proc evaluateSuitMask(rankCounts: array[totalRanks, int], needsPair: bool): int =
  var flagMask = 0
  if not needsPair:
    if canFormRegularMelds(rankCounts):
      flagMask = flagMask or maskAny
    if canFormChunkiousMelds(rankCounts):
      flagMask = flagMask or maskChunkious
    if canFormSkyGroundMelds(rankCounts):
      flagMask = flagMask or maskSkyGround
    if canFormBothMelds(rankCounts):
      flagMask = flagMask or maskBoth
    return flagMask
  var reducedCounts = rankCounts
  for pairRank in 0 ..< totalRanks:
    if rankCounts[pairRank] >= 2:
      reducedCounts[pairRank] = rankCounts[pairRank] - 2
      if (flagMask and maskAny) == 0 and canFormRegularMelds(reducedCounts):
        flagMask = flagMask or maskAny
      if (flagMask and maskChunkious) == 0 and canFormChunkiousMelds(reducedCounts):
        flagMask = flagMask or maskChunkious
      if isTerminalRank(pairRank):
        if (flagMask and maskSkyGround) == 0 and canFormSkyGroundMelds(reducedCounts):
          flagMask = flagMask or maskSkyGround
        if (flagMask and maskBoth) == 0 and canFormBothMelds(reducedCounts):
          flagMask = flagMask or maskBoth
      reducedCounts[pairRank] = rankCounts[pairRank]
  return flagMask

proc bestHandScore(
  hiddenCounts: array[totalSuits, array[totalRanks, int]],
  declaredCounts: array[totalSuits, array[totalRanks, int]],
  declaredChunkCount: int,
  declaredAllTerminal: bool,
  declaredAllRoyal: bool
): int =
  var suitCount = 0
  var dragonCount = 0
  var allTilesTerminal = declaredAllTerminal
  var allTilesRoyal = declaredAllRoyal
  var allHiddenEven = true
  var suitHiddenTotal: array[totalSuits, int]

  for suitIndex in 0 ..< totalSuits:
    var suitHasAny = false
    for rankIndex in 0 ..< totalRanks:
      let hiddenVal = hiddenCounts[suitIndex][rankIndex]
      let declaredVal = declaredCounts[suitIndex][rankIndex]
      let combinedVal = hiddenVal + declaredVal
      suitHiddenTotal[suitIndex] += hiddenVal
      if combinedVal > 0:
        suitHasAny = true
      if combinedVal == maxCopiesPerTile:
        dragonCount += 1
      if hiddenVal > 0:
        if not isTerminalRank(rankIndex):
          allTilesTerminal = false
        if not isRoyalRank(rankIndex):
          allTilesRoyal = false
      if (hiddenVal and 1) != 0:
        allHiddenEven = false
    if suitHasAny:
      suitCount += 1

  if suitCount > maxAllowedSuits:
    return 0

  var baseScore = 1 + dragonCount
  if suitCount == 1:
    baseScore += 2

  var bestScore = 0
  if declaredChunkCount == 0 and allHiddenEven:
    var sevenPairsScore = baseScore + 2
    if allTilesTerminal:
      sevenPairsScore += 2
    if sevenPairsScore > bestScore:
      bestScore = sevenPairsScore

  var pairSuit = -1
  var validModCounts = true
  for suitIndex in 0 ..< totalSuits:
    let remainder = suitHiddenTotal[suitIndex] mod 3
    if remainder == 1:
      validModCounts = false
      break
    if remainder == 2:
      if pairSuit != -1:
        validModCounts = false
        break
      pairSuit = suitIndex

  if validModCounts and pairSuit != -1:
    var combinedMask = maskAny or maskChunkious
    if declaredAllTerminal:
      combinedMask = combinedMask or maskSkyGround or maskBoth
    for suitIndex in 0 ..< totalSuits:
      if suitHiddenTotal[suitIndex] > 0:
        combinedMask = combinedMask and evaluateSuitMask(hiddenCounts[suitIndex], suitIndex == pairSuit)
        if combinedMask == 0:
          break
    if combinedMask != 0:
      var bestRegularBonus = 0
      if (combinedMask and maskChunkious) != 0:
        var chunkiousBonus = 1
        if allTilesRoyal:
          chunkiousBonus = 3
        if chunkiousBonus > bestRegularBonus:
          bestRegularBonus = chunkiousBonus
      if (combinedMask and maskSkyGround) != 0:
        if 2 > bestRegularBonus:
          bestRegularBonus = 2
      if (combinedMask and maskBoth) != 0:
        var bothBonus = 3
        if allTilesRoyal:
          bothBonus = 5
        if bothBonus > bestRegularBonus:
          bestRegularBonus = bothBonus
      let regularScore = baseScore + bestRegularBonus
      if regularScore > bestScore:
        bestScore = regularScore

  return bestScore

proc parseTileString(
  inputData: string,
  tokenStart: int,
  tokenEnd: int,
  tileCounts: var array[totalSuits, array[totalRanks, int]]
) =
  var charIndex = tokenStart
  while charIndex + 1 < tokenEnd:
    let rankIndex = ord(inputData[charIndex]) - firstDigitCode - 1
    let suitIndex = suitIndexFromChar(inputData[charIndex + 1])
    tileCounts[suitIndex][rankIndex] += 1
    charIndex += 2

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(1 shl 14)

  for caseNumber in 1 .. caseCount:
    var hiddenCounts: array[totalSuits, array[totalRanks, int]]
    var declaredCounts: array[totalSuits, array[totalRanks, int]]
    var hiddenStart = 0
    var hiddenEnd = 0
    var declaredStart = 0
    var declaredEnd = 0
    nextToken(inputData, scanPos, hiddenStart, hiddenEnd)
    nextToken(inputData, scanPos, declaredStart, declaredEnd)
    parseTileString(inputData, hiddenStart, hiddenEnd, hiddenCounts)

    let declaredIsNone = (declaredEnd - declaredStart == 4) and (inputData[declaredStart] == 'N')
    if not declaredIsNone:
      parseTileString(inputData, declaredStart, declaredEnd, declaredCounts)

    var declaredChunkCount = 0
    var declaredAllTerminal = true
    var declaredAllRoyal = true
    for suitIndex in 0 ..< totalSuits:
      for rankIndex in 0 ..< totalRanks:
        if declaredCounts[suitIndex][rankIndex] > 0:
          declaredChunkCount += 1
          if not isTerminalRank(rankIndex):
            declaredAllTerminal = false
          if not isRoyalRank(rankIndex):
            declaredAllRoyal = false

    outputBuffer.add "Case #"
    outputBuffer.add $caseNumber
    outputBuffer.add ":\n"

    var foundWait = false
    for suitIndex in 0 ..< totalSuits:
      for rankIndex in 0 ..< totalRanks:
        if hiddenCounts[suitIndex][rankIndex] + declaredCounts[suitIndex][rankIndex] < maxCopiesPerTile:
          hiddenCounts[suitIndex][rankIndex] += 1
          let waitScore = bestHandScore(
            hiddenCounts,
            declaredCounts,
            declaredChunkCount,
            declaredAllTerminal,
            declaredAllRoyal
          )
          hiddenCounts[suitIndex][rankIndex] -= 1
          if waitScore > 0:
            foundWait = true
            outputBuffer.add char(firstDigitCode + rankIndex + 1)
            outputBuffer.add suitLabels[suitIndex]
            outputBuffer.add ": "
            outputBuffer.add char(firstDigitCode + waitScore)
            outputBuffer.add '\n'

    if not foundWait:
      outputBuffer.add "NONE\n"
    maybeFlush(outputBuffer)

  flushBuffer(outputBuffer)

main()
