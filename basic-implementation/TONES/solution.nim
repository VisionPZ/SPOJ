{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const firstUpperLetter = 65
const semitoneCount = 12
const noteNames: array[semitoneCount, string] = [
  "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"
]
const letterOffsets: array[7, int] = [9, 11, 0, 2, 4, 5, 7]

proc skipWhitespace(inputData: string, scanPos: var int, inputLength: int) =
  while scanPos < inputLength and inputData[scanPos] <= ' ':
    inc scanPos

proc nextInt(inputData: string, scanPos: var int, inputLength: int): int =
  skipWhitespace(inputData, scanPos, inputLength)
  var signValue = 1
  if scanPos < inputLength:
    if inputData[scanPos] == '-':
      signValue = -1
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var parsedValue = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return signValue * parsedValue

proc appendTransposedChord(outputBuffer: var string, inputData: string, chordStart, chordEnd, shiftStep: int) =
  let rootIndex = int(inputData[chordStart]) - firstUpperLetter
  var noteIndex = letterOffsets[rootIndex]
  var suffixPos = chordStart + 1
  if suffixPos < chordEnd and inputData[suffixPos] == '#':
    inc noteIndex
    inc suffixPos
  let targetIndex = (noteIndex + shiftStep) mod semitoneCount
  outputBuffer.add noteNames[targetIndex]
  for charIndex in suffixPos ..< chordEnd:
    outputBuffer.add inputData[charIndex]

proc main() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add '\n'
  let inputLength = inputData.len
  var scanPos = 0
  var outputBuffer = ""
  while true:
    let chordCount = nextInt(inputData, scanPos, inputLength)
    if chordCount == 0:
      break
    let rawShift = nextInt(inputData, scanPos, inputLength)
    var shiftStep = rawShift mod semitoneCount
    if shiftStep < 0:
      shiftStep = shiftStep + semitoneCount
    for chordIndex in 0 ..< chordCount:
      skipWhitespace(inputData, scanPos, inputLength)
      let chordStart = scanPos
      while scanPos < inputLength and inputData[scanPos] > ' ':
        inc scanPos
      if chordIndex > 0:
        outputBuffer.add ' '
      appendTransposedChord(outputBuffer, inputData, chordStart, scanPos, shiftStep)
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0
    outputBuffer.add '\n'
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
