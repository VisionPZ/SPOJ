{.push checks: off.}
{.passC: "-O3".}

const readBlockBytes = 1 shl 16
const flushBlockBytes = 1 shl 17
const roundSeconds = 240
const stunSeconds = 7
const stunReward = 300
const poisonReward = 1800
const poisonMinimum = 2
const playerCount = 6
const teamCount = 3
const groupCount = 2

var readBufferData: array[readBlockBytes, char]
var readPos = 0
var readLen = 0

proc nextChar(): char {.inline.} =
  if readPos >= readLen:
    readLen = readBuffer(stdin, addr readBufferData[0], readBlockBytes)
    readPos = 0
    if readLen == 0:
      return '\0'
  result = readBufferData[readPos]
  readPos += 1

proc nextInt(): int {.inline.} =
  var ch = nextChar()
  while ch != '\0' and (ch < '0' or ch > '9'):
    ch = nextChar()
  var value = 0
  while ch >= '0' and ch <= '9':
    value = value * 10 + int(ch) - 48
    ch = nextChar()
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var playerExperience: array[playerCount, int]
var arrivalTimes: array[playerCount, int]
var groupMembers: array[groupCount, array[teamCount, int]]

while true:
  let goalExperience = nextInt()
  let roundTotal = nextInt()
  if goalExperience == 0 and roundTotal == 0:
    break
  for playerIndex in 0 .. playerCount - 1:
    playerExperience[playerIndex] = nextInt()
  var winnerIdentifier = 0
  var winnerRound = 0
  for playerIndex in 0 .. playerCount - 1:
    if playerExperience[playerIndex] >= goalExperience:
      winnerIdentifier = playerIndex + 1
      break
  for roundNumber in 1 .. roundTotal:
    for playerIndex in 0 .. playerCount - 1:
      arrivalTimes[playerIndex] = nextInt()
    if winnerIdentifier != 0:
      continue
    for teamIndex in 0 .. teamCount - 1:
      let lowerPlayer = teamIndex * 2
      let higherPlayer = teamIndex * 2 + 1
      if arrivalTimes[lowerPlayer] <= arrivalTimes[higherPlayer]:
        groupMembers[0][teamIndex] = lowerPlayer
        groupMembers[1][teamIndex] = higherPlayer
      else:
        groupMembers[0][teamIndex] = higherPlayer
        groupMembers[1][teamIndex] = lowerPlayer
    var bestSecond = roundSeconds + 1
    var roundWinner = 0
    var groupGain: array[groupCount, int]
    for groupIndex in 0 .. groupCount - 1:
      var startSecond = arrivalTimes[groupMembers[groupIndex][0]]
      let secondArrival = arrivalTimes[groupMembers[groupIndex][1]]
      let thirdArrival = arrivalTimes[groupMembers[groupIndex][2]]
      if secondArrival > startSecond: startSecond = secondArrival
      if thirdArrival > startSecond: startSecond = thirdArrival
      var stunRounds = (roundSeconds - startSecond) div stunSeconds
      if stunRounds < 0: stunRounds = 0
      let stunTotal = stunRounds * stunReward
      let remainingSeconds = roundSeconds - startSecond - stunRounds * stunSeconds
      let poisonBonus = if remainingSeconds >= poisonMinimum: poisonReward else: 0
      let totalGain = stunTotal + poisonBonus
      groupGain[groupIndex] = totalGain
      for memberIndex in 0 .. teamCount - 1:
        let playerIndex = groupMembers[groupIndex][memberIndex]
        let needed = goalExperience - playerExperience[playerIndex]
        if needed <= totalGain:
          let finishSecond =
            if needed <= stunTotal:
              startSecond + ((needed + stunReward - 1) div stunReward) * stunSeconds
            else:
              roundSeconds
          if finishSecond < bestSecond or
              (finishSecond == bestSecond and (roundWinner == 0 or playerIndex + 1 < roundWinner)):
            bestSecond = finishSecond
            roundWinner = playerIndex + 1
    if roundWinner != 0:
      winnerIdentifier = roundWinner
      winnerRound = roundNumber
    else:
      for groupIndex in 0 .. groupCount - 1:
        let totalGain = groupGain[groupIndex]
        for memberIndex in 0 .. teamCount - 1:
          let playerIndex = groupMembers[groupIndex][memberIndex]
          playerExperience[playerIndex] += totalGain
  if winnerIdentifier != 0:
    appendOutput($winnerIdentifier)
    outputBuffer.add ' '
    appendOutput($winnerRound)
    outputBuffer.add '\n'
  else:
    appendOutput("-1")
    for playerIndex in 0 .. playerCount - 1:
      outputBuffer.add ' '
      appendOutput($playerExperience[playerIndex])
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
