{.push checks: off.}
{.passC: "-O3".}

const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const julianEpochOffset = 2
const weekdayEpochOffset = 3
const daysPerGregorianEra = 146097
const daysPerJulianEra = 1461
const gregorianEraYears = 400
const julianEraYears = 4
const daysPerStandardYear = 365
const daysPerWeek = 7
const marchShiftOffset = 3
const janFebShiftOffset = 9
const dayNames = [
  "Sunday", "Monday", "Tuesday", "Wednesday",
  "Thursday", "Friday", "Saturday"
]
const monthNames = [
  "", "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December"
]

proc isGregorianLeap(yearNumber: int): bool =
  (yearNumber mod 4 == 0 and yearNumber mod 100 != 0) or
    (yearNumber mod 400 == 0)

proc isValidGregorianDate(yearNumber, monthNumber, dayNumber: int): bool =
  not (monthNumber == 2 and dayNumber == 29 and not isGregorianLeap(yearNumber))

proc gregorianToDay(yearNumber, monthNumber, dayNumber: int): int =
  let shiftedYear = yearNumber - (if monthNumber <= 2: 1 else: 0)
  let shiftedMonth =
    if monthNumber > 2: monthNumber - marchShiftOffset
    else: monthNumber + janFebShiftOffset
  let dayOfYear = (153 * shiftedMonth + 2) div 5 + dayNumber - 1
  let era = shiftedYear div gregorianEraYears
  let yearOfEra = shiftedYear - era * gregorianEraYears
  let dayOfEra =
    yearOfEra * daysPerStandardYear + yearOfEra div 4 -
    yearOfEra div 100 + dayOfYear
  era * daysPerGregorianEra + dayOfEra

proc julianToDay(yearNumber, monthNumber, dayNumber: int): int =
  let shiftedYear = yearNumber - (if monthNumber <= 2: 1 else: 0)
  let shiftedMonth =
    if monthNumber > 2: monthNumber - marchShiftOffset
    else: monthNumber + janFebShiftOffset
  let dayOfYear = (153 * shiftedMonth + 2) div 5 + dayNumber - 1
  let era = shiftedYear div julianEraYears
  let yearOfEra = shiftedYear - era * julianEraYears
  let dayOfEra = yearOfEra * daysPerStandardYear + dayOfYear
  era * daysPerJulianEra + dayOfEra - julianEpochOffset

proc dayToGregorian(dayNumber: int, yearNumber, monthNumber, dayOfMonth: var int) =
  let era = dayNumber div daysPerGregorianEra
  let dayOfEra = dayNumber - era * daysPerGregorianEra
  let yearOfEra = (
    dayOfEra - dayOfEra div 1460 + dayOfEra div 36524 -
    dayOfEra div 146096
  ) div daysPerStandardYear
  let shiftedYear = yearOfEra + era * gregorianEraYears
  let dayOfYear =
    dayOfEra - (daysPerStandardYear * yearOfEra + yearOfEra div 4 -
    yearOfEra div 100)
  let shiftedMonth = (5 * dayOfYear + 2) div 153
  dayOfMonth = dayOfYear - (153 * shiftedMonth + 2) div 5 + 1
  monthNumber =
    if shiftedMonth < 10: shiftedMonth + marchShiftOffset
    else: shiftedMonth - janFebShiftOffset
  yearNumber = shiftedYear + (if monthNumber <= 2: 1 else: 0)

proc dayToJulian(dayNumber: int, yearNumber, monthNumber, dayOfMonth: var int) =
  let shiftedDay = dayNumber + julianEpochOffset
  let era = shiftedDay div daysPerJulianEra
  let dayOfEra = shiftedDay - era * daysPerJulianEra
  let yearOfEra = (dayOfEra - dayOfEra div 1460) div daysPerStandardYear
  let shiftedYear = yearOfEra + era * julianEraYears
  let dayOfYear = dayOfEra - daysPerStandardYear * yearOfEra
  let shiftedMonth = (5 * dayOfYear + 2) div 153
  dayOfMonth = dayOfYear - (153 * shiftedMonth + 2) div 5 + 1
  monthNumber =
    if shiftedMonth < 10: shiftedMonth + marchShiftOffset
    else: shiftedMonth - janFebShiftOffset
  yearNumber = shiftedYear + (if monthNumber <= 2: 1 else: 0)

proc readAllStdin(): string =
  var readChunk = newString(readChunkBytes)
  var inputData = newStringOfCap(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLength = inputData.len
    inputData.setLen(previousLength + bytesRead)
    copyMem(addr inputData[previousLength], addr readChunk[0], bytesRead)
  inputData

proc skipWhitespace(inputData: string, scanPos: var int) =
  let totalBytes = inputData.len
  while scanPos < totalBytes and inputData[scanPos] <= ' ':
    inc scanPos

proc skipWord(inputData: string, scanPos: var int) =
  let totalBytes = inputData.len
  while scanPos < totalBytes and inputData[scanPos] > ' ':
    inc scanPos

proc parseWeekday(inputData: string, scanPos: var int): int =
  let firstChar = inputData[scanPos]
  let secondChar =
    if scanPos + 1 < inputData.len: inputData[scanPos + 1] else: '\0'
  skipWord(inputData, scanPos)
  case firstChar
  of 'S':
    if secondChar == 'u': 0 else: 6
  of 'M':
    1
  of 'T':
    if secondChar == 'u': 2 else: 4
  of 'W':
    3
  else:
    5

proc parseMonth(inputData: string, scanPos: var int): int =
  let firstChar = inputData[scanPos]
  let secondChar =
    if scanPos + 1 < inputData.len: inputData[scanPos + 1] else: '\0'
  let thirdChar =
    if scanPos + 2 < inputData.len: inputData[scanPos + 2] else: '\0'
  skipWord(inputData, scanPos)
  case firstChar
  of 'J':
    if secondChar == 'a': 1
    elif thirdChar == 'n': 6
    else: 7
  of 'F':
    2
  of 'M':
    if thirdChar == 'r': 3 else: 5
  of 'A':
    if secondChar == 'p': 4 else: 8
  of 'S':
    9
  of 'O':
    10
  of 'N':
    11
  else:
    12

proc nextInt(inputData: string, scanPos: var int): int =
  skipWhitespace(inputData, scanPos)
  let totalBytes = inputData.len
  var value = 0
  while scanPos < totalBytes:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    value = value * 10 + digitValue
    inc scanPos
  value

proc solve() =
  let inputData = readAllStdin()
  let totalBytes = inputData.len
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var convertedYear = 0
  var convertedMonth = 0
  var convertedDay = 0
  while true:
    skipWhitespace(inputData, scanPos)
    if scanPos >= totalBytes or inputData[scanPos] == '#':
      break
    let weekdayIndex = parseWeekday(inputData, scanPos)
    let dayNumber = nextInt(inputData, scanPos)
    skipWhitespace(inputData, scanPos)
    let monthNumber = parseMonth(inputData, scanPos)
    let yearNumber = nextInt(inputData, scanPos)
    let gregorianDay = gregorianToDay(yearNumber, monthNumber, dayNumber)
    let matchesGregorian =
      isValidGregorianDate(yearNumber, monthNumber, dayNumber) and
      (gregorianDay + weekdayEpochOffset) mod daysPerWeek == weekdayIndex
    outputBuffer.add dayNames[weekdayIndex]
    outputBuffer.add ' '
    if matchesGregorian:
      dayToJulian(gregorianDay, convertedYear, convertedMonth, convertedDay)
      outputBuffer.add $convertedDay
      outputBuffer.add '*'
    else:
      let julianDay = julianToDay(yearNumber, monthNumber, dayNumber)
      dayToGregorian(julianDay, convertedYear, convertedMonth, convertedDay)
      outputBuffer.add $convertedDay
    outputBuffer.add ' '
    outputBuffer.add monthNames[convertedMonth]
    outputBuffer.add ' '
    outputBuffer.add $convertedYear
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

solve()
