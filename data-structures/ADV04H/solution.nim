{.push checks: off.}
{.passC: "-O3".}

const
  OutBufCap = 1 shl 18
  DigitPairs = "00010203040506070809101112131415161718192021222324252627282930313233343536373839404142434445464748495051525354555657585960616263646566676869707172737475767778798081828384858687888990919293949596979899"

var
  inputData = ""
  lineBuffer = ""
  scanPos = 0
  outBuf: array[OutBufCap, char]
  outLen = 0

proc flushOutput() =
  if outLen > 0:
    discard stdout.writeBuffer(addr outBuf[0], outLen)
    outLen = 0

proc appendChar(ch: char) =
  if outLen == OutBufCap:
    flushOutput()
  outBuf[outLen] = ch
  inc outLen

proc appendStr(text: string) =
  for i in 0..<text.len:
    appendChar(text[i])

proc appendInt(rawValue: int32) =
  var value = int(rawValue)
  if value == 0:
    outBuf[outLen] = '0'
    inc outLen
    return
  var digits: array[16, char]
  var digitCount = 0
  while value >= 100:
    let pairIdx = (value mod 100) * 2
    value = value div 100
    digits[digitCount] = DigitPairs[pairIdx + 1]
    inc digitCount
    digits[digitCount] = DigitPairs[pairIdx]
    inc digitCount
  if value >= 10:
    let pairIdx = value * 2
    digits[digitCount] = DigitPairs[pairIdx + 1]
    inc digitCount
    digits[digitCount] = DigitPairs[pairIdx]
    inc digitCount
  else:
    digits[digitCount] = char(48 + value)
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outBuf[outLen] = digits[digitCount]
    inc outLen

while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add '\n'

let totalLen = inputData.len

proc isBlankChar(ch: char): bool =
  ch == ' ' or ch == '\t' or ch == '\r'

proc isIdentChar(ch: char): bool =
  (ch >= 'a' and ch <= 'z') or (ch >= 'A' and ch <= 'Z') or (ch >= '0' and ch <= '9') or ch == '_'

proc skipToNextLine() =
  while scanPos < totalLen and inputData[scanPos] != '\n':
    inc scanPos
  if scanPos < totalLen:
    inc scanPos

proc readNextInt(): int32 =
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value: int32 = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10'i32 + int32(ord(inputData[scanPos]) - 48)
    inc scanPos
  value

proc readHeaderCols(): seq[string] =
  result = @[]
  while true:
    while scanPos < totalLen and isBlankChar(inputData[scanPos]):
      inc scanPos
    if scanPos >= totalLen:
      return
    if inputData[scanPos] == '\n':
      inc scanPos
      continue
    while scanPos < totalLen and inputData[scanPos] != '\n':
      while scanPos < totalLen and isBlankChar(inputData[scanPos]):
        inc scanPos
      if scanPos >= totalLen or inputData[scanPos] == '\n':
        break
      let startPos = scanPos
      while scanPos < totalLen and isIdentChar(inputData[scanPos]):
        inc scanPos
      if scanPos > startPos:
        result.add inputData[startPos..<scanPos]
      else:
        inc scanPos
    if scanPos < totalLen and inputData[scanPos] == '\n':
      inc scanPos
    if result.len > 0:
      return

proc readLineWords(): seq[string] =
  result = @[]
  while true:
    while scanPos < totalLen and isBlankChar(inputData[scanPos]):
      inc scanPos
    if scanPos >= totalLen:
      return
    if inputData[scanPos] == '\n':
      inc scanPos
      continue
    while scanPos < totalLen and inputData[scanPos] != '\n':
      while scanPos < totalLen and not isIdentChar(inputData[scanPos]) and inputData[scanPos] != '\n':
        inc scanPos
      if scanPos >= totalLen or inputData[scanPos] == '\n':
        break
      let startPos = scanPos
      while scanPos < totalLen and isIdentChar(inputData[scanPos]):
        inc scanPos
      if scanPos > startPos:
        result.add inputData[startPos..<scanPos]
    if scanPos < totalLen and inputData[scanPos] == '\n':
      inc scanPos
    if result.len > 0:
      return

proc findCol(cols: seq[string], name: string): int =
  for i in 0..<cols.len:
    if cols[i] == name:
      return i
  -1

let colsOne = readHeaderCols()
let colsOneCount = colsOne.len
let rowsOne = int(readNextInt())
var dataOne = newSeq[int32](rowsOne * colsOneCount)
for i in 0..<(rowsOne * colsOneCount):
  dataOne[i] = readNextInt()
skipToNextLine()

let colsTwo = readHeaderCols()
let colsTwoCount = colsTwo.len
let rowsTwo = int(readNextInt())
var dataTwo = newSeq[int32](rowsTwo * colsTwoCount)
var maxValTwo: int32 = 0
for i in 0..<(rowsTwo * colsTwoCount):
  let value = readNextInt()
  dataTwo[i] = value
  if value > maxValTwo:
    maxValTwo = value
skipToNextLine()

let bucketCap = int(maxValTwo) + 1
var headKey = newSeq[int32](bucketCap)
var stampKey = newSeq[int32](bucketCap)
var nextRow = newSeq[int32](rowsTwo)

let queryCount = int(readNextInt())
skipToNextLine()

var pairsOne = newSeqOfCap[int32](50000)
var pairsTwo = newSeqOfCap[int32](50000)
var selIsTwo: seq[bool] = @[]
var selOffset: seq[int] = @[]
var selCount = 0

var rngState: uint32 = 0x9E3779B9'u32

proc nextRand(): uint32 =
  rngState = rngState xor (rngState shl 13)
  rngState = rngState xor (rngState shr 17)
  rngState = rngState xor (rngState shl 5)
  rngState

proc swapPairs(leftIdx, rightIdx: int) =
  let savedOne = pairsOne[leftIdx]
  pairsOne[leftIdx] = pairsOne[rightIdx]
  pairsOne[rightIdx] = savedOne
  let savedTwo = pairsTwo[leftIdx]
  pairsTwo[leftIdx] = pairsTwo[rightIdx]
  pairsTwo[rightIdx] = savedTwo

proc insertionSortPairs(lo, hi, startDepth: int) =
  for i in (lo + 1)..hi:
    let keyOne = pairsOne[i]
    let keyTwo = pairsTwo[i]
    var pos = i - 1
    while pos >= lo:
      var cmp = 0
      for depth in startDepth..<selCount:
        let posVal = if selIsTwo[depth]:
          dataTwo[int(pairsTwo[pos]) + selOffset[depth]]
        else:
          dataOne[int(pairsOne[pos]) + selOffset[depth]]
        let keyVal = if selIsTwo[depth]:
          dataTwo[int(keyTwo) + selOffset[depth]]
        else:
          dataOne[int(keyOne) + selOffset[depth]]
        if posVal != keyVal:
          cmp = (if posVal > keyVal: 1 else: -1)
          break
      if cmp <= 0:
        break
      pairsOne[pos + 1] = pairsOne[pos]
      pairsTwo[pos + 1] = pairsTwo[pos]
      dec pos
    pairsOne[pos + 1] = keyOne
    pairsTwo[pos + 1] = keyTwo

type SortRange = object
  lo: int32
  hi: int32
  depth: int32

var stack = newSeqOfCap[SortRange](256)

proc multiKeySort(totalPairs: int) =
  if totalPairs <= 1 or selCount == 0:
    return
  stack.setLen(0)
  stack.add SortRange(lo: 0'i32, hi: int32(totalPairs - 1), depth: 0'i32)
  while stack.len > 0:
    let rangeItem = stack[stack.len - 1]
    stack.setLen(stack.len - 1)
    let lo = int(rangeItem.lo)
    let hi = int(rangeItem.hi)
    let depth = int(rangeItem.depth)
    if hi - lo <= 16:
      insertionSortPairs(lo, hi, depth)
      continue
    let span = hi - lo + 1
    let pivotIdx = lo + int(nextRand() mod uint32(span))
    let isTwo = selIsTwo[depth]
    let colOff = selOffset[depth]
    var lt = lo
    var gt = hi
    var cur = lo
    if isTwo:
      let pivotVal = dataTwo[int(pairsTwo[pivotIdx]) + colOff]
      while cur <= gt:
        let curVal = dataTwo[int(pairsTwo[cur]) + colOff]
        if curVal < pivotVal:
          swapPairs(lt, cur)
          inc lt
          inc cur
        elif curVal > pivotVal:
          swapPairs(cur, gt)
          dec gt
        else:
          inc cur
    else:
      let pivotVal = dataOne[int(pairsOne[pivotIdx]) + colOff]
      while cur <= gt:
        let curVal = dataOne[int(pairsOne[cur]) + colOff]
        if curVal < pivotVal:
          swapPairs(lt, cur)
          inc lt
          inc cur
        elif curVal > pivotVal:
          swapPairs(cur, gt)
          dec gt
        else:
          inc cur
    if lt - 1 > lo:
      stack.add SortRange(lo: int32(lo), hi: int32(lt - 1), depth: int32(depth))
    if hi > gt + 1:
      stack.add SortRange(lo: int32(gt + 1), hi: int32(hi), depth: int32(depth))
    if depth + 1 < selCount and gt > lt:
      stack.add SortRange(lo: int32(lt), hi: int32(gt), depth: int32(depth + 1))

for queryIdx in 1..queryCount:
  let selectWords = readLineWords()
  let joinWords = readLineWords()
  var selNames: seq[string] = @[]
  selIsTwo.setLen(0)
  selOffset.setLen(0)
  for i in 1..<selectWords.len:
    let colName = selectWords[i]
    let idxOne = findCol(colsOne, colName)
    if idxOne >= 0:
      selNames.add colName
      selIsTwo.add false
      selOffset.add idxOne
    else:
      let idxTwo = findCol(colsTwo, colName)
      if idxTwo >= 0:
        selNames.add colName
        selIsTwo.add true
        selOffset.add idxTwo
  selCount = selNames.len
  let joinOne = findCol(colsOne, joinWords[2])
  let joinTwo = findCol(colsTwo, joinWords[3])
  let stampVal = int32(queryIdx)
  for rowTwo in 0..<rowsTwo:
    let baseTwo = rowTwo * colsTwoCount
    let key = int(dataTwo[baseTwo + joinTwo])
    if stampKey[key] != stampVal:
      stampKey[key] = stampVal
      headKey[key] = -1'i32
    nextRow[rowTwo] = headKey[key]
    headKey[key] = int32(rowTwo)
  pairsOne.setLen(0)
  pairsTwo.setLen(0)
  for rowOne in 0..<rowsOne:
    let baseOne = rowOne * colsOneCount
    let key = int(dataOne[baseOne + joinOne])
    if key >= 0 and key < bucketCap and stampKey[key] == stampVal:
      var matchRow = headKey[key]
      while matchRow >= 0:
        pairsOne.add int32(baseOne)
        pairsTwo.add matchRow * int32(colsTwoCount)
        matchRow = nextRow[int(matchRow)]
  let matchCount = pairsOne.len
  multiKeySort(matchCount)
  for colIdx in 0..<selCount:
    if colIdx > 0:
      appendChar(' ')
    appendStr(selNames[colIdx])
  appendChar('\n')
  let needFlush = OutBufCap - (selCount * 12 + 16)
  for rowIdx in 0..<matchCount:
    if outLen >= needFlush:
      flushOutput()
    let baseOne = int(pairsOne[rowIdx])
    let baseTwo = int(pairsTwo[rowIdx])
    for colIdx in 0..<selCount:
      if colIdx > 0:
        outBuf[outLen] = ' '
        inc outLen
      let val = if selIsTwo[colIdx]:
        dataTwo[baseTwo + selOffset[colIdx]]
      else:
        dataOne[baseOne + selOffset[colIdx]]
      appendInt(val)
    outBuf[outLen] = '\n'
    inc outLen
  appendChar('\n')

flushOutput()
