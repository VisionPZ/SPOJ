{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const chunkSize = 1 shl 20

var chunk = newString(chunkSize)
var hasCount = false
var remainingCount = 0
var xorSum = 0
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
        remainingCount = currentVal
        hasCount = true
      elif remainingCount > 0:
        xorSum = xorSum xor currentVal
        remainingCount = remainingCount - 1
      currentVal = 0
      inToken = false

if inToken and hasCount and remainingCount > 0:
  xorSum = xorSum xor currentVal

stdout.write $xorSum & "\n"
