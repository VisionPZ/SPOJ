{.push checks: off.}
{.passC: "-O3".}

const
  flushLimit = 1 shl 18
  chunkBytes = 1 shl 16

proc readAllInput(): string =
  var data = newString(chunkBytes)
  var used = 0
  while true:
    if used + chunkBytes > data.len:
      data.setLen(data.len * 2)
    let bytesRead = stdin.readBuffer(addr data[used], chunkBytes)
    if bytesRead == 0:
      break
    used += bytesRead
  data.setLen(used)
  result = data

proc readInt(data: string; cursor: var int): int =
  let limit = data.len
  while cursor < limit and data[cursor] <= ' ':
    inc cursor
  var value = 0
  while cursor < limit and data[cursor] >= '0' and data[cursor] <= '9':
    value = value * 10 + (ord(data[cursor]) - ord('0'))
    inc cursor
  result = value

proc flushOutput(buffer: var string) =
  if buffer.len > 0:
    discard stdout.writeBuffer(addr buffer[0], buffer.len)
    buffer.setLen(0)

proc appendInt(buffer: var string; value: int) =
  if value == 0:
    buffer.add('0')
    return
  var digits: array[20, char]
  var count = 0
  var current = value
  while current > 0:
    digits[count] = chr(ord('0') + (current mod 10))
    current = current div 10
    inc count
  while count > 0:
    dec count
    buffer.add(digits[count])

proc solve() =
  let inputData = readAllInput()
  var cursor = 0
  while cursor < inputData.len and inputData[cursor] <= ' ':
    inc cursor
  if cursor >= inputData.len:
    return
  let caseCount = readInt(inputData, cursor)
  var prefixSums: array[105, int]
  var bestYours: array[105, int]
  var outputBuffer = newStringOfCap(flushLimit)
  for caseIndex in 0 ..< caseCount:
    let taskCount = readInt(inputData, cursor)
    prefixSums[0] = 0
    for i in 1 .. taskCount:
      prefixSums[i] = prefixSums[i - 1] + readInt(inputData, cursor)
    let totalWork = prefixSums[taskCount]
    bestYours[taskCount] = 0
    var startPos = taskCount - 1
    while startPos >= 0:
      let startSum = prefixSums[startPos]
      var bestValue = 0
      var splitPos = startPos + 1
      for endPos in (startPos + 1) .. taskCount:
        let threshold = startSum + prefixSums[endPos]
        while splitPos <= taskCount and prefixSums[splitPos] * 2 <= threshold:
          inc splitPos
        if splitPos > taskCount:
          break
        if splitPos <= endPos:
          let candidate = (prefixSums[endPos] - prefixSums[splitPos]) + bestYours[endPos]
          if candidate > bestValue:
            bestValue = candidate
      bestYours[startPos] = bestValue
      dec startPos
    let yourWork = bestYours[0]
    let lingatesWork = totalWork - yourWork
    appendInt(outputBuffer, lingatesWork)
    outputBuffer.add(' ')
    appendInt(outputBuffer, yourWork)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushLimit:
      flushOutput(outputBuffer)
  flushOutput(outputBuffer)

solve()
