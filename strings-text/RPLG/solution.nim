{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 18
const initialTableCap = 128

proc cMemchr(haystack: pointer, needle: cint, count: csize): pointer {.importc: "memchr", header: "<string.h>".}
proc cMemcmp(lhs: pointer, rhs: pointer, count: csize): cint {.importc: "memcmp", header: "<string.h>".}

type LabelEntry = object
  hashVal: uint64
  startPos: int
  labelLen: int
  lineIdx: int
  stamp: int32

type LabelTable = object
  slots: seq[LabelEntry]
  mask: int
  usedCount: int
  stamp: int32

proc initLabelTable(table: var LabelTable) =
  table.slots.setLen(initialTableCap)
  table.mask = initialTableCap - 1
  table.usedCount = 0
  table.stamp = 1

proc resetLabelTable(table: var LabelTable) {.inline.} =
  table.usedCount = 0
  if table.stamp == high(int32):
    for idx in 0 ..< table.slots.len:
      table.slots[idx].stamp = 0
    table.stamp = 1
  else:
    table.stamp += 1

proc mix64(value: uint64): uint64 {.inline.} =
  var mixed = value
  mixed = (mixed xor (mixed shr 30)) * 0xbf58476d1ce4e5b9'u64
  mixed = (mixed xor (mixed shr 27)) * 0x94d049bb133111eb'u64
  mixed xor (mixed shr 31)

proc hashLabel(data: ptr UncheckedArray[uint8], startPos: int, labelLen: int): uint64 {.inline.} =
  var acc = 0x9e3779b97f4a7c15'u64 xor (uint64(labelLen) * 0x517cc1b727220a95'u64)
  var pos = startPos
  let stopPos = startPos + labelLen
  while pos + 8 <= stopPos:
    var chunk: uint64 = 0
    copyMem(addr chunk, addr data[pos], 8)
    acc = mix64(acc xor chunk)
    pos += 8
  var tail: uint64 = 0
  var shift = 0
  while pos < stopPos:
    tail = tail or (uint64(data[pos]) shl shift)
    shift += 8
    pos += 1
  if shift > 0:
    acc = mix64(acc xor tail)
  if acc == 0'u64:
    acc = 1'u64
  acc

proc growLabelTable(table: var LabelTable) =
  let oldCap = table.slots.len
  let newCap = oldCap shl 1
  let newMask = newCap - 1
  let currentStamp = table.stamp
  var newSlots: seq[LabelEntry]
  newSlots.setLen(newCap)
  for idx in 0 ..< oldCap:
    if table.slots[idx].stamp == currentStamp:
      var slot = int(table.slots[idx].hashVal and uint64(newMask))
      while newSlots[slot].stamp == currentStamp:
        slot = (slot + 1) and newMask
      newSlots[slot] = table.slots[idx]
  table.slots = move(newSlots)
  table.mask = newMask

proc setLabelLine(table: var LabelTable, data: ptr UncheckedArray[uint8], startPos: int, labelLen: int, lineIdx: int) =
  if (table.usedCount + 1) * 2 > table.slots.len:
    growLabelTable(table)
  let h = hashLabel(data, startPos, labelLen)
  let currentStamp = table.stamp
  let mask = table.mask
  var slot = int(h and uint64(mask))
  while table.slots[slot].stamp == currentStamp:
    if table.slots[slot].hashVal == h and table.slots[slot].labelLen == labelLen:
      if cMemcmp(addr data[table.slots[slot].startPos], addr data[startPos], csize(labelLen)) == 0:
        table.slots[slot].lineIdx = lineIdx
        return
    slot = (slot + 1) and mask
  table.slots[slot].hashVal = h
  table.slots[slot].startPos = startPos
  table.slots[slot].labelLen = labelLen
  table.slots[slot].lineIdx = lineIdx
  table.slots[slot].stamp = currentStamp
  table.usedCount += 1

proc findLabelLine(table: LabelTable, data: ptr UncheckedArray[uint8], startPos: int, labelLen: int, foundLine: var int): bool =
  let h = hashLabel(data, startPos, labelLen)
  let currentStamp = table.stamp
  let mask = table.mask
  var slot = int(h and uint64(mask))
  while table.slots[slot].stamp == currentStamp:
    if table.slots[slot].hashVal == h and table.slots[slot].labelLen == labelLen:
      if cMemcmp(addr data[table.slots[slot].startPos], addr data[startPos], csize(labelLen)) == 0:
        foundLine = table.slots[slot].lineIdx
        return true
    slot = (slot + 1) and mask
  false

proc isAsciiLetter(ch: uint8): bool {.inline.} =
  uint8((ch or 32'u8) - 97'u8) < 26'u8

proc allAsciiLetters(data: ptr UncheckedArray[uint8], startPos: int, stopPos: int): bool {.inline.} =
  for pos in startPos ..< stopPos:
    if not isAsciiLetter(data[pos]):
      return false
  true

proc readAllStdin(buffer: var seq[uint8]): int =
  var cap = readChunkBytes
  buffer.setLen(cap)
  var total = 0
  while true:
    if cap - total < readChunkBytes:
      cap = cap shl 1
      buffer.setLen(cap)
    let got = readBuffer(stdin, addr buffer[total], cap - total)
    if got <= 0:
      break
    total += got
  total

proc readInt(data: ptr UncheckedArray[uint8], totalLen: int, cursor: var int, value: var int): bool =
  while cursor < totalLen and data[cursor] <= 32'u8:
    cursor += 1
  if cursor >= totalLen:
    return false
  var resultVal = 0
  var sawDigit = false
  while cursor < totalLen:
    let ch = data[cursor]
    if ch >= 48'u8 and ch <= 57'u8:
      resultVal = resultVal * 10 + int(ch - 48'u8)
      sawDigit = true
      cursor += 1
    else:
      break
  if not sawDigit:
    return false
  value = resultVal
  true

proc consumeEndOfLine(data: ptr UncheckedArray[uint8], totalLen: int, cursor: var int) {.inline.} =
  while cursor < totalLen and (data[cursor] == 32'u8 or data[cursor] == 9'u8 or data[cursor] == 13'u8):
    cursor += 1
  if cursor < totalLen and data[cursor] == 10'u8:
    cursor += 1

proc findNewline(data: ptr UncheckedArray[uint8], startPos: int, totalLen: int): int {.inline.} =
  if startPos >= totalLen:
    return totalLen
  let foundPtr = cMemchr(addr data[startPos], cint(10), csize(totalLen - startPos))
  if foundPtr.isNil:
    return totalLen
  cast[int](foundPtr) - cast[int](data)

proc flushOutput(outBuf: var string, force: bool) {.inline.} =
  if outBuf.len > 0 and (force or outBuf.len >= flushBlockBytes):
    discard writeBuffer(stdout, unsafeAddr outBuf[0], outBuf.len)
    outBuf.setLen(0)

proc appendDecimal(outBuf: var string, value: int64) {.inline.} =
  var digits: array[24, char]
  var count = 0
  var rem = value
  if rem == 0'i64:
    outBuf.add('0')
    return
  while rem > 0'i64:
    let q = rem div 10'i64
    digits[count] = char(48'i64 + (rem - q * 10'i64))
    count += 1
    rem = q
  for idx in countdown(count - 1, 0):
    outBuf.add(digits[idx])

proc appendScenarioResult(outBuf: var string, caseNum: int, totalLines: int64) =
  outBuf.add("Scenario #")
  appendDecimal(outBuf, int64(caseNum))
  outBuf.add(": ")
  appendDecimal(outBuf, totalLines)
  outBuf.add('\n')
  flushOutput(outBuf, false)

proc main() =
  var rawInput: seq[uint8]
  let totalLen = readAllStdin(rawInput)
  if totalLen == 0:
    return
  let data = cast[ptr UncheckedArray[uint8]](addr rawInput[0])
  var cursor = 0
  var caseCount = 0
  if not readInt(data, totalLen, cursor, caseCount):
    return
  var table: LabelTable
  initLabelTable(table)
  var outBuf = newStringOfCap(flushBlockBytes * 2)
  for caseNum in 1 .. caseCount:
    var lineCount = 0
    if not readInt(data, totalLen, cursor, lineCount):
      break
    consumeEndOfLine(data, totalLen, cursor)
    resetLabelTable(table)
    var totalGap = 0'i64
    for lineIdx in 0 ..< lineCount:
      let lineStart = cursor
      let lineEnd = findNewline(data, lineStart, totalLen)
      if lineEnd < totalLen:
        cursor = lineEnd + 1
      else:
        cursor = totalLen
      var left = lineStart
      while left < lineEnd and (data[left] == 32'u8 or data[left] == 9'u8):
        left += 1
      var right = lineEnd
      while right > left and (data[right - 1] == 32'u8 or data[right - 1] == 9'u8 or data[right - 1] == 13'u8):
        right -= 1
      if left == right:
        continue
      let lastByte = data[right - 1]
      if lastByte == 58'u8:
        let labelEnd = right - 1
        if labelEnd > left and allAsciiLetters(data, left, labelEnd):
          setLabelLine(table, data, left, labelEnd - left, lineIdx)
      elif lastByte == 59'u8:
        if right - left >= 7 and
           data[left] == 103'u8 and data[left + 1] == 111'u8 and
           data[left + 2] == 116'u8 and data[left + 3] == 111'u8 and
           (data[left + 4] == 32'u8 or data[left + 4] == 9'u8):
          var labelStart = left + 5
          let labelEnd = right - 1
          while labelStart < labelEnd and (data[labelStart] == 32'u8 or data[labelStart] == 9'u8):
            labelStart += 1
          if labelEnd > labelStart and allAsciiLetters(data, labelStart, labelEnd):
            var defLine = 0
            if findLabelLine(table, data, labelStart, labelEnd - labelStart, defLine):
              totalGap += int64(lineIdx - defLine - 1)
    appendScenarioResult(outBuf, caseNum, totalGap)
  flushOutput(outBuf, true)

main()
