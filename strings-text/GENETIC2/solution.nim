{.push checks: off.}
{.passC: "-O3".}

const
  MaxAlphabet = 26
  MaxStrandLen = 52
  ReadChunkBytes = 1 shl 18
  FlushBlockBytes = 1 shl 18
  AsciiUpperA = 65
  AsciiUpperZ = 90
  AsciiLowerA = 97
  AsciiZero = 48
  AsciiSpace = 32
  AsciiEndE = 69
  AsciiEndN = 78
  AsciiEndD = 68

var
  parentVertex: array[MaxStrandLen, int]
  firstTail: array[MaxAlphabet, int]
  firstHead: array[MaxAlphabet, int]
  firstFace: array[MaxAlphabet, int]

proc readAllInput(): string =
  var totalRead = 0
  result = newString(ReadChunkBytes)
  while true:
    if totalRead == result.len:
      result.setLen(result.len * 2)
    let gotBytes = stdin.readBuffer(addr result[totalRead], result.len - totalRead)
    if gotBytes <= 0:
      break
    totalRead += gotBytes
  result.setLen(totalRead)

proc findRoot(vertex: int): int =
  var currVertex = vertex
  while parentVertex[currVertex] != currVertex:
    parentVertex[currVertex] = parentVertex[parentVertex[currVertex]]
    currVertex = parentVertex[currVertex]
  result = currVertex

proc unionVertices(firstVertex, secondVertex: int, componentCount: var int) =
  let firstRoot = findRoot(firstVertex)
  let secondRoot = findRoot(secondVertex)
  if firstRoot != secondRoot:
    parentVertex[firstRoot] = secondRoot
    dec componentCount

proc appendSmallCount(outputBuffer: var string, countValue: int) =
  if countValue >= 10:
    outputBuffer.add(char(AsciiZero + (countValue div 10)))
    outputBuffer.add(char(AsciiZero + (countValue mod 10)))
  else:
    outputBuffer.add(char(AsciiZero + countValue))

proc flushIfFull(outputBuffer: var string) =
  if outputBuffer.len >= FlushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc processStrand(inputData: string, tokenStart, strandLen: int, outputBuffer: var string) =
  for letterIndex in 0 ..< MaxAlphabet:
    firstTail[letterIndex] = -1
  for vertexIndex in 0 ..< strandLen:
    parentVertex[vertexIndex] = vertexIndex
  var vertexCount = strandLen
  var hasSameFace = false
  for offset in 0 ..< strandLen:
    let nextVertex = if offset + 1 == strandLen: 0 else: offset + 1
    let byteVal = int(inputData[tokenStart + offset])
    var letterCode = 0
    var faceFlag = 0
    var tailVertex = offset
    var headVertex = nextVertex
    if byteVal <= AsciiUpperZ:
      letterCode = byteVal - AsciiUpperA
      faceFlag = 1
      tailVertex = nextVertex
      headVertex = offset
    else:
      letterCode = byteVal - AsciiLowerA
    if firstTail[letterCode] < 0:
      firstTail[letterCode] = tailVertex
      firstHead[letterCode] = headVertex
      firstFace[letterCode] = faceFlag
    else:
      if firstFace[letterCode] == faceFlag:
        hasSameFace = true
      unionVertices(firstTail[letterCode], tailVertex, vertexCount)
      unionVertices(firstHead[letterCode], headVertex, vertexCount)
  let pairCount = strandLen shr 1
  let eulerDefect = pairCount + 1 - vertexCount
  if hasSameFace:
    if eulerDefect == 1:
      outputBuffer.add("1 arm\n")
    else:
      appendSmallCount(outputBuffer, eulerDefect)
      outputBuffer.add(" arms\n")
  else:
    let legCount = eulerDefect shr 1
    if legCount == 0:
      outputBuffer.add("none\n")
    elif legCount == 1:
      outputBuffer.add("1 leg\n")
    else:
      appendSmallCount(outputBuffer, legCount)
      outputBuffer.add(" legs\n")

proc main() =
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0
  var outputBuffer = newStringOfCap(FlushBlockBytes + 64)
  while scanPos < inputLen:
    while scanPos < inputLen and int(inputData[scanPos]) <= AsciiSpace:
      inc scanPos
    if scanPos >= inputLen:
      break
    let tokenStart = scanPos
    while scanPos < inputLen and int(inputData[scanPos]) > AsciiSpace:
      inc scanPos
    let strandLen = scanPos - tokenStart
    if strandLen == 3 and
       int(inputData[tokenStart]) == AsciiEndE and
       int(inputData[tokenStart + 1]) == AsciiEndN and
       int(inputData[tokenStart + 2]) == AsciiEndD:
      break
    processStrand(inputData, tokenStart, strandLen, outputBuffer)
    flushIfFull(outputBuffer)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

main()
