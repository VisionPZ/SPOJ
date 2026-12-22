{.push checks: off.}
{.passC: "-O3".}

const
  maxPlayers = 8
  maxGames = 100
  maxWalkStates = 2 * maxGames + 1
  probScale = 100
  halfProb = 50
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  roundEpsilon = 1e-7
  pairingOrder: array[3, array[4, int]] = [
    [0, 1, 2, 3],
    [0, 2, 1, 3],
    [0, 3, 1, 2]
  ]

type
  PairStats = tuple[winProb, expGames: float64]
  QuadBracket = object
    expGames: float64
    winProb: array[4, float64]

var
  cachedGames = -1
  cachedDiff = -1
  cacheValid: array[halfProb + 1, bool]
  cacheStats: array[halfProb + 1, PairStats]
  matchProb: array[maxPlayers, array[maxPlayers, float64]]
  matchExp: array[maxPlayers, array[maxPlayers, float64]]

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= totalLen:
    return -1
  var isNeg = false
  if inputData[scanPos] == '-':
    isNeg = true
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  if isNeg: -value else: value

proc computeSetStatsRaw(probInt, needGames, needDiff: int): PairStats =
  if probInt == 0:
    return (0.0, float64(needGames))
  let winP = float64(probInt) / float64(probScale)
  let loseP = float64(probScale - probInt) / float64(probScale)
  var walkWin: array[maxWalkStates, float64]
  var walkExp: array[maxWalkStates, float64]
  let span = 2 * needDiff
  if needDiff == 1:
    walkWin[0] = 0.0
    walkWin[1] = winP
    walkWin[2] = 1.0
    walkExp[0] = 0.0
    walkExp[1] = 1.0
    walkExp[2] = 0.0
  elif probInt == halfProb:
    let denom = float64(span)
    let diffSq = float64(needDiff * needDiff)
    for lead in (-needDiff)..needDiff:
      walkWin[lead + needDiff] = float64(lead + needDiff) / denom
      walkExp[lead + needDiff] = diffSq - float64(lead * lead)
  else:
    let ratio = float64(probInt) / float64(probScale - probInt)
    let probGap = float64(probScale - 2 * probInt) / float64(probScale)
    var ratioPow: array[maxWalkStates, float64]
    ratioPow[0] = 1.0
    for step in 1..span:
      ratioPow[step] = ratioPow[step - 1] * ratio
    let denom = 1.0 - ratioPow[span]
    for lead in (-needDiff)..needDiff:
      let winHere = (ratioPow[needDiff - lead] - ratioPow[span]) / denom
      walkWin[lead + needDiff] = winHere
      walkExp[lead + needDiff] = (float64(lead + needDiff) - float64(span) * winHere) / probGap
  let deuceStart = needGames - needDiff
  if deuceStart == 0:
    return (walkWin[needDiff], walkExp[needDiff])
  var totalWin = 0.0
  var totalExp = 0.0
  var term = 1.0
  for step in 1..needGames:
    term = term * winP
  for loseCount in 0..<deuceStart:
    totalWin = totalWin + term
    totalExp = totalExp + term * float64(needGames + loseCount)
    term = term * loseP * float64(needGames + loseCount) / float64(loseCount + 1)
  term = 1.0
  for step in 1..needGames:
    term = term * loseP
  for winCount in 0..<deuceStart:
    totalExp = totalExp + term * float64(needGames + winCount)
    term = term * winP * float64(needGames + winCount) / float64(winCount + 1)
  let prodProb = winP * loseP
  var entryBase = prodProb
  for step in 1..<deuceStart:
    entryBase = entryBase * prodProb * float64(2 * (2 * step + 1)) / float64(step + 1)
  term = entryBase
  for winCount in deuceStart..<needGames:
    let leadIdx = winCount - deuceStart + needDiff
    totalWin = totalWin + term * walkWin[leadIdx]
    totalExp = totalExp + term * (float64(winCount + deuceStart) + walkExp[leadIdx])
    term = term * winP * float64(winCount + deuceStart) / float64(winCount + 1)
  term = entryBase
  for loseCount in deuceStart..<needGames:
    let leadIdx = deuceStart - loseCount + needDiff
    totalWin = totalWin + term * walkWin[leadIdx]
    totalExp = totalExp + term * (float64(deuceStart + loseCount) + walkExp[leadIdx])
    term = term * loseP * float64(loseCount + deuceStart) / float64(loseCount + 1)
  return (totalWin, totalExp)

proc getSetStats(probInt, needGames, needDiff: int): PairStats =
  if needGames != cachedGames or needDiff != cachedDiff:
    cachedGames = needGames
    cachedDiff = needDiff
    for idx in 0..halfProb:
      cacheValid[idx] = false
  if probInt <= halfProb:
    if not cacheValid[probInt]:
      cacheStats[probInt] = computeSetStatsRaw(probInt, needGames, needDiff)
      cacheValid[probInt] = true
    return cacheStats[probInt]
  let mirrorInt = probScale - probInt
  if not cacheValid[mirrorInt]:
    cacheStats[mirrorInt] = computeSetStatsRaw(mirrorInt, needGames, needDiff)
    cacheValid[mirrorInt] = true
  let mirrored = cacheStats[mirrorInt]
  return (1.0 - mirrored.winProb, mirrored.expGames)

proc computeMatchStats(setWin, setExp: float64, needSets: int): PairStats =
  let setLose = 1.0 - setWin
  var winMatch = 0.0
  var expSets = 0.0
  var term = 1.0
  for step in 1..needSets:
    term = term * setWin
  for loseSets in 0..<needSets:
    winMatch = winMatch + term
    expSets = expSets + term * float64(needSets + loseSets)
    term = term * setLose * float64(needSets + loseSets) / float64(loseSets + 1)
  term = 1.0
  for step in 1..needSets:
    term = term * setLose
  for winSets in 0..<needSets:
    expSets = expSets + term * float64(needSets + winSets)
    term = term * setWin * float64(needSets + winSets) / float64(winSets + 1)
  return (winMatch, expSets * setExp)

proc buildQuadBrackets(group: array[4, int], results: var array[3, QuadBracket]) =
  for pairIdx in 0..2:
    let firstA = group[pairingOrder[pairIdx][0]]
    let firstB = group[pairingOrder[pairIdx][1]]
    let secondA = group[pairingOrder[pairIdx][2]]
    let secondB = group[pairingOrder[pairIdx][3]]
    let firstPlayers: array[2, int] = [firstA, firstB]
    let secondPlayers: array[2, int] = [secondA, secondB]
    let firstProb: array[2, float64] = [matchProb[firstA][firstB], matchProb[firstB][firstA]]
    let secondProb: array[2, float64] = [matchProb[secondA][secondB], matchProb[secondB][secondA]]
    var bracketExp = matchExp[firstA][firstB] + matchExp[secondA][secondB]
    var winVec: array[4, float64]
    for firstIdx in 0..1:
      let leftPlayer = firstPlayers[firstIdx]
      let leftChance = firstProb[firstIdx]
      for secondIdx in 0..1:
        let rightPlayer = secondPlayers[secondIdx]
        let meetChance = leftChance * secondProb[secondIdx]
        bracketExp = bracketExp + meetChance * matchExp[leftPlayer][rightPlayer]
        winVec[firstIdx] = winVec[firstIdx] + meetChance * matchProb[leftPlayer][rightPlayer]
        winVec[2 + secondIdx] = winVec[2 + secondIdx] + meetChance * matchProb[rightPlayer][leftPlayer]
    results[pairIdx].expGames = bracketExp
    results[pairIdx].winProb = winVec

proc solveCase(rounds, needSets, needGames, needDiff: int,
               gameProb: array[maxPlayers, array[maxPlayers, int]]): float64 =
  let playerCount = 1 shl rounds
  for leftPlayer in 0..<playerCount:
    for rightPlayer in (leftPlayer + 1)..<playerCount:
      let setRes = getSetStats(gameProb[leftPlayer][rightPlayer], needGames, needDiff)
      let matchRes = computeMatchStats(setRes.winProb, setRes.expGames, needSets)
      matchProb[leftPlayer][rightPlayer] = matchRes.winProb
      matchProb[rightPlayer][leftPlayer] = 1.0 - matchRes.winProb
      matchExp[leftPlayer][rightPlayer] = matchRes.expGames
      matchExp[rightPlayer][leftPlayer] = matchRes.expGames
  if rounds == 1:
    return matchExp[0][1]
  if rounds == 2:
    let allPlayers: array[4, int] = [0, 1, 2, 3]
    var quads: array[3, QuadBracket]
    buildQuadBrackets(allPlayers, quads)
    var bestExp = quads[0].expGames
    if quads[1].expGames > bestExp:
      bestExp = quads[1].expGames
    if quads[2].expGames > bestExp:
      bestExp = quads[2].expGames
    return bestExp
  var bestExp = 0.0
  var leftGroup: array[4, int]
  var rightGroup: array[4, int]
  var leftQuads: array[3, QuadBracket]
  var rightQuads: array[3, QuadBracket]
  var leftPlayers: array[4, int]
  var rightPlayers: array[4, int]
  leftGroup[0] = 0
  for pickOne in 1..5:
    leftGroup[1] = pickOne
    for pickTwo in (pickOne + 1)..6:
      leftGroup[2] = pickTwo
      for pickThree in (pickTwo + 1)..7:
        leftGroup[3] = pickThree
        var rightLen = 0
        for candidate in 1..7:
          if candidate != pickOne and candidate != pickTwo and candidate != pickThree:
            rightGroup[rightLen] = candidate
            inc rightLen
        buildQuadBrackets(leftGroup, leftQuads)
        buildQuadBrackets(rightGroup, rightQuads)
        for leftIdx in 0..2:
          for pos in 0..3:
            leftPlayers[pos] = leftGroup[pairingOrder[leftIdx][pos]]
          for rightIdx in 0..2:
            for pos in 0..3:
              rightPlayers[pos] = rightGroup[pairingOrder[rightIdx][pos]]
            var totalExp = leftQuads[leftIdx].expGames + rightQuads[rightIdx].expGames
            for leftPos in 0..3:
              let leftPlayer = leftPlayers[leftPos]
              let leftChance = leftQuads[leftIdx].winProb[leftPos]
              for rightPos in 0..3:
                let rightPlayer = rightPlayers[rightPos]
                totalExp = totalExp + leftChance * rightQuads[rightIdx].winProb[rightPos] * matchExp[leftPlayer][rightPlayer]
            if totalExp > bestExp:
              bestExp = totalExp
  return bestExp

proc appendFormatted(outputBuffer: var string, value: float64) =
  let scaled = int64(value * 100.0 + 0.5 + roundEpsilon)
  let wholePart = scaled div 100
  let fracPart = scaled mod 100
  outputBuffer.add $wholePart
  outputBuffer.add '.'
  if fracPart < 10:
    outputBuffer.add '0'
  outputBuffer.add $fracPart
  outputBuffer.add '\n'

proc main() =
  var inputData = ""
  var line = ""
  while readLine(stdin, line):
    inputData.add line
    inputData.add '\n'
  var scanPos = 0
  var outputBuffer = ""
  var gameProb: array[maxPlayers, array[maxPlayers, int]]
  while true:
    let rounds = nextInt(inputData, scanPos)
    let needSets = nextInt(inputData, scanPos)
    let needGames = nextInt(inputData, scanPos)
    let needDiff = nextInt(inputData, scanPos)
    if rounds == -1:
      break
    let playerCount = 1 shl rounds
    for row in 0..<playerCount:
      for col in 0..<playerCount:
        gameProb[row][col] = nextInt(inputData, scanPos)
    let answer = solveCase(rounds, needSets, needGames, needDiff, gameProb)
    appendFormatted(outputBuffer, answer)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
