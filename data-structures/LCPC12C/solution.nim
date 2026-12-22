{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 17
const modBase = 835454957'i32
const stepAddend = 13'i32
const maxRingSize = 50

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

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + ord(data[pos]) - firstDigitValue
    inc pos
  result = value

proc appendInt(buffer: var string, value: int64) =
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

proc solve() =
  let inputData = readStdinAll()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var ring: array[maxRingSize, int32]
  var minStack = newSeq[int32](0)
  var stackCap = 0
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 1 .. caseCount:
    let dayCount = nextInt(inputData, scanPos)
    let ringSize = nextInt(inputData, scanPos)
    for i in 0 ..< ringSize:
      ring[i] = int32(nextInt(inputData, scanPos))
    if dayCount + 1 > stackCap:
      stackCap = dayCount + 1
      minStack.setLen(stackCap)
    minStack[0] = modBase
    var stackTop = 0
    var ringIndex = 0
    var totalSum: int64 = 0
    for day in 0 ..< dayCount:
      let currentValue = ring[ringIndex]
      var nextIndex = ringIndex + 1
      if nextIndex == ringSize:
        nextIndex = 0
      var nextValue = (currentValue xor ring[nextIndex]) + stepAddend
      if nextValue >= modBase:
        nextValue -= modBase
      ring[ringIndex] = nextValue
      ringIndex = nextIndex
      let action = currentValue mod 3
      if action == 0:
        if stackTop > 0:
          totalSum += int64(minStack[stackTop])
      elif action == 1:
        if stackTop > 0:
          dec stackTop
      else:
        let prevMin = minStack[stackTop]
        inc stackTop
        if currentValue < prevMin:
          minStack[stackTop] = currentValue
        else:
          minStack[stackTop] = prevMin
    appendInt(outputBuffer, int64(caseIndex))
    outputBuffer.add '.'
    outputBuffer.add ' '
    appendInt(outputBuffer, totalSum)
    outputBuffer.add '\n'
    flushOutput(outputBuffer, false)
  flushOutput(outputBuffer, true)

solve()
