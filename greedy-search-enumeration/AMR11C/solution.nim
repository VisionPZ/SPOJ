{.push checks: off.}
{.passC: "-O3".}

const firstDigitCode = 48
const maxBagValue = 10_000_000
const maxEaters = 50
const maxVaults = 50
const maxVaultItems = 25
const bitWordCount = (maxBagValue shr 6) + 2
const leftSumCap = 1 shl 11
const rightSumCap = 1 shl 14
const flushBlockBytes = 1 shl 18

var inputData = ""
var lineBuf = ""
var scanPos = 0

proc nextInt(): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (int(ch) - firstDigitCode)
    inc scanPos
  value

proc gcdValue(firstNum, secondNum: int): int =
  var leftNum = firstNum
  var rightNum = secondNum
  while rightNum != 0:
    let rem = leftNum mod rightNum
    leftNum = rightNum
    rightNum = rem
  leftNum

var rightBitset = newSeq[uint64](bitWordCount)
var dirtyWords = newSeq[int32](rightSumCap)
var leftSums = newSeq[int32](leftSumCap)
var rightSums = newSeq[int32](rightSumCap)

var rawCaps: array[maxEaters, int32]
var uniqueCaps: array[maxEaters, int32]
var capFreq: array[maxEaters, int32]
var vaultItems: array[maxVaultItems, int32]
var adjVaults: array[maxEaters, array[maxVaults, int32]]
var adjCounts: array[maxEaters, int32]
var vaultOwner: array[maxVaults, int32]
var vaultSeen: array[maxVaults, int32]
var capSeen: array[maxEaters, int32]
var visitStamp: int32 = 0

proc tryAugment(capIdx: int32): bool =
  capSeen[capIdx] = visitStamp
  let degree = int(adjCounts[capIdx])
  for edgePos in 0 ..< degree:
    let vaultIdx = adjVaults[capIdx][edgePos]
    if vaultSeen[vaultIdx] != visitStamp and vaultOwner[vaultIdx] == -1:
      vaultSeen[vaultIdx] = visitStamp
      vaultOwner[vaultIdx] = capIdx
      return true
  for edgePos in 0 ..< degree:
    let vaultIdx = adjVaults[capIdx][edgePos]
    if vaultSeen[vaultIdx] == visitStamp:
      continue
    vaultSeen[vaultIdx] = visitStamp
    let ownerCap = vaultOwner[vaultIdx]
    if capSeen[ownerCap] != visitStamp and tryAugment(ownerCap):
      vaultOwner[vaultIdx] = capIdx
      return true
  false

proc solveCase(): int64 =
  let eaterCount = nextInt()
  let vaultCount = nextInt()
  for eaterIdx in 0 ..< eaterCount:
    let bagCap = int32(nextInt())
    var insertPos = eaterIdx
    while insertPos > 0 and rawCaps[insertPos - 1] < bagCap:
      rawCaps[insertPos] = rawCaps[insertPos - 1]
      dec insertPos
    rawCaps[insertPos] = bagCap

  var uniqueCount = 0
  for eaterIdx in 0 ..< eaterCount:
    let bagCap = rawCaps[eaterIdx]
    if uniqueCount == 0 or uniqueCaps[uniqueCount - 1] != bagCap:
      uniqueCaps[uniqueCount] = bagCap
      capFreq[uniqueCount] = 1
      adjCounts[uniqueCount] = 0
      inc uniqueCount
    else:
      inc capFreq[uniqueCount - 1]

  let maxBagCap = if uniqueCount > 0: int(uniqueCaps[0]) else: 0

  for vaultIdx in 0 ..< vaultCount:
    let rawItemCount = nextInt()
    var keptCount = 0
    var vaultTotal = 0
    var vaultGcd = 0
    for itemPos in 0 ..< rawItemCount:
      let itemWeight = nextInt()
      if itemWeight <= maxBagCap:
        var insertPos = keptCount
        while insertPos > 0 and int(vaultItems[insertPos - 1]) < itemWeight:
          vaultItems[insertPos] = vaultItems[insertPos - 1]
          dec insertPos
        vaultItems[insertPos] = int32(itemWeight)
        inc keptCount
        vaultTotal += itemWeight
        vaultGcd = if vaultGcd == 0: itemWeight else: gcdValue(vaultGcd, itemWeight)

    if keptCount == 0:
      continue

    let targetCap = if vaultTotal < maxBagCap: vaultTotal else: maxBagCap
    let leftCount = if keptCount <= 3: 0 else: (keptCount - 3) div 2
    let rightStart = keptCount - leftCount

    leftSums[0] = 0
    var leftLen = 1
    for itemPos in rightStart ..< keptCount:
      let itemWeight = int32(vaultItems[itemPos])
      let prevLen = leftLen
      for sumPos in 0 ..< prevLen:
        let nextSum = leftSums[sumPos] + itemWeight
        if int(nextSum) <= targetCap:
          leftSums[leftLen] = nextSum
          inc leftLen

    rightSums[0] = 0
    var rightLen = 1
    rightBitset[0] = 1'u64
    dirtyWords[0] = 0
    var dirtyCount = 1
    for itemPos in 0 ..< rightStart:
      let itemWeight = int32(vaultItems[itemPos])
      let prevLen = rightLen
      for sumPos in 0 ..< prevLen:
        let nextSum = rightSums[sumPos] + itemWeight
        if int(nextSum) <= targetCap:
          let wordIdx = nextSum shr 6
          let bitMask = 1'u64 shl (nextSum and 63)
          let prevWord = rightBitset[wordIdx]
          if (prevWord and bitMask) == 0'u64:
            if prevWord == 0'u64:
              dirtyWords[dirtyCount] = wordIdx
              inc dirtyCount
            rightBitset[wordIdx] = prevWord or bitMask
            rightSums[rightLen] = nextSum
            inc rightLen

    for capIdx in 0 ..< uniqueCount:
      let target = int(uniqueCaps[capIdx])
      if target > vaultTotal:
        continue
      if vaultGcd > 1 and (target mod vaultGcd) != 0:
        continue
      var matched = target == vaultTotal
      if not matched:
        for sumPos in 0 ..< leftLen:
          let needed = target - int(leftSums[sumPos])
          if needed >= 0:
            if ((rightBitset[needed shr 6] shr (needed and 63)) and 1'u64) != 0'u64:
              matched = true
              break
      if matched:
        let edgePos = int(adjCounts[capIdx])
        adjVaults[capIdx][edgePos] = int32(vaultIdx)
        adjCounts[capIdx] = int32(edgePos + 1)

    for dirtyPos in 0 ..< dirtyCount:
      rightBitset[dirtyWords[dirtyPos]] = 0'u64

  for vaultIdx in 0 ..< vaultCount:
    vaultOwner[vaultIdx] = -1

  var totalWeight: int64 = 0
  var matchedVaults = 0
  for capIdx in 0 ..< uniqueCount:
    if matchedVaults == vaultCount:
      break
    if adjCounts[capIdx] == 0:
      continue
    let copies = int(capFreq[capIdx])
    let capWeight = int64(uniqueCaps[capIdx])
    for copyIdx in 0 ..< copies:
      inc visitStamp
      if tryAugment(int32(capIdx)):
        totalWeight += capWeight
        inc matchedVaults
      else:
        break
  totalWeight

while readLine(stdin, lineBuf):
  inputData.add lineBuf
  inputData.add ' '

let caseCount = nextInt()
var outputBuffer = newStringOfCap(flushBlockBytes + 64)
for caseIdx in 0 ..< caseCount:
  let answer = solveCase()
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
if outputBuffer.len > 0:
  stdout.write outputBuffer
