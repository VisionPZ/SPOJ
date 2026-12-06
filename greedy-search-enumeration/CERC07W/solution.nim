{.push checks: off.}
{.passC: "-O3".}

import strutils

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const integrationPrecision = 400
const glassDensity = 2.5
const waterDensity = 1.0
const heightPrecision = 0.0000000001
const piValue = 3.14159265358979323846
const opNumber = 0
const opAdd = 1
const opSubtract = 2
const opMultiply = 3
const opDivide = 4
const opVariable = 5
const opNegate = 6
const opSquare = 7

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextFloat(data: string, pos: var int): float =
  while pos < data.len and not ((data[pos] >= '0' and data[pos] <= '9') or data[pos] == '.' or data[pos] == '-'):
    pos += 1
  var sign = 1.0
  if pos < data.len and data[pos] == '-':
    sign = -1.0
    pos += 1
  var value = 0.0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10.0 + float(int(data[pos]) - firstDigitValue)
    pos += 1
  if pos < data.len and data[pos] == '.':
    pos += 1
    var weight = 0.1
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      value = value + float(int(data[pos]) - firstDigitValue) * weight
      weight = weight * 0.1
      pos += 1
  return sign * value

proc nextLine(data: string, pos: var int): string =
  while pos < data.len and (data[pos] == '\n' or data[pos] == '\r' or data[pos] == ' ' or data[pos] == '\t'):
    pos += 1
  var lineText = ""
  while pos < data.len and data[pos] != '\n' and data[pos] != '\r':
    lineText.add data[pos]
    pos += 1
  while lineText.len > 0 and (lineText[lineText.len - 1] == ' ' or lineText[lineText.len - 1] == '\t'):
    lineText.setLen(lineText.len - 1)
  return lineText

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

type ExpressionParser = object
  text: string
  position: int
  opCodes: seq[int]
  values: seq[float]
  leftChild: seq[int]
  rightChild: seq[int]

proc addNode(parser: var ExpressionParser, opCode: int, leftIndex: int, rightIndex: int): int =
  parser.opCodes.add opCode
  parser.values.add 0.0
  parser.leftChild.add leftIndex
  parser.rightChild.add rightIndex
  return parser.opCodes.len - 1

proc peekChar(parser: var ExpressionParser): char =
  while parser.position < parser.text.len and (parser.text[parser.position] == ' ' or parser.text[parser.position] == '\t'):
    parser.position += 1
  if parser.position < parser.text.len:
    return parser.text[parser.position]
  return '\0'

proc takeChar(parser: var ExpressionParser): char =
  let currentChar = peekChar(parser)
  if currentChar != '\0':
    parser.position += 1
  return currentChar

proc parseNumberNode(parser: var ExpressionParser): int =
  let nodeIndex = addNode(parser, opNumber, 0, 0)
  var numberValue = 0.0
  var decimalWeight = 0.1
  var decimalPart = false
  while true:
    let currentChar = peekChar(parser)
    if currentChar >= '0' and currentChar <= '9':
      if decimalPart:
        numberValue = numberValue + float(int(currentChar) - firstDigitValue) * decimalWeight
        decimalWeight = decimalWeight * 0.1
      else:
        numberValue = numberValue * 10.0 + float(int(currentChar) - firstDigitValue)
    elif currentChar == '.':
      decimalPart = true
    else:
      break
    discard takeChar(parser)
  parser.values[nodeIndex] = numberValue
  return nodeIndex

proc parseExpression(parser: var ExpressionParser): int

proc parseOperand(parser: var ExpressionParser): int =
  var negate = false
  var nodeIndex = 0
  while true:
    let currentChar = peekChar(parser)
    if currentChar == '+':
      discard takeChar(parser)
    elif currentChar == '-':
      negate = not negate
      discard takeChar(parser)
    elif currentChar == '(':
      discard takeChar(parser)
      nodeIndex = parseExpression(parser)
      if peekChar(parser) == ')':
        discard takeChar(parser)
      break
    elif currentChar == 'x':
      discard takeChar(parser)
      nodeIndex = addNode(parser, opVariable, 0, 0)
      break
    else:
      nodeIndex = parseNumberNode(parser)
      if negate:
        parser.values[nodeIndex] = -parser.values[nodeIndex]
      return nodeIndex
  if negate:
    nodeIndex = addNode(parser, opNegate, nodeIndex, 0)
  return nodeIndex

proc parseProduct(parser: var ExpressionParser): int =
  var leftIndex = parseOperand(parser)
  while true:
    let currentChar = peekChar(parser)
    if currentChar != '*' and currentChar != '/':
      return leftIndex
    discard takeChar(parser)
    let rightIndex = parseOperand(parser)
    if currentChar == '*':
      leftIndex = addNode(parser, opMultiply, leftIndex, rightIndex)
    else:
      leftIndex = addNode(parser, opDivide, leftIndex, rightIndex)

proc parseExpression(parser: var ExpressionParser): int =
  var leftIndex = parseProduct(parser)
  while true:
    let currentChar = peekChar(parser)
    if currentChar != '+' and currentChar != '-':
      return leftIndex
    discard takeChar(parser)
    let rightIndex = parseProduct(parser)
    if currentChar == '+':
      leftIndex = addNode(parser, opAdd, leftIndex, rightIndex)
    else:
      leftIndex = addNode(parser, opSubtract, leftIndex, rightIndex)

var evaluationStack: seq[float]

proc buildOrder(parser: ExpressionParser, nodeIndex: int, order: var seq[int]) =
  let opCode = parser.opCodes[nodeIndex]
  if opCode == opNumber or opCode == opVariable:
    order.add nodeIndex
    return
  buildOrder(parser, parser.leftChild[nodeIndex], order)
  if opCode != opNegate and opCode != opSquare:
    buildOrder(parser, parser.rightChild[nodeIndex], order)
  order.add nodeIndex

proc evaluatePlan(parser: ExpressionParser, order: seq[int], xValue: float): float =
  var stackTop = 0
  for nodeIndex in order:
    let opCode = parser.opCodes[nodeIndex]
    if opCode == opNumber:
      evaluationStack[stackTop] = parser.values[nodeIndex]
      stackTop += 1
    elif opCode == opVariable:
      evaluationStack[stackTop] = xValue
      stackTop += 1
    elif opCode == opNegate:
      evaluationStack[stackTop - 1] = -evaluationStack[stackTop - 1]
    elif opCode == opSquare:
      evaluationStack[stackTop - 1] = evaluationStack[stackTop - 1] * evaluationStack[stackTop - 1]
    else:
      stackTop -= 1
      let leftValue = evaluationStack[stackTop - 1]
      let rightValue = evaluationStack[stackTop]
      if opCode == opAdd:
        evaluationStack[stackTop - 1] = leftValue + rightValue
      elif opCode == opSubtract:
        evaluationStack[stackTop - 1] = leftValue - rightValue
      elif opCode == opMultiply:
        evaluationStack[stackTop - 1] = leftValue * rightValue
      else:
        evaluationStack[stackTop - 1] = leftValue / rightValue
  return evaluationStack[0]

proc integratePair(parser: ExpressionParser, order: seq[int], lowerBound: float, upperBound: float): tuple[area: float, moment: float] =
  if upperBound <= lowerBound:
    return (0.0, 0.0)
  let subintervals = 2 * integrationPrecision
  let deltaWidth = (upperBound - lowerBound) / float(subintervals)
  let firstVal = evaluatePlan(parser, order, lowerBound)
  let lastVal = evaluatePlan(parser, order, upperBound)
  var areaSum = firstVal + lastVal
  var momentSum = lowerBound * firstVal + upperBound * lastVal
  for stepIndex in 1 .. integrationPrecision - 1:
    let oddPoint = lowerBound + float(2 * stepIndex - 1) * deltaWidth
    let oddVal = evaluatePlan(parser, order, oddPoint)
    areaSum = areaSum + 4.0 * oddVal
    momentSum = momentSum + 4.0 * oddPoint * oddVal
    let evenPoint = oddPoint + deltaWidth
    let evenVal = evaluatePlan(parser, order, evenPoint)
    areaSum = areaSum + 2.0 * evenVal
    momentSum = momentSum + 2.0 * evenPoint * evenVal
  let finalOddPoint = upperBound - deltaWidth
  let finalOddVal = evaluatePlan(parser, order, finalOddPoint)
  areaSum = areaSum + 4.0 * finalOddVal
  momentSum = momentSum + 4.0 * finalOddPoint * finalOddVal
  let scale = deltaWidth / 3.0
  return (scale * areaSum, scale * momentSum)

proc combinedCenter(parser: ExpressionParser, innerOrder: seq[int],
                    glassMassCenter: float, glassWeight: float, bottomValue: float, levelValue: float): float =
  let waterPair = integratePair(parser, innerOrder, bottomValue, levelValue)
  let waterWeight = waterDensity * waterPair.area
  if waterWeight <= 0.0:
    return glassMassCenter
  let waterMoment = waterDensity * waterPair.moment
  return (glassMassCenter * glassWeight + waterMoment) / (glassWeight + waterWeight)

var innerOrder: seq[int]
var outerOrder: seq[int]

while true:
  let heightValue = nextFloat(inputData, scanPos)
  let bottomValue = nextFloat(inputData, scanPos)
  if heightValue <= 0.0 and bottomValue <= 0.0:
    break
  let radiusExpression = nextLine(inputData, scanPos)
  let thicknessExpression = nextLine(inputData, scanPos)

  var parser: ExpressionParser
  parser.position = 0
  parser.opCodes = @[]
  parser.values = @[]
  parser.leftChild = @[]
  parser.rightChild = @[]
  parser.text = radiusExpression
  let outerRoot = parseExpression(parser)
  parser.text = thicknessExpression
  parser.position = 0
  let thicknessRoot = parseExpression(parser)
  let innerRoot = addNode(parser, opSubtract, outerRoot, thicknessRoot)
  let innerSquareRoot = addNode(parser, opSquare, innerRoot, 0)
  let outerSquareRoot = addNode(parser, opSquare, outerRoot, 0)

  evaluationStack = newSeq[float](parser.opCodes.len + 2)
  innerOrder = @[]
  outerOrder = @[]
  buildOrder(parser, innerSquareRoot, innerOrder)
  buildOrder(parser, outerSquareRoot, outerOrder)

  let outerPair = integratePair(parser, outerOrder, 0.0, heightValue)
  let innerPair = integratePair(parser, innerOrder, bottomValue, heightValue)
  let fullWeight = glassDensity * outerPair.area
  let airWeight = glassDensity * innerPair.area
  let glassWeight = fullWeight - airWeight
  let glassMassCenter = (glassDensity * outerPair.moment - glassDensity * innerPair.moment) / glassWeight

  var lowLevel = bottomValue
  var highLevel = heightValue
  var waterLevel: float
  if glassMassCenter <= lowLevel:
    waterLevel = lowLevel
  elif combinedCenter(parser, innerOrder, glassMassCenter, glassWeight, bottomValue, highLevel) >= highLevel:
    waterLevel = highLevel
  else:
    while highLevel - lowLevel > heightPrecision:
      let middleLevel = (lowLevel + highLevel) / 2.0
      let centerValue = combinedCenter(parser, innerOrder, glassMassCenter, glassWeight, bottomValue, middleLevel)
      if middleLevel < centerValue:
        lowLevel = middleLevel
      else:
        highLevel = middleLevel
    waterLevel = (lowLevel + highLevel) / 2.0

  let waterPair = integratePair(parser, innerOrder, bottomValue, waterLevel)
  var literCount = piValue * waterDensity * waterPair.area / 1000.0
  var waterDepth = waterLevel - bottomValue
  if literCount < 0.0:
    literCount = 0.0
  if waterDepth < 0.0:
    waterDepth = 0.0
  appendOutput("Pour " & formatFloat(literCount, ffDecimal, 3) & " litres / " &
               formatFloat(waterDepth, ffDecimal, 3) & " cm of water.\n")

stdout.write outputBuffer
outputBuffer.setLen 0
