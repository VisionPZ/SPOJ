{.push checks: off.}
{.passC: "-O3".}

const
  TankCapacity = 200
  HalfTank = 100
  InfCost: int64 = 1_000_000_000_000_000'i64
  InChunk = 1 shl 16
  OutChunk = 1 shl 18

type
  Station = object
    pos: int64
    price: int64

var
  outBuf = newString(OutChunk)
  outPos = 0

proc readAllInput(): string =
  var data = newString(InChunk)
  var totalLen = 0
  while true:
    if totalLen + InChunk > data.len:
      data.setLen(data.len * 2)
    let got = stdin.readBuffer(addr data[totalLen], InChunk)
    if got <= 0:
      break
    totalLen += got
  data.setLen(totalLen)
  return data

proc readLineInts(buf: string; pos: var int; nums: var seq[int64]): bool =
  let totalLen = buf.len
  nums.setLen(0)
  while pos < totalLen:
    while pos < totalLen and (buf[pos] == ' ' or buf[pos] == '\t' or buf[pos] == '\r'):
      inc pos
    if pos >= totalLen:
      break
    if buf[pos] == '\n':
      inc pos
      return true
    var sign: int64 = 1'i64
    if buf[pos] == '-':
      sign = -1'i64
      inc pos
    var hasDigit = false
    var acc: int64 = 0'i64
    while pos < totalLen and buf[pos] >= '0' and buf[pos] <= '9':
      hasDigit = true
      acc = acc * 10'i64 + int64(ord(buf[pos]) - ord('0'))
      inc pos
    if hasDigit:
      nums.add(acc * sign)
    else:
      inc pos
  return nums.len > 0

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeTextLine(text: string) =
  let textLen = text.len
  if outPos + textLen + 1 > OutChunk:
    flushOut()
  for i in 0 ..< textLen:
    outBuf[outPos] = text[i]
    inc outPos
  outBuf[outPos] = '\n'
  inc outPos

proc writeInt64Line(val: int64) =
  if outPos + 32 > OutChunk:
    flushOut()
  var digits: array[24, char]
  var count = 0
  var rem = val
  if rem == 0'i64:
    digits[0] = '0'
    count = 1
  else:
    while rem > 0'i64:
      let nextRem = rem div 10'i64
      digits[count] = chr(ord('0') + int(rem - nextRem * 10'i64))
      inc count
      rem = nextRem
  for i in countdown(count - 1, 0):
    outBuf[outPos] = digits[i]
    inc outPos
  outBuf[outPos] = '\n'
  inc outPos

proc sortStations(stations: var seq[Station]) =
  for i in 1 ..< stations.len:
    let key = stations[i]
    var j = i - 1
    while j >= 0 and stations[j].pos > key.pos:
      stations[j + 1] = stations[j]
      dec j
    stations[j + 1] = key

proc advanceFuel(
  dp: var array[TankCapacity + 1, int64];
  nextDp: var array[TankCapacity + 1, int64];
  distanceGap: int64
) =
  if distanceGap > int64(TankCapacity):
    for fuel in 0 .. TankCapacity:
      dp[fuel] = InfCost
    return
  let gap = int(distanceGap)
  let maxStartFuel = TankCapacity - gap
  for fuel in 0 .. maxStartFuel:
    nextDp[fuel] = dp[fuel + gap]
  for fuel in (maxStartFuel + 1) .. TankCapacity:
    nextDp[fuel] = InfCost
  for fuel in 0 .. TankCapacity:
    dp[fuel] = nextDp[fuel]

proc buyAtStation(
  dp: var array[TankCapacity + 1, int64];
  unitPrice: int64
) =
  for fuel in 1 .. TankCapacity:
    if dp[fuel - 1] < InfCost:
      let candidate = dp[fuel - 1] + unitPrice
      if candidate < dp[fuel]:
        dp[fuel] = candidate

proc solveCase(
  totalDist: int64;
  stations: var seq[Station];
  dp: var array[TankCapacity + 1, int64];
  nextDp: var array[TankCapacity + 1, int64]
) =
  if totalDist < 0'i64:
    writeTextLine("Impossible")
    return
  sortStations(stations)
  for fuel in 0 .. TankCapacity:
    dp[fuel] = InfCost
  dp[HalfTank] = 0'i64

  var curPos: int64 = 0'i64
  var reachable = true
  for i in 0 ..< stations.len:
    let gap = stations[i].pos - curPos
    advanceFuel(dp, nextDp, gap)
    buyAtStation(dp, stations[i].price)
    curPos = stations[i].pos
    var hasValid = false
    for fuel in 0 .. TankCapacity:
      if dp[fuel] < InfCost:
        hasValid = true
        break
    if not hasValid:
      reachable = false
      break

  if not reachable or totalDist - curPos > int64(HalfTank):
    writeTextLine("Impossible")
    return

  let finalGap = int(totalDist - curPos)
  let minStartFuel = HalfTank + finalGap
  var bestCost = InfCost
  for fuel in minStartFuel .. TankCapacity:
    if dp[fuel] < bestCost:
      bestCost = dp[fuel]

  if bestCost >= InfCost:
    writeTextLine("Impossible")
  else:
    writeInt64Line(bestCost)

proc main() =
  let inputData = readAllInput()
  var pos = 0
  var dp: array[TankCapacity + 1, int64]
  var nextDp: array[TankCapacity + 1, int64]
  var stations = newSeq[Station](0)
  var nums = newSeq[int64](0)
  var totalDist: int64 = 0'i64
  var hasCase = false

  while readLineInts(inputData, pos, nums):
    if nums.len == 0:
      continue
    if nums.len == 1:
      if hasCase:
        solveCase(totalDist, stations, dp, nextDp)
      totalDist = nums[0]
      stations.setLen(0)
      hasCase = true
    else:
      if not hasCase:
        continue
      var i = 0
      while i + 1 < nums.len:
        let stationPos = nums[i]
        let stationPrice = nums[i + 1]
        if stationPos >= 0'i64 and stationPos <= totalDist:
          stations.add(Station(pos: stationPos, price: stationPrice))
        i += 2

  if hasCase:
    solveCase(totalDist, stations, dp, nextDp)
  flushOut()

main()
{.pop.}
