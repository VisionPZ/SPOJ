{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const nameLength = 8

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc splitName(fullName: string, namePart: var string, extPart: var string) =
  var pointPos = 0
  for charPos in 0 ..< fullName.len:
    if fullName[charPos] == '.':
      pointPos = charPos
      break
  if pointPos == 0: pointPos = fullName.len
  namePart = fullName[1 ..< pointPos]
  if pointPos < fullName.len:
    extPart = fullName[pointPos + 1 ..< fullName.len]
  else:
    extPart = ""

proc createMask(names: seq[string]): string =
  var mask = ""
  for charPos in 0 ..< nameLength:
    var sameChar = true
    var oneEnded = false
    var allEnded = true
    for name in names:
      if name.len <= charPos:
        oneEnded = true
      else:
        allEnded = false
    if allEnded or oneEnded:
      if not allEnded: mask.add '*'
      return mask
    var lastChar = ' '
    for name in names:
      if lastChar == ' ':
        lastChar = name[charPos]
      elif lastChar != name[charPos]:
        sameChar = false
    if sameChar:
      mask.add lastChar
    else:
      mask.add '?'
  return mask

proc fits(value: string, mask: string): bool =
  for charPos in 0 ..< mask.len:
    if mask[charPos] == '*': return true
    if charPos >= value.len: return false
    if mask[charPos] != '?' and mask[charPos] != value[charPos]:
      return false
  return value.len == mask.len

proc separates(nameMask: string, extMask: string,
               keepNames: seq[string], keepExts: seq[string]): bool =
  for index in 0 ..< keepNames.len:
    if fits(keepNames[index], nameMask) and fits(keepExts[index], extMask):
      return false
  return true

proc widenComponent(baseMask: string, isName: bool,
                    nameMask: var string, extMask: var string,
                    keepNames: seq[string], keepExts: seq[string]) =
  if baseMask == "*": return
  var candidateName = if isName: "*" else: nameMask
  var candidateExt = if isName: extMask else: "*"
  if separates(candidateName, candidateExt, keepNames, keepExts):
    if isName: nameMask = candidateName else: extMask = candidateExt
    return
  var widened = baseMask
  for charPos in 0 ..< widened.len:
    if widened[charPos] == '*': break
    if widened[charPos] == '?': continue
    let savedChar = widened[charPos]
    widened[charPos] = '?'
    candidateName = if isName: widened else: nameMask
    candidateExt = if isName: extMask else: widened
    if not separates(candidateName, candidateExt, keepNames, keepExts):
      widened[charPos] = savedChar
  for starStart in 0 ..< widened.len:
    var withStar = widened[0 ..< starStart]
    withStar.add '*'
    candidateName = if isName: withStar else: nameMask
    candidateExt = if isName: extMask else: withStar
    if separates(candidateName, candidateExt, keepNames, keepExts):
      widened = withStar
      break
  if isName: nameMask = widened else: extMask = widened

var linePos = 0
var datasetCount = 0
while linePos < inputData.len and inputData[linePos] != '\n': linePos += 1
for charPos in 0 ..< linePos:
  if inputData[charPos] >= '0' and inputData[charPos] <= '9':
    datasetCount = datasetCount * 10 + int(inputData[charPos]) - firstDigitValue
linePos += 1

for datasetIndex in 0 ..< datasetCount:
  var deleteNames: seq[string]
  var deleteExts: seq[string]
  var keepNames: seq[string]
  var keepExts: seq[string]
  while linePos <= inputData.len:
    var lineEnd = linePos
    while lineEnd < inputData.len and inputData[lineEnd] != '\n': lineEnd += 1
    let token = if lineEnd < inputData.len: inputData[linePos ..< lineEnd] else: ""
    linePos = lineEnd + 1
    if token.len == 0:
      if deleteNames.len > 0 or keepNames.len > 0: break
      continue
    var namePart = ""
    var extPart = ""
    splitName(token, namePart, extPart)
    if token[0] == '-':
      deleteNames.add namePart
      deleteExts.add extPart
    else:
      keepNames.add namePart
      keepExts.add extPart
    if linePos >= inputData.len: break
  var nameMask = createMask(deleteNames)
  var extMask = createMask(deleteExts)
  if not separates(nameMask, extMask, keepNames, keepExts):
    if datasetIndex > 0: outputBuffer.add '\n'
    outputBuffer.add "IMPOSSIBLE\n"
    continue
  widenComponent(nameMask, true, nameMask, extMask, keepNames, keepExts)
  widenComponent(extMask, false, nameMask, extMask, keepNames, keepExts)
  if datasetIndex > 0: outputBuffer.add '\n'
  outputBuffer.add "DEL "
  outputBuffer.add nameMask
  outputBuffer.add '.'
  outputBuffer.add extMask
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
