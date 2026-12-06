{.push checks: off.}
{.passC: "-O3".}

import algorithm

const firstDigitValue = 48
const maxCases = 20
const maxPairs = 100

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc numDigits(value: int): int =
  if value == 0:
    return 1
  result = 0
  var temp = value
  while temp > 0:
    temp = temp div 10
    result += 1

proc formatY(xValue, yValue: int): string =
  let digitCount = numDigits(xValue) - 1
  if yValue == 0:
    result = ""
    for _ in 1..digitCount:
      result.add '0'
    return
  var temp = yValue
  var digits: seq[char]
  while temp > 0:
    digits.add char(temp mod 10 + firstDigitValue)
    temp = temp div 10
  result = ""
  for _ in digits.len..<digitCount:
    result.add '0'
  for idx in countdown(digits.len - 1, 0):
    result.add digits[idx]

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)

var outputBuffer = ""

for caseIndex in 0..<caseCount:
  let nValue = nextInt(inputData, scanPos)
  var pairSet: seq[tuple[xVal: int, yVal: int]]
  var nStr = $nValue
  let nDigits = nStr.len
  var pow10 = 1
  var pow10Next = 10

  for digitIndex in 0..nDigits:
    if pow10 > nValue * 10:
      break
    let q = nValue div pow10
    let r = nValue mod pow10
    for carry in 0..1:
      var bValue: int
      if carry == 0:
        if (r and 1) != 0:
          continue
        bValue = r div 2
      else:
        let total = r + pow10
        if (total and 1) != 0:
          continue
        bValue = total div 2
        if bValue >= pow10:
          continue
      let val = q - carry
      if val < 0:
        continue
      let aVal = val div 11
      let dVal = val mod 11
      if dVal > 9:
        continue
      if aVal == 0 and dVal == 0:
        continue
      if aVal == 0 and dVal > 0 and digitIndex < 1:
        continue
      let xVal = aVal * pow10Next + dVal * pow10 + bValue
      let yVal = aVal * pow10 + bValue
      if xVal + yVal != nValue:
        continue
      if xVal < 10:
        continue
      var found = false
      for pairIdx in 0..<pairSet.len:
        if pairSet[pairIdx].xVal == xVal and pairSet[pairIdx].yVal == yVal:
          found = true
          break
      if not found:
        pairSet.add((xVal, yVal))
    pow10 = pow10Next
    pow10Next = pow10Next * 10

  pairSet.sort(
    proc(l, r: tuple[xVal: int, yVal: int]): int =
      if l.xVal < r.xVal: return -1
      if l.xVal > r.xVal: return 1
      return 0
  )
  outputBuffer.add $pairSet.len
  outputBuffer.add '\n'
  for pairIdx in 0..<pairSet.len:
    let xVal = pairSet[pairIdx].xVal
    let yVal = pairSet[pairIdx].yVal
    outputBuffer.add $xVal
    outputBuffer.add " + "
    outputBuffer.add formatY(xVal, yVal)
    outputBuffer.add " = "
    outputBuffer.add $nValue
    outputBuffer.add '\n'

stdout.write outputBuffer