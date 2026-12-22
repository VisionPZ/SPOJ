{.push checks: off.}
{.passC: "-O3".}

const maxNodes = 101
const maxConnections = 1000
const digitOffset = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc skipSeparators() =
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\n', '\r'}:
    inc scanPos

proc nextInt(): int =
  skipSeparators()
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - digitOffset)
    inc scanPos
  sign * value

proc nextReal(): float64 =
  skipSeparators()
  var sign = 1.0
  if scanPos < inputData.len and (inputData[scanPos] == '-' or inputData[scanPos] == '+'):
    if inputData[scanPos] == '-':
      sign = -1.0
    inc scanPos
  var value = 0.0
  var sawDigit = false
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10.0 + float64(int(inputData[scanPos]) - digitOffset)
    inc scanPos
    sawDigit = true
  if scanPos < inputData.len and inputData[scanPos] == '.':
    inc scanPos
    var scale = 0.1
    while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
      value += float64(int(inputData[scanPos]) - digitOffset) * scale
      scale *= 0.1
      inc scanPos
      sawDigit = true
  if sawDigit and scanPos < inputData.len and (inputData[scanPos] == 'e' or inputData[scanPos] == 'E'):
    inc scanPos
    var exponentSign = 1
    if scanPos < inputData.len and (inputData[scanPos] == '-' or inputData[scanPos] == '+'):
      if inputData[scanPos] == '-':
        exponentSign = -1
      inc scanPos
    var exponent = 0
    while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
      exponent = exponent * 10 + (int(inputData[scanPos]) - digitOffset)
      inc scanPos
    var factor = 1.0
    for _ in 0..<exponent:
      factor *= 10.0
    if exponentSign < 0:
      value /= factor
    else:
      value *= factor
  sign * value

var parent: array[maxNodes, int]

proc findRoot(node: int): int =
  var current = node
  while parent[current] != current:
    parent[current] = parent[parent[current]]
    current = parent[current]
  current

proc unite(first, second: int) =
  let rootFirst = findRoot(first)
  let rootSecond = findRoot(second)
  if rootFirst != rootSecond:
    parent[rootFirst] = rootSecond

var edgeFirst: array[maxConnections, int]
var edgeSecond: array[maxConnections, int]
var edgeImpedanceRe: array[maxConnections, float64]
var edgeImpedanceIm: array[maxConnections, float64]

var matrixRe: array[maxNodes, array[maxNodes, float64]]
var matrixIm: array[maxNodes, array[maxNodes, float64]]
var rhsRe: array[maxNodes, float64]
var rhsIm: array[maxNodes, float64]
var nodePosition: array[maxNodes, int]
var solutionRe: array[maxNodes, float64]
var solutionIm: array[maxNodes, float64]

proc buildSystem(nodeCount, connectionCount, ground, source: int): int =
  let sourceRoot = findRoot(source)
  var size = 0
  for node in 1..nodeCount:
    if node != ground and findRoot(node) == sourceRoot:
      nodePosition[node] = size
      inc size
  for row in 0..<size:
    rhsRe[row] = 0.0
    rhsIm[row] = 0.0
    for column in 0..<size:
      matrixRe[row][column] = 0.0
      matrixIm[row][column] = 0.0
  for edge in 0..<connectionCount:
    let first = edgeFirst[edge]
    let second = edgeSecond[edge]
    if first == second:
      continue
    let impedanceRe = edgeImpedanceRe[edge]
    let impedanceIm = edgeImpedanceIm[edge]
    let impedanceNorm = impedanceRe * impedanceRe + impedanceIm * impedanceIm
    let admitRe = impedanceRe / impedanceNorm
    let admitIm = -impedanceIm / impedanceNorm
    if first != ground:
      matrixRe[nodePosition[first]][nodePosition[first]] += admitRe
      matrixIm[nodePosition[first]][nodePosition[first]] += admitIm
    if second != ground:
      matrixRe[nodePosition[second]][nodePosition[second]] += admitRe
      matrixIm[nodePosition[second]][nodePosition[second]] += admitIm
    if first != ground and second != ground:
      matrixRe[nodePosition[first]][nodePosition[second]] -= admitRe
      matrixIm[nodePosition[first]][nodePosition[second]] -= admitIm
      matrixRe[nodePosition[second]][nodePosition[first]] -= admitRe
      matrixIm[nodePosition[second]][nodePosition[first]] -= admitIm
  rhsRe[nodePosition[source]] = 1.0
  rhsIm[nodePosition[source]] = 0.0
  size

proc solveSystem(size: int) =
  for column in 0..<size:
    var pivot = column
    var bestMagnitude = matrixRe[column][column] * matrixRe[column][column] +
                        matrixIm[column][column] * matrixIm[column][column]
    for row in column + 1..<size:
      let magnitude = matrixRe[row][column] * matrixRe[row][column] +
                      matrixIm[row][column] * matrixIm[row][column]
      if magnitude > bestMagnitude:
        bestMagnitude = magnitude
        pivot = row
    if pivot != column:
      for k in 0..<size:
        let swapRe = matrixRe[column][k]
        matrixRe[column][k] = matrixRe[pivot][k]
        matrixRe[pivot][k] = swapRe
        let swapIm = matrixIm[column][k]
        matrixIm[column][k] = matrixIm[pivot][k]
        matrixIm[pivot][k] = swapIm
      let swapRhsRe = rhsRe[column]
      rhsRe[column] = rhsRe[pivot]
      rhsRe[pivot] = swapRhsRe
      let swapRhsIm = rhsIm[column]
      rhsIm[column] = rhsIm[pivot]
      rhsIm[pivot] = swapRhsIm
    let pivotRe = matrixRe[column][column]
    let pivotIm = matrixIm[column][column]
    let pivotNorm = pivotRe * pivotRe + pivotIm * pivotIm
    for row in column + 1..<size:
      let entryRe = matrixRe[row][column]
      let entryIm = matrixIm[row][column]
      if entryRe == 0.0 and entryIm == 0.0:
        continue
      let factorRe = (entryRe * pivotRe + entryIm * pivotIm) / pivotNorm
      let factorIm = (entryIm * pivotRe - entryRe * pivotIm) / pivotNorm
      for k in column..<size:
        matrixRe[row][k] -= factorRe * matrixRe[column][k] - factorIm * matrixIm[column][k]
        matrixIm[row][k] -= factorRe * matrixIm[column][k] + factorIm * matrixRe[column][k]
      rhsRe[row] -= factorRe * rhsRe[column] - factorIm * rhsIm[column]
      rhsIm[row] -= factorRe * rhsIm[column] + factorIm * rhsRe[column]
  for row in countdown(size - 1, 0):
    var sumRe = rhsRe[row]
    var sumIm = rhsIm[row]
    for k in row + 1..<size:
      sumRe -= matrixRe[row][k] * solutionRe[k] - matrixIm[row][k] * solutionIm[k]
      sumIm -= matrixRe[row][k] * solutionIm[k] + matrixIm[row][k] * solutionRe[k]
    let diagonalRe = matrixRe[row][row]
    let diagonalIm = matrixIm[row][row]
    let diagonalNorm = diagonalRe * diagonalRe + diagonalIm * diagonalIm
    solutionRe[row] = (sumRe * diagonalRe + sumIm * diagonalIm) / diagonalNorm
    solutionIm[row] = (sumIm * diagonalRe - sumRe * diagonalIm) / diagonalNorm

var outputBuffer = ""

proc appendFixed2(value: float64) =
  var scaled = value * 100.0
  var rounded: int64
  if scaled >= 0.0:
    rounded = int64(scaled + 0.5)
  else:
    rounded = -int64(-scaled + 0.5)
  if rounded < 0:
    outputBuffer.add '-'
    rounded = -rounded
  outputBuffer.add $(rounded div 100)
  outputBuffer.add '.'
  let fraction = int(rounded mod 100)
  if fraction < 10:
    outputBuffer.add '0'
  outputBuffer.add $fraction

while true:
  let nodeCount = nextInt()
  let connectionCount = nextInt()
  let queryCount = nextInt()
  if nodeCount == 0 and connectionCount == 0 and queryCount == 0:
    break
  for node in 1..nodeCount:
    parent[node] = node
  for edge in 0..<connectionCount:
    let first = nextInt()
    let second = nextInt()
    edgeFirst[edge] = first
    edgeSecond[edge] = second
    edgeImpedanceRe[edge] = nextReal()
    edgeImpedanceIm[edge] = nextReal()
    if first != second:
      unite(first, second)
  for _ in 0..<queryCount:
    let source = nextInt()
    let sink = nextInt()
    if source == sink:
      outputBuffer.add "0.00 0.00\n"
    elif findRoot(source) != findRoot(sink):
      outputBuffer.add "no connection\n"
    else:
      let size = buildSystem(nodeCount, connectionCount, sink, source)
      solveSystem(size)
      let position = nodePosition[source]
      appendFixed2(solutionRe[position])
      outputBuffer.add ' '
      appendFixed2(solutionIm[position])
      outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  outputBuffer.add '\n'
stdout.write outputBuffer
