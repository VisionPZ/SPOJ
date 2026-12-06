{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 17
const maxRooms = 10
const maxBeds = 30
const maxPatients = 100
const minutesPerHour = 60

const patientTableHeader =
  " Patient          Operating Room          Recovery Room\n" &
  " #  Name     Room#  Begin   End      Bed#  Begin    End\n" &
  " ------------------------------------------------------\n"

const facilityTableHeader =
  "\nFacility Utilization\n" &
  "Type  # Minutes  % Used\n" &
  "-------------------------\n"

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc skipWhitespace(data: string, pos: var int) =
  while pos < data.len and data[pos] <= ' ':
    pos += 1

proc nextInt(data: string, pos: var int): int =
  skipWhitespace(data, pos)
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  skipWhitespace(data, pos)
  let startPos = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  return substr(data, startPos, pos - 1)

var outputBuffer = ""

proc flushIfFull() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendSpaces(spaceCount: int) =
  for i in 1 .. spaceCount: outputBuffer.add ' '

proc appendRightAlignedInt(value, fieldWidth: int) =
  var digits: array[12, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      digits[digitCount] = char(firstDigitValue + (remaining mod 10))
      digitCount += 1
      remaining = remaining div 10
  if digitCount < fieldWidth:
    appendSpaces(fieldWidth - digitCount)
  for i in 1 .. digitCount: outputBuffer.add digits[digitCount - i]

proc appendTwoDigits(value: int) =
  outputBuffer.add char(firstDigitValue + (value div 10))
  outputBuffer.add char(firstDigitValue + (value mod 10))

proc appendLeftAlignedText(text: string, fieldWidth: int) =
  outputBuffer.add text
  if text.len < fieldWidth:
    appendSpaces(fieldWidth - text.len)

proc appendClockTime(totalMinutes: int) =
  let hourValue = totalMinutes div minutesPerHour
  let minuteValue = totalMinutes mod minutesPerHour
  appendRightAlignedInt(hourValue, 2)
  outputBuffer.add ':'
  appendTwoDigits(minuteValue)

proc appendPercentage(usedMinutes, availableMinutes: int) =
  var percentHundredths = 0
  if availableMinutes > 0:
    let scaledUsed = usedMinutes * 10000
    percentHundredths = scaledUsed div availableMinutes
    let remainder = scaledUsed mod availableMinutes
    if remainder * 2 > availableMinutes or
       (remainder * 2 == availableMinutes and (percentHundredths and 1) == 1):
      percentHundredths += 1
  appendRightAlignedInt(percentHundredths div 100, 3)
  outputBuffer.add '.'
  appendTwoDigits(percentHundredths mod 100)

var roomReadyMinute: array[maxRooms + 1, int]
var roomUsedMinutes: array[maxRooms + 1, int]
var bedReadyMinute: array[maxBeds + 1, int]
var bedUsedMinutes: array[maxBeds + 1, int]
var patientNames: array[maxPatients, string]
var surgeryDuration: array[maxPatients, int]
var recoveryDuration: array[maxPatients, int]
var assignedRoom: array[maxPatients, int]
var assignedBed: array[maxPatients, int]
var surgeryBegin: array[maxPatients, int]
var surgeryEnd: array[maxPatients, int]
var recoveryBegin: array[maxPatients, int]
var recoveryEnd: array[maxPatients, int]
var departureOrder: array[maxPatients, int]

proc leavesSurgeryEarlier(leftPatient, rightPatient: int): bool =
  if surgeryEnd[leftPatient] != surgeryEnd[rightPatient]:
    return surgeryEnd[leftPatient] < surgeryEnd[rightPatient]
  if assignedRoom[leftPatient] != assignedRoom[rightPatient]:
    return assignedRoom[leftPatient] < assignedRoom[rightPatient]
  return leftPatient < rightPatient

while true:
  skipWhitespace(inputData, scanPos)
  if scanPos >= inputData.len:
    break

  let roomCount = nextInt(inputData, scanPos)
  let bedCount = nextInt(inputData, scanPos)
  let startHour = nextInt(inputData, scanPos)
  let transportMinutes = nextInt(inputData, scanPos)
  let roomPrepMinutes = nextInt(inputData, scanPos)
  let bedPrepMinutes = nextInt(inputData, scanPos)
  let patientCount = nextInt(inputData, scanPos)

  for patientIndex in 0 ..< patientCount:
    patientNames[patientIndex] = nextToken(inputData, scanPos)
    surgeryDuration[patientIndex] = nextInt(inputData, scanPos)
    recoveryDuration[patientIndex] = nextInt(inputData, scanPos)

  let startMinute = startHour * minutesPerHour
  for roomIndex in 1 .. roomCount:
    roomReadyMinute[roomIndex] = startMinute
    roomUsedMinutes[roomIndex] = 0

  for patientIndex in 0 ..< patientCount:
    var chosenRoom = 1
    for roomIndex in 2 .. roomCount:
      if roomReadyMinute[roomIndex] < roomReadyMinute[chosenRoom]:
        chosenRoom = roomIndex
    let beginMinute = roomReadyMinute[chosenRoom]
    let endMinute = beginMinute + surgeryDuration[patientIndex]
    assignedRoom[patientIndex] = chosenRoom
    surgeryBegin[patientIndex] = beginMinute
    surgeryEnd[patientIndex] = endMinute
    roomUsedMinutes[chosenRoom] += surgeryDuration[patientIndex]
    roomReadyMinute[chosenRoom] = endMinute + roomPrepMinutes
    departureOrder[patientIndex] = patientIndex

  for orderIndex in 1 ..< patientCount:
    let currentPatient = departureOrder[orderIndex]
    var insertPos = orderIndex
    while insertPos > 0 and leavesSurgeryEarlier(currentPatient, departureOrder[insertPos - 1]):
      departureOrder[insertPos] = departureOrder[insertPos - 1]
      insertPos -= 1
    departureOrder[insertPos] = currentPatient

  for bedIndex in 1 .. bedCount:
    bedReadyMinute[bedIndex] = 0
    bedUsedMinutes[bedIndex] = 0

  var lastRecoveryEnd = startMinute
  for orderIndex in 0 ..< patientCount:
    let patientIndex = departureOrder[orderIndex]
    let leaveMinute = surgeryEnd[patientIndex]
    var chosenBed = 1
    for bedIndex in 1 .. bedCount:
      if bedReadyMinute[bedIndex] <= leaveMinute:
        chosenBed = bedIndex
        break
    assignedBed[patientIndex] = chosenBed
    recoveryBegin[patientIndex] = leaveMinute + transportMinutes
    recoveryEnd[patientIndex] = recoveryBegin[patientIndex] + recoveryDuration[patientIndex]
    bedUsedMinutes[chosenBed] += recoveryDuration[patientIndex]
    bedReadyMinute[chosenBed] = recoveryEnd[patientIndex] + bedPrepMinutes
    if recoveryEnd[patientIndex] > lastRecoveryEnd:
      lastRecoveryEnd = recoveryEnd[patientIndex]

  outputBuffer.add patientTableHeader
  for patientIndex in 0 ..< patientCount:
    appendRightAlignedInt(patientIndex + 1, 2)
    appendSpaces(2)
    appendLeftAlignedText(patientNames[patientIndex], 8)
    appendSpaces(2)
    appendRightAlignedInt(assignedRoom[patientIndex], 2)
    appendSpaces(3)
    appendClockTime(surgeryBegin[patientIndex])
    appendSpaces(3)
    appendClockTime(surgeryEnd[patientIndex])
    appendSpaces(5)
    appendRightAlignedInt(assignedBed[patientIndex], 2)
    appendSpaces(3)
    appendClockTime(recoveryBegin[patientIndex])
    appendSpaces(3)
    appendClockTime(recoveryEnd[patientIndex])
    outputBuffer.add '\n'
    flushIfFull()

  let availableMinutes = lastRecoveryEnd - startMinute
  outputBuffer.add facilityTableHeader
  for roomIndex in 1 .. roomCount:
    outputBuffer.add "Room "
    appendRightAlignedInt(roomIndex, 2)
    outputBuffer.add ' '
    appendRightAlignedInt(roomUsedMinutes[roomIndex], 7)
    appendSpaces(2)
    appendPercentage(roomUsedMinutes[roomIndex], availableMinutes)
    outputBuffer.add '\n'
  for bedIndex in 1 .. bedCount:
    outputBuffer.add "Bed  "
    appendRightAlignedInt(bedIndex, 2)
    outputBuffer.add ' '
    appendRightAlignedInt(bedUsedMinutes[bedIndex], 7)
    appendSpaces(2)
    appendPercentage(bedUsedMinutes[bedIndex], availableMinutes)
    outputBuffer.add '\n'
  outputBuffer.add '\n'
  flushIfFull()

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
