{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 17
const maxSafeBeforeMul = 900_000_000_000_000_000'i64

proc readStdinAll(): string =
  result = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead == result.len:
      result.setLen(result.len * 2)
    let got = stdin.readBuffer(addr result[totalRead], result.len - totalRead)
    if got <= 0:
      break
    totalRead += got
  result.setLen(totalRead)

proc nextInt32(data: string, pos: var int): int32 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value: int32 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int32(ord(data[pos]) - firstDigitValue)
    inc pos
  result = value

proc nextInt64Clamped(data: string, pos: var int, overflow: var bool): int64 =
  overflow = false
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    let digit = int64(ord(data[pos]) - firstDigitValue)
    if overflow or value > maxSafeBeforeMul:
      overflow = true
    else:
      value = value * 10 + digit
    inc pos
  result = value

proc appendInt64(buffer: var string, value: int64) =
  var digits: array[32, char]
  var count = 0
  var rem = value
  if rem == 0:
    buffer.add '0'
    return
  while rem > 0:
    let nextRem = rem div 10
    digits[count] = chr(firstDigitValue + int(rem - nextRem * 10))
    rem = nextRem
    inc count
  while count > 0:
    dec count
    buffer.add digits[count]

proc flushOutput(buffer: var string, force: bool) =
  if buffer.len > 0 and (force or buffer.len >= flushBlockBytes):
    stdout.write buffer
    buffer.setLen 0

proc findLeftmostAtLeast(prefixMax: seq[int32], rightLimit: int, target: int32): int =
  var low = 0
  var high = rightLimit
  while low < high:
    let mid = (low + high) shr 1
    if prefixMax[mid] >= target:
      high = mid
    else:
      low = mid + 1
  result = low

proc findRightmostAtLeast(suffixMax: seq[int32], leftLimit: int, lastIndex: int, target: int32): int =
  var low = leftLimit
  var high = lastIndex
  while low < high:
    let mid = (low + high + 1) shr 1
    if suffixMax[mid] >= target:
      low = mid
    else:
      high = mid - 1
  result = low

proc solve() =
  let inputData = readStdinAll()
  var scanPos = 0
  let studentCount = int(nextInt32(inputData, scanPos))
  if studentCount <= 0:
    return
  var boardValues = newSeq[int32](studentCount)
  for idx in 0 ..< studentCount:
    boardValues[idx] = nextInt32(inputData, scanPos)
  var prefixMax = newSeq[int32](studentCount)
  var runningMax = boardValues[0]
  prefixMax[0] = runningMax
  for idx in 1 ..< studentCount:
    if boardValues[idx] > runningMax:
      runningMax = boardValues[idx]
    prefixMax[idx] = runningMax
  var suffixMax = newSeq[int32](studentCount)
  let lastIndex = studentCount - 1
  runningMax = boardValues[lastIndex]
  suffixMax[lastIndex] = runningMax
  for idx in countdown(lastIndex - 1, 0):
    if boardValues[idx] > runningMax:
      runningMax = boardValues[idx]
    suffixMax[idx] = runningMax
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var claimedOverflow = false
  while scanPos < inputData.len:
    let studentNum = int(nextInt32(inputData, scanPos))
    if scanPos >= inputData.len and studentNum == 0:
      break
    let claimedValue = nextInt64Clamped(inputData, scanPos, claimedOverflow)
    if studentNum == 0 and (not claimedOverflow and claimedValue == 0):
      break
    let studentIdx = studentNum - 1
    let boardValue = boardValues[studentIdx]
    let leftPos = findLeftmostAtLeast(prefixMax, studentIdx, boardValue)
    let rightPos = findRightmostAtLeast(suffixMax, studentIdx, lastIndex, boardValue)
    let leftDist = studentIdx - leftPos
    let rightDist = rightPos - studentIdx
    var bestDist = leftDist
    if rightDist > bestDist:
      bestDist = rightDist
    let maxVismin = int64(bestDist) * int64(boardValue)
    if claimedOverflow or claimedValue > maxVismin:
      outputBuffer.add "Not possible\n"
    elif claimedValue == maxVismin:
      outputBuffer.add "Maximum\n"
    else:
      appendInt64(outputBuffer, maxVismin - claimedValue)
      outputBuffer.add '\n'
    flushOutput(outputBuffer, false)
  flushOutput(outputBuffer, true)

solve()
