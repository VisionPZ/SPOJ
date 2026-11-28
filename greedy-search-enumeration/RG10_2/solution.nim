const firstDigitValue = 48
const minutesPerHour = 60
const minutesPerDay = 24 * 60
const flushBlockBytes = 1 shl 17

proc nextInt(inputData: string, scanPos: var int, found: var bool): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  if scanPos >= inputData.len:
    found = false
    return 0
  found = true
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos = scanPos + 1
  return value

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
var outputBuffer = ""
while true:
  var hasHour = false
  var hasMinute = false
  let hours = nextInt(inputData, scanPos, hasHour)
  let minutes = nextInt(inputData, scanPos, hasMinute)
  if not hasHour or not hasMinute:
    break
  if hours == 0 and minutes == 0:
    break
  let remaining = minutesPerDay - (hours * minutesPerHour + minutes)
  outputBuffer.add $remaining
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
