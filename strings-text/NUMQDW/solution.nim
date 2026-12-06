{.push checks: off.}
{.passC: "-O3".}

const modulusValue = 4242
const alphabetOffset = 65
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add "\n"

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let start = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  if start == pos: return ""
  return data[start .. pos - 1]

proc countQuiteDifferent(wordLength: int, alphabetSize: int, word: string): int =
  var firstPos = newSeq[int](alphabetSize)
  var lastPos = newSeq[int](alphabetSize)
  var occurrences = newSeq[int](alphabetSize)
  for letter in 0 ..< alphabetSize:
    firstPos[letter] = -1
    lastPos[letter] = -1
  for index in 0 ..< word.len:
    let letter = int(word[index]) - alphabetOffset
    if letter >= 0 and letter < alphabetSize:
      if firstPos[letter] == -1: firstPos[letter] = index
      lastPos[letter] = index
      occurrences[letter] += 1
  var restricted: seq[int]
  for letter in 0 ..< alphabetSize:
    if firstPos[letter] >= 0: restricted.add letter
  let restrictedCount = restricted.len
  let freeCount = alphabetSize - restrictedCount
  let stateCount = 1 shl restrictedCount
  var transition = newSeq[seq[int]](stateCount)
  for state in 0 ..< stateCount:
    transition[state] = newSeq[int](stateCount)
  for state in 0 ..< stateCount:
    var chainValid = true
    var lastLetter = -1
    for posA in 0 ..< restrictedCount:
      if (state and (1 shl posA)) == 0: continue
      let letterA = restricted[posA]
      var isLast = true
      for posB in 0 ..< restrictedCount:
        if posA == posB or (state and (1 shl posB)) == 0: continue
        let letterB = restricted[posB]
        let aBeforeB = firstPos[letterA] > lastPos[letterB]
        let bBeforeA = firstPos[letterB] > lastPos[letterA]
        if aBeforeB == bBeforeA: chainValid = false
        if not bBeforeA: isLast = false
      if isLast: lastLetter = letterA
    if not chainValid: continue
    var selfLoops = freeCount
    if lastLetter >= 0 and occurrences[lastLetter] == 1: selfLoops += 1
    transition[state][state] = selfLoops mod modulusValue
    for posX in 0 ..< restrictedCount:
      if (state and (1 shl posX)) != 0: continue
      let letterX = restricted[posX]
      var canAdd = true
      for posY in 0 ..< restrictedCount:
        if (state and (1 shl posY)) == 0: continue
        let letterY = restricted[posY]
        if not (firstPos[letterY] > lastPos[letterX]): canAdd = false
      if canAdd: transition[state][state or (1 shl posX)] += 1
  var vector = newSeq[int](stateCount)
  vector[0] = 1
  var power = transition
  var exponent = wordLength
  while exponent > 0:
    if (exponent and 1) == 1:
      var nextVector = newSeq[int](stateCount)
      for fromState in 0 ..< stateCount:
        let weight = vector[fromState]
        if weight == 0: continue
        for toState in 0 ..< stateCount:
          let step = power[fromState][toState]
          if step != 0:
            nextVector[toState] = (nextVector[toState] + weight * step) mod modulusValue
      vector = nextVector
    exponent = exponent div 2
    if exponent > 0:
      var nextPower = newSeq[seq[int]](stateCount)
      for state in 0 ..< stateCount:
        nextPower[state] = newSeq[int](stateCount)
      for fromState in 0 ..< stateCount:
        for midState in 0 ..< stateCount:
          let firstStep = power[fromState][midState]
          if firstStep == 0: continue
          for toState in 0 ..< stateCount:
            let secondStep = power[midState][toState]
            if secondStep == 0: continue
            nextPower[fromState][toState] =
              (nextPower[fromState][toState] + firstStep * secondStep) mod modulusValue
      power = nextPower
  var answer = 0
  for value in vector: answer = (answer + value) mod modulusValue
  return answer

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let wordLength = nextInt(inputData, scanPos)
  let alphabetSize = nextInt(inputData, scanPos)
  let givenWord = nextToken(inputData, scanPos)
  appendOutput($(countQuiteDifferent(wordLength, alphabetSize, givenWord)))
  outputBuffer.add "\n"

stdout.write outputBuffer
