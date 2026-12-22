{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

const maxCompanies = 234
const maxWords = (maxCompanies + 63) div 64

var reachable: array[maxCompanies * maxWords, uint64]
var outputBuffer = ""
var caseNumber = 1

while true:
  let companyCount = nextInt()
  let transactionCount = nextInt()
  if companyCount == 0 and transactionCount == 0:
    break
  let wordCount = (companyCount + 63) div 64
  for index in 0..<companyCount * wordCount:
    reachable[index] = 0'u64
  for company in 0..<companyCount:
    reachable[company * wordCount + (company shr 6)] = 1'u64 shl (company and 63)
  var rejectedCount = 0
  for _ in 0..<transactionCount:
    let buyer = nextInt() - 1
    let target = nextInt() - 1
    let targetRow = target * wordCount
    let buyerWord = buyer shr 6
    let buyerMask = 1'u64 shl (buyer and 63)
    if (reachable[targetRow + buyerWord] and buyerMask) != 0'u64:
      inc rejectedCount
    else:
      for company in 0..<companyCount:
        let row = company * wordCount
        if (reachable[row + buyerWord] and buyerMask) != 0'u64:
          for wordIndex in 0..<wordCount:
            reachable[row + wordIndex] = reachable[row + wordIndex] or reachable[targetRow + wordIndex]
  outputBuffer.add $caseNumber
  outputBuffer.add ". "
  outputBuffer.add $rejectedCount
  outputBuffer.add '\n'
  inc caseNumber

stdout.write outputBuffer
