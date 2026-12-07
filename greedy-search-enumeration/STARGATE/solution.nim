{.push checks: off.}
{.passC: "-O3".}

proc fastMemset(destination: pointer, fillByte: cint, byteCount: int): pointer {.importc: "memset", header: "<string.h>".}
proc fastMalloc(byteCount: int): pointer {.importc: "malloc", header: "<stdlib.h>".}

const firstDigitValue = 48
const lowerCaseOffset = 32
const initialReadBytes = 1 shl 16
const outputBlockBytes = 1 shl 18
const maxPlanets = 6000000

var inputData = ""
inputData.setLen(initialReadBytes)
var inputLength = 0

while true:
  if inputLength == inputData.len:
    inputData.setLen(inputData.len * 2)
  let bytesRead = readBuffer(stdin, addr inputData[inputLength], inputData.len - inputLength)
  if bytesRead <= 0:
    break
  inputLength += bytesRead

var parentNode: ptr UncheckedArray[int32] = nil

proc findRoot(planet: int): int =
  var current = planet
  while true:
    let parent = int(parentNode[current])
    if parent < 0:
      return current
    let grandparent = int(parentNode[parent])
    if grandparent < 0:
      return parent
    parentNode[current] = int32(grandparent)
    current = grandparent

proc uniteNodes(firstPlanet: int, secondPlanet: int) =
  var firstRoot = findRoot(firstPlanet)
  var secondRoot = findRoot(secondPlanet)
  if firstRoot == secondRoot:
    return
  if parentNode[firstRoot] > parentNode[secondRoot]:
    let swapRoot = firstRoot
    firstRoot = secondRoot
    secondRoot = swapRoot
  parentNode[firstRoot] = parentNode[firstRoot] + parentNode[secondRoot]
  parentNode[secondRoot] = int32(firstRoot)

var outputBuffer: array[outputBlockBytes, char]
var outputLength = 0

proc flushOutput() =
  if outputLength > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLength)
    outputLength = 0

proc appendInt(value: int64) =
  if outputLength + 24 > outputBuffer.len:
    flushOutput()
  if value == 0:
    outputBuffer[outputLength] = '0'
    outputLength += 1
    return
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digitCount += 1
    remaining = remaining div 10
  outputLength += digitCount
  var writePos = outputLength
  remaining = value
  while remaining > 0:
    writePos -= 1
    outputBuffer[writePos] = chr(firstDigitValue + int(remaining mod 10))
    remaining = remaining div 10

let dataPtr = cast[ptr UncheckedArray[char]](addr inputData[0])
var scanPos = 0
var planetLimit = -1
var tableReady = false
var hasLinks = false

while scanPos < inputLength:
  var lineEnd = scanPos
  while lineEnd < inputLength and dataPtr[lineEnd] != '\n':
    lineEnd += 1
  var cursor = scanPos
  while cursor < lineEnd and dataPtr[cursor] <= ' ':
    cursor += 1
  if cursor < lineEnd:
    var command = dataPtr[cursor]
    cursor += 1
    if command >= 'a' and command <= 'z':
      command = chr(int(command) - lowerCaseOffset)
    var numbersRead = 0
    var firstNumber = 0
    var secondNumber = 0
    var thirdNumber = 0
    var fourthNumber = 0
    var fifthNumber = 0
    while cursor < lineEnd and numbersRead < 5:
      while cursor < lineEnd and dataPtr[cursor] <= ' ':
        cursor += 1
      if cursor >= lineEnd:
        break
      var sign = 1
      if dataPtr[cursor] == '-':
        sign = -1
        cursor += 1
      var value = 0
      while cursor < lineEnd and dataPtr[cursor] >= '0' and dataPtr[cursor] <= '9':
        value = value * 10 + int(dataPtr[cursor]) - firstDigitValue
        cursor += 1
      value = value * sign
      case numbersRead
      of 0: firstNumber = value
      of 1: secondNumber = value
      of 2: thirdNumber = value
      of 3: fourthNumber = value
      else: fifthNumber = value
      numbersRead += 1
    if command == 'D' and numbersRead >= 1:
      planetLimit = firstNumber
      if parentNode == nil:
        parentNode = cast[ptr UncheckedArray[int32]](fastMalloc((maxPlanets + 1) * sizeof(int32)))
      discard fastMemset(parentNode, 0xFF, (planetLimit + 1) * sizeof(int32))
      tableReady = true
      hasLinks = false
    elif (command == 'C' or command == 'Q') and numbersRead >= 2:
      let sourcePlanet = firstNumber
      let destinationPlanet = secondNumber
      var pairCount = 1
      var destinationStep = 0
      var sourceStep = 0
      if numbersRead >= 3:
        pairCount = thirdNumber
        destinationStep = 1
      if numbersRead >= 4:
        destinationStep = fourthNumber
      if numbersRead >= 5:
        sourceStep = fifthNumber
      if command == 'C':
        if not tableReady:
          if parentNode == nil:
            parentNode = cast[ptr UncheckedArray[int32]](fastMalloc((maxPlanets + 1) * sizeof(int32)))
          if planetLimit < 0:
            planetLimit = maxPlanets
          discard fastMemset(parentNode, 0xFF, (planetLimit + 1) * sizeof(int32))
          tableReady = true
        hasLinks = true
        for pairIndex in 0 .. pairCount - 1:
          let firstPlanet = sourcePlanet + pairIndex * sourceStep
          let secondPlanet = destinationPlanet + pairIndex * destinationStep
          if firstPlanet >= 1 and firstPlanet <= planetLimit and secondPlanet >= 1 and secondPlanet <= planetLimit:
            uniteNodes(firstPlanet, secondPlanet)
      else:
        var connectedPairs: int64 = 0
        var disconnectedPairs: int64 = 0
        if not hasLinks:
          for pairIndex in 0 .. pairCount - 1:
            let firstPlanet = sourcePlanet + pairIndex * sourceStep
            let secondPlanet = destinationPlanet + pairIndex * destinationStep
            if firstPlanet == secondPlanet:
              connectedPairs += 1
            else:
              disconnectedPairs += 1
        else:
          for pairIndex in 0 .. pairCount - 1:
            let firstPlanet = sourcePlanet + pairIndex * sourceStep
            let secondPlanet = destinationPlanet + pairIndex * destinationStep
            if firstPlanet >= 1 and firstPlanet <= planetLimit and secondPlanet >= 1 and secondPlanet <= planetLimit:
              if findRoot(firstPlanet) == findRoot(secondPlanet):
                connectedPairs += 1
              else:
                disconnectedPairs += 1
        appendInt(connectedPairs)
        outputBuffer[outputLength] = ' '
        outputLength += 1
        appendInt(disconnectedPairs)
        outputBuffer[outputLength] = '\n'
        outputLength += 1
  scanPos = lineEnd + 1

flushOutput()
