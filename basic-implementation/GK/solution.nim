{.push checks: off.}
{.passC: "-O3".}

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0
let inputLength = inputData.len

proc nextToken(): string =
  while scanPos < inputLength and inputData[scanPos] in {' ', '\t', '\r', '\n'}:
    inc scanPos
  result = ""
  while scanPos < inputLength and inputData[scanPos] notin {' ', '\t', '\r', '\n'}:
    result.add inputData[scanPos]
    inc scanPos

proc tokenAsInt(token: string): int =
  var value = 0
  var negative = false
  for position in 0 ..< token.len:
    let ch = token[position]
    if ch == '-':
      negative = true
    elif ch >= '0' and ch <= '9':
      value = value * 10 + (int(ch) - 48)
  if negative: -value else: value

proc diatonicIndex(letter: char): int =
  case letter
  of 'E': 0
  of 'F': 1
  of 'G': 2
  of 'A': 3
  of 'B': 4
  of 'C': 5
  of 'D': 6
  else: 0

const
  notesPerBlock = 16
  groupsPerBlock = 4
  slotsPerGroup = 4
  rowsPerBlock = 11
  slotWidth = 6
  lowestNoteRow = 9
  outputFlushThreshold = 1 shl 16

var outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var notes: seq[string] = @[]

while true:
  let countToken = nextToken()
  if countToken.len == 0:
    break
  let noteCount = tokenAsInt(countToken)
  if noteCount < 0:
    break
  notes.setLen 0
  for _ in 0 ..< noteCount:
    notes.add nextToken()
  let blockTotal = (noteCount + notesPerBlock - 1) div notesPerBlock
  for blockIndex in 0 ..< blockTotal:
    for rowIndex in 0 ..< rowsPerBlock:
      let background = if rowIndex mod 2 == 0: ' ' else: '-'
      if blockIndex == 0:
        outputBuffer.add '|'
      else:
        outputBuffer.add ' '
      outputBuffer.add '|'
      for groupIndex in 0 ..< groupsPerBlock:
        for slotIndex in 0 ..< slotsPerGroup:
          let noteIndex = blockIndex * notesPerBlock + groupIndex * slotsPerGroup + slotIndex
          var noteRow = -100
          var isSharp = false
          if noteIndex < noteCount and notes[noteIndex].len > 0:
            noteRow = lowestNoteRow - diatonicIndex(notes[noteIndex][0])
            isSharp = notes[noteIndex].len > 1
          for columnIndex in 0 ..< slotWidth:
            var drawn = background
            if columnIndex == 0 and isSharp and rowIndex == noteRow:
              drawn = '#'
            elif columnIndex == 1 and rowIndex == noteRow:
              drawn = 'x'
            elif columnIndex == 2:
              if rowIndex == noteRow or rowIndex == noteRow - 1 or rowIndex == noteRow - 2:
                drawn = '|'
            elif columnIndex == 3 and rowIndex == noteRow - 2:
              drawn = '\\'
            outputBuffer.add drawn
        outputBuffer.add '|'
      if blockIndex == blockTotal - 1:
        outputBuffer.add '|'
      outputBuffer.add '\n'
      if outputBuffer.len >= outputFlushThreshold:
        flushOutput()
  outputBuffer.add '\n'
flushOutput()
