const upperLetterBase = 65
const lowerLetterBase = 97
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

proc scanStoreCode(data: string, scanPos: var int, storeIndex: int): int64 =
  var letterIndex = 0
  var storeCode: int64 = 0
  while scanPos < data.len and data[scanPos] != '"':
    let currentChar = data[scanPos]
    if currentChar >= 'A' and currentChar <= 'Z':
      storeCode += int64(int(currentChar) - upperLetterBase + letterIndex + storeIndex)
      inc letterIndex
    elif currentChar >= 'a' and currentChar <= 'z':
      storeCode += int64(int(currentChar) - lowerLetterBase + letterIndex + storeIndex)
      inc letterIndex
    inc scanPos
  if scanPos < data.len and data[scanPos] == '"':
    inc scanPos
  return storeCode

var scanPos = 0
var outputBuffer = ""

while scanPos < inputData.len:
  while scanPos < inputData.len and inputData[scanPos] != '{':
    inc scanPos
  if scanPos >= inputData.len:
    break
  inc scanPos
  outputBuffer.add '{'
  var storeIndex = 0
  while scanPos < inputData.len:
    while scanPos < inputData.len and inputData[scanPos] != '"' and inputData[scanPos] != '}':
      inc scanPos
    if scanPos >= inputData.len:
      break
    if inputData[scanPos] == '}':
      inc scanPos
      break
    inc scanPos
    let storeCode = scanStoreCode(inputData, scanPos, storeIndex)
    if storeIndex > 0:
      outputBuffer.add ','
    outputBuffer.add $storeCode
    inc storeIndex
  outputBuffer.add "}\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
