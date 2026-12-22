{.push checks: off.}
{.passC: "-O3".}

const
  maxSequenceLength = 100
  alphabetSize = 26
  maxRecipes = 30
  impossibleCost = 500_000_000'i32
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  firstUpperCode = 65
  firstLowerCode = 97
  spaceCode = 32
  maxQueries = 10

type
  Recipe = object
    parentSym: int
    leftSym: int
    rightSym: int
    cost: int32

var
  dpStart: array[alphabetSize, array[maxSequenceLength, array[maxSequenceLength, int32]]]
  dpEnd: array[alphabetSize, array[maxSequenceLength, array[maxSequenceLength, int32]]]
  startMaskLo: array[alphabetSize, array[maxSequenceLength, uint64]]
  startMaskHi: array[alphabetSize, array[maxSequenceLength, uint64]]
  endMaskLo: array[alphabetSize, array[maxSequenceLength, uint64]]
  endMaskHi: array[alphabetSize, array[maxSequenceLength, uint64]]
  pairLeftSym: array[maxRecipes, int]
  pairRightSym: array[maxRecipes, int]
  pairRuleStart: array[maxRecipes, int]
  pairRuleCount: array[maxRecipes, int]
  groupedParent: array[maxRecipes, int]
  groupedCost: array[maxRecipes, int32]
  dedupCost: array[alphabetSize, array[alphabetSize, array[alphabetSize, int32]]]
  rawRecipes: array[maxRecipes, Recipe]
  reachableRecipes: array[maxRecipes, Recipe]
  activeRecipes: array[maxRecipes, Recipe]
  compactMap: array[alphabetSize, int]
  patternBuf: array[maxSequenceLength, int]
  cachedPatterns: array[maxQueries, array[maxSequenceLength, int]]
  cachedLengths: array[maxQueries, int]
  cachedAnswers: array[maxQueries, int32]

proc readAllInput(): string =
  result = newStringOfCap(1 shl 18)
  var lineText = ""
  while readLine(stdin, lineText):
    result.add lineText
    result.add '\n'

proc skipSpaces(inputBuffer: string; scanPos: var int) =
  let totalLength = inputBuffer.len
  while scanPos < totalLength and int(inputBuffer[scanPos]) <= spaceCode:
    scanPos += 1

proc nextInt(inputBuffer: string; scanPos: var int): int =
  skipSpaces(inputBuffer, scanPos)
  let totalLength = inputBuffer.len
  var value = 0
  while scanPos < totalLength:
    let digit = int(inputBuffer[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    scanPos += 1
  return value

proc nextSymbol(inputBuffer: string; scanPos: var int): int =
  skipSpaces(inputBuffer, scanPos)
  let symbolCode = int(inputBuffer[scanPos]) - firstUpperCode
  scanPos += 1
  return symbolCode

proc nextPattern(inputBuffer: string; scanPos: var int; targetLength: int): int =
  skipSpaces(inputBuffer, scanPos)
  let totalLength = inputBuffer.len
  var count = 0
  while scanPos < totalLength and count < targetLength:
    let charCode = int(inputBuffer[scanPos]) - firstLowerCode
    if charCode < 0 or charCode >= alphabetSize:
      break
    patternBuf[count] = charCode
    count += 1
    scanPos += 1
  return count

proc flushOutput(outputBuffer: var string; forceFlush: bool) =
  if outputBuffer.len >= flushBlockBytes or (forceFlush and outputBuffer.len > 0):
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc solveSequence(seqLen: int; reachableCount: int): int32 =
  if seqLen == 1:
    if patternBuf[0] == 0:
      return 1'i32
    return impossibleCost

  var aliveMask = 0'u32
  for pos in 0 ..< seqLen:
    aliveMask = aliveMask or (1'u32 shl patternBuf[pos])

  var changed = true
  while changed:
    changed = false
    for idx in 0 ..< reachableCount:
      let recipe = reachableRecipes[idx]
      let parentBit = 1'u32 shl recipe.parentSym
      if (aliveMask and parentBit) == 0'u32:
        if (aliveMask and (1'u32 shl recipe.leftSym)) != 0'u32 and
           (aliveMask and (1'u32 shl recipe.rightSym)) != 0'u32:
          aliveMask = aliveMask or parentBit
          changed = true

  if (aliveMask and 1'u32) == 0'u32:
    return impossibleCost

  var activeSymCount = 0
  for sym in 0 ..< alphabetSize:
    if (aliveMask and (1'u32 shl sym)) != 0'u32:
      compactMap[sym] = activeSymCount
      activeSymCount += 1
    else:
      compactMap[sym] = -1

  var activeCount = 0
  var minRuleCost = 1001'i32
  for idx in 0 ..< reachableCount:
    let recipe = reachableRecipes[idx]
    let parentId = compactMap[recipe.parentSym]
    let leftId = compactMap[recipe.leftSym]
    let rightId = compactMap[recipe.rightSym]
    if parentId >= 0 and leftId >= 0 and rightId >= 0:
      activeRecipes[activeCount] = Recipe(parentSym: parentId, leftSym: leftId, rightSym: rightId, cost: recipe.cost)
      activeCount += 1
      if recipe.cost < minRuleCost:
        minRuleCost = recipe.cost

  if activeCount == 0:
    return impossibleCost

  var pairCount = 0
  for idx in 0 ..< activeCount:
    let recipe = activeRecipes[idx]
    var foundPair = -1
    for pIdx in 0 ..< pairCount:
      if pairLeftSym[pIdx] == recipe.leftSym and pairRightSym[pIdx] == recipe.rightSym:
        foundPair = pIdx
        break
    if foundPair < 0:
      pairLeftSym[pairCount] = recipe.leftSym
      pairRightSym[pairCount] = recipe.rightSym
      pairRuleCount[pairCount] = 0
      pairCount += 1

  var writeOffset = 0
  for pIdx in 0 ..< pairCount:
    pairRuleStart[pIdx] = writeOffset
    let targetLeft = pairLeftSym[pIdx]
    let targetRight = pairRightSym[pIdx]
    for idx in 0 ..< activeCount:
      let recipe = activeRecipes[idx]
      if recipe.leftSym == targetLeft and recipe.rightSym == targetRight:
        groupedParent[writeOffset] = recipe.parentSym
        groupedCost[writeOffset] = recipe.cost
        writeOffset += 1
    pairRuleCount[pIdx] = writeOffset - pairRuleStart[pIdx]

  for sym in 0 ..< activeSymCount:
    for leftIdx in 0 ..< seqLen:
      startMaskLo[sym][leftIdx] = 0'u64
      startMaskHi[sym][leftIdx] = 0'u64
      endMaskLo[sym][leftIdx] = 0'u64
      endMaskHi[sym][leftIdx] = 0'u64
      for rightIdx in leftIdx ..< seqLen:
        dpStart[sym][leftIdx][rightIdx] = impossibleCost
      for splitIdx in 0 ..< leftIdx:
        dpEnd[sym][leftIdx][splitIdx] = impossibleCost

  for pos in 0 ..< seqLen:
    let sym = compactMap[patternBuf[pos]]
    dpStart[sym][pos][pos] = 1'i32
    if pos < 64:
      startMaskLo[sym][pos] = 1'u64 shl pos
    else:
      startMaskHi[sym][pos] = 1'u64 shl (pos - 64)
    if pos > 0:
      let splitPos = pos - 1
      dpEnd[sym][pos][splitPos] = 1'i32
      if splitPos < 64:
        endMaskLo[sym][pos] = 1'u64 shl splitPos
      else:
        endMaskHi[sym][pos] = 1'u64 shl (splitPos - 64)

  let startCompact = compactMap[0]
  for spanLen in 2 .. seqLen:
    let lastStart = seqLen - spanLen
    let pairFloor = int32(spanLen + (spanLen - 2) * minRuleCost)
    for leftIdx in 0 .. lastStart:
      let rightIdx = leftIdx + spanLen - 1
      for pIdx in 0 ..< pairCount:
        let lSym = pairLeftSym[pIdx]
        let rSym = pairRightSym[pIdx]
        let commonLo = startMaskLo[lSym][leftIdx] and endMaskLo[rSym][rightIdx]
        let commonHi = startMaskHi[lSym][leftIdx] and endMaskHi[rSym][rightIdx]
        if (commonLo or commonHi) == 0'u64:
          continue
        let ruleBegin = pairRuleStart[pIdx]
        let ruleFinish = ruleBegin + pairRuleCount[pIdx]
        var maxNeeded = 0'i32
        for rIdx in ruleBegin ..< ruleFinish:
          let gap = dpStart[groupedParent[rIdx]][leftIdx][rightIdx] - groupedCost[rIdx]
          if gap > maxNeeded:
            maxNeeded = gap
        if maxNeeded <= pairFloor:
          continue
        var bestPairCost = impossibleCost
        for splitIdx in leftIdx ..< rightIdx:
          let pairSum = dpStart[lSym][leftIdx][splitIdx] + dpEnd[rSym][rightIdx][splitIdx]
          if pairSum < bestPairCost:
            bestPairCost = pairSum
        if bestPairCost >= impossibleCost:
          continue
        for rIdx in ruleBegin ..< ruleFinish:
          let parentId = groupedParent[rIdx]
          let candidate = bestPairCost + groupedCost[rIdx]
          if candidate < dpStart[parentId][leftIdx][rightIdx]:
            dpStart[parentId][leftIdx][rightIdx] = candidate
            if rightIdx < 64:
              startMaskLo[parentId][leftIdx] = startMaskLo[parentId][leftIdx] or (1'u64 shl rightIdx)
            else:
              startMaskHi[parentId][leftIdx] = startMaskHi[parentId][leftIdx] or (1'u64 shl (rightIdx - 64))
            if leftIdx > 0:
              let splitPos = leftIdx - 1
              dpEnd[parentId][rightIdx][splitPos] = candidate
              if splitPos < 64:
                endMaskLo[parentId][rightIdx] = endMaskLo[parentId][rightIdx] or (1'u64 shl splitPos)
              else:
                endMaskHi[parentId][rightIdx] = endMaskHi[parentId][rightIdx] or (1'u64 shl (splitPos - 64))

  return dpStart[startCompact][0][seqLen - 1]

proc main() =
  let inputBuffer = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputBuffer, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 1024)

  for caseIdx in 1 .. caseCount:
    let recipeCount = nextInt(inputBuffer, scanPos)
    let queryCount = nextInt(inputBuffer, scanPos)

    var rawCount = 0
    for rIdx in 0 ..< recipeCount:
      let parentSym = nextSymbol(inputBuffer, scanPos)
      let leftSym = nextSymbol(inputBuffer, scanPos)
      let rightSym = nextSymbol(inputBuffer, scanPos)
      let diamondCost = int32(nextInt(inputBuffer, scanPos))
      if rawCount == 0 or dedupCost[parentSym][leftSym][rightSym] < 0:
        dedupCost[parentSym][leftSym][rightSym] = diamondCost
        rawRecipes[rawCount] = Recipe(parentSym: parentSym, leftSym: leftSym, rightSym: rightSym, cost: diamondCost)
        rawCount += 1
      elif diamondCost < dedupCost[parentSym][leftSym][rightSym]:
        dedupCost[parentSym][leftSym][rightSym] = diamondCost
        for recIdx in 0 ..< rawCount:
          if rawRecipes[recIdx].parentSym == parentSym and
             rawRecipes[recIdx].leftSym == leftSym and
             rawRecipes[recIdx].rightSym == rightSym:
            rawRecipes[recIdx].cost = diamondCost
            break

    for recIdx in 0 ..< rawCount:
      let recipe = rawRecipes[recIdx]
      dedupCost[recipe.parentSym][recipe.leftSym][recipe.rightSym] = -1'i32

    var reachableMask = 1'u32
    var expanded = true
    while expanded:
      expanded = false
      for recIdx in 0 ..< rawCount:
        let recipe = rawRecipes[recIdx]
        if (reachableMask and (1'u32 shl recipe.parentSym)) != 0'u32:
          let leftBit = 1'u32 shl recipe.leftSym
          let rightBit = 1'u32 shl recipe.rightSym
          if (reachableMask and leftBit) == 0'u32:
            reachableMask = reachableMask or leftBit
            expanded = true
          if (reachableMask and rightBit) == 0'u32:
            reachableMask = reachableMask or rightBit
            expanded = true

    var reachableCount = 0
    for recIdx in 0 ..< rawCount:
      let recipe = rawRecipes[recIdx]
      if (reachableMask and (1'u32 shl recipe.parentSym)) != 0'u32:
        reachableRecipes[reachableCount] = recipe
        reachableCount += 1

    outputBuffer.add "CASE #"
    outputBuffer.add $caseIdx
    outputBuffer.add '\n'

    var cachedCount = 0
    for qIdx in 0 ..< queryCount:
      let declaredLen = nextInt(inputBuffer, scanPos)
      let seqLen = nextPattern(inputBuffer, scanPos, declaredLen)
      var foundCache = -1
      for cIdx in 0 ..< cachedCount:
        if cachedLengths[cIdx] == seqLen:
          var matched = true
          for pos in 0 ..< seqLen:
            if cachedPatterns[cIdx][pos] != patternBuf[pos]:
              matched = false
              break
          if matched:
            foundCache = cIdx
            break
      var answer: int32
      if foundCache >= 0:
        answer = cachedAnswers[foundCache]
      else:
        answer = solveSequence(seqLen, reachableCount)
        cachedLengths[cachedCount] = seqLen
        for pos in 0 ..< seqLen:
          cachedPatterns[cachedCount][pos] = patternBuf[pos]
        cachedAnswers[cachedCount] = answer
        cachedCount += 1

      if answer < impossibleCost:
        outputBuffer.add "POSSIBLE WITH "
        outputBuffer.add $answer
        outputBuffer.add " DIAMONDS\n"
      else:
        outputBuffer.add "IMPOSSIBLE\n"
      flushOutput(outputBuffer, false)

  flushOutput(outputBuffer, true)

for pSym in 0 ..< alphabetSize:
  for lSym in 0 ..< alphabetSize:
    for rSym in 0 ..< alphabetSize:
      dedupCost[pSym][lSym][rSym] = -1'i32

main()
