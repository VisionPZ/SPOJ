{.push checks: off.}
{.passC: "-O3".}

import strutils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

type
  HuffNode = object
    frequency: int
    earliestIndex: int
    memberIndices: seq[int]

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc precedes(leftNode, rightNode: HuffNode): bool =
  if leftNode.frequency != rightNode.frequency:
    return leftNode.frequency < rightNode.frequency
  return leftNode.earliestIndex < rightNode.earliestIndex

proc sortNodes(nodeList: var seq[HuffNode]) =
  for rightPos in 1 .. nodeList.len - 1:
    var cursor = rightPos
    while cursor > 0 and not precedes(nodeList[cursor - 1], nodeList[cursor]):
      swap nodeList[cursor - 1], nodeList[cursor]
      cursor -= 1

proc encodeSet(radix, symbolCount: int, frequencies: seq[int]): seq[seq[int]] =
  var nodeList: seq[HuffNode]
  for symbolPos in 0 .. symbolCount - 1:
    var members: seq[int]
    members.add symbolPos
    nodeList.add HuffNode(frequency: frequencies[symbolPos], earliestIndex: symbolPos, memberIndices: members)
  var paddedCount = symbolCount
  while (paddedCount - 1) mod (radix - 1) != 0:
    var members: seq[int]
    nodeList.add HuffNode(frequency: 0, earliestIndex: paddedCount, memberIndices: members)
    paddedCount += 1
  var codeDigits: seq[seq[int]]
  for symbolPos in 0 .. symbolCount - 1:
    codeDigits.add newSeq[int]()
  while nodeList.len > 1:
    sortNodes(nodeList)
    var combinedFrequency = 0
    var combinedEarliest = nodeList[0].earliestIndex
    var combinedMembers: seq[int]
    for digit in 0 .. radix - 1:
      for member in nodeList[digit].memberIndices:
        codeDigits[member].add digit
        combinedMembers.add member
      combinedFrequency += nodeList[digit].frequency
      if nodeList[digit].earliestIndex < combinedEarliest:
        combinedEarliest = nodeList[digit].earliestIndex
    var combinedNode = HuffNode(frequency: combinedFrequency, earliestIndex: combinedEarliest, memberIndices: combinedMembers)
    var nextList: seq[HuffNode]
    for nodePos in radix .. nodeList.len - 1:
      nextList.add nodeList[nodePos]
    nextList.add combinedNode
    nodeList = nextList
  return codeDigits

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""
var caseNumber = 0
var radix = nextInt(inputData, scanPos)
while radix != 0:
  let symbolCount = nextInt(inputData, scanPos)
  var frequencies: seq[int]
  for symbolPos in 0 .. symbolCount - 1:
    frequencies.add nextInt(inputData, scanPos)
  caseNumber += 1
  let codeDigits = encodeSet(radix, symbolCount, frequencies)
  var weightedLength = 0.int64
  var totalFrequency = 0.int64
  for symbolPos in 0 .. symbolCount - 1:
    weightedLength += int64(frequencies[symbolPos]) * int64(codeDigits[symbolPos].len)
    totalFrequency += int64(frequencies[symbolPos])
  let average = formatFloat(float64(weightedLength) / float64(totalFrequency), ffDecimal, 2)
  outputBuffer.add "Set "
  outputBuffer.add $caseNumber
  outputBuffer.add "; average length "
  outputBuffer.add average
  outputBuffer.add '\n'
  for symbolPos in 0 .. symbolCount - 1:
    outputBuffer.add "    "
    outputBuffer.add char(ord('A') + symbolPos)
    outputBuffer.add ": "
    for digitPos in countdown(codeDigits[symbolPos].len - 1, 0):
      outputBuffer.add char(firstDigitValue + codeDigits[symbolPos][digitPos])
    outputBuffer.add '\n'
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  radix = nextInt(inputData, scanPos)

stdout.write outputBuffer
