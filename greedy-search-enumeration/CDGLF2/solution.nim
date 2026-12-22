{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkSize = 1 shl 18
  OutputFlushLimit = 1 shl 18

proc readAllInput(): string =
  result = ""
  var chunk: array[ReadChunkSize, char]
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], ReadChunkSize)
    if bytesRead <= 0:
      break
    let previousLen = result.len
    result.setLen(previousLen + bytesRead)
    copyMem(addr result[previousLen], addr chunk[0], bytesRead)

proc nextInt64(data: string, cursor: var int, parsed: var int64): bool =
  let totalLen = data.len
  while cursor < totalLen and data[cursor] <= ' ':
    inc cursor
  if cursor >= totalLen:
    return false
  var isNegative = false
  if data[cursor] == '-':
    isNegative = true
    inc cursor
  elif data[cursor] == '+':
    inc cursor
  var accumulator = 0'i64
  while cursor < totalLen and data[cursor] >= '0' and data[cursor] <= '9':
    accumulator = accumulator * 10'i64 + int64(ord(data[cursor]) - ord('0'))
    inc cursor
  if isNegative:
    accumulator = -accumulator
  parsed = accumulator
  return true

proc appendInt64(buffer: var string, value: int64) =
  if value == 0'i64:
    buffer.add('0')
    return
  var remaining = value
  if remaining < 0'i64:
    buffer.add('-')
    remaining = -remaining
  var digits: array[24, char]
  var digitCount = 0
  while remaining > 0'i64:
    digits[digitCount] = chr(ord('0') + int(remaining mod 10'i64))
    remaining = remaining div 10'i64
    inc digitCount
  while digitCount > 0:
    dec digitCount
    buffer.add(digits[digitCount])

proc solve() =
  let inputData = readAllInput()
  var cursor = 0
  var testCountRaw = 0'i64
  if not nextInt64(inputData, cursor, testCountRaw):
    return
  let testCount = int(testCountRaw)
  var distances: seq[int64] = @[]
  var bestByDist: seq[int64] = @[]
  var outputBuffer = newStringOfCap(OutputFlushLimit + 64)
  for caseIndex in 0 ..< testCount:
    var siteCountRaw = 0'i64
    var maxDistanceRaw = 0'i64
    if not nextInt64(inputData, cursor, siteCountRaw):
      break
    if not nextInt64(inputData, cursor, maxDistanceRaw):
      break
    let siteCount = int(siteCountRaw)
    if siteCount > distances.len:
      distances.setLen(siteCount)
    for siteIndex in 0 ..< siteCount:
      var distValue = 0'i64
      if not nextInt64(inputData, cursor, distValue):
        break
      distances[siteIndex] = distValue
    var halfCapacity = 0
    if maxDistanceRaw > 0'i64:
      halfCapacity = int(maxDistanceRaw div 2'i64)
    if halfCapacity + 1 > bestByDist.len:
      bestByDist.setLen(halfCapacity + 1)
    for used in 0 .. halfCapacity:
      bestByDist[used] = 0'i64
    var freePoints = 0'i64
    for siteIndex in 0 ..< siteCount:
      var bagPoints = 0'i64
      if not nextInt64(inputData, cursor, bagPoints):
        break
      if bagPoints <= 0'i64:
        continue
      let siteDist = distances[siteIndex]
      if siteDist == 0'i64:
        freePoints += bagPoints
        continue
      if siteDist < 0'i64 or siteDist > int64(halfCapacity):
        continue
      let weight = int(siteDist)
      for used in countdown(halfCapacity, weight):
        let candidate = bestByDist[used - weight] + bagPoints
        if candidate > bestByDist[used]:
          bestByDist[used] = candidate
    let bestTotal = freePoints + bestByDist[halfCapacity]
    appendInt64(outputBuffer, bestTotal)
    outputBuffer.add('\n')
    if outputBuffer.len >= OutputFlushLimit:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
