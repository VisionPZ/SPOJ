{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 17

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

proc appendInt(buffer: var string, value: int) =
  var digits: array[32, char]
  var count = 0
  var rem = value
  if rem == 0:
    buffer.add '0'
    return
  while rem > 0:
    let nextRem = rem div 10
    digits[count] = chr(firstDigitValue + (rem - nextRem * 10))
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
  let bankCount = nextInt(inputData, scanPos)
  if bankCount < 2:
    return
  let remBytes = inputData.len - scanPos
  var counts = newSeq[int32](remBytes + 2)
  counts[0] = int32(bankCount)
  var lowestValue = 0
  var secondValue = 0
  var idx = scanPos
  let totalBytes = inputData.len
  while idx < totalBytes:
    let ch = inputData[idx]
    if ch == '1':
      dec counts[lowestValue]
      inc counts[lowestValue + 1]
      if lowestValue == secondValue:
        if counts[lowestValue] == 1:
          inc secondValue
      else:
        inc lowestValue
    elif ch == '2':
      dec counts[secondValue]
      inc counts[secondValue + 1]
      if lowestValue == secondValue:
        if counts[secondValue] == 1:
          inc secondValue
      elif counts[secondValue] == 0:
        inc secondValue
    inc idx
  var outputBuffer = newStringOfCap(flushBlockBytes)
  appendInt(outputBuffer, lowestValue)
  outputBuffer.add ' '
  appendInt(outputBuffer, secondValue)
  outputBuffer.add '\n'
  flushOutput(outputBuffer, true)

solve()
