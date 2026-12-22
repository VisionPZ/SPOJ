{.push checks: off.}
{.passC: "-O3".}

const
  ModValue: int32 = 100000007
  InputInitCap = 1 shl 16
  OutputCap = 1 shl 18

var
  inputData: seq[char]
  inputLen = 0
  readPos = 0
  outputBuf: array[OutputCap, char]
  outputLen = 0

proc readAllStdin() =
  inputData = newSeq[char](InputInitCap)
  inputLen = 0
  while true:
    if inputLen == inputData.len:
      inputData.setLen(inputData.len shl 1)
    let avail = inputData.len - inputLen
    let bytesRead = stdin.readBuffer(addr inputData[inputLen], avail)
    if bytesRead <= 0:
      break
    inputLen += bytesRead

proc readNextInt(): int =
  while readPos < inputLen and inputData[readPos] <= ' ':
    inc readPos
  if readPos >= inputLen:
    return -1
  var isNegative = false
  if inputData[readPos] == '-':
    isNegative = true
    inc readPos
  var parsed = 0
  while readPos < inputLen and inputData[readPos] >= '0' and inputData[readPos] <= '9':
    parsed = parsed * 10 + (ord(inputData[readPos]) - ord('0'))
    inc readPos
  if isNegative:
    return -parsed
  return parsed

proc flushOutput() =
  if outputLen > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputLen)
    outputLen = 0

proc writeIntLine(value: int32) =
  if outputLen > OutputCap - 24:
    flushOutput()
  var current = value
  if current == 0:
    outputBuf[outputLen] = '0'
    inc outputLen
  else:
    var digits: array[16, char]
    var digitCount = 0
    while current > 0:
      let nextVal = current div 10
      digits[digitCount] = chr(ord('0') + int(current - nextVal * 10))
      inc digitCount
      current = nextVal
    while digitCount > 0:
      dec digitCount
      outputBuf[outputLen] = digits[digitCount]
      inc outputLen
  outputBuf[outputLen] = '\n'
  inc outputLen

proc solve() =
  readAllStdin()
  let testCount = readNextInt()
  if testCount <= 0:
    return
  var queries = newSeq[int](testCount)
  var queryCount = 0
  var maxTarget = 0
  while queryCount < testCount:
    let targetN = readNextInt()
    if targetN < 0:
      break
    queries[queryCount] = targetN
    inc queryCount
    if targetN > maxTarget:
      maxTarget = targetN
  if queryCount == 0:
    return
  var prefixWays = newSeq[int32](maxTarget + 1)
  if maxTarget >= 2:
    for index in 2 .. maxTarget:
      prefixWays[index] = 1
    let thirdLimit = maxTarget div 3
    let halfLimit = maxTarget div 2
    for divisor in 2 .. thirdLimit:
      var runningVal = prefixWays[divisor]
      var multiple = divisor + divisor
      while multiple <= maxTarget:
        var combined = prefixWays[multiple] + runningVal
        if combined >= ModValue:
          combined -= ModValue
        prefixWays[multiple] = combined
        runningVal = combined
        multiple += divisor
    var pairStart = thirdLimit + 1
    if pairStart < 2:
      pairStart = 2
    for divisor in pairStart .. halfLimit:
      let doubled = divisor + divisor
      var combined = prefixWays[doubled] + prefixWays[divisor]
      if combined >= ModValue:
        combined -= ModValue
      prefixWays[doubled] = combined
  for index in 0 ..< queryCount:
    writeIntLine(prefixWays[queries[index]])
  flushOutput()

solve()
