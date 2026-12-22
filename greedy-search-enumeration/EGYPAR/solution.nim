{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  ScaleFactor = 1_000_000_000'i64
  DigitZero = ord('0')

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)
  partyVotes = newSeqOfCap[int64](10005)
  candVotes = newSeqOfCap[int64](10005)
  candDens = newSeqOfCap[int64](10005)
  candParties = newSeqOfCap[int](10005)
  rngState = 88172645463325252'u64

proc loadStdinBuffer(): string =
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

proc appendCaseLine(caseIndex: int, methodCode: int) =
  outputBuffer.add("Case ")
  var digits: array[16, char]
  var digitCount = 0
  var rem = caseIndex
  if rem == 0:
    digits[0] = '0'
    digitCount = 1
  else:
    while rem > 0:
      digits[digitCount] = char(DigitZero + (rem mod 10))
      inc digitCount
      rem = rem div 10
  for idx in countdown(digitCount - 1, 0):
    outputBuffer.add(digits[idx])
  if methodCode > 0:
    outputBuffer.add(": D\n")
  elif methodCode < 0:
    outputBuffer.add(": S\n")
  else:
    outputBuffer.add(": No difference\n")
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - DigitZero)
    inc scanPos
  value = acc
  return true

proc readPartyIsAcm(): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and ord(inputData[scanPos]) <= 32:
    inc scanPos
  let nameStart = scanPos
  while scanPos < dataLen and ord(inputData[scanPos]) > 32:
    inc scanPos
  let nameLen = scanPos - nameStart
  return nameLen == 3 and
    inputData[nameStart] == 'A' and
    inputData[nameStart + 1] == 'C' and
    inputData[nameStart + 2] == 'M'

proc readVoteValue(): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var acc = 0'i64
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if ch >= '0' and ch <= '9':
      acc = acc * 10'i64 + int64(ord(ch) - DigitZero)
      inc scanPos
    elif ch == ',':
      inc scanPos
    else:
      break
  return acc

proc hasAtLeastSeats(threshold: int64, partyCount, seatCount: int, step: int64): bool =
  var allocated = 0'i64
  let limit = int64(seatCount)
  for idx in 0..<partyCount:
    let v = partyVotes[idx]
    if v == 0'i64:
      continue
    let maxDen = (v * ScaleFactor) div threshold
    if maxDen >= 1'i64:
      allocated += (maxDen - 1'i64) div step + 1'i64
      if allocated >= limit:
        return true
  return false

proc nextRandIndex(span: int): int =
  var x = rngState
  x = x xor (x shl 13)
  x = x xor (x shr 7)
  x = x xor (x shl 17)
  rngState = x
  return int(x mod uint64(span))

proc swapCand(leftIdx, rightIdx: int) =
  let tv = candVotes[leftIdx]
  candVotes[leftIdx] = candVotes[rightIdx]
  candVotes[rightIdx] = tv
  let td = candDens[leftIdx]
  candDens[leftIdx] = candDens[rightIdx]
  candDens[rightIdx] = td
  let tp = candParties[leftIdx]
  candParties[leftIdx] = candParties[rightIdx]
  candParties[rightIdx] = tp

proc isBetterCand(leftVote, leftDen: int64, leftParty: int,
                  rightVote, rightDen: int64, rightParty: int): bool =
  let lhs = leftVote * rightDen
  let rhs = rightVote * leftDen
  if lhs != rhs:
    return lhs > rhs
  return leftParty < rightParty

proc selectTopCandidates(totalCount, targetCount: int) =
  var lo = 0
  var hi = totalCount - 1
  while lo < hi:
    let pivotIdx = lo + nextRandIndex(hi - lo + 1)
    let pVote = candVotes[pivotIdx]
    let pDen = candDens[pivotIdx]
    let pParty = candParties[pivotIdx]
    swapCand(pivotIdx, hi)
    var store = lo
    for idx in lo..<hi:
      if isBetterCand(candVotes[idx], candDens[idx], candParties[idx], pVote, pDen, pParty):
        swapCand(idx, store)
        inc store
    swapCand(store, hi)
    if store == targetCount - 1 or store == targetCount:
      return
    if store < targetCount:
      lo = store + 1
    else:
      hi = store - 1

proc exactBinarySearchSeats(loInit, hiInit: int64, partyCount, seatCount, acmIdx: int, step: int64): int =
  var lo = loInit
  var hi = hiInit
  while lo < hi:
    let mid = lo + ((hi - lo + 1'i64) shr 1)
    if hasAtLeastSeats(mid, partyCount, seatCount, step):
      lo = mid
    else:
      hi = mid - 1'i64
  var strictTotal = 0
  var acmStrict = 0
  var acmHasTie = false
  var tiedBeforeAcm = 0
  for idx in 0..<partyCount:
    let v = partyVotes[idx]
    if v == 0'i64:
      continue
    let scaled = v * ScaleFactor
    let maxDenAll = scaled div lo
    let allSeats = if maxDenAll >= 1'i64: int((maxDenAll - 1'i64) div step + 1'i64) else: 0
    let maxDenStrict = scaled div (lo + 1'i64)
    let strictSeats = if maxDenStrict >= 1'i64: int((maxDenStrict - 1'i64) div step + 1'i64) else: 0
    strictTotal += strictSeats
    if idx == acmIdx:
      acmStrict = strictSeats
      acmHasTie = allSeats > strictSeats
    elif idx < acmIdx and allSeats > strictSeats:
      inc tiedBeforeAcm
  let remaining = seatCount - strictTotal
  if acmHasTie and tiedBeforeAcm < remaining:
    return acmStrict + 1
  return acmStrict

proc computeAcmSeats(partyCount, seatCount, acmIdx: int, stepInt: int,
                     sumVotes, maxVote: int64): int =
  if partyVotes[acmIdx] == 0'i64 or maxVote == 0'i64:
    return 0
  let step = int64(stepInt)
  let invStep = 1.0 / float64(stepInt)
  let sumFloat = float64(sumVotes)
  var qLo = sumFloat / float64(stepInt * seatCount + partyCount)
  var qHi = float64(maxVote)
  if stepInt * seatCount > partyCount:
    let qBound = sumFloat / float64(stepInt * seatCount - partyCount)
    if qBound < qHi:
      qHi = qBound
  if qLo > qHi:
    qLo = qHi * 0.999999
  for iter in 0..<56:
    let qMid = 0.5 * (qLo + qHi)
    let invQ = 1.0 / qMid
    var allocated = 0
    for idx in 0..<partyCount:
      let ratio = float64(partyVotes[idx]) * invQ
      if ratio >= 1.0:
        allocated += int((ratio - 1.0) * invStep) + 1
        if allocated >= seatCount:
          break
    if allocated >= seatCount:
      qLo = qMid
    else:
      qHi = qMid
  let maxThresh = maxVote * ScaleFactor
  let scaleFloat = float64(ScaleFactor)
  let lowFloat = qLo * (1.0 - 1e-9) * scaleFloat
  let highFloat = qHi * (1.0 + 1e-9) * scaleFloat
  var lowThresh =
    if lowFloat < 1.0: 1'i64
    elif lowFloat >= float64(maxThresh): maxThresh
    else: int64(lowFloat)
  var highThresh =
    if highFloat < 1.0: 1'i64
    elif highFloat >= float64(maxThresh): maxThresh
    else: int64(highFloat) + 2'i64
  if highThresh > maxThresh:
    highThresh = maxThresh
  if lowThresh > highThresh:
    lowThresh = highThresh
  while lowThresh > 1'i64 and not hasAtLeastSeats(lowThresh, partyCount, seatCount, step):
    lowThresh = lowThresh shr 1
    if lowThresh < 1'i64:
      lowThresh = 1'i64
  while highThresh < maxThresh and hasAtLeastSeats(highThresh + 1'i64, partyCount, seatCount, step):
    if highThresh > maxThresh shr 1:
      highThresh = maxThresh
    else:
      highThresh = highThresh shl 1
  candVotes.setLen(0)
  candDens.setLen(0)
  candParties.setLen(0)
  var strictTotal = 0
  var acmBase = 0
  var acmUpper = 0
  let maxCandCap = partyCount shl 1
  let highPlusOne = highThresh + 1'i64
  for idx in 0..<partyCount:
    let v = partyVotes[idx]
    if v == 0'i64:
      continue
    let scaled = v * ScaleFactor
    let maxDenStrict = scaled div highPlusOne
    let baseCount = if maxDenStrict >= 1'i64: int((maxDenStrict - 1'i64) div step + 1'i64) else: 0
    let maxDenAll = scaled div lowThresh
    var upperCount = if maxDenAll >= 1'i64: int((maxDenAll - 1'i64) div step + 1'i64) else: 0
    if upperCount > seatCount:
      upperCount = seatCount
    strictTotal += baseCount
    if idx == acmIdx:
      acmBase = baseCount
      acmUpper = upperCount
    if upperCount > baseCount:
      if candVotes.len + (upperCount - baseCount) > maxCandCap:
        return exactBinarySearchSeats(lowThresh, highThresh, partyCount, seatCount, acmIdx, step)
      for seatIdx in baseCount..<upperCount:
        candVotes.add(v)
        candDens.add(step * int64(seatIdx) + 1'i64)
        candParties.add(idx)
  let remaining = seatCount - strictTotal
  if remaining <= 0:
    return acmBase
  let totalCand = candVotes.len
  if remaining >= totalCand:
    return acmUpper
  selectTopCandidates(totalCand, remaining)
  var extra = 0
  for idx in 0..<remaining:
    if candParties[idx] == acmIdx:
      inc extra
  return acmBase + extra

proc main() =
  inputData = loadStdinBuffer()
  var caseCount = 0
  if not readNextInt(caseCount):
    return
  for caseIndex in 1..caseCount:
    var partyCount = 0
    var seatCount = 0
    if not readNextInt(partyCount):
      break
    discard readNextInt(seatCount)
    partyVotes.setLen(partyCount)
    var acmIdx = 0
    var sumVotes = 0'i64
    var maxVote = 0'i64
    for idx in 0..<partyCount:
      if readPartyIsAcm():
        acmIdx = idx
      let v = readVoteValue()
      partyVotes[idx] = v
      sumVotes += v
      if v > maxVote:
        maxVote = v
    if maxVote == 0'i64 or partyVotes[acmIdx] == 0'i64:
      appendCaseLine(caseIndex, 0)
    else:
      let dhondtSeats = computeAcmSeats(partyCount, seatCount, acmIdx, 1, sumVotes, maxVote)
      let sainteSeats = computeAcmSeats(partyCount, seatCount, acmIdx, 2, sumVotes, maxVote)
      if dhondtSeats > sainteSeats:
        appendCaseLine(caseIndex, 1)
      elif sainteSeats > dhondtSeats:
        appendCaseLine(caseIndex, -1)
      else:
        appendCaseLine(caseIndex, 0)
  flushOutput()

main()
