{.push checks: off.}
{.passC: "-O3".}

const
  MaxCardValue = 6
  TotalCardSum = 84
  TargetSum = 31
  StateCount = 15625
  FullDeckState = 15624
  InputChunkBytes = 1 shl 16
  OutputChunkBytes = 1 shl 18

const CardStrides: array[MaxCardValue + 1, int] = [0, 1, 5, 25, 125, 625, 3125]

var currentPlayerWins: array[StateCount, uint8]
var inputBuffer: array[InputChunkBytes, char]
var outputBuffer: array[OutputChunkBytes, char]
var outputLen = 0

proc buildWinTable() =
  var cardCounts: array[MaxCardValue + 1, int]
  for stateIndex in 0 ..< StateCount:
    var remainingCode = stateIndex
    var playedSum = TotalCardSum
    for cardValue in 1 .. MaxCardValue:
      let countLeft = remainingCode mod 5
      remainingCode = remainingCode div 5
      cardCounts[cardValue] = countLeft
      playedSum -= cardValue * countLeft
    if playedSum > TargetSum:
      continue
    var canForceWin: uint8 = 0
    for cardValue in 1 .. MaxCardValue:
      if cardCounts[cardValue] > 0 and playedSum + cardValue <= TargetSum:
        if currentPlayerWins[stateIndex - CardStrides[cardValue]] == 0:
          canForceWin = 1
          break
    currentPlayerWins[stateIndex] = canForceWin

proc flushOutput() =
  var written = 0
  while written < outputLen:
    let chunkWritten = stdout.writeBuffer(addr outputBuffer[written], outputLen - written)
    if chunkWritten <= 0:
      break
    written += chunkWritten
  outputLen = 0

proc emitWinner(stateIndex: int, turnBit: int) =
  if outputLen + 3 > OutputChunkBytes:
    flushOutput()
  outputBuffer[outputLen] = ' '
  if currentPlayerWins[stateIndex] != uint8(turnBit):
    outputBuffer[outputLen + 1] = 'A'
  else:
    outputBuffer[outputLen + 1] = 'B'
  outputBuffer[outputLen + 2] = '\n'
  outputLen += 3

proc main() =
  buildWinTable()
  var stateIndex = FullDeckState
  var turnBit = 0
  var lineOpen = false
  while true:
    let bytesRead = stdin.readBuffer(addr inputBuffer[0], InputChunkBytes)
    if bytesRead <= 0:
      break
    for byteIndex in 0 ..< bytesRead:
      let ch = inputBuffer[byteIndex]
      if ch >= '1' and ch <= '6':
        let cardValue = ord(ch) - ord('0')
        stateIndex -= CardStrides[cardValue]
        turnBit = turnBit xor 1
        lineOpen = true
        if outputLen >= OutputChunkBytes:
          flushOutput()
        outputBuffer[outputLen] = ch
        inc outputLen
      elif ch == '\n':
        emitWinner(stateIndex, turnBit)
        stateIndex = FullDeckState
        turnBit = 0
        lineOpen = false
      elif ch == '\r' or ch == ' ' or ch == '\t':
        lineOpen = true
  if lineOpen:
    emitWinner(stateIndex, turnBit)
  flushOutput()

main()
