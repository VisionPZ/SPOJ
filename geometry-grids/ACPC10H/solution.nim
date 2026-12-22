{.push checks: off.}
{.passC: "-O3".}

const
  MaxBeans = 26
  FlushThreshold = 1 shl 18

var
  partialPerm: array[MaxBeans + 1, array[MaxBeans + 1, array[MaxBeans, int]]]
  cycleId: array[MaxBeans + 1, array[MaxBeans, int]]
  cycleOffset: array[MaxBeans + 1, array[MaxBeans, int]]
  cycleLength: array[MaxBeans + 1, array[MaxBeans, int]]
  cycleNodes: array[MaxBeans + 1, array[MaxBeans, array[MaxBeans, int]]]

proc buildTables() =
  for size in 1..MaxBeans:
    var order: array[MaxBeans, int]
    var jumped: array[MaxBeans, bool]
    for i in 0..<size:
      order[i] = i
      jumped[i] = false
      partialPerm[size][0][i] = i
    for step in 1..size:
      var chosenPos = 0
      for i in 0..<size:
        if not jumped[order[i]]:
          chosenPos = i
          break
      let bean = order[chosenPos]
      jumped[bean] = true
      let targetPos = (chosenPos + step) mod size
      if targetPos > chosenPos:
        for i in chosenPos..<targetPos:
          order[i] = order[i + 1]
        order[targetPos] = bean
      elif targetPos < chosenPos:
        for i in countdown(chosenPos, targetPos + 1):
          order[i] = order[i - 1]
        order[targetPos] = bean
      for i in 0..<size:
        partialPerm[size][step][i] = order[i]
    var visited: array[MaxBeans, bool]
    var groupCount = 0
    for start in 0..<size:
      if not visited[start]:
        var current = start
        var length = 0
        while not visited[current]:
          visited[current] = true
          cycleId[size][current] = groupCount
          cycleOffset[size][current] = length
          cycleNodes[size][groupCount][length] = current
          inc(length)
          current = partialPerm[size][size][current]
        cycleLength[size][groupCount] = length
        inc(groupCount)

proc appendInt(buffer: var string, value: int) =
  var digits: array[20, char]
  var count = 0
  var current = value
  if current == 0:
    buffer.add('0')
    return
  while current > 0:
    digits[count] = chr(ord('0') + (current mod 10))
    current = current div 10
    inc(count)
  for i in countdown(count - 1, 0):
    buffer.add(digits[i])

proc main() =
  buildTables()
  var inputData = newStringOfCap(1 shl 20)
  var lineBuffer = newStringOfCap(1024)
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')
  let inputLen = inputData.len
  var cursor = 0
  var outputBuffer = newStringOfCap(1 shl 19)
  var letters: array[MaxBeans, char]
  var caseIndex = 0
  while true:
    while cursor < inputLen and ord(inputData[cursor]) <= ord(' '):
      inc(cursor)
    if cursor >= inputLen:
      break
    var totalSeconds: int64 = 0
    while cursor < inputLen and inputData[cursor] >= '0' and inputData[cursor] <= '9':
      totalSeconds = totalSeconds * 10 + int64(ord(inputData[cursor]) - ord('0'))
      inc(cursor)
    if totalSeconds == 0:
      break
    while cursor < inputLen and ord(inputData[cursor]) <= ord(' '):
      inc(cursor)
    var size = 0
    while cursor < inputLen and ord(inputData[cursor]) > ord(' '):
      if size < MaxBeans:
        letters[size] = inputData[cursor]
        inc(size)
      inc(cursor)
    if size == 0:
      break
    inc(caseIndex)
    let rounds = totalSeconds div int64(size)
    let rem = int(totalSeconds mod int64(size))
    appendInt(outputBuffer, caseIndex)
    outputBuffer.add('.')
    outputBuffer.add(' ')
    for i in 0..<size:
      let midPos = partialPerm[size][rem][i]
      let group = cycleId[size][midPos]
      let length = cycleLength[size][group]
      let shift = int(rounds mod int64(length))
      let offset = (cycleOffset[size][midPos] + shift) mod length
      let sourcePos = cycleNodes[size][group][offset]
      outputBuffer.add(letters[sourcePos])
    outputBuffer.add('\n')
    if outputBuffer.len >= FlushThreshold:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
