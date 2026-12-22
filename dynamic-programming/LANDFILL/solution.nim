{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < dataLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return value

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendIntLine(outputBuffer: var string, value: int) =
  outputBuffer.add $value
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer(outputBuffer)

proc canReachHeight(
  targetHeight: int,
  plotCount: int,
  budgetLimit: int,
  maskCount: int,
  keepMask: int,
  heights: seq[int],
  elevations: seq[int],
  costs: seq[int],
  prevGainTable: seq[int],
  currentCost: var seq[int],
  nextCost: var seq[int]
): bool =
  let infinityCost = budgetLimit + 1
  for maskIndex in 0 ..< maskCount:
    currentCost[maskIndex] = infinityCost
  currentCost[0] = 0
  var plotIndex = 0
  while plotIndex < plotCount:
    let requiredGain = targetHeight - heights[plotIndex]
    let opCost = costs[plotIndex]
    let opGain = elevations[plotIndex]
    let tableOffset = plotIndex * maskCount
    for maskIndex in 0 ..< maskCount:
      nextCost[maskIndex] = infinityCost
    var bestStepCost = infinityCost
    let canBuyOp = opCost <= budgetLimit
    var maskIndex = 0
    while maskIndex < maskCount:
      let baseCost = currentCost[maskIndex]
      if baseCost <= budgetLimit:
        let gainWithoutOp = prevGainTable[tableOffset + maskIndex]
        if gainWithoutOp >= requiredGain:
          let skipMask = (maskIndex shl 1) and keepMask
          if baseCost < nextCost[skipMask]:
            nextCost[skipMask] = baseCost
            if baseCost < bestStepCost:
              bestStepCost = baseCost
        if canBuyOp:
          let buyCost = baseCost + opCost
          if buyCost <= budgetLimit and gainWithoutOp + opGain >= requiredGain:
            let buyMask = ((maskIndex shl 1) or 1) and keepMask
            if buyCost < nextCost[buyMask]:
              nextCost[buyMask] = buyCost
              if buyCost < bestStepCost:
                bestStepCost = buyCost
      inc maskIndex
    if bestStepCost > budgetLimit:
      return false
    swap(currentCost, nextCost)
    inc plotIndex
  return true

proc solve() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add ' '
  var scanPos = 0
  let plotCount = nextInt(inputData, scanPos)
  let budgetLimit = nextInt(inputData, scanPos)
  let rawSpan = nextInt(inputData, scanPos)
  let effectiveSpan = if rawSpan < plotCount: rawSpan else: plotCount
  let windowBits = effectiveSpan - 1
  let maskCount = 1 shl windowBits
  let keepMask = maskCount - 1
  var heights = newSeq[int](plotCount)
  var elevations = newSeq[int](plotCount)
  var costs = newSeq[int](plotCount)
  var lowHeight = 0
  var plotIndex = 0
  while plotIndex < plotCount:
    heights[plotIndex] = nextInt(inputData, scanPos)
    elevations[plotIndex] = nextInt(inputData, scanPos)
    costs[plotIndex] = nextInt(inputData, scanPos)
    if plotIndex == 0 or heights[plotIndex] < lowHeight:
      lowHeight = heights[plotIndex]
    inc plotIndex
  var highHeight = 0
  plotIndex = 0
  while plotIndex < plotCount:
    var possibleGain = 0
    let startOp = if plotIndex - effectiveSpan + 1 > 0: plotIndex - effectiveSpan + 1 else: 0
    var opIndex = startOp
    while opIndex <= plotIndex:
      if costs[opIndex] <= budgetLimit:
        possibleGain += elevations[opIndex]
      inc opIndex
    let maxPlotHeight = heights[plotIndex] + possibleGain
    if plotIndex == 0 or maxPlotHeight < highHeight:
      highHeight = maxPlotHeight
    inc plotIndex
  var prevGainTable = newSeq[int](plotCount * maskCount)
  plotIndex = 0
  while plotIndex < plotCount:
    let tableOffset = plotIndex * maskCount
    prevGainTable[tableOffset] = 0
    var bitIndex = 0
    while bitIndex < windowBits:
      let bitValue = 1 shl bitIndex
      let prevOpIndex = plotIndex - 1 - bitIndex
      let addGain = if prevOpIndex >= 0 and costs[prevOpIndex] <= budgetLimit: elevations[prevOpIndex] else: 0
      var subMask = 0
      while subMask < bitValue:
        prevGainTable[tableOffset + subMask + bitValue] = prevGainTable[tableOffset + subMask] + addGain
        inc subMask
      inc bitIndex
    inc plotIndex
  var currentCost = newSeq[int](maskCount)
  var nextCost = newSeq[int](maskCount)
  while lowHeight < highHeight:
    let midHeight = lowHeight + (highHeight - lowHeight + 1) div 2
    if canReachHeight(
      midHeight, plotCount, budgetLimit, maskCount, keepMask,
      heights, elevations, costs, prevGainTable, currentCost, nextCost
    ):
      lowHeight = midHeight
    else:
      highHeight = midHeight - 1
  var outputBuffer = ""
  appendIntLine(outputBuffer, lowHeight)
  flushBuffer(outputBuffer)

solve()
