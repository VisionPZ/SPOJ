{.push checks: off.}
{.passC: "-O3".}

const deckNumbers = [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]
const deckSuits = ["espada", "basto", "copa", "oro"]
const flushBlockBytes = 1 shl 16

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
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\r', '\n'}:
    inc scanPos
  result = ""
  while scanPos < inputData.len and inputData[scanPos] notin {' ', '\t', '\r', '\n'}:
    result.add inputData[scanPos]
    inc scanPos

proc envidoValue(number: int): int =
  if number >= 10: 0 else: number

proc handScore(numbers: array[3, int], suits: array[3, string]): int =
  result = 0
  for index in 0..2:
    let singleValue = envidoValue(numbers[index])
    if singleValue > result:
      result = singleValue
  for first in 0..2:
    for second in (first + 1)..2:
      if suits[first] == suits[second]:
        let pairValue = 20 + envidoValue(numbers[first]) + envidoValue(numbers[second])
        if pairValue > result:
          result = pairValue

var outputBuffer = ""
while true:
  let firstNumber = nextInt()
  let firstSuit = nextWord()
  if firstNumber == -1:
    break
  var numbers: array[3, int]
  var suits: array[3, string]
  numbers[0] = firstNumber
  suits[0] = firstSuit
  numbers[1] = nextInt()
  suits[1] = nextWord()
  numbers[2] = nextInt()
  suits[2] = nextWord()

  let originalScore = handScore(numbers, suits)
  var bestGain = 0
  for discardIndex in 0..2:
    var keptNumbers: array[2, int]
    var keptSuits: array[2, string]
    var keptCount = 0
    for cardIndex in 0..2:
      if cardIndex != discardIndex:
        keptNumbers[keptCount] = numbers[cardIndex]
        keptSuits[keptCount] = suits[cardIndex]
        inc keptCount
    for deckNumber in deckNumbers:
      for deckSuit in deckSuits:
        var inHand = false
        for cardIndex in 0..2:
          if numbers[cardIndex] == deckNumber and suits[cardIndex] == deckSuit:
            inHand = true
        if inHand:
          continue
        var newNumbers: array[3, int]
        var newSuits: array[3, string]
        newNumbers[0] = keptNumbers[0]
        newSuits[0] = keptSuits[0]
        newNumbers[1] = keptNumbers[1]
        newSuits[1] = keptSuits[1]
        newNumbers[2] = deckNumber
        newSuits[2] = deckSuit
        let gain = handScore(newNumbers, newSuits) - originalScore
        if gain > bestGain:
          bestGain = gain
  outputBuffer.add $bestGain
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
