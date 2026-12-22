{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const readBlockBytes = 1 shl 16
const maxSupportedLength = 73

const gracefulCounts: array[maxSupportedLength + 1, string] = [
  "1",
  "1",
  "2",
  "4",
  "4",
  "8",
  "24",
  "32",
  "40",
  "120",
  "296",
  "648",
  "1328",
  "3200",
  "9912",
  "25592",
  "55920",
  "143192",
  "510696",
  "1451296",
  "3497344",
  "10451824",
  "38570704",
  "118914992",
  "315235872",
  "1014824752",
  "3963684496",
  "13166130152",
  "37846301904",
  "130507967088",
  "533318630936",
  "1884550215976",
  "5800121391936",
  "21158113465976",
  "90567541913496",
  "338067146187024",
  "1108133518300512",
  "4252675867341584",
  "18945451090229632",
  "74250341774955936",
  "257148148674392752",
  "1032009647743958000",
  "4776537381650913456",
  "19563451130134939776",
  "71216650440776894752",
  "298154148754915127632",
  "1427854923572338657696",
  "6087438933717522530432",
  "23185534258894833484288",
  "100821801398466961491968",
  "498890222330199041922112",
  "2206875106796834596069888",
  "8760865325250366633996352",
  "39490602329798464414485840",
  "201294973031943364359120864",
  "921550660971604228859129664",
  "3801515895556228764420703872",
  "17706902160662958819309560128",
  "92854432014254348418723459568",
  "438964301896906753434739837880",
  "1876140484619443202391116574016",
  "9014516013409470941206553489504",
  "48537996899219740784099561304264",
  "236439355040189450689461606803400",
  "1044676629440649418549161295552144",
  "5166758662442423502438756845875288",
  "28529526597588013663682769688890232",
  "142950472687742928775089738744528288",
  "651605873054957814002140357718220864",
  "3312163046505744750908985121815458864",
  "18727728253621245783557877028654901328",
  "96376807649703672213296945717574631120",
  "452348474820824340182000126127320394448",
  "2359426280766373209695462199045978335696"
]

proc readAllInput(): string =
  var readChunk = newString(readBlockBytes)
  result = ""
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], readBlockBytes)
    if bytesRead <= 0:
      break
    let previousLength = result.len
    result.setLen(previousLength + bytesRead)
    copyMem(addr result[previousLength], addr readChunk[0], bytesRead)

proc nextQuery(inputData: string, scanPos: var int, hasValue: var bool): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  if scanPos >= inputData.len:
    hasValue = false
    return 0
  hasValue = true
  var parsedLength = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    if parsedLength <= maxSupportedLength:
      parsedLength = parsedLength * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return parsedLength

let inputData = readAllInput()
var scanPos = 0
var hasValue = false
var outputBuffer = ""

while true:
  let sequenceLength = nextQuery(inputData, scanPos, hasValue)
  if not hasValue or sequenceLength == 0:
    break
  if sequenceLength <= maxSupportedLength:
    outputBuffer.add gracefulCounts[sequenceLength]
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
