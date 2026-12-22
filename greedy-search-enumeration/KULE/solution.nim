{.push checks: off.}
{.passC: "-O3".}

proc nextCleanLine(): string =
  var line = ""
  while readLine(stdin, line):
    var first = 0
    var last = line.len - 1
    while first <= last and line[first] in {' ', '\t', '\r'}:
      inc first
    while last >= first and line[last] in {' ', '\t', '\r'}:
      dec last
    if first <= last:
      return line[first..last]
  return ""

proc firstInteger(text: string): int =
  var value = 0
  var seenDigit = false
  for ch in text:
    if ch >= '0' and ch <= '9':
      value = value * 10 + (int(ch) - 48)
      seenDigit = true
    elif seenDigit:
      break
  return value

let sphereCount = firstInteger(nextCleanLine())
let minimumSphere = 1
let maximumSphere = sphereCount

proc emitWeighing(leftList, rightList: seq[int]) =
  var line = "WEIGHT "
  line.add $leftList.len
  for id in leftList:
    line.add ' '
    line.add $id
  for id in rightList:
    line.add ' '
    line.add $id
  line.add '\n'
  stdout.write line
  stdout.flushFile()

proc readResponse(): string =
  return nextCleanLine()

proc genuineSphere(excludedList: seq[int]): int =
  for id in minimumSphere..maximumSphere:
    var isExcluded = false
    for other in excludedList:
      if other == id:
        isExcluded = true
    if not isExcluded:
      return id
  return minimumSphere

var heavyList: seq[int] = @[]
var lightList: seq[int] = @[]
var candidateList: seq[int] = @[]
for id in minimumSphere..maximumSphere:
  candidateList.add id

while candidateList.len >= 2:
  let currentCount = candidateList.len
  let groupSize = max(1, (currentCount + 1) div 3)
  let leftList = candidateList[0..<groupSize]
  let rightList = candidateList[groupSize..<2 * groupSize]
  let restList = candidateList[2 * groupSize..<currentCount]
  emitWeighing(leftList, rightList)
  let response = readResponse()
  if response == "EQUAL":
    candidateList = restList
    if candidateList.len == 0:
      candidateList = @[leftList[0]]
  else:
    if response == "LEFT":
      heavyList = leftList
      lightList = rightList
    else:
      heavyList = rightList
      lightList = leftList
    break

if heavyList.len == 0 and lightList.len == 0:
  if candidateList.len >= 1:
    heavyList = @[candidateList[0]]
    lightList = @[candidateList[0]]
  else:
    heavyList = @[minimumSphere]
    lightList = @[minimumSphere]

while heavyList.len + lightList.len > 2:
  let heavyCount = heavyList.len
  let lightCount = lightList.len
  let totalCount = heavyCount + lightCount
  let targetCount = (totalCount + 1) div 3
  var heavyLeft = min(heavyCount div 2, (targetCount + 1) div 2)
  var lightLeft = min(lightCount div 2, targetCount - heavyLeft)
  if heavyLeft + lightLeft < targetCount:
    heavyLeft = min(heavyCount div 2, targetCount - lightLeft)
  var leftList = heavyList[0..<heavyLeft]
  leftList.add lightList[0..<lightLeft]
  var rightList = heavyList[heavyLeft..<2 * heavyLeft]
  rightList.add lightList[lightLeft..<2 * lightLeft]
  emitWeighing(leftList, rightList)
  let response = readResponse()
  if response == "LEFT":
    heavyList = heavyList[0..<heavyLeft]
    lightList = lightList[lightLeft..<2 * lightLeft]
  elif response == "RIGHT":
    heavyList = heavyList[heavyLeft..<2 * heavyLeft]
    lightList = lightList[0..<lightLeft]
  else:
    heavyList = heavyList[2 * heavyLeft..<heavyCount]
    lightList = lightList[2 * lightLeft..<lightCount]

var answer = 0
if heavyList.len + lightList.len == 1:
  if heavyList.len == 1:
    answer = heavyList[0]
  else:
    answer = -lightList[0]
elif heavyList.len == 1 and lightList.len == 1 and heavyList[0] == lightList[0]:
  let suspect = heavyList[0]
  let honest = genuineSphere(@[suspect])
  emitWeighing(@[suspect], @[honest])
  let response = readResponse()
  if response == "LEFT":
    answer = suspect
  else:
    answer = -suspect
elif heavyList.len == 2:
  let firstSuspect = heavyList[0]
  let secondSuspect = heavyList[1]
  emitWeighing(@[firstSuspect], @[secondSuspect])
  let response = readResponse()
  if response == "LEFT":
    answer = firstSuspect
  else:
    answer = secondSuspect
elif lightList.len == 2:
  let firstSuspect = lightList[0]
  let secondSuspect = lightList[1]
  emitWeighing(@[firstSuspect], @[secondSuspect])
  let response = readResponse()
  if response == "RIGHT":
    answer = -firstSuspect
  else:
    answer = -secondSuspect
else:
  let heavySuspect = heavyList[0]
  let lightSuspect = lightList[0]
  let honest = genuineSphere(@[heavySuspect, lightSuspect])
  emitWeighing(@[heavySuspect], @[honest])
  let response = readResponse()
  if response == "LEFT":
    answer = heavySuspect
  else:
    answer = -lightSuspect

var answerLine = "ANSWER "
answerLine.add $answer
answerLine.add '\n'
stdout.write answerLine
stdout.flushFile()
