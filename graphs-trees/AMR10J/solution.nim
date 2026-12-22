{.push checks: off.}
{.passC: "-O3".}

const
  modValue = 1_000_000_007'i64
  flushThreshold = 1 shl 18

var
  outputBuf: string

proc readAllInput(): string =
  const chunkSize = 1 shl 16
  var inputData = newString(chunkSize)
  var totalRead = 0
  while true:
    if totalRead + chunkSize > inputData.len:
      inputData.setLen(inputData.len * 2)
    let got = stdin.readBuffer(addr inputData[totalRead], chunkSize)
    if got <= 0:
      break
    totalRead += got
  inputData.setLen(totalRead)
  result = inputData

proc nextInt(inputData: string, cursor: var int): int =
  let totalLen = inputData.len
  while cursor < totalLen and ord(inputData[cursor]) <= 32:
    inc cursor
  var sign = 1
  if cursor < totalLen and inputData[cursor] == '-':
    sign = -1
    inc cursor
  var parsed = 0
  while cursor < totalLen and inputData[cursor] >= '0' and inputData[cursor] <= '9':
    parsed = parsed * 10 + (ord(inputData[cursor]) - ord('0'))
    inc cursor
  result = parsed * sign

proc flushOutput() =
  if outputBuf.len > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputBuf.len)
    outputBuf.setLen(0)

proc appendInt64(value: int64) =
  if value == 0'i64:
    outputBuf.add('0')
    return
  var num = value
  var digits: array[24, char]
  var count = 0
  while num > 0'i64:
    digits[count] = char(ord('0') + int(num mod 10'i64))
    num = num div 10'i64
    inc count
  while count > 0:
    dec count
    outputBuf.add(digits[count])

proc solveCase(chemicalCount, boxCount: int, conflict: seq[int]): int64 =
  let base = int64(boxCount - 1)
  var powBase = newSeq[int64](chemicalCount + 1)
  powBase[0] = 1'i64
  for step in 1..chemicalCount:
    powBase[step] = (powBase[step - 1] * base) mod modValue
  var visitStamp = newSeq[int](chemicalCount)
  var stepIndex = newSeq[int](chemicalCount)
  var ways = 1'i64
  var nonCycleCount = chemicalCount
  for start in 0..<chemicalCount:
    if visitStamp[start] != 0:
      continue
    let mark = start + 1
    var node = start
    var depth = 0
    while visitStamp[node] == 0:
      visitStamp[node] = mark
      stepIndex[node] = depth
      inc depth
      node = conflict[node]
    if visitStamp[node] == mark:
      let cycleLen = depth - stepIndex[node]
      nonCycleCount -= cycleLen
      var cycleWays = powBase[cycleLen]
      if (cycleLen and 1) == 0:
        cycleWays = (cycleWays + base) mod modValue
      else:
        cycleWays = (cycleWays - base + modValue) mod modValue
      ways = (ways * cycleWays) mod modValue
  result = (ways * powBase[nonCycleCount]) mod modValue

proc main() =
  let inputData = readAllInput()
  var cursor = 0
  let testCount = nextInt(inputData, cursor)
  for caseIdx in 0..<testCount:
    let chemicalCount = nextInt(inputData, cursor)
    let boxCount = nextInt(inputData, cursor)
    var conflict = newSeq[int](chemicalCount)
    for i in 0..<chemicalCount:
      conflict[i] = nextInt(inputData, cursor)
    let answer = solveCase(chemicalCount, boxCount, conflict)
    appendInt64(answer)
    outputBuf.add('\n')
    if outputBuf.len >= flushThreshold:
      flushOutput()
  flushOutput()

main()
