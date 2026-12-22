{.push checks: off.}
{.passC: "-O3".}

const maxSec = 50
const flushBytes = 1 shl 18
const chunkBytes = 1 shl 16
const spaceByte = 32
const digitZero = 48
const digitNine = 57

var compat: array[maxSec, array[maxSec, bool]]
var matchLeft: array[maxSec, int]
var matchRight: array[maxSec, int]
var seenStamp: array[maxSec, int]
var stamp = 0
var keyOne = newStringOfCap(128)
var keyTwo = newStringOfCap(128)
var secCount = 0
var secLen = 0

proc readAllInput(): string =
  var inData = newStringOfCap(chunkBytes)
  var chunk = newString(chunkBytes)
  while true:
    let got = readBuffer(stdin, addr(chunk[0]), chunkBytes)
    if got <= 0: break
    let prev = inData.len
    inData.setLen(prev + got)
    copyMem(addr(inData[prev]), addr(chunk[0]), got)
  inData

proc skipSpaces(inData: string, scanPos: var int) =
  while scanPos < inData.len and int(inData[scanPos]) <= spaceByte:
    inc scanPos

proc readNextInt(inData: string, scanPos: var int): int =
  skipSpaces(inData, scanPos)
  var value = 0
  while scanPos < inData.len:
    let code = int(inData[scanPos])
    if code < digitZero or code > digitNine: break
    value = value * 10 + (code - digitZero)
    inc scanPos
  value

proc readNextToken(inData: string, scanPos: var int, target: var string) =
  skipSpaces(inData, scanPos)
  target.setLen 0
  while scanPos < inData.len and int(inData[scanPos]) > spaceByte:
    target.add inData[scanPos]
    inc scanPos

proc tryAugment(leftIdx, blockedLeft, targetOff: int, targetChar: char): bool =
  for rightIdx in 0 ..< secCount:
    if seenStamp[rightIdx] == stamp or not compat[leftIdx][rightIdx]:
      continue
    if leftIdx == blockedLeft:
      let otherChar = keyTwo[rightIdx * secLen + targetOff]
      if otherChar != '?' and otherChar != targetChar:
        continue
    seenStamp[rightIdx] = stamp
    if matchRight[rightIdx] < 0 or
       tryAugment(matchRight[rightIdx], blockedLeft, targetOff, targetChar):
      matchRight[rightIdx] = leftIdx
      matchLeft[leftIdx] = rightIdx
      return true
  false

proc solveCase(): bool =
  secLen = keyOne.len div secCount
  stamp = 0
  for leftIdx in 0 ..< secCount:
    matchLeft[leftIdx] = -1
    matchRight[leftIdx] = -1
    seenStamp[leftIdx] = 0
    let leftBase = leftIdx * secLen
    for rightIdx in 0 ..< secCount:
      let rightBase = rightIdx * secLen
      var ok = true
      for off in 0 ..< secLen:
        let chOne = keyOne[leftBase + off]
        let chTwo = keyTwo[rightBase + off]
        if chOne != '?' and chTwo != '?' and chOne != chTwo:
          ok = false
          break
      compat[leftIdx][rightIdx] = ok
  for leftIdx in 0 ..< secCount:
    inc stamp
    if not tryAugment(leftIdx, -1, 0, '?'):
      return false
  for pos in 0 ..< keyOne.len:
    if keyOne[pos] != '?': continue
    let leftIdx = pos div secLen
    let off = pos mod secLen
    let partner = matchLeft[leftIdx]
    let partnerChar = keyTwo[partner * secLen + off]
    for cand in 'a' .. 'f':
      var ok = partnerChar == '?' or partnerChar == cand
      if not ok:
        matchLeft[leftIdx] = -1
        matchRight[partner] = -1
        inc stamp
        if tryAugment(leftIdx, leftIdx, off, cand):
          ok = true
        else:
          matchLeft[leftIdx] = partner
          matchRight[partner] = leftIdx
      if ok:
        keyOne[pos] = cand
        for rightIdx in 0 ..< secCount:
          let otherChar = keyTwo[rightIdx * secLen + off]
          if otherChar != '?' and otherChar != cand:
            compat[leftIdx][rightIdx] = false
        break
  true

proc main() =
  let inData = readAllInput()
  var scanPos = 0
  let testCount = readNextInt(inData, scanPos)
  var outBuf = newStringOfCap(flushBytes + 128)
  for caseNum in 1 .. testCount:
    secCount = readNextInt(inData, scanPos)
    readNextToken(inData, scanPos, keyOne)
    readNextToken(inData, scanPos, keyTwo)
    outBuf.add "Case #"
    outBuf.add $caseNum
    outBuf.add ": "
    outBuf.add(if solveCase(): keyOne else: "IMPOSSIBLE")
    outBuf.add '\n'
    if outBuf.len >= flushBytes:
      stdout.write outBuf
      outBuf.setLen 0
  if outBuf.len > 0:
    stdout.write outBuf

main()
