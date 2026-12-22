{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  firstUpperValue = 65
  maxAgents = 26
  maxRoomSlots = 10000
  maxFloorSlots = 100
  enterExitSeconds = 30
  transferSeconds = 10
  floorTravelSeconds = 30
  elevPeriodSeconds = 5
  stateEntry = 0
  stateWaitRoom = 1
  stateWaitElev = 2
  stateDone = 3
  neverTime = 1000000000

type
  AgentState = object
    code: char
    present: bool
    rooms: seq[int]
    stays: seq[int]
    nextRoomIndex: int
    phase: int
    readyTime: int
    currentFloor: int
    currentRoom: int
    outputLog: string

proc skipSpaces(inputData: string, scanPos: var int) =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos += 1

proc readInt(inputData: string, scanPos: var int): int =
  skipSpaces(inputData, scanPos)
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  result = value

proc readTimeSeconds(inputData: string, scanPos: var int): int =
  let hoursValue = readInt(inputData, scanPos)
  if scanPos < inputData.len and inputData[scanPos] == ':':
    scanPos += 1
  let minsValue = readInt(inputData, scanPos)
  if scanPos < inputData.len and inputData[scanPos] == ':':
    scanPos += 1
  let secsValue = readInt(inputData, scanPos)
  result = hoursValue * 3600 + minsValue * 60 + secsValue

proc nextElevTime(baseTime: int): int =
  let remainder = baseTime mod elevPeriodSeconds
  if remainder == 0:
    result = baseTime
  else:
    result = baseTime + elevPeriodSeconds - remainder

proc appendTwoDigits(buffer: var string, value: int) =
  buffer.add char(firstDigitValue + (value div 10))
  buffer.add char(firstDigitValue + (value mod 10))

proc appendTime(buffer: var string, totalSeconds: int) =
  let hoursValue = totalSeconds div 3600
  let minsValue = (totalSeconds mod 3600) div 60
  let secsValue = totalSeconds mod 60
  appendTwoDigits(buffer, hoursValue)
  buffer.add ':'
  appendTwoDigits(buffer, minsValue)
  buffer.add ':'
  appendTwoDigits(buffer, secsValue)

proc appendRoomCode(buffer: var string, roomCode: int) =
  buffer.add char(firstDigitValue + (roomCode div 1000) mod 10)
  buffer.add char(firstDigitValue + (roomCode div 100) mod 10)
  buffer.add char(firstDigitValue + (roomCode div 10) mod 10)
  buffer.add char(firstDigitValue + (roomCode mod 10))

proc appendSpanPrefix(buffer: var string, startTime: int, endTime: int) =
  appendTime(buffer, startTime)
  buffer.add ' '
  appendTime(buffer, endTime)
  buffer.add ' '

proc appendInterval(buffer: var string, startTime: int, endTime: int, message: string) =
  appendSpanPrefix(buffer, startTime, endTime)
  buffer.add message
  buffer.add '\n'

proc appendRoomMsg(buffer: var string, startTime: int, endTime: int, prefix: string, roomCode: int) =
  appendSpanPrefix(buffer, startTime, endTime)
  buffer.add prefix
  appendRoomCode(buffer, roomCode)
  buffer.add '\n'

proc appendRoomToRoom(buffer: var string, startTime: int, endTime: int, fromRoom: int, toRoom: int) =
  appendSpanPrefix(buffer, startTime, endTime)
  buffer.add "Transfer from room "
  appendRoomCode(buffer, fromRoom)
  buffer.add " to room "
  appendRoomCode(buffer, toRoom)
  buffer.add '\n'

proc appendRoomToElev(buffer: var string, startTime: int, endTime: int, fromRoom: int) =
  appendSpanPrefix(buffer, startTime, endTime)
  buffer.add "Transfer from room "
  appendRoomCode(buffer, fromRoom)
  buffer.add " to elevator\n"

proc appendElevToRoom(buffer: var string, startTime: int, endTime: int, toRoom: int) =
  appendSpanPrefix(buffer, startTime, endTime)
  buffer.add "Transfer from elevator to room "
  appendRoomCode(buffer, toRoom)
  buffer.add '\n'

proc main() =
  var inputData = ""
  var lineBuf = ""
  while readLine(stdin, lineBuf):
    inputData.add lineBuf
    inputData.add '\n'

  var agents: array[maxAgents, AgentState]
  var roomFreeAt: array[maxRoomSlots, int]
  var elevFreeAt: array[maxFloorSlots, int]
  var activeCount = 0

  var scanPos = 0
  while true:
    skipSpaces(inputData, scanPos)
    if scanPos >= inputData.len:
      break
    let codeChar = inputData[scanPos]
    if codeChar == '.':
      break
    scanPos += 1
    let agentIndex = int(codeChar) - firstUpperValue
    let enterTime = readTimeSeconds(inputData, scanPos)
    agents[agentIndex].code = codeChar
    agents[agentIndex].present = true
    agents[agentIndex].rooms = @[]
    agents[agentIndex].stays = @[]
    agents[agentIndex].nextRoomIndex = 0
    agents[agentIndex].phase = stateEntry
    agents[agentIndex].readyTime = enterTime
    agents[agentIndex].currentFloor = 1
    agents[agentIndex].currentRoom = 0
    agents[agentIndex].outputLog = ""
    while true:
      let roomCode = readInt(inputData, scanPos)
      if roomCode == 0:
        break
      let stayDuration = readInt(inputData, scanPos)
      agents[agentIndex].rooms.add roomCode
      agents[agentIndex].stays.add stayDuration
    activeCount += 1

  while activeCount > 0:
    var bestTime = neverTime
    var bestAgent = -1
    for agentIndex in 0 .. maxAgents - 1:
      if not agents[agentIndex].present or agents[agentIndex].phase == stateDone:
        continue
      var earliestTime = neverTime
      let phase = agents[agentIndex].phase
      if phase == stateEntry:
        earliestTime = agents[agentIndex].readyTime
      elif phase == stateWaitRoom:
        let freeAt = roomFreeAt[agents[agentIndex].currentRoom]
        if agents[agentIndex].readyTime > freeAt:
          earliestTime = agents[agentIndex].readyTime
        else:
          earliestTime = freeAt
      else:
        let freeAt = elevFreeAt[agents[agentIndex].currentFloor]
        let waitBase = if agents[agentIndex].readyTime > freeAt: agents[agentIndex].readyTime else: freeAt
        earliestTime = nextElevTime(waitBase)
      if earliestTime < bestTime:
        bestTime = earliestTime
        bestAgent = agentIndex

    if bestAgent < 0:
      break

    let phase = agents[bestAgent].phase
    if phase == stateEntry:
      let leaveReception = bestTime + enterExitSeconds
      appendInterval(agents[bestAgent].outputLog, bestTime, leaveReception, "Entry")
      let firstRoom = agents[bestAgent].rooms[0]
      let firstFloor = firstRoom div 100
      agents[bestAgent].readyTime = leaveReception
      if firstFloor == 1:
        agents[bestAgent].phase = stateWaitRoom
        agents[bestAgent].currentFloor = 1
        agents[bestAgent].currentRoom = firstRoom
      else:
        agents[bestAgent].phase = stateWaitElev
        agents[bestAgent].currentFloor = 1
    elif phase == stateWaitRoom:
      let waitStart = agents[bestAgent].readyTime
      let currentRoom = agents[bestAgent].currentRoom
      if bestTime > waitStart:
        appendRoomMsg(agents[bestAgent].outputLog, waitStart, bestTime, "Waiting in front of room ", currentRoom)
      let roomIdx = agents[bestAgent].nextRoomIndex
      let stayDuration = agents[bestAgent].stays[roomIdx]
      let leaveRoomTime = bestTime + stayDuration
      appendRoomMsg(agents[bestAgent].outputLog, bestTime, leaveRoomTime, "Stay in room ", currentRoom)
      roomFreeAt[currentRoom] = leaveRoomTime
      agents[bestAgent].nextRoomIndex = roomIdx + 1
      if agents[bestAgent].nextRoomIndex >= agents[bestAgent].rooms.len:
        if agents[bestAgent].currentFloor == 1:
          appendInterval(agents[bestAgent].outputLog, leaveRoomTime, leaveRoomTime + enterExitSeconds, "Exit")
          agents[bestAgent].phase = stateDone
          activeCount -= 1
        else:
          let reachElevTime = leaveRoomTime + transferSeconds
          appendRoomToElev(agents[bestAgent].outputLog, leaveRoomTime, reachElevTime, currentRoom)
          agents[bestAgent].phase = stateWaitElev
          agents[bestAgent].readyTime = reachElevTime
      else:
        let nextRoom = agents[bestAgent].rooms[agents[bestAgent].nextRoomIndex]
        let nextFloor = nextRoom div 100
        let arriveNextTime = leaveRoomTime + transferSeconds
        if nextFloor == agents[bestAgent].currentFloor:
          appendRoomToRoom(agents[bestAgent].outputLog, leaveRoomTime, arriveNextTime, currentRoom, nextRoom)
          agents[bestAgent].currentRoom = nextRoom
          agents[bestAgent].phase = stateWaitRoom
          agents[bestAgent].readyTime = arriveNextTime
        else:
          appendRoomToElev(agents[bestAgent].outputLog, leaveRoomTime, arriveNextTime, currentRoom)
          agents[bestAgent].phase = stateWaitElev
          agents[bestAgent].readyTime = arriveNextTime
    else:
      let waitStart = agents[bestAgent].readyTime
      if bestTime > waitStart:
        appendInterval(agents[bestAgent].outputLog, waitStart, bestTime, "Waiting in elevator queue")
      let curFloor = agents[bestAgent].currentFloor
      elevFreeAt[curFloor] = bestTime + elevPeriodSeconds
      let isExiting = agents[bestAgent].nextRoomIndex >= agents[bestAgent].rooms.len
      let targetFloor = if isExiting: 1 else: agents[bestAgent].rooms[agents[bestAgent].nextRoomIndex] div 100
      let floorDiff = if targetFloor >= curFloor: targetFloor - curFloor else: curFloor - targetFloor
      let arriveFloorTime = bestTime + floorDiff * floorTravelSeconds
      appendInterval(agents[bestAgent].outputLog, bestTime, arriveFloorTime, "Stay in elevator")
      if isExiting:
        appendInterval(agents[bestAgent].outputLog, arriveFloorTime, arriveFloorTime + enterExitSeconds, "Exit")
        agents[bestAgent].phase = stateDone
        activeCount -= 1
      else:
        let nextRoom = agents[bestAgent].rooms[agents[bestAgent].nextRoomIndex]
        let arriveRoomTime = arriveFloorTime + transferSeconds
        appendElevToRoom(agents[bestAgent].outputLog, arriveFloorTime, arriveRoomTime, nextRoom)
        agents[bestAgent].currentFloor = targetFloor
        agents[bestAgent].currentRoom = nextRoom
        agents[bestAgent].phase = stateWaitRoom
        agents[bestAgent].readyTime = arriveRoomTime

  var outputBuffer = ""
  var wroteAny = false
  for agentIndex in 0 .. maxAgents - 1:
    if agents[agentIndex].present:
      if wroteAny:
        outputBuffer.add '\n'
      wroteAny = true
      outputBuffer.add agents[agentIndex].code
      outputBuffer.add '\n'
      outputBuffer.add agents[agentIndex].outputLog
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
