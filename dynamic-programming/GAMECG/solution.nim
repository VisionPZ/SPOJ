{.push checks: off.}
{.passC: "-O3".}

const modulus64 = 1300031'i64
const exceedCap = 1300031'i64
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const maxTableTeams = 16
const exceedsLine = "\nExceeds\n"
const withinLine = "\nDoes not exceed\n"

proc modularPower(baseValue, exponentValue: int64): int64 =
  var base = baseValue mod modulus64
  var exponent = exponentValue
  var powerResult = 1'i64
  while exponent > 0:
    if (exponent and 1) == 1:
      powerResult = (powerResult * base) mod modulus64
    base = (base * base) mod modulus64
    exponent = exponent shr 1
  powerResult

proc readAllInput(): string =
  var buffer = newStringOfCap(1 shl 20)
  var chunk = newString(readChunkBytes)
  while true:
    let readCount = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if readCount <= 0:
      break
    let previousLen = buffer.len
    buffer.setLen(previousLen + readCount)
    copyMem(addr buffer[previousLen], addr chunk[0], readCount)
  buffer

proc nextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let charCode = ord(inputData[scanPos])
    if charCode >= firstDigitValue and charCode <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= totalLen:
    return false
  var accumulated = 0
  while scanPos < totalLen:
    let digitValue = ord(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    accumulated = accumulated * 10 + digitValue
    inc scanPos
  parsedValue = accumulated
  true

proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc main() =
  let inputData = readAllInput()
  var studentCounts = newSeqOfCap[int32](1 shl 14)
  var teamSizes = newSeqOfCap[int32](1 shl 14)
  var scanPos = 0
  var maxStudents = 0
  while true:
    var totalStudents = 0
    if not nextInt(inputData, scanPos, totalStudents):
      break
    var teamSize = 0
    if not nextInt(inputData, scanPos, teamSize):
      break
    studentCounts.add(int32(totalStudents))
    teamSizes.add(int32(teamSize))
    if totalStudents > maxStudents:
      maxStudents = totalStudents

  if studentCounts.len == 0:
    return

  var factorials = newSeq[int32](maxStudents + 1)
  var inverseFactorials = newSeq[int32](maxStudents + 1)
  factorials[0] = 1
  for idx in 1 .. maxStudents:
    factorials[idx] = int32((int64(factorials[idx - 1]) * int64(idx)) mod modulus64)
  inverseFactorials[maxStudents] = int32(modularPower(int64(factorials[maxStudents]), modulus64 - 2'i64))
  for idx in countdown(maxStudents - 1, 0):
    inverseFactorials[idx] = int32((int64(inverseFactorials[idx + 1]) * int64(idx + 1)) mod modulus64)

  var minStudentsToExceed: array[maxTableTeams, int]
  minStudentsToExceed[1] = int(exceedCap)
  var alwaysExceedSize = maxTableTeams
  for smallTeamSize in 2 ..< maxTableTeams:
    var binomialValue = 1'i64
    var students = smallTeamSize
    while binomialValue < exceedCap:
      inc students
      binomialValue = (binomialValue * int64(students)) div int64(students - smallTeamSize)
    minStudentsToExceed[smallTeamSize] = students
    if students <= 2 * smallTeamSize:
      alwaysExceedSize = smallTeamSize
      break

  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  let queryCount = studentCounts.len
  for queryIdx in 0 ..< queryCount:
    let totalStudents = int(studentCounts[queryIdx])
    let teamSize = int(teamSizes[queryIdx])
    let complementSize = totalStudents - teamSize
    let numeratorPart = int64(factorials[totalStudents])
    let inverseTeam = int64(inverseFactorials[teamSize])
    let inverseComplement = int64(inverseFactorials[complementSize])
    let remainder = int32(((numeratorPart * inverseTeam) mod modulus64 * inverseComplement) mod modulus64)
    let smallerSize = if teamSize < complementSize: teamSize else: complementSize
    let exceedsLimit =
      if smallerSize == 0: false
      elif smallerSize >= alwaysExceedSize: true
      else: totalStudents >= minStudentsToExceed[smallerSize]
    outputBuffer.add($remainder)
    if exceedsLimit:
      outputBuffer.add(exceedsLine)
    else:
      outputBuffer.add(withinLine)
    flushBuffer(outputBuffer, false)
  flushBuffer(outputBuffer, true)

main()
