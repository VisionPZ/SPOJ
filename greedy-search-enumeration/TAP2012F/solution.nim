{.push checks: off.}
{.passC: "-O3".}

const
  MaxPlayers = 9
  MaxListLength = 100
  MaxPairsCapacity = 512
  MaxOneCapacity = 1024
  InputBufferSize = 1 shl 18
  OutputBufferSize = 1 shl 18
  FlushReserveBytes = 1024
  ZeroDigitCode = 48

var
  rivalLists: array[MaxPlayers + 1, array[MaxListLength + 1, uint8]]
  listLengths: array[MaxPlayers + 1, int]
  readPositions: array[MaxPlayers + 1, int]
  pairLeft: array[MaxPairsCapacity, int]
  pairRight: array[MaxPairsCapacity, int]
  pairTop: int
  oneStack: array[MaxOneCapacity, int]
  oneTop: int
  inputBuf: array[InputBufferSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufferSize, char]
  outputPos: int

proc readByte(targetChar: var char): bool =
  if inputPos >= inputLen:
    inputPos = 0
    inputLen = readBuffer(stdin, addr inputBuf[0], InputBufferSize)
    if inputLen <= 0:
      return false
  targetChar = inputBuf[inputPos]
  inc inputPos
  result = true

proc readNextInt(parsedValue: var int): bool =
  var currentChar = '\0'
  while true:
    if not readByte(currentChar):
      return false
    if currentChar > ' ':
      break

  var sign = 1
  if currentChar == '-':
    sign = -1
    if not readByte(currentChar):
      return false
  elif currentChar == '+':
    if not readByte(currentChar):
      return false

  var accumulator = 0
  while currentChar >= '0' and currentChar <= '9':
    accumulator = accumulator * 10 + (ord(currentChar) - ZeroDigitCode)
    if not readByte(currentChar):
      break

  parsedValue = sign * accumulator
  result = true

proc readRivalList(player: int) =
  var currentChar = '\0'
  while true:
    if not readByte(currentChar):
      listLengths[player] = 0
      return
    if currentChar > ' ':
      break

  var lengthCount = 0
  while currentChar > ' ':
    rivalLists[player][lengthCount] = uint8(ord(currentChar) - ZeroDigitCode)
    inc lengthCount
    if not readByte(currentChar):
      break

  listLengths[player] = lengthCount

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc registerFront(player: int) =
  if readPositions[player] >= listLengths[player]:
    return
  let rival = int(rivalLists[player][readPositions[player]])
  if rival == 1:
    oneStack[oneTop] = player
    inc oneTop
  elif readPositions[rival] < listLengths[rival] and
      int(rivalLists[rival][readPositions[rival]]) == player:
    pairLeft[pairTop] = player
    pairRight[pairTop] = rival
    inc pairTop

proc solveCase(playerCount: int) =
  pairTop = 0
  oneTop = 0

  for player in 2 .. playerCount:
    readRivalList(player)
    readPositions[player] = 0

  for player in 2 .. playerCount:
    if readPositions[player] < listLengths[player]:
      let rival = int(rivalLists[player][0])
      if rival == 1:
        oneStack[oneTop] = player
        inc oneTop
      elif rival < player and readPositions[rival] < listLengths[rival] and
          int(rivalLists[rival][0]) == player:
        pairLeft[pairTop] = rival
        pairRight[pairTop] = player
        inc pairTop

  if outputPos + FlushReserveBytes >= OutputBufferSize:
    flushOutput()

  while pairTop > 0 or oneTop > 0:
    while pairTop > 0:
      dec pairTop
      let firstPlayer = pairLeft[pairTop]
      let secondPlayer = pairRight[pairTop]
      inc readPositions[firstPlayer]
      inc readPositions[secondPlayer]
      if readPositions[firstPlayer] < listLengths[firstPlayer] and
          readPositions[secondPlayer] < listLengths[secondPlayer] and
          int(rivalLists[firstPlayer][readPositions[firstPlayer]]) == secondPlayer and
          int(rivalLists[secondPlayer][readPositions[secondPlayer]]) == firstPlayer:
        pairLeft[pairTop] = firstPlayer
        pairRight[pairTop] = secondPlayer
        inc pairTop
      else:
        registerFront(firstPlayer)
        registerFront(secondPlayer)
    if oneTop > 0:
      dec oneTop
      let rivalPlayer = oneStack[oneTop]
      outputBuf[outputPos] = char(ZeroDigitCode + rivalPlayer)
      inc outputPos
      inc readPositions[rivalPlayer]
      registerFront(rivalPlayer)

  outputBuf[outputPos] = '\n'
  inc outputPos

proc solveAll() =
  var playerCount = 0
  while readNextInt(playerCount):
    if playerCount < 0:
      break
    solveCase(playerCount)
  flushOutput()

solveAll()
