# DOUTI — Double Time (SPOJ)

https://www.spoj.com/problems/DOUTI/

## Problem

Each input line gives a weekday name and a calendar date in either the Julian (old style) or Gregorian (new style) calendar. Identify which calendar produced that date, then print the same physical day in the other calendar.

Input lines follow the shape `Weekday Day Month Year`, using capitalized weekday and month names. Input dates fall between `1 January 1600` and `31 December 2099`, though converted outputs can cross into `1599` or `2100`. A line containing `#` ends the input.

Print one converted line per input line, separated by single spaces. Append `*` directly after the day number when the output date is in the Julian calendar.

This table lists the stated input bounds and judge limits.

| Item | Value |
| :--- | :--- |
| Input date range | `1 January 1600` to `31 December 2099` |
| Converted output range | Can fall outside `1600` to `2099` |
| Anchor rule | `4 October 1582` (Julian) precedes `15 October 1582` (Gregorian) |
| Terminator | Single `#` line |
| Time limit | `4.615 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The program reads valid dates until `#` and emits one converted line for each date.

Sample input:

```text
Saturday 29 August 1992
Saturday 16 August 1992
Wednesday 19 December 1991
Monday 1 January 1900
#
```

Sample output:

```text
Saturday 16* August 1992
Saturday 29 August 1992
Wednesday 1 January 1992
Monday 20* December 1899
```

## Idea

Think of both calendars as two numbered rulers laid over the same strip of physical days. Convert every date into a day count from `1 March 0000` (Gregorian). Match the weekday to pick the ruler, then read the same count off the other ruler.

This method uses closed-form calendar math with a fixed `O(1)` cost per input line. A naive day-by-day walk between years wastes work on every date, while fixed offset tables invite boundary mistakes at century leaps.

Closed-form day numbers handle every leap rule and year crossing in constant time.

## Why It Works

1. Both calendars agree on the weekday of every physical day.
2. In the Gregorian calendar, `15 October 1582` equals `5 October 1582` in the Julian calendar, fixing the constant alignment offset.
3. Moving March to month `0` places `29 February` at the end of the year, removing mid-year leap branches.
4. Across `1 January 1600` to `31 December 2099`, the gap between Gregorian and Julian dates stays in `{10, 11, 12, 13}` days.
5. None of `{10, 11, 12, 13}` is divisible by `7`, so the two calendars never assign the same weekday to the same numeric date.
6. Guarding `isValidGregorianDate` stops non-existent dates such as `29 February 1700` from ever matching the Gregorian calendar.

This table defines every term used by the date conversion equations.

| Term | Meaning |
| :--- | :--- |
| `shiftedYear` | Year number adjusted down by `1` for January and February |
| `shiftedMonth` | Month index `0..11` starting at March (`0`) and ending at February (`11`) |
| `dayOfYear` | Zero-based day index within the March-based year (`0..365`) |
| `gregorianEraYears` | `400`-year Gregorian cycle spanning `146097` days |
| `julianEraYears` | `4`-year Julian cycle spanning `1461` days |
| `julianEpochOffset` | Constant shift `2` aligning both day counts at `15 October 1582` (Gregorian) |
| `weekdayEpochOffset` | Constant shift `3` because day `0` (`1 March 0000` Gregorian) is Wednesday |

Each formula maps a calendar date to one shared day index and back in constant integer arithmetic.

The worked examples below show four sample and boundary conversions with exact intermediate day counts.

| Input line | `gregorianDay` | Gregorian weekday | `julianDay` | Julian weekday | Output line |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `Saturday 29 August 1992` | `727744` | `Saturday` | `727757` | `Friday` | `Saturday 16* August 1992` |
| `Wednesday 19 December 1991` | `727490` | `Thursday` | `727503` | `Wednesday` | `Wednesday 1 January 1992` |
| `Monday 1 January 1900` | `693901` | `Monday` | `693913` | `Saturday` | `Monday 20* December 1899` |
| `Thursday 29 February 1700` | `620912` (invalid) | `Monday` | `620922` | `Thursday` | `Thursday 11 March 1700` |

Every row resolves uniquely because only the true source calendar matches the given weekday and leap rule.

## Code

Role: compiler pragmas, I/O buffer constants, calendar cycle constants, and output name tables.

```nim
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
```

These constants eliminate repeated literals across parsing, conversion, and buffered output. The `1 shl 16` read chunk and `1 shl 18` write flush cap memory use while avoiding per-line system calls.

Role: Gregorian leap checks and forward date-to-day conversions for both calendars.

```nim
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
```

Both converters shift March to month `0` so `dayOfYear` stays branch-free across leap days. `isValidGregorianDate` blocks dates like `29 February 1700` from matching the Gregorian rule; each call runs in `O(1)` time.

Role: inverse conversions from the shared day count back to Gregorian and Julian dates.

```nim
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
```

Subtracting the leap-day terms inside `yearOfEra` keeps `dayOfEra` exact even on the final day of a cycle. Both inverse procedures run in `O(1)` time and handle cross-year shifts such as `1599` and `2100` automatically.

Role: bulk stdin reader and allocation-free token scanners.

```nim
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
```

`readAllStdin` pulls raw bytes in `64 KiB` chunks into one string `inputData`, avoiding per-line read overhead. `scanPos` walks `inputData` once, skipping tabs, spaces, carriage returns, and blank lines without allocating token strings.

Role: main conversion loop with block-buffered output flushing.

```nim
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
```

The loop halts at `#` or end of input, ignoring any trailing bytes after `#`. `outputBuffer` flushes every `256 KiB` and once at the end, keeping output memory bounded.

## Complexity

Let `L` be the number of input lines and `B` be the total input byte length.

This table breaks down time and space cost by phase.

| Phase | Time | Space |
| :--- | :---: | :---: |
| Bulk input read | `O(B)` | `O(B)` |
| Line scanning and dispatch | `O(B)` | `O(1)` |
| Date conversion per line | `O(1)` | `O(1)` |
| Buffered output formatting | `O(L)` | `O(flushBlockBytes)` |
| Total | `O(B)` | `O(B)` |

A naive year-by-year stepping loop spends `O(Y)` work per date instead of `O(1)`.

The program finishes in linear `O(B)` time with constant work per date.
