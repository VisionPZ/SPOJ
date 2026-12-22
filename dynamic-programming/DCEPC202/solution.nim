{.push checks: off.}
{.passC: "-O3".}

const
  MinCorridor = 4'i64
  MaxCorridor = 100000'i64
  ReadChunkSize = 1 shl 16
  OutBufferSize = 1 shl 18

var
  rawInput: seq[char] = @[]
  inputPos = 0
  readChunk: array[ReadChunkSize, char]
  outBuffer: array[OutBufferSize, char]
  outPos = 0

proc loadAllInput() =
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], ReadChunkSize)
    if bytesRead <= 0:
      break
    let prevLen = rawInput.len
    rawInput.setLen(prevLen + bytesRead)
    copyMem(addr rawInput[prevLen], addr readChunk[0], bytesRead)

proc readNextInt64(value: var int64): bool =
  let totalLen = rawInput.len
  while inputPos < totalLen and ord(rawInput[inputPos]) <= ord(' '):
    inc(inputPos)
  if inputPos >= totalLen:
    return false
  var acc = 0'i64
  while inputPos < totalLen:
    let ch = rawInput[inputPos]
    if ch < '0' or ch > '9':
      break
    acc = acc * 10'i64 + int64(ord(ch) - ord('0'))
    inc(inputPos)
  value = acc
  return true

proc flushOutput() =
  var sent = 0
  while sent < outPos:
    let written = writeBuffer(stdout, addr outBuffer[sent], outPos - sent)
    if written <= 0:
      break
    sent += written
  outPos = 0

proc writeChar(ch: char) =
  if outPos == OutBufferSize:
    flushOutput()
  outBuffer[outPos] = ch
  inc(outPos)

proc writeInt64(value: int64) =
  if value == 0'i64:
    writeChar('0')
    return
  var digits: array[32, char]
  var count = 0
  var cur = value
  while cur > 0'i64:
    let quot = cur div 10'i64
    digits[count] = chr(ord('0') + int(cur - quot * 10'i64))
    cur = quot
    inc(count)
  while count > 0:
    dec(count)
    writeChar(digits[count])

proc countShortestPaths(length: int64): int64 =
  let half = length div 2'i64
  if (length and 1'i64) == 0'i64:
    let pairProd = half * (half - 1'i64)
    let quadTerm = half * half + 2'i64 * half - 5'i64
    if (pairProd mod 3'i64) == 0'i64:
      return (pairProd div 3'i64) * quadTerm
    return pairProd * (quadTerm div 3'i64)
  var firstTerm = half
  var secondTerm = half - 1'i64
  var thirdTerm = half + 4'i64
  if (firstTerm mod 3'i64) == 0'i64:
    firstTerm = firstTerm div 3'i64
  elif (secondTerm mod 3'i64) == 0'i64:
    secondTerm = secondTerm div 3'i64
  else:
    thirdTerm = thirdTerm div 3'i64
  return (firstTerm * half) * (secondTerm * thirdTerm)

proc minCorridorLength(requiredPaths: int64): int64 =
  var low = MinCorridor
  var high = MaxCorridor
  while low < high:
    let mid = low + ((high - low) shr 1)
    if countShortestPaths(mid) >= requiredPaths:
      high = mid
    else:
      low = mid + 1'i64
  return low

proc solve() =
  loadAllInput()
  var testCount = 0'i64
  if not readNextInt64(testCount):
    return
  var requiredPaths = 0'i64
  for _ in 0'i64 ..< testCount:
    if not readNextInt64(requiredPaths):
      break
    writeInt64(minCorridorLength(requiredPaths))
    writeChar('\n')
  flushOutput()

solve()
