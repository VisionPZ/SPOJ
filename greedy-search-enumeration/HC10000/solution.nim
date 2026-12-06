{.push checks: off.}
{.optimization: speed.}
{.passC: "-O3".}
const flushBlockBytes = 1 shl 17
const modulusValue = 1000000000'i64
const maximumLevel = 62
const tableStride = 68
const degreeLimit = 66

var countsTable: seq[int64]
var sumsTable: seq[int64]
var levelBase: array[tableStride, int64]
var offsetStack: array[tableStride, array[tableStride, int64]]
var answerSum: int64

proc tableSlot(flagIndex, height, degree: int): int =
  ((flagIndex * (maximumLevel + 1) + height) * (degreeLimit + 1) + degree) * tableStride

proc reduceMod(value: int64): int64 =
  result = value mod modulusValue
  if result < 0:
    result += modulusValue

proc childDegreeOf(degree, childIndex: int, lastFlag: bool): int =
  if childIndex == degree and lastFlag:
    return degree + 1
  return childIndex

proc childIsLastChild(degree, childIndex: int, lastFlag: bool): bool =
  return childIndex == degree and lastFlag

proc buildTables() =
  countsTable = newSeq[int64]((2 * (maximumLevel + 1) * (degreeLimit + 1)) * tableStride)
  sumsTable = newSeq[int64](countsTable.len)
  levelBase[0] = 1
  levelBase[1] = 0
  var power: int64 = 1
  for depth in 2 .. tableStride - 1:
    levelBase[depth] = power
    power = (power * 2) mod modulusValue
  for flagIndex in 0 .. 1:
    for degree in 0 .. degreeLimit:
      let base = tableSlot(flagIndex, 0, degree)
      countsTable[base + 1] = 1
      sumsTable[base + 1] = 1
  var running: array[tableStride, int64]
  for height in 1 .. maximumLevel:
    let highestDegree = maximumLevel - height
    for degree in 1 .. highestDegree:
      for flagIndex in 0 .. 1:
        let target = tableSlot(flagIndex, height, degree)
        for level in 0 .. tableStride - 1:
          running[level] = 0
        for childIndex in 1 .. degree:
          let lastChild = childIsLastChild(degree, childIndex, flagIndex == 1)
          let degreeOfChild = childDegreeOf(degree, childIndex, flagIndex == 1)
          let source = tableSlot(if lastChild: 1 else: 0, height - 1, degreeOfChild)
          var shift = 0'i64
          for level in 1 .. height:
            let addCount = countsTable[source + level]
            sumsTable[target + level + 1] = (sumsTable[target + level + 1] +
              sumsTable[source + level] +
              (addCount mod modulusValue) * (shift mod modulusValue)) mod modulusValue
            countsTable[target + level + 1] += addCount
            shift = running[level]
            running[level] += addCount
        countsTable[target + 1] = 1
        sumsTable[target + 1] = 1

proc placeAggregate(tableBase, tableLevel, levelTotal, depth: int) =
  var partial: int64 = 0
  for levelIndex in 1 .. levelTotal:
    let tableIndex = tableBase + tableLevel + levelIndex - 1
    let nodeCount = countsTable[tableIndex]
    partial = (partial +
      levelBase[depth + levelIndex] * (nodeCount mod modulusValue) +
      sumsTable[tableIndex] +
      (nodeCount mod modulusValue) * (offsetStack[depth][levelIndex - 1] mod modulusValue)) mod modulusValue
  answerSum = (answerSum + partial) mod modulusValue

proc deepestCount(height, degree: int, lastFlag: bool): int64 =
  if height == 0:
    return 1
  return countsTable[tableSlot(if lastFlag: 1 else: 0, height, degree) + height + 1]

proc walkPrefix(height, degree: int, lastFlag: bool, depth: int,
                parentPosition: int64, remaining: int64) =
  answerSum = (answerSum + levelBase[depth] + parentPosition) mod modulusValue
  if height == 0:
    return
  let flagIndex = if lastFlag: 1 else: 0
  let stateSlot = tableSlot(flagIndex, height, degree)
  if remaining == countsTable[stateSlot + height + 1]:
    placeAggregate(stateSlot, 2, height, depth)
    return
  var childIndex = 1
  var consumed: int64 = 0
  while childIndex <= degree:
    let lastChild = childIsLastChild(degree, childIndex, lastFlag)
    let degreeOfChild = childDegreeOf(degree, childIndex, lastFlag)
    let childDeep = deepestCount(height - 1, degreeOfChild, lastChild)
    if consumed + childDeep >= remaining:
      break
    consumed += childDeep
    childIndex += 1
  var prefixSlot = -1
  if childIndex > 1:
    prefixSlot = tableSlot(0, height, childIndex - 1)
    placeAggregate(prefixSlot, 2, height, depth)
  let cutLast = childIsLastChild(degree, childIndex, lastFlag)
  let cutDegree = childDegreeOf(degree, childIndex, lastFlag)
  for levelIndex in 0 .. height - 1:
    var prefixCount = 0'i64
    if prefixSlot >= 0:
      prefixCount = countsTable[prefixSlot + levelIndex + 2]
    offsetStack[depth + 1][levelIndex] = offsetStack[depth][levelIndex + 1] + prefixCount
  walkPrefix(height - 1, cutDegree, cutLast, depth + 1,
             offsetStack[depth][0] + 1, remaining - consumed)
  if childIndex < degree and height >= 2:
    let fullSlot = tableSlot(flagIndex, height, degree)
    let prefixAllSlot = tableSlot(0, height, childIndex)
    var partial: int64 = 0
    var previousPrefixCount: int64 = 0
    for levelIndex in 1 .. height - 1:
      let fullIndex = fullSlot + 1 + levelIndex
      let prefixIndex = prefixAllSlot + 1 + levelIndex
      let suffixCount = countsTable[fullIndex] - countsTable[prefixIndex]
      let suffixSum = reduceMod(sumsTable[fullIndex] - sumsTable[prefixIndex] -
        (suffixCount mod modulusValue) * (previousPrefixCount mod modulusValue))
      let shift = offsetStack[depth][levelIndex - 1] + previousPrefixCount
      partial = (partial +
        levelBase[depth + levelIndex] * (suffixCount mod modulusValue) +
        suffixSum +
        (suffixCount mod modulusValue) * (shift mod modulusValue)) mod modulusValue
      previousPrefixCount = countsTable[prefixIndex]
    answerSum = (answerSum + partial) mod modulusValue

proc solveOne(target: int64): int64 =
  if target == 1:
    return 1
  if target == 2:
    return 2
  var generation = 0
  var power: int64 = 1
  while power * 2 <= target - 1:
    power = power * 2
    generation += 1
  generation += 1
  for level in 0 .. tableStride - 1:
    offsetStack[1][level] = 0
  answerSum = 1
  walkPrefix(generation - 1, 2, true, 1, 1, target - power)
  return answerSum

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - 48)
    pos += 1
  return value

buildTables()

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = int(nextInt(inputData, scanPos))
for caseIndex in 0 .. caseCount - 1:
  let target = nextInt(inputData, scanPos)
  appendOutput($solveOne(target))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
