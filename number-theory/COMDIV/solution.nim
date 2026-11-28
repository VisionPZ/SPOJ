import sequtils

const firstDigitValue = 48
const maxLimit = 1000000
const chunkSize = 1 shl 20
const flushBlockBytes = 1 shl 17

proc buildDivisorCounts(): seq[int] =
  var counts = repeat(1, maxLimit + 1)
  for divisor in 2 .. maxLimit:
    var multiple = divisor
    while multiple <= maxLimit:
      counts[multiple] = counts[multiple] + 1
      multiple = multiple + divisor
  return counts

proc gcd(firstVal, secondVal: int): int =
  var left = firstVal
  var right = secondVal
  while right != 0:
    let rem = left mod right
    left = right
    right = rem
  return left

let divisorCounts = buildDivisorCounts()
var chunk = newString(chunkSize)
var outputBuffer = ""
var hasCount = false
var remainingPairs = 0
var hasFirst = false
var firstVal = 0
var currentVal = 0
var inToken = false

while true:
  let bytesRead = stdin.readBuffer(addr chunk[0], chunkSize)
  if bytesRead == 0:
    break
  for idx in 0 ..< bytesRead:
    let ch = chunk[idx]
    if ch >= '0' and ch <= '9':
      currentVal = currentVal * 10 + int(ch) - firstDigitValue
      inToken = true
    elif inToken:
      if not hasCount:
        remainingPairs = currentVal
        hasCount = true
      elif not hasFirst:
        firstVal = currentVal
        hasFirst = true
      else:
        if remainingPairs > 0:
          let common = gcd(firstVal, currentVal)
          outputBuffer.add $divisorCounts[common]
          outputBuffer.add "\n"
          remainingPairs = remainingPairs - 1
          if outputBuffer.len >= flushBlockBytes:
            stdout.write outputBuffer
            outputBuffer.setLen 0
        hasFirst = false
      currentVal = 0
      inToken = false

if inToken and hasCount and hasFirst and remainingPairs > 0:
  let common = gcd(firstVal, currentVal)
  outputBuffer.add $divisorCounts[common]
  outputBuffer.add "\n"

if outputBuffer.len > 0:
  stdout.write outputBuffer
