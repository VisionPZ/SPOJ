{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const noValue = 1 shl 30

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc ensureLength[T](data: var seq[T], needed: int) =
  if data.len < needed:
    data.setLen(needed)

proc ensureNoValue(data: var seq[int], needed: int) =
  let oldLength = data.len
  if oldLength < needed:
    data.setLen(needed)
    for index in oldLength..<needed:
      data[index] = noValue

var image = newSeq[int](0)
var seen = newSeq[bool](0)
var cycleLength = newSeq[int](0)
var smallestInLength = newSeq[int](0)
var bestValue = newSeq[int](0)
var resultValue = newSeq[int](0)
var usedLengths = newSeq[int](0)

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0..<caseCount:
  let size = nextInt(inputData, scanPos)
  let bound = size + 1
  ensureLength(image, bound)
  ensureLength(seen, bound)
  ensureLength(cycleLength, bound)
  ensureNoValue(smallestInLength, bound)
  ensureNoValue(bestValue, bound)
  ensureLength(resultValue, bound)
  for index in 1..size:
    image[index] = nextInt(inputData, scanPos)
    seen[index] = false
    resultValue[index] = 0
  usedLengths.setLen(0)
  for start in 1..size:
    if not seen[start]:
      var length = 0
      var smallest = noValue
      var walker = start
      while not seen[walker]:
        seen[walker] = true
        if walker < smallest:
          smallest = walker
        walker = image[walker]
        length += 1
      walker = start
      for step in 0..<length:
        cycleLength[walker] = length
        walker = image[walker]
      if smallestInLength[length] == noValue:
        usedLengths.add length
      if smallest < smallestInLength[length]:
        smallestInLength[length] = smallest
  for length in usedLengths:
    var multiple = length
    while multiple <= size:
      if smallestInLength[length] < bestValue[multiple]:
        bestValue[multiple] = smallestInLength[length]
      multiple += length
  for start in 1..size:
    if resultValue[start] == 0:
      let length = cycleLength[start]
      var walker = start
      var value = bestValue[length]
      for step in 0..<length:
        resultValue[walker] = value
        walker = image[walker]
        value = image[value]
  for index in 1..size:
    appendOutput($resultValue[index])
    if index < size:
      outputBuffer.add ' '
  outputBuffer.add '\n'
  for length in usedLengths:
    smallestInLength[length] = noValue
    var multiple = length
    while multiple <= size:
      bestValue[multiple] = noValue
      multiple += length

stdout.write outputBuffer
outputBuffer.setLen 0
