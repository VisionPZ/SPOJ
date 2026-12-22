{.push checks: off.}
{.passC: "-O3".}

const
  modulusValue: int64 = 999999937
  maxCities = 1000000
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57

type
  CityNode = object
    parentOrSize: int32
    lastStamp: int32

var
  cityNodes: array[maxCities + 1, CityNode]
  touchedCities: seq[int32]
  inputBuffer: string
  inputLength: int
  scanPos: int
  outputBuffer: string

proc loadAllInput() =
  var capacity = readChunkBytes
  inputBuffer = newString(capacity)
  inputLength = 0
  while true:
    if inputLength + readChunkBytes > capacity:
      capacity = capacity * 2
      inputBuffer.setLen(capacity)
    let bytesRead = readBuffer(stdin, addr inputBuffer[inputLength], readChunkBytes)
    if bytesRead <= 0:
      break
    inputLength += bytesRead
  scanPos = 0

proc nextInt(): int32 {.inline.} =
  while scanPos < inputLength:
    let byteCode = int(inputBuffer[scanPos])
    if byteCode >= firstDigitCode and byteCode <= lastDigitCode:
      break
    inc scanPos
  if scanPos >= inputLength:
    return 0
  var parsedValue: int32 = 0
  while scanPos < inputLength:
    let byteCode = int(inputBuffer[scanPos])
    if byteCode < firstDigitCode or byteCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + int32(byteCode - firstDigitCode)
    inc scanPos
  result = parsedValue

proc ensureCity(cityIndex: int32, caseStamp: int32) {.inline.} =
  if cityNodes[cityIndex].lastStamp != caseStamp:
    cityNodes[cityIndex].lastStamp = caseStamp
    cityNodes[cityIndex].parentOrSize = -1
    touchedCities.add(cityIndex)

proc findRoot(startCity: int32): int32 {.inline.} =
  var currentCity = startCity
  while true:
    let parentValue = cityNodes[currentCity].parentOrSize
    if parentValue < 0:
      return currentCity
    let grandParentValue = cityNodes[parentValue].parentOrSize
    if grandParentValue < 0:
      return parentValue
    cityNodes[currentCity].parentOrSize = grandParentValue
    currentCity = grandParentValue

proc unionCities(firstCity: int32, secondCity: int32): bool {.inline.} =
  var firstRoot = findRoot(firstCity)
  var secondRoot = findRoot(secondCity)
  if firstRoot == secondRoot:
    return false
  if cityNodes[firstRoot].parentOrSize > cityNodes[secondRoot].parentOrSize:
    let swapRoot = firstRoot
    firstRoot = secondRoot
    secondRoot = swapRoot
  cityNodes[firstRoot].parentOrSize += cityNodes[secondRoot].parentOrSize
  cityNodes[secondRoot].parentOrSize = firstRoot
  result = true

proc modPower(initialBase: int64, initialExponent: int64): int64 =
  var powerResult: int64 = 1
  var baseValue = initialBase mod modulusValue
  var exponentValue = initialExponent
  while exponentValue > 0:
    if (exponentValue and 1) != 0:
      powerResult = (powerResult * baseValue) mod modulusValue
    baseValue = (baseValue * baseValue) mod modulusValue
    exponentValue = exponentValue shr 1
  result = powerResult

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendAnswer(answerValue: int64) =
  outputBuffer.add($answerValue)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc solveAll() =
  loadAllInput()
  let testCaseCount = nextInt()
  for caseIndex in 1..testCaseCount:
    let caseStamp = int32(caseIndex)
    let cityCount = nextInt()
    let routeCount = nextInt()
    touchedCities.setLen(0)
    var componentCount = cityCount
    for routeIndex in 1..routeCount:
      let firstCity = nextInt()
      let secondCity = nextInt()
      ensureCity(firstCity, caseStamp)
      ensureCity(secondCity, caseStamp)
      if unionCities(firstCity, secondCity):
        dec componentCount
    if componentCount <= 1:
      appendAnswer(1)
    else:
      var sizeProduct: int64 = 1
      for touchedIndex in 0..<touchedCities.len:
        let cityIndex = touchedCities[touchedIndex]
        let parentValue = cityNodes[cityIndex].parentOrSize
        if parentValue < 0:
          sizeProduct = (sizeProduct * int64(-parentValue)) mod modulusValue
      let wayCount = (sizeProduct * modPower(int64(cityCount), int64(componentCount - 2))) mod modulusValue
      appendAnswer(wayCount)
  flushOutput()

solveAll()
