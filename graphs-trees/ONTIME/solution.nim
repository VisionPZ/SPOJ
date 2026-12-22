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

proc nextTime(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var hour = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    hour = hour * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  var minute = 0
  if scanPos < inputData.len and inputData[scanPos] == ':':
    inc scanPos
    while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
      minute = minute * 10 + (int(inputData[scanPos]) - 48)
      inc scanPos
  hour * 60 + minute

type
  Shuttle = tuple[fromStation, firstRide, travelTime, frequency: int]

const
  campusDeadline = 8 * 60 + 15
  unreachable = -1

var outputBuffer = ""

proc appendNumber(value: int) =
  if value < 10:
    outputBuffer.add '0'
  outputBuffer.add $value

while true:
  let stationCount = nextInt()
  let connectionCount = nextInt()
  let requestCount = nextInt()
  if stationCount == 0 and connectionCount == 0 and requestCount == 0:
    break

  var incomingEdges = newSeq[seq[Shuttle]](stationCount + 1)
  for _ in 0..<connectionCount:
    let fromStation = nextInt()
    let toStation = nextInt()
    let firstRide = nextTime()
    let travelTime = nextInt()
    let frequency = nextInt()
    if fromStation >= 0 and fromStation <= stationCount and
       toStation >= 0 and toStation <= stationCount:
      incomingEdges[toStation].add (fromStation, firstRide, travelTime, frequency)

  var latestAt = newSeq[int](stationCount + 1)
  var settled = newSeq[bool](stationCount + 1)
  for station in 0..stationCount:
    latestAt[station] = unreachable
  latestAt[stationCount] = campusDeadline

  for _ in 0..<stationCount + 1:
    var pick = -1
    var pickValue = unreachable
    for station in 0..stationCount:
      if not settled[station] and latestAt[station] > pickValue:
        pickValue = latestAt[station]
        pick = station
    if pick < 0:
      break
    settled[pick] = true
    for shuttle in incomingEdges[pick]:
      if settled[shuttle.fromStation]:
        continue
      let arriveAllowed = latestAt[pick] - shuttle.travelTime
      if arriveAllowed < shuttle.firstRide:
        continue
      var departure = shuttle.firstRide
      if shuttle.frequency > 0:
        departure = shuttle.firstRide +
          ((arriveAllowed - shuttle.firstRide) div shuttle.frequency) * shuttle.frequency
      if departure > latestAt[shuttle.fromStation]:
        latestAt[shuttle.fromStation] = departure

  for _ in 0..<requestCount:
    let homeStation = nextInt()
    let walkTime = nextInt()
    var latest = unreachable
    if homeStation >= 0 and homeStation <= stationCount:
      latest = latestAt[homeStation]
    if latest == unreachable:
      outputBuffer.add "Doomed to be late\n"
    else:
      let leaveTime = latest - walkTime
      if leaveTime < 0:
        outputBuffer.add "Doomed to be late\n"
      else:
        outputBuffer.add "Leave no later than "
        appendNumber(leaveTime div 60)
        outputBuffer.add ':'
        appendNumber(leaveTime mod 60)
        outputBuffer.add '\n'
  outputBuffer.add '\n'

stdout.write outputBuffer
