{.push checks: off.}
{.passC: "-O3".}

const
  maxCities = 2000
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

proc readNextInt(inputData: string; scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return value

proc solve(cityCount: int) =
  if cityCount < 4:
    return
  var citySuffix: array[maxCities + 1, array[10, char]]
  var citySuffixLen: array[maxCities + 1, int]
  var digitScratch: array[4, char]
  for city in 1 .. cityCount:
    var remaining = city
    var digitCount = 0
    while remaining > 0:
      digitScratch[digitCount] = char(firstDigitValue + (remaining mod 10))
      remaining = remaining div 10
      inc digitCount
    for pos in 0 ..< digitCount:
      citySuffix[city][pos] = digitScratch[digitCount - 1 - pos]
    citySuffix[city][digitCount] = ' '
    citySuffix[city][digitCount + 1] = '1'
    citySuffix[city][digitCount + 2] = ' '
    citySuffix[city][digitCount + 3] = '2'
    citySuffix[city][digitCount + 4] = '\n'
    citySuffixLen[city] = digitCount + 5

  var outputBuffer: array[flushBlockBytes + 64, char]
  var bufferPos = 0

  for firstCity in 3 .. cityCount - 1:
    let prefixLen = citySuffixLen[firstCity] - 4
    var prefix: array[5, char]
    copyMem(addr prefix[0], addr citySuffix[firstCity][0], prefixLen)
    for secondCity in firstCity + 1 .. cityCount:
      let suffixLen = citySuffixLen[secondCity]
      copyMem(addr outputBuffer[bufferPos], addr prefix[0], prefixLen)
      bufferPos += prefixLen
      copyMem(addr outputBuffer[bufferPos], addr citySuffix[secondCity][0], suffixLen)
      bufferPos += suffixLen
      if bufferPos >= flushBlockBytes:
        discard stdout.writeBuffer(addr outputBuffer[0], bufferPos)
        bufferPos = 0

  let lastLen = citySuffixLen[cityCount] - 5
  for secondCity in 3 .. cityCount - 1:
    outputBuffer[bufferPos] = '2'
    outputBuffer[bufferPos + 1] = ' '
    bufferPos += 2
    let midLen = citySuffixLen[secondCity] - 4
    copyMem(addr outputBuffer[bufferPos], addr citySuffix[secondCity][0], midLen)
    bufferPos += midLen
    outputBuffer[bufferPos] = '1'
    outputBuffer[bufferPos + 1] = ' '
    bufferPos += 2
    copyMem(addr outputBuffer[bufferPos], addr citySuffix[cityCount][0], lastLen)
    bufferPos += lastLen
    outputBuffer[bufferPos] = '\n'
    inc bufferPos
    if bufferPos >= flushBlockBytes:
      discard stdout.writeBuffer(addr outputBuffer[0], bufferPos)
      bufferPos = 0

  if bufferPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], bufferPos)

proc main() =
  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add ' '
  var scanPos = 0
  let cityCount = readNextInt(inputData, scanPos)
  solve(cityCount)

main()
