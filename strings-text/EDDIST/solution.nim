{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  if scanPos >= inputData.len:
    return -1
  var sign = 1
  if inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value

proc nextWord(): string =
  while scanPos < inputData.len and inputData[scanPos] notin {'a'..'z'}:
    inc scanPos
  result = ""
  while scanPos < inputData.len and inputData[scanPos] in {'a'..'z'}:
    result.add inputData[scanPos]
    inc scanPos

var outputBuffer = ""
var budget = nextInt()
while budget != -1:
  let word = nextWord()
  let wordLength = word.len
  var distance = newSeq[int](wordLength + 1)
  var nextDistance = newSeq[int](wordLength + 1)
  for index in 0..wordLength:
    distance[index] = index
  var answer = ""
  while distance[wordLength] > budget:
    for letter in 'a'..'z':
      nextDistance[0] = distance[0] + 1
      var rowMinimum = nextDistance[0]
      for index in 1..wordLength:
        var value = distance[index] + 1
        let insertion = nextDistance[index - 1] + 1
        if insertion < value:
          value = insertion
        let substitution = distance[index - 1] +
          (if word[index - 1] == letter: 0 else: 1)
        if substitution < value:
          value = substitution
        nextDistance[index] = value
        if value < rowMinimum:
          rowMinimum = value
      if rowMinimum <= budget:
        swap(distance, nextDistance)
        answer.add letter
        break
  outputBuffer.add answer
  outputBuffer.add '\n'
  budget = nextInt()
stdout.write outputBuffer
