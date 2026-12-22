{.push checks: off.}
{.passC: "-O3".}

import tables
import algorithm

const flushBlockBytes = 1 shl 18
const asciiZero = 48
const spaceChar = ' '
const tabChar = '\t'
const newlineChar = '\n'
const carriageReturn = '\r'

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add newlineChar

var readPos = 0

proc readLineAt(data: string, position: var int): string =
  let start = position
  while position < data.len and data[position] != newlineChar:
    inc position
  var stop = position
  if position < data.len:
    inc position
  if stop > start and data[stop - 1] == carriageReturn:
    dec stop
  return data[start ..< stop]

proc isBlank(line: string): bool =
  for character in line:
    if character != spaceChar and character != tabChar and character != carriageReturn:
      return false
  return true

proc nextNonBlank(data: string, position: var int): string =
  while position < data.len:
    let line = readLineAt(data, position)
    if not isBlank(line):
      return line
  return ""

proc firstInt(line: string): int =
  var position = 0
  while position < line.len and (line[position] < '0' or line[position] > '9'):
    inc position
  var value = 0
  while position < line.len and line[position] >= '0' and line[position] <= '9':
    value = value * 10 + int(line[position]) - asciiZero
    inc position
  return value

proc splitTokens(line: string): seq[string] =
  result = @[]
  var position = 0
  while position < line.len:
    while position < line.len and (line[position] == spaceChar or line[position] == tabChar):
      inc position
    if position >= line.len:
      break
    let start = position
    while position < line.len and line[position] != spaceChar and line[position] != tabChar:
      inc position
    result.add line[start ..< position]

type
  ExpressionTable = Table[string, seq[string]]
  ValueTable = Table[string, int]

proc parseExpression(tokens: seq[string], position: var int,
                     expressions: ExpressionTable,
                     values: var ValueTable): int

proc evaluateCell(cell: string, expressions: ExpressionTable,
                  values: var ValueTable): int =
  if values.hasKey(cell):
    return values[cell]
  let tokens = expressions[cell]
  var position = 0
  let value = parseExpression(tokens, position, expressions, values)
  values[cell] = value
  return value

proc parseNatural(token: string): int =
  var value = 0
  for character in token:
    value = value * 10 + int(character) - asciiZero
  return value

proc parseFactor(tokens: seq[string], position: var int,
                 expressions: ExpressionTable,
                 values: var ValueTable): int =
  let token = tokens[position]
  inc position
  if token[0] >= '0' and token[0] <= '9':
    return parseNatural(token)
  return evaluateCell(token, expressions, values)

proc parseTerm(tokens: seq[string], position: var int,
               expressions: ExpressionTable,
               values: var ValueTable): int =
  result = parseFactor(tokens, position, expressions, values)
  while position < tokens.len and (tokens[position] == "*" or tokens[position] == "/"):
    let operator = tokens[position]
    inc position
    let rightValue = parseFactor(tokens, position, expressions, values)
    if operator == "*":
      result = result * rightValue
    else:
      result = result div rightValue

proc parseExpression(tokens: seq[string], position: var int,
                     expressions: ExpressionTable,
                     values: var ValueTable): int =
  result = parseTerm(tokens, position, expressions, values)
  while position < tokens.len and (tokens[position] == "+" or tokens[position] == "-"):
    let operator = tokens[position]
    inc position
    let rightValue = parseTerm(tokens, position, expressions, values)
    if operator == "+":
      result = result + rightValue
    else:
      result = result - rightValue

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let testCount = firstInt(nextNonBlank(inputData, readPos))
for caseIndex in 0 ..< testCount:
  let cellCount = firstInt(nextNonBlank(inputData, readPos))
  var expressions: ExpressionTable = initTable[string, seq[string]]()
  var cellNames: seq[string] = @[]
  for definitionIndex in 0 ..< cellCount:
    let formula = nextNonBlank(inputData, readPos)
    let parts = splitTokens(formula)
    let cellName = parts[0]
    expressions[cellName] = parts[2 .. ^1]
    cellNames.add cellName
  var values: ValueTable = initTable[string, int]()
  sort(cellNames, cmp[string])
  for cellName in cellNames:
    let value = evaluateCell(cellName, expressions, values)
    appendOutput(cellName)
    appendOutput(" = ")
    appendOutput($value)
    appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
