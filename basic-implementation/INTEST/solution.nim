{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const chunkSize = 1 shl 20

var chunk = newString(chunkSize)
var stage = 0
var remainingCount = 0
var divisor = 0
var divisibleCount = 0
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
      if stage == 0:
        remainingCount = currentVal
        stage = 1
      elif stage == 1:
        divisor = currentVal
        stage = 2
      else:
        if remainingCount > 0:
          if currentVal mod divisor == 0:
            divisibleCount = divisibleCount + 1
          remainingCount = remainingCount - 1
      currentVal = 0
      inToken = false

if inToken and stage == 2 and remainingCount > 0:
  if currentVal mod divisor == 0:
    divisibleCount = divisibleCount + 1

stdout.write $divisibleCount & "\n"
