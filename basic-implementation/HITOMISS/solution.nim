{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const playerLimit = 10
const cardLimit = 52
const countLimit = 13
const stepCeiling = 200000

type GameState = object
  decks: array[playerLimit, array[cardLimit, int]]
  deckLengths: array[playerLimit, int]
  deckHeads: array[playerLimit, int]
  counts: array[playerLimit, int]

proc nextInt(inputData: string, pos: var int): int =
  while pos < inputData.len and (inputData[pos] < '0' or inputData[pos] > '9'):
    pos += 1
  var value = 0
  while pos < inputData.len and inputData[pos] >= '0' and inputData[pos] <= '9':
    value = value * 10 + int(inputData[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc advanceGame(state: var GameState, playerCount: int,
                 lastPassed: var array[playerLimit, int]) =
  var incoming: array[playerLimit, int]
  var hasIncoming: array[playerLimit, bool]
  for playerIndex in 0 ..< playerCount:
    if state.deckLengths[playerIndex] > 0:
      let topCard = state.decks[playerIndex][state.deckHeads[playerIndex]]
      state.deckHeads[playerIndex] = (state.deckHeads[playerIndex] + 1) mod cardLimit
      if topCard == state.counts[playerIndex]:
        lastPassed[playerIndex] = topCard
        state.deckLengths[playerIndex] -= 1
        if playerIndex + 1 < playerCount:
          incoming[playerIndex + 1] = topCard
          hasIncoming[playerIndex + 1] = true
      else:
        state.decks[playerIndex][(state.deckHeads[playerIndex] +
            state.deckLengths[playerIndex] - 1) mod cardLimit] = topCard
      state.counts[playerIndex] = state.counts[playerIndex] mod countLimit + 1
  for playerIndex in 1 ..< playerCount:
    if hasIncoming[playerIndex]:
      let tailSlot = (state.deckHeads[playerIndex] +
          state.deckLengths[playerIndex]) mod cardLimit
      state.decks[playerIndex][tailSlot] = incoming[playerIndex]
      state.deckLengths[playerIndex] += 1

proc cardsRemaining(state: GameState, playerCount: int): int =
  var total = 0
  for playerIndex in 0 ..< playerCount:
    total += state.deckLengths[playerIndex]
  return total

proc sameState(leftState, rightState: GameState, playerCount: int): bool =
  for playerIndex in 0 ..< playerCount:
    if leftState.deckLengths[playerIndex] != rightState.deckLengths[playerIndex]:
      return false
    if leftState.counts[playerIndex] != rightState.counts[playerIndex]:
      return false
    for slotIndex in 0 ..< leftState.deckLengths[playerIndex]:
      let leftSlot = (leftState.deckHeads[playerIndex] + slotIndex) mod cardLimit
      let rightSlot = (rightState.deckHeads[playerIndex] + slotIndex) mod cardLimit
      if leftState.decks[playerIndex][leftSlot] != rightState.decks[playerIndex][rightSlot]:
        return false
  return true

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var liveState: GameState
var hareState: GameState
var lastPassed: array[playerLimit, int]
var ignoredPassed: array[playerLimit, int]

for caseIndex in 1 .. caseCount:
  let playerCount = nextInt(inputData, scanPos)
  for playerIndex in 0 ..< playerLimit:
    liveState.deckLengths[playerIndex] = 0
    liveState.deckHeads[playerIndex] = 0
    liveState.counts[playerIndex] = 1
    lastPassed[playerIndex] = 0
  for cardIndex in 0 ..< cardLimit:
    liveState.decks[0][cardIndex] = nextInt(inputData, scanPos)
  liveState.deckLengths[0] = cardLimit
  hareState = liveState

  var stepCount = 0
  var isWon = false
  while stepCount < stepCeiling:
    advanceGame(liveState, playerCount, lastPassed)
    advanceGame(hareState, playerCount, ignoredPassed)
    advanceGame(hareState, playerCount, ignoredPassed)
    stepCount += 1
    if cardsRemaining(liveState, playerCount) == 0:
      isWon = true
      break
    if sameState(liveState, hareState, playerCount):
      break

  appendOutput("Case ")
  appendOutput($caseIndex)
  appendOutput(": ")
  if isWon:
    for playerIndex in 0 ..< playerCount:
      if playerIndex > 0: outputBuffer.add ' '
      appendOutput($lastPassed[playerIndex])
  else:
    appendOutput("unwinnable")
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
