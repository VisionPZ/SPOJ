{.passC: "-O3".}
{.push checks: off, assertions: off, stackTrace: off, lineTrace: off.}

const firstDigitValue = 48
const maxLimit = 1000000
const rootLimit = 1000
const chunkSize = 1 shl 20
const flushBlockBytes = 1 shl 17

var divisorCounts: array[maxLimit + 1, uint8]
var inputChunk: array[chunkSize, char]
var outputChunk: array[flushBlockBytes + 16, char]
var outPos = 0

proc countTrailingZeros(val: uint32): cint {.importc: "__builtin_ctz", nodecl.}

proc buildDivisorCounts() =
  for smallDiv in 1 .. rootLimit:
    let squareVal = smallDiv * smallDiv
    divisorCounts[squareVal] += 1'u8
    var multiple = squareVal + smallDiv
    while multiple <= maxLimit:
      divisorCounts[multiple] += 2'u8
      multiple += smallDiv

proc gcd(firstVal, secondVal: uint32): uint32 {.inline.} =
  var left = firstVal
  var right = secondVal
  if left == 0'u32:
    return right
  if right == 0'u32:
    return left
  let shift = countTrailingZeros(left or right)
  left = left shr countTrailingZeros(left)
  while true:
    right = right shr countTrailingZeros(right)
    if left > right:
      let temp = left
      left = right
      right = temp
    right = right - left
    if right == 0'u32:
      return left shl shift

proc flushOutput() {.inline.} =
  if outPos > 0:
    discard stdout.writeBuffer(addr outputChunk[0], outPos)
    outPos = 0

proc appendCount(countVal: int) {.inline.} =
  if countVal >= 100:
    let rem = countVal - (countVal div 100) * 100
    outputChunk[outPos] = char(firstDigitValue + countVal div 100)
    outputChunk[outPos + 1] = char(firstDigitValue + rem div 10)
    outputChunk[outPos + 2] = char(firstDigitValue + rem mod 10)
    outputChunk[outPos + 3] = '\n'
    outPos += 4
  elif countVal >= 10:
    outputChunk[outPos] = char(firstDigitValue + countVal div 10)
    outputChunk[outPos + 1] = char(firstDigitValue + countVal mod 10)
    outputChunk[outPos + 2] = '\n'
    outPos += 3
  else:
    outputChunk[outPos] = char(firstDigitValue + countVal)
    outputChunk[outPos + 1] = '\n'
    outPos += 2
  if outPos >= flushBlockBytes:
    flushOutput()

buildDivisorCounts()

var hasCount = false
var remainingPairs = 0
var hasFirst = false
var firstVal = 0'u32
var currentVal = 0'u32
var inToken = false

while true:
  let bytesRead = stdin.readBuffer(addr inputChunk[0], chunkSize)
  if bytesRead == 0:
    break
  for i in 0 ..< bytesRead:
    let ch = inputChunk[i]
    if ch >= '0' and ch <= '9':
      currentVal = currentVal * 10'u32 + uint32(ord(ch) - firstDigitValue)
      inToken = true
    elif inToken:
      if not hasCount:
        remainingPairs = int(currentVal)
        hasCount = true
      elif not hasFirst:
        firstVal = currentVal
        hasFirst = true
      else:
        if remainingPairs > 0:
          let common = gcd(firstVal, currentVal)
          appendCount(int(divisorCounts[int(common)]))
          remainingPairs -= 1
        hasFirst = false
      currentVal = 0'u32
      inToken = false

if inToken and hasCount and hasFirst and remainingPairs > 0:
  let common = gcd(firstVal, currentVal)
  appendCount(int(divisorCounts[int(common)]))

flushOutput()
