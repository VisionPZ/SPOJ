{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const twoPi = 6.28318530717958647692
const costTolerance = 1e-9

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc formatHundredths(value: float): string =
  let cents = int(value * 100.0 + 0.5)
  result = $(cents div 100)
  result.add '.'
  let fraction = cents mod 100
  if fraction < 10:
    result.add '0'
  result.add $fraction

proc solveCase(colors: seq[int]): float =
  let locationCount = colors.len
  if locationCount == 0:
    return 0.0
  let inverseRadius = twoPi / float(locationCount)
  let doubledCount = 2 * locationCount
  var doubledColors = newSeq[int](doubledCount)
  for index in 0..<doubledCount:
    doubledColors[index] = colors[index mod locationCount]
  var costMatrix = newSeq[float](doubledCount * doubledCount)
  var heightMatrix = newSeq[int](doubledCount * doubledCount)
  for length in countup(2, locationCount, 2):
    for left in 0..(doubledCount - length):
      let right = left + length - 1
      var bestCost = 1e18
      var bestHeight = 0
      var partner = left + 1
      while partner <= right:
        if doubledColors[left] != doubledColors[partner]:
          var innerCost = 0.0
          var innerHeight = 0
          if partner > left + 1:
            innerCost = costMatrix[(left + 1) * doubledCount + (partner - 1)]
            innerHeight = heightMatrix[(left + 1) * doubledCount + (partner - 1)]
          var restCost = 0.0
          var restHeight = 0
          if partner < right:
            restCost = costMatrix[(partner + 1) * doubledCount + right]
            restHeight = heightMatrix[(partner + 1) * doubledCount + right]
          let pipeHeight = innerHeight + 1
          let span = partner - left
          let total = innerCost + float(span) +
                      float(pipeHeight) * (2.0 + float(span) * inverseRadius) + restCost
          let overallHeight = max(pipeHeight, restHeight)
          if total < bestCost - costTolerance or
             (total <= bestCost + costTolerance and overallHeight < bestHeight):
            bestCost = total
            bestHeight = overallHeight
        partner += 2
      costMatrix[left * doubledCount + right] = bestCost
      heightMatrix[left * doubledCount + right] = bestHeight
  result = 1e18
  for start in 0..<locationCount:
    let windowCost = costMatrix[start * doubledCount + (start + locationCount - 1)]
    if windowCost < result:
      result = windowCost

var colors: seq[int] = @[]
while true:
  let locationCount = nextInt()
  if locationCount == 0:
    break
  colors.setLen locationCount
  for index in 0..<locationCount:
    colors[index] = nextInt()
  appendOutput(formatHundredths(solveCase(colors)))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
