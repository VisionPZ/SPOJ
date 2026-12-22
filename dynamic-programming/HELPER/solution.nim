{.push checks: off.}
{.passC: "-O3".}

const
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FlushMargin = 64
  FirstDigitCode = 48
  MinutesPerDay = 1440
  MinutesPerHour = 60
  MaxSubjects = 100
  MaxStudents = 100
  BusySegmentCount = 4
  UnreachableProfit = -1'i64

type
  Task = object
    studentIndex: int
    duration: int
    deadline: int
    profit: int64

var
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int
  digitScratch: array[32, char]
  subjectNames: array[MaxSubjects, string]
  subjectDurations: array[MaxSubjects, int]
  isBusyMinute: array[MinutesPerDay, bool]
  freePerDay: array[MinutesPerDay, int]
  freePrefix: array[MinutesPerDay + 1, int]
  tasks: array[MaxStudents, Task]
  chosenOrder: array[MaxStudents, int]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readToken(token: var string): bool =
  token.setLen 0
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  while true:
    token.add ch
    if not nextByte(ch):
      break
    if ch <= ' ':
      break
  return true

proc parseInt(token: string): int =
  var acc = 0
  for idx in 0 ..< token.len:
    acc = acc * 10 + (int(token[idx]) - FirstDigitCode)
  return acc

proc parseInt64(token: string): int64 =
  var acc = 0'i64
  for idx in 0 ..< token.len:
    acc = acc * 10'i64 + int64(int(token[idx]) - FirstDigitCode)
  return acc

proc parseMinuteOfDay(token: string; startPos: var int): int =
  var hourVal = 0
  while startPos < token.len and token[startPos] != ':':
    hourVal = hourVal * 10 + (int(token[startPos]) - FirstDigitCode)
    inc startPos
  inc startPos
  var minuteVal = 0
  while startPos < token.len and token[startPos] >= '0' and token[startPos] <= '9':
    minuteVal = minuteVal * 10 + (int(token[startPos]) - FirstDigitCode)
    inc startPos
  return hourVal * MinutesPerHour + minuteVal

proc parseSegment(token: string; startMinute: var int; endMinute: var int) =
  var cursor = 0
  startMinute = parseMinuteOfDay(token, cursor)
  inc cursor
  endMinute = parseMinuteOfDay(token, cursor)

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendByte(ch: char) =
  if outputPos >= OutputBufSize:
    flushOutput()
  outputBuf[outputPos] = ch
  inc outputPos

proc appendInt64(value: int64) =
  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var rem = value
  var digitCount = 0
  while rem > 0'i64:
    digitScratch[digitCount] = char(FirstDigitCode + int(rem mod 10'i64))
    rem = rem div 10'i64
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = digitScratch[digitCount]
    inc outputPos

proc appendTwoDigits(value: int) =
  appendByte(char(FirstDigitCode + value div 10))
  appendByte(char(FirstDigitCode + value mod 10))

proc appendTimestamp(minuteOfDay: int) =
  appendTwoDigits(minuteOfDay div MinutesPerHour)
  appendByte(':')
  appendTwoDigits(minuteOfDay mod MinutesPerHour)

proc appendScheduleLine(studentIndex: int; startDay: int; startMinute: int; endDay: int; endMinute: int) =
  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()
  appendInt64(int64(studentIndex))
  appendByte(' ')
  appendInt64(int64(startDay))
  appendByte(' ')
  appendTimestamp(startMinute)
  appendByte(' ')
  appendInt64(int64(endDay))
  appendByte(' ')
  appendTimestamp(endMinute)
  appendByte('\n')

proc findSubjectDuration(name: string; subjectCount: int): int =
  for idx in 0 ..< subjectCount:
    if subjectNames[idx] == name:
      return subjectDurations[idx]
  return -1

proc sortTasks(taskCount: int) =
  for idx in 1 ..< taskCount:
    let current = tasks[idx]
    var shift = idx
    while shift > 0 and (tasks[shift - 1].deadline > current.deadline or
        (tasks[shift - 1].deadline == current.deadline and tasks[shift - 1].studentIndex > current.studentIndex)):
      tasks[shift] = tasks[shift - 1]
      dec shift
    tasks[shift] = current

proc solve() =
  var token = ""
  if not readToken(token):
    return
  let subjectCount = parseInt(token)
  discard readToken(token)
  let studentCount = parseInt(token)
  discard readToken(token)
  let dayCount = parseInt(token)

  for idx in 0 ..< subjectCount:
    discard readToken(subjectNames[idx])
  for idx in 0 ..< subjectCount:
    discard readToken(token)
    subjectDurations[idx] = parseInt(token)

  for idx in 0 ..< BusySegmentCount:
    discard readToken(token)
    var busyStart = 0
    var busyEnd = 0
    parseSegment(token, busyStart, busyEnd)
    for minute in busyStart .. busyEnd:
      isBusyMinute[minute] = true

  var freePerDayCount = 0
  for minute in 0 ..< MinutesPerDay:
    freePrefix[minute] = freePerDayCount
    if not isBusyMinute[minute]:
      freePerDay[freePerDayCount] = minute
      inc freePerDayCount
  freePrefix[MinutesPerDay] = freePerDayCount

  var taskCount = 0
  var totalDuration = 0
  for studentNum in 1 .. studentCount:
    discard readToken(token)
    let duration = findSubjectDuration(token, subjectCount)
    discard readToken(token)
    let examDay = parseInt(token)
    discard readToken(token)
    var timeCursor = 0
    let examMinute = parseMinuteOfDay(token, timeCursor)
    discard readToken(token)
    let payAmount = parseInt64(token)
    if duration < 0 or payAmount <= 0'i64:
      continue
    if examDay < 1 or examDay > dayCount:
      continue
    let deadline = (examDay - 1) * freePerDayCount + freePrefix[examMinute]
    if duration <= deadline:
      tasks[taskCount] = Task(
        studentIndex: studentNum,
        duration: duration,
        deadline: deadline,
        profit: payAmount
      )
      inc taskCount
      totalDuration += duration

  if taskCount == 0 or freePerDayCount == 0:
    appendInt64(0'i64)
    appendByte('\n')
    appendInt64(0'i64)
    appendByte('\n')
    flushOutput()
    return

  sortTasks(taskCount)

  let maxDeadline = tasks[taskCount - 1].deadline
  let maxCapacity = if totalDuration < maxDeadline: totalDuration else: maxDeadline
  let stride = maxCapacity + 1

  var dpTable = newSeq[int64](stride)
  for timeIdx in 1 .. maxCapacity:
    dpTable[timeIdx] = UnreachableProfit
  dpTable[0] = 0'i64

  var takeTable = newSeq[uint8](taskCount * stride)
  var runningLimit = 0

  for taskIdx in 0 ..< taskCount:
    let duration = tasks[taskIdx].duration
    let profit = tasks[taskIdx].profit
    let maxFinish = if tasks[taskIdx].deadline < maxCapacity: tasks[taskIdx].deadline else: maxCapacity
    var maxStart = maxFinish - duration
    if runningLimit < maxStart:
      maxStart = runningLimit
    let rowOffset = taskIdx * stride
    var prevTime = maxStart
    while prevTime >= 0:
      let baseProfit = dpTable[prevTime]
      if baseProfit >= 0'i64:
        let nextTime = prevTime + duration
        let candProfit = baseProfit + profit
        if candProfit > dpTable[nextTime]:
          dpTable[nextTime] = candProfit
          takeTable[rowOffset + nextTime] = 1'u8
      dec prevTime
    runningLimit += duration
    if runningLimit > maxCapacity:
      runningLimit = maxCapacity

  var bestProfit = 0'i64
  var bestTime = 0
  for curTime in 1 .. maxCapacity:
    if dpTable[curTime] > bestProfit:
      bestProfit = dpTable[curTime]
      bestTime = curTime

  var chosenCount = 0
  var remTime = bestTime
  var backIdx = taskCount - 1
  while backIdx >= 0:
    if takeTable[backIdx * stride + remTime] != 0'u8:
      chosenOrder[chosenCount] = backIdx
      inc chosenCount
      remTime -= tasks[backIdx].duration
    dec backIdx

  appendInt64(bestProfit)
  appendByte('\n')
  appendInt64(int64(chosenCount))
  appendByte('\n')

  var workCursor = 0
  var orderPos = chosenCount - 1
  while orderPos >= 0:
    let item = tasks[chosenOrder[orderPos]]
    let startIdx = workCursor
    let endIdx = workCursor + item.duration - 1
    workCursor += item.duration
    let startDay = (startIdx div freePerDayCount) + 1
    let startMinute = freePerDay[startIdx mod freePerDayCount]
    let endDay = (endIdx div freePerDayCount) + 1
    let endMinute = freePerDay[endIdx mod freePerDayCount]
    appendScheduleLine(item.studentIndex, startDay, startMinute, endDay, endMinute)
    dec orderPos

  flushOutput()

solve()
