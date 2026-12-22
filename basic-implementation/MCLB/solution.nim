{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  CasePrefix = "Case "
  CaseSeparator = ": "
  ReachablePrefix = "The goal state could be reached after "
  ReachableSuffix = " laser beams.\n"
  UnreachableSuffix = "The goal state will never be reached!\n"

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 128)

proc readAllStdin(): string =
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

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value = acc
  return true

proc readCrystalMask(mask: var uint64): bool =
  let dataLen = inputData.len
  var bits = 0'u64
  var crystalCount = 0
  while crystalCount < 64:
    if scanPos >= dataLen:
      return false
    let ch = inputData[scanPos]
    inc scanPos
    if ch == 'B':
      bits = (bits shl 1) or 1'u64
      inc crystalCount
    elif ch == 'R':
      bits = bits shl 1
      inc crystalCount
  mask = bits
  return true

proc appendUInt64(value: uint64) =
  var digits: array[20, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0'u64:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0'u64:
      let nextRemaining = remaining div 10'u64
      digits[digitCount] = char(ord('0') + int(remaining - nextRemaining * 10'u64))
      inc digitCount
      remaining = nextRemaining
  for idx in countdown(digitCount - 1, 0):
    outputBuffer.add(digits[idx])

proc solve() =
  inputData = readAllStdin()
  var testCaseCount = 0
  if not readNextInt(testCaseCount):
    return
  for caseIndex in 1..testCaseCount:
    var startMask = 0'u64
    var goalMask = 0'u64
    if not readCrystalMask(startMask) or not readCrystalMask(goalMask):
      break
    outputBuffer.add(CasePrefix)
    appendUInt64(uint64(caseIndex))
    outputBuffer.add(CaseSeparator)
    if startMask == 0'u64 or goalMask == 0'u64 or goalMask < startMask:
      outputBuffer.add(UnreachableSuffix)
    else:
      outputBuffer.add(ReachablePrefix)
      appendUInt64(goalMask - startMask)
      outputBuffer.add(ReachableSuffix)
    if outputBuffer.len >= FlushBlockBytes:
      flushOutput()
  flushOutput()

solve()
