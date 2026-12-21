import algorithm

{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int64 =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  if scanPos >= inputData.len:
    return -1
  var sign = 1
  if inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value: int64 = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + int64(int(inputData[scanPos]) - 48)
    inc scanPos
  int64(sign) * value

var values = newSeq[int64]()
var limit = nextInt()
while limit != -1:
  values.add limit
  limit = nextInt()

proc compareValue(left, right: int64): int =
  if left < right: return -1
  if left > right: return 1
  0

var sortedValues = values
sort(sortedValues, compareValue)
var difference = newSeq[int64](values.len + 1)
let maximumLimit = sortedValues[^1]

var column: int64 = 2
while (column + 1) * (column + 2) div 2 <= maximumLimit:
  var value = column + 1
  var row = column + 1
  while value <= maximumLimit:
    var low = 0
    var high = values.len
    while low < high:
      let middle = (low + high) shr 1
      if sortedValues[middle] < value: low = middle + 1
      else: high = middle
    if low < values.len:
      inc difference[low]
    inc row
    value = value * row div (row - column)
  inc column

var order = newSeq[int](values.len)
for index in 0..<values.len:
  order[index] = index

proc compareQuery(left, right: int): int =
  if values[left] < values[right]: return -1
  if values[left] > values[right]: return 1
  left - right

sort(order, compareQuery)

var answers = newSeq[int64](values.len)
var running: int64 = 0
for rank in 0..<values.len:
  running += difference[rank]
  let query = order[rank]
  answers[query] = running + (values[query] - 1)
  let tail = values[query] - column
  if tail > 0:
    answers[query] += tail

var outputBuffer = ""
for answer in answers:
  outputBuffer.add $answer
  outputBuffer.add '\n'
stdout.write outputBuffer
