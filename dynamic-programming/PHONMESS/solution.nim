{.push checks: off.}
{.passC: "-O3".}

const readChunkBytes = 1 shl 18
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

type Entry = object
  firstOff, firstLen, lastOff, lastLen, phoneOff, phoneLen, personId: int
  conflict: bool

proc isBlank(ch: char): bool = ch == ' ' or ch == '\t' or ch == '\r'
proc isLetter(ch: char): bool = (ch >= 'a' and ch <= 'z') or (ch >= 'A' and ch <= 'Z')
proc isDigit(ch: char): bool = ch >= '0' and ch <= '9'

proc compareSlice(pool: string, offA, lenA, offB, lenB: int): int =
  let minLen = min(lenA, lenB)
  for idx in 0..<minLen:
    let ca = pool[offA + idx]
    let cb = pool[offB + idx]
    if ca != cb:
      return (if ca < cb: -1 else: 1)
  if lenA < lenB: -1 elif lenA > lenB: 1 else: 0

proc compareByName(pool: string, a, b: Entry, idxA, idxB: int): int =
  let lastCmp = compareSlice(pool, a.lastOff, a.lastLen, b.lastOff, b.lastLen)
  if lastCmp != 0: return lastCmp
  let firstCmp = compareSlice(pool, a.firstOff, a.firstLen, b.firstOff, b.firstLen)
  if firstCmp != 0: return firstCmp
  if idxA < idxB: -1 elif idxA > idxB: 1 else: 0

proc compareByPhone(pool: string, a, b: Entry): int =
  compareSlice(pool, a.phoneOff, a.phoneLen, b.phoneOff, b.phoneLen)

proc mergeSortIndices(order, tmp: var seq[int], entries: seq[Entry], pool: string, count: int, byName: bool) =
  var width = 1
  while width < count:
    var left = 0
    while left < count:
      let mid = min(left + width, count)
      let right = min(left + width + width, count)
      var i = left
      var j = mid
      var k = left
      while i < mid and j < right:
        let ia = order[i]
        let ib = order[j]
        let cmp = if byName: compareByName(pool, entries[ia], entries[ib], ia, ib) else: compareByPhone(pool, entries[ia], entries[ib])
        if cmp <= 0:
          tmp[k] = ia
          i += 1
        else:
          tmp[k] = ib
          j += 1
        k += 1
      while i < mid:
        tmp[k] = order[i]
        i += 1
        k += 1
      while j < right:
        tmp[k] = order[j]
        j += 1
        k += 1
      left += width + width
    for idx in 0..<count: order[idx] = tmp[idx]
    width += width

proc appendNormalizedName(pool: var string, data: string, startPos, endPos: int): int =
  let beginOff = pool.len
  var isFirst = true
  for idx in startPos..<endPos:
    let ch = data[idx]
    if isLetter(ch):
      if isFirst:
        pool.add(if ch >= 'a' and ch <= 'z': char(ord(ch) - 32) else: ch)
        isFirst = false
      else:
        pool.add(if ch >= 'A' and ch <= 'Z': char(ord(ch) + 32) else: ch)
  pool.len - beginOff

proc appendDigits(pool: var string, data: string, startPos, endPos: int) =
  for idx in startPos..<endPos:
    let ch = data[idx]
    if isDigit(ch): pool.add ch

proc appendRange(dst: var string, src: string, off, length: int) =
  if length > 0:
    let oldLen = dst.len
    dst.setLen(oldLen + length)
    copyMem(addr dst[oldLen], unsafeAddr src[off], length)

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and not isDigit(data[pos]): pos += 1
  var value = 0
  while pos < data.len and isDigit(data[pos]):
    value = value * 10 + ord(data[pos]) - firstDigitValue
    pos += 1
  value

proc readInputAll(): string =
  var data = newStringOfCap(1 shl 22)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0: break
    let oldLen = data.len
    data.setLen(oldLen + bytesRead)
    copyMem(addr data[oldLen], addr chunk[0], bytesRead)
  data

proc parseLine(data: string, left, right: int, homeArea: string, pool: var string): Entry =
  var nameStart, nameEnd, phoneStart, phoneEnd = 0
  if isLetter(data[left]):
    var splitPos = left
    while splitPos < right and not isDigit(data[splitPos]): splitPos += 1
    nameStart = left
    nameEnd = splitPos
    while nameEnd > nameStart and isBlank(data[nameEnd - 1]): nameEnd -= 1
    phoneStart = splitPos
    phoneEnd = right
  else:
    var splitPos = left
    while splitPos < right and not isLetter(data[splitPos]): splitPos += 1
    phoneStart = left
    phoneEnd = splitPos
    while phoneEnd > phoneStart and isBlank(data[phoneEnd - 1]): phoneEnd -= 1
    nameStart = splitPos
    nameEnd = right
  var commaPos = -1
  for idx in nameStart..<nameEnd:
    if data[idx] == ',':
      commaPos = idx
      break
  var entry: Entry
  if commaPos >= 0:
    entry.lastOff = pool.len
    entry.lastLen = appendNormalizedName(pool, data, nameStart, commaPos)
    entry.firstOff = pool.len
    entry.firstLen = appendNormalizedName(pool, data, commaPos + 1, nameEnd)
  else:
    var firstEnd = nameStart
    while firstEnd < nameEnd and isLetter(data[firstEnd]): firstEnd += 1
    entry.firstOff = pool.len
    entry.firstLen = appendNormalizedName(pool, data, nameStart, firstEnd)
    var secondStart = firstEnd
    while secondStart < nameEnd and not isLetter(data[secondStart]): secondStart += 1
    entry.lastOff = pool.len
    entry.lastLen = appendNormalizedName(pool, data, secondStart, nameEnd)
  var sepPos = -1
  for idx in phoneStart..<phoneEnd:
    if data[idx] == '-' or data[idx] == '/':
      sepPos = idx
      break
  entry.phoneOff = pool.len
  if sepPos >= 0:
    appendDigits(pool, data, phoneStart, sepPos)
    pool.add '-'
    appendDigits(pool, data, sepPos + 1, phoneEnd)
  else:
    pool.add homeArea
    pool.add '-'
    appendDigits(pool, data, phoneStart, phoneEnd)
  entry.phoneLen = pool.len - entry.phoneOff
  entry.personId = -1
  entry.conflict = false
  entry

var outputBuffer = newStringOfCap(flushBlockBytes + 1024)
proc flushIfNeeded() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let inputData = readInputAll()
var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var pool = newStringOfCap(1 shl 16)
var homeArea = newStringOfCap(16)
var entries: seq[Entry] = @[]
var orderIdx, mergeTmp, latestForPerson: seq[int] = @[]

for caseIdx in 0..<caseCount:
  let entryCount = nextInt(inputData, scanPos)
  homeArea.setLen 0
  while scanPos < inputData.len and inputData[scanPos] != '\n':
    if isDigit(inputData[scanPos]): homeArea.add inputData[scanPos]
    scanPos += 1
  if scanPos < inputData.len: scanPos += 1
  pool.setLen 0
  entries.setLen entryCount
  orderIdx.setLen entryCount
  mergeTmp.setLen entryCount
  for idx in 0..<entryCount:
    var left, right = 0
    while scanPos < inputData.len:
      let lineStart = scanPos
      while scanPos < inputData.len and inputData[scanPos] != '\n': scanPos += 1
      let lineEnd = scanPos
      if scanPos < inputData.len: scanPos += 1
      left = lineStart
      right = lineEnd
      while left < right and isBlank(inputData[left]): left += 1
      while right > left and isBlank(inputData[right - 1]): right -= 1
      if left < right: break
    entries[idx] = parseLine(inputData, left, right, homeArea, pool)
    orderIdx[idx] = idx
  mergeSortIndices(orderIdx, mergeTmp, entries, pool, entryCount, true)
  var personCount = 0
  for pos in 0..<entryCount:
    let curIdx = orderIdx[pos]
    if pos == 0:
      entries[curIdx].personId = 0
      personCount = 1
    else:
      let prevIdx = orderIdx[pos - 1]
      let sameLast = compareSlice(pool, entries[prevIdx].lastOff, entries[prevIdx].lastLen, entries[curIdx].lastOff, entries[curIdx].lastLen) == 0
      let sameFirst = compareSlice(pool, entries[prevIdx].firstOff, entries[prevIdx].firstLen, entries[curIdx].firstOff, entries[curIdx].firstLen) == 0
      if not sameLast or not sameFirst:
        entries[curIdx].personId = personCount
        personCount += 1
      else:
        entries[curIdx].personId = personCount - 1
  mergeSortIndices(orderIdx, mergeTmp, entries, pool, entryCount, false)
  var runStart = 0
  while runStart < entryCount:
    var runEnd = runStart + 1
    let baseIdx = orderIdx[runStart]
    let basePerson = entries[baseIdx].personId
    var hasConflict = false
    while runEnd < entryCount:
      let curIdx = orderIdx[runEnd]
      if compareByPhone(pool, entries[baseIdx], entries[curIdx]) != 0: break
      if entries[curIdx].personId != basePerson: hasConflict = true
      runEnd += 1
    if hasConflict:
      for pos in runStart..<runEnd: entries[orderIdx[pos]].conflict = true
    runStart = runEnd
  latestForPerson.setLen personCount
  for pid in 0..<personCount: latestForPerson[pid] = -1
  for idx in 0..<entryCount:
    if not entries[idx].conflict: latestForPerson[entries[idx].personId] = idx
  var validCount = 0
  for pid in 0..<personCount:
    if latestForPerson[pid] >= 0: validCount += 1
  outputBuffer.add($validCount)
  outputBuffer.add '\n'
  flushIfNeeded()
  for pid in 0..<personCount:
    let chosenIdx = latestForPerson[pid]
    if chosenIdx >= 0:
      let item = entries[chosenIdx]
      appendRange(outputBuffer, pool, item.firstOff, item.firstLen)
      outputBuffer.add ' '
      appendRange(outputBuffer, pool, item.lastOff, item.lastLen)
      outputBuffer.add ": "
      appendRange(outputBuffer, pool, item.phoneOff, item.phoneLen)
      outputBuffer.add '\n'
      flushIfNeeded()

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
