{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const firstUpperValue = 65
const firstLowerValue = 97
const upperLetterCount = 26
const bitsPerLetter = 6
const flushBlockBytes = 1 shl 18
const maxPaperCount = 1000
const maxReviewsPerPaper = 5
const maxTotalReviews = maxPaperCount * maxReviewsPerPaper

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextInstitutionCode(data: string, pos: var int): int64 =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var code = 0'i64
  while pos < data.len and data[pos] > ' ':
    let letterByte = int64(data[pos])
    let letterValue =
      if letterByte <= 90'i64:
        letterByte - firstUpperValue + 1'i64
      else:
        letterByte - firstLowerValue + upperLetterCount + 1'i64
    code = (code shl bitsPerLetter) or letterValue
    pos += 1
  return code

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var institutionCodes: array[maxPaperCount + 1, int64]
var reviewCounts: array[maxPaperCount + 1, int]
var paperHasProblem: array[maxPaperCount + 1, bool]
var assignedPapers: array[maxTotalReviews, int]

while true:
  let reviewsPerPaper = nextInt(inputData, scanPos)
  let paperCount = nextInt(inputData, scanPos)
  if reviewsPerPaper == 0 and paperCount == 0:
    break

  for paperIdx in 1..paperCount:
    reviewCounts[paperIdx] = 0
    paperHasProblem[paperIdx] = false

  for authorIdx in 1..paperCount:
    institutionCodes[authorIdx] = nextInstitutionCode(inputData, scanPos)
    let rowStart = (authorIdx - 1) * reviewsPerPaper
    for slotIdx in 0..<reviewsPerPaper:
      let paperId = nextInt(inputData, scanPos)
      assignedPapers[rowStart + slotIdx] = paperId
      reviewCounts[paperId] += 1
      for earlierIdx in 0..<slotIdx:
        if assignedPapers[rowStart + earlierIdx] == paperId:
          paperHasProblem[paperId] = true

  for authorIdx in 1..paperCount:
    let reviewerInstitution = institutionCodes[authorIdx]
    let rowStart = (authorIdx - 1) * reviewsPerPaper
    for slotIdx in 0..<reviewsPerPaper:
      let paperId = assignedPapers[rowStart + slotIdx]
      if institutionCodes[paperId] == reviewerInstitution:
        paperHasProblem[paperId] = true

  var problemCount = 0
  for paperIdx in 1..paperCount:
    if paperHasProblem[paperIdx] or reviewCounts[paperIdx] != reviewsPerPaper:
      problemCount += 1

  if problemCount == 0:
    appendOutput("NO PROBLEMS FOUND\n")
  elif problemCount == 1:
    appendOutput("1 PROBLEM FOUND\n")
  else:
    appendOutput($problemCount)
    appendOutput(" PROBLEMS FOUND\n")

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
