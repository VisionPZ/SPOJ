{.push checks: off.}
{.passC: "-O3".}

const emptyEdge = 0
const firstDigitValue = 48
const initialBufferBytes = 1 shl 20

var inputBuffer: ptr UncheckedArray[char]
var inputLength = 0
var fallbackInput = ""

proc loadInput() =
  var reportedSize: int64 = 0
  try:
    reportedSize = getFileSize(stdin)
  except IOError:
    reportedSize = 0
  if reportedSize > 0:
    let totalBytes = int(reportedSize)
    inputBuffer = cast[ptr UncheckedArray[char]](alloc(totalBytes + 1))
    var loadedBytes = 0
    while loadedBytes < totalBytes:
      let gotBytes = stdin.readBuffer(addr inputBuffer[loadedBytes], totalBytes - loadedBytes)
      if gotBytes <= 0:
        break
      loadedBytes += gotBytes
    inputBuffer[loadedBytes] = '\n'
    inputLength = loadedBytes
  else:
    fallbackInput = newString(initialBufferBytes)
    var loadedBytes = 0
    while true:
      if loadedBytes == fallbackInput.len:
        fallbackInput.setLen(fallbackInput.len * 2)
      let gotBytes = stdin.readBuffer(addr fallbackInput[loadedBytes], fallbackInput.len - loadedBytes)
      if gotBytes <= 0:
        break
      loadedBytes += gotBytes
    fallbackInput.setLen(loadedBytes + 1)
    fallbackInput[loadedBytes] = '\n'
    inputLength = loadedBytes
    inputBuffer = cast[ptr UncheckedArray[char]](addr fallbackInput[0])

loadInput()

var scanIndex = 0

proc nextInt(): int =
  var index = scanIndex
  while index < inputLength and (inputBuffer[index] < '0' or inputBuffer[index] > '9'):
    index += 1
  var value = 0
  while true:
    let digit = int(inputBuffer[index]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    index += 1
  scanIndex = index
  return value

proc answerText(isStrong: bool): string =
  if isStrong:
    return "Yes"
  return "No"

var outputBuffer = ""
let caseCount = nextInt()
for caseNumber in 0 .. caseCount - 1:
  let fieldWidth = nextInt()
  let fieldHeight = nextInt()
  let passCount = nextInt()
  let rowLength = fieldHeight + 1
  let siteCount = (fieldWidth + 1) * rowLength
  let goalSite = fieldWidth * rowLength + fieldHeight div 2
  var reverseHead = newSeq[int](siteCount)
  var edgeFrom = newSeq[int](passCount + 1)
  var edgeNext = newSeq[int](passCount + 1)
  var usedSite = newSeq[bool](siteCount)
  var isStrong = true
  var edgeIndex = 0
  for passNumber in 0 .. passCount - 1:
    let startX = nextInt()
    let startY = nextInt()
    let endX = nextInt()
    let endY = nextInt()
    if endX < startX:
      isStrong = false
    let startSite = startX * rowLength + startY
    let endSite = endX * rowLength + endY
    usedSite[startSite] = true
    usedSite[endSite] = true
    edgeIndex += 1
    edgeFrom[edgeIndex] = startSite
    edgeNext[edgeIndex] = reverseHead[endSite]
    reverseHead[endSite] = edgeIndex
  var reachable = newSeq[bool](siteCount)
  var queue = newSeq[int](siteCount)
  var queueHead = 0
  var queueTail = 0
  reachable[goalSite] = true
  queue[queueTail] = goalSite
  queueTail += 1
  while queueHead < queueTail:
    let currentSite = queue[queueHead]
    queueHead += 1
    var edgeCursor = reverseHead[currentSite]
    while edgeCursor != emptyEdge:
      let previousSite = edgeFrom[edgeCursor]
      if not reachable[previousSite]:
        reachable[previousSite] = true
        queue[queueTail] = previousSite
        queueTail += 1
      edgeCursor = edgeNext[edgeCursor]
  if isStrong:
    for siteIndex in 0 .. siteCount - 1:
      if usedSite[siteIndex] and not reachable[siteIndex]:
        isStrong = false
        break
  outputBuffer.add answerText(isStrong)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
