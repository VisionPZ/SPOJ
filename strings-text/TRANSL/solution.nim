{.push checks: off.}
{.passC: "-O3".}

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

proc findWord(words: seq[string], token: string): int =
  for index in 0 ..< words.len:
    if words[index] == token: return index
  return -1

proc internWord(words: var seq[string], token: string): int =
  let existing = findWord(words, token)
  if existing >= 0: return existing
  words.add token
  return words.len - 1

proc bitCount(value: int): int =
  var current = value
  result = 0
  while current != 0:
    result += current and 1
    current = current shr 1

proc propagate(candidates: var seq[int], leftFirst: seq[int],
               rightFirst: seq[int], leftSecond: seq[int],
               rightSecond: seq[int], countFirst: int, countSecond: int): bool =
  while true:
    var changed = false
    for edge in 0 ..< leftFirst.len:
      let source = leftFirst[edge]
      let target = rightFirst[edge]
      var allowedSource = 0
      var allowedTarget = 0
      for other in 0 ..< leftSecond.len:
        let imageSource = leftSecond[other]
        let imageTarget = rightSecond[other]
        if (candidates[target] and (1 shl imageTarget)) != 0:
          allowedSource = allowedSource or (1 shl imageSource)
        if (candidates[source] and (1 shl imageSource)) != 0:
          allowedTarget = allowedTarget or (1 shl imageTarget)
      let narrowedSource = candidates[source] and allowedSource
      let narrowedTarget = candidates[target] and allowedTarget
      if narrowedSource != candidates[source]:
        candidates[source] = narrowedSource
        changed = true
      if narrowedTarget != candidates[target]:
        candidates[target] = narrowedTarget
        changed = true
      if candidates[source] == 0 or candidates[target] == 0: return false
    for word in 0 ..< countFirst:
      if bitCount(candidates[word]) == 1:
        let onlyBit = candidates[word]
        for other in 0 ..< countFirst:
          if other != word and (candidates[other] and onlyBit) != 0:
            candidates[other] = candidates[other] and (not onlyBit)
            changed = true
            if candidates[other] == 0: return false
    for image in 0 ..< countSecond:
      let imageBit = 1 shl image
      var holder = -1
      var holderCount = 0
      for word in 0 ..< countFirst:
        if (candidates[word] and imageBit) != 0:
          holder = word
          holderCount += 1
      if holderCount == 0: return false
      if holderCount == 1 and bitCount(candidates[holder]) > 1:
        candidates[holder] = imageBit
        changed = true
    if not changed: break
  return true

proc solveMapping(candidates: var seq[int], leftFirst: seq[int],
                  rightFirst: seq[int], leftSecond: seq[int],
                  rightSecond: seq[int], countFirst: int, countSecond: int): bool =
  if not propagate(candidates, leftFirst, rightFirst, leftSecond,
                   rightSecond, countFirst, countSecond): return false
  var branchWord = -1
  var branchCount = countSecond + 1
  for word in 0 ..< countFirst:
    let options = bitCount(candidates[word])
    if options > 1 and options < branchCount:
      branchCount = options
      branchWord = word
  if branchWord == -1: return true
  let options = candidates[branchWord]
  for image in 0 ..< countSecond:
    if (options and (1 shl image)) != 0:
      var trial = candidates
      trial[branchWord] = 1 shl image
      if solveMapping(trial, leftFirst, rightFirst, leftSecond,
                      rightSecond, countFirst, countSecond):
        candidates = trial
        return true
  return false

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var caseIndex = 0
while true:
  let phraseCount = nextInt(inputData, scanPos)
  if phraseCount == 0: break
  var wordsFirst: seq[string]
  var wordsSecond: seq[string]
  var leftFirst: seq[int]
  var rightFirst: seq[int]
  var leftSecond: seq[int]
  var rightSecond: seq[int]
  for phrase in 0 ..< phraseCount:
    let firstWord = nextToken(inputData, scanPos)
    let secondWord = nextToken(inputData, scanPos)
    leftFirst.add internWord(wordsFirst, firstWord)
    rightFirst.add internWord(wordsFirst, secondWord)
  for phrase in 0 ..< phraseCount:
    let firstWord = nextToken(inputData, scanPos)
    let secondWord = nextToken(inputData, scanPos)
    leftSecond.add internWord(wordsSecond, firstWord)
    rightSecond.add internWord(wordsSecond, secondWord)
  let countFirst = wordsFirst.len
  let countSecond = wordsSecond.len
  var outFirst = newSeq[int](countFirst)
  var inFirst = newSeq[int](countFirst)
  var outSecond = newSeq[int](countSecond)
  var inSecond = newSeq[int](countSecond)
  for edge in 0 ..< phraseCount:
    outFirst[leftFirst[edge]] += 1
    inFirst[rightFirst[edge]] += 1
    outSecond[leftSecond[edge]] += 1
    inSecond[rightSecond[edge]] += 1
  var candidates: seq[int]
  for word in 0 ..< countFirst:
    var allowed = 0
    for image in 0 ..< countSecond:
      if outFirst[word] == outSecond[image] and inFirst[word] == inSecond[image]:
        allowed = allowed or (1 shl image)
    candidates.add allowed
  discard solveMapping(candidates, leftFirst, rightFirst, leftSecond,
                       rightSecond, countFirst, countSecond)
  var order: seq[int]
  for word in 0 ..< countFirst: order.add word
  for index in 1 ..< order.len:
    let key = order[index]
    var previous = index - 1
    while previous >= 0 and wordsFirst[order[previous]] > wordsFirst[key]:
      order[previous + 1] = order[previous]
      previous -= 1
    order[previous + 1] = key
  if caseIndex > 0: outputBuffer.add "\n"
  for position in order:
    var image = 0
    while (candidates[position] and (1 shl image)) == 0: image += 1
    appendOutput(wordsFirst[position] & "/" & wordsSecond[image] & "\n")
  caseIndex += 1

stdout.write outputBuffer
