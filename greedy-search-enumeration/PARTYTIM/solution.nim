{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const infiniteCost = int64(1000000000000000000)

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
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let floorCount = nextInt(inputData, scanPos)
  var elevatorAValues = newSeq[int](floorCount + 1)
  var elevatorBValues = newSeq[int](floorCount + 1)
  for floorIndex in 0 .. floorCount:
    elevatorAValues[floorIndex] = nextInt(inputData, scanPos)
  for floorIndex in 0 .. floorCount:
    elevatorBValues[floorIndex] = nextInt(inputData, scanPos)
  var peoplePrefix = newSeq[int](floorCount + 1)
  for floorIndex in 0 .. floorCount - 1:
    peoplePrefix[floorIndex + 1] =
      peoplePrefix[floorIndex] + nextInt(inputData, scanPos)

  var costBothStopped = newSeq[int64](floorCount)
  var costOnlyA = newSeq[int64](floorCount)
  var costOnlyB = newSeq[int64](floorCount)
  var aStoppedStates = newSeq[seq[seq[int64]]](floorCount)
  var bStoppedStates = newSeq[seq[seq[int64]]](floorCount)
  costBothStopped[0] = 0
  costOnlyA[0] = 0
  costOnlyB[0] = 0
  aStoppedStates[0] = @[]
  bStoppedStates[0] = @[]

  for floorIndex in 1 .. floorCount - 1:
    let previousPeople = peoplePrefix[floorIndex]
    let currentPeople = peoplePrefix[floorIndex + 1]
    let waitingHere = currentPeople - previousPeople
    let aStepBase = elevatorAValues[floorIndex - 1] xor elevatorAValues[floorIndex]
    let bStepBase = elevatorBValues[floorIndex - 1] xor elevatorBValues[floorIndex]

    var bestSame = infiniteCost
    for passengersA in 0 .. previousPeople:
      let candidate = costBothStopped[floorIndex - 1] +
        int64(aStepBase xor passengersA) +
        int64(bStepBase xor (previousPeople - passengersA))
      if candidate < bestSame:
        bestSame = candidate

    for otherStop in 0 .. floorIndex - 2:
      let oldArr = aStoppedStates[floorIndex - 1][otherStop]
      let bLegBase = elevatorBValues[otherStop] xor elevatorBValues[floorIndex]
      for passengersA in 0 .. previousPeople:
        let candidate = oldArr[passengersA] +
          int64(aStepBase xor passengersA) +
          int64(bLegBase xor (previousPeople - passengersA))
        if candidate < bestSame:
          bestSame = candidate

    for otherStop in 0 .. floorIndex - 2:
      let oldArr = bStoppedStates[floorIndex - 1][otherStop]
      let aLegBase = elevatorAValues[otherStop] xor elevatorAValues[floorIndex]
      for passengersA in 0 .. previousPeople:
        let candidate = oldArr[passengersA] +
          int64(aLegBase xor passengersA) +
          int64(bStepBase xor (previousPeople - passengersA))
        if candidate < bestSame:
          bestSame = candidate

    var newAStopped = newSeq[seq[int64]](floorIndex + 1)
    for otherStop in 0 .. floorIndex - 2:
      let oldArr = aStoppedStates[floorIndex - 1][otherStop]
      var newArr = newSeq[int64](currentPeople + 1)
      for passengersA in 0 .. currentPeople:
        newArr[passengersA] = infiniteCost
      for passengersA in 0 .. previousPeople:
        let candidate = oldArr[passengersA] + int64(aStepBase xor passengersA)
        if candidate < newArr[passengersA + waitingHere]:
          newArr[passengersA + waitingHere] = candidate
      newAStopped[otherStop] = newArr

    var mergedA = newSeq[int64](currentPeople + 1)
    for passengersA in 0 .. currentPeople:
      mergedA[passengersA] = infiniteCost
    for passengersA in 0 .. previousPeople:
      let candidate = costBothStopped[floorIndex - 1] + int64(aStepBase xor passengersA)
      if candidate < mergedA[passengersA + waitingHere]:
        mergedA[passengersA + waitingHere] = candidate
    for otherStop in 0 .. floorIndex - 2:
      let oldArr = bStoppedStates[floorIndex - 1][otherStop]
      let aLegBase = elevatorAValues[otherStop] xor elevatorAValues[floorIndex]
      for passengersA in 0 .. previousPeople:
        let candidate = oldArr[passengersA] + int64(aLegBase xor passengersA)
        if candidate < mergedA[passengersA + waitingHere]:
          mergedA[passengersA + waitingHere] = candidate
    newAStopped[floorIndex - 1] = mergedA

    var newBStopped = newSeq[seq[int64]](floorIndex + 1)
    for otherStop in 0 .. floorIndex - 2:
      let oldArr = bStoppedStates[floorIndex - 1][otherStop]
      var newArr = newSeq[int64](currentPeople + 1)
      for passengersA in 0 .. currentPeople:
        newArr[passengersA] = infiniteCost
      for passengersA in 0 .. previousPeople:
        let candidate = oldArr[passengersA] +
          int64(bStepBase xor (previousPeople - passengersA))
        if candidate < newArr[passengersA]:
          newArr[passengersA] = candidate
      newBStopped[otherStop] = newArr

    var mergedB = newSeq[int64](currentPeople + 1)
    for passengersA in 0 .. currentPeople:
      mergedB[passengersA] = infiniteCost
    for passengersA in 0 .. previousPeople:
      let candidate = costBothStopped[floorIndex - 1] +
        int64(bStepBase xor (previousPeople - passengersA))
      if candidate < mergedB[passengersA]:
        mergedB[passengersA] = candidate
    for otherStop in 0 .. floorIndex - 2:
      let oldArr = aStoppedStates[floorIndex - 1][otherStop]
      let bLegBase = elevatorBValues[otherStop] xor elevatorBValues[floorIndex]
      for passengersA in 0 .. previousPeople:
        let candidate = oldArr[passengersA] +
          int64(bLegBase xor (previousPeople - passengersA))
        if candidate < mergedB[passengersA]:
          mergedB[passengersA] = candidate
    newBStopped[floorIndex - 1] = mergedB

    let singleACandidate = costOnlyA[floorIndex - 1] +
      int64(aStepBase xor previousPeople)
    let singleBCandidate = costOnlyB[floorIndex - 1] +
      int64(bStepBase xor previousPeople)
    costOnlyA[floorIndex] = singleACandidate
    if bestSame < costOnlyA[floorIndex]:
      costOnlyA[floorIndex] = bestSame
    costOnlyB[floorIndex] = singleBCandidate
    if bestSame < costOnlyB[floorIndex]:
      costOnlyB[floorIndex] = bestSame
    costBothStopped[floorIndex] = bestSame
    aStoppedStates[floorIndex] = newAStopped
    bStoppedStates[floorIndex] = newBStopped

  let topFloor = floorCount - 1
  let totalPeople = peoplePrefix[floorCount]
  let finalAStep = elevatorAValues[topFloor] xor elevatorAValues[floorCount]
  let finalBStep = elevatorBValues[topFloor] xor elevatorBValues[floorCount]
  var bestCost = costOnlyA[topFloor] + int64(finalAStep xor totalPeople)
  let singleBTotal = costOnlyB[topFloor] + int64(finalBStep xor totalPeople)
  if singleBTotal < bestCost:
    bestCost = singleBTotal
  for passengersA in 0 .. totalPeople:
    let candidate = costBothStopped[topFloor] +
      int64(finalAStep xor passengersA) +
      int64(finalBStep xor (totalPeople - passengersA))
    if candidate < bestCost:
      bestCost = candidate
  for otherStop in 0 .. topFloor - 1:
    let oldArr = aStoppedStates[topFloor][otherStop]
    let bLegBase = elevatorBValues[otherStop] xor elevatorBValues[floorCount]
    for passengersA in 0 .. totalPeople:
      let candidate = oldArr[passengersA] +
        int64(finalAStep xor passengersA) +
        int64(bLegBase xor (totalPeople - passengersA))
      if candidate < bestCost:
        bestCost = candidate
  for otherStop in 0 .. topFloor - 1:
    let oldArr = bStoppedStates[topFloor][otherStop]
    let aLegBase = elevatorAValues[otherStop] xor elevatorAValues[floorCount]
    for passengersA in 0 .. totalPeople:
      let candidate = oldArr[passengersA] +
        int64(aLegBase xor passengersA) +
        int64(finalBStep xor (totalPeople - passengersA))
      if candidate < bestCost:
        bestCost = candidate
  appendOutput($bestCost)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
