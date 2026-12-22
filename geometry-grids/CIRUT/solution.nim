{.push checks: off.}
{.passC: "-O3".}
{.passL: "-lm".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const piValue = 3.1415926535897932384626433832795
const tauValue = 6.283185307179586476925286766559

proc cSqrt(val: float64): float64 {.importc: "sqrt", header: "<math.h>".}
proc cAcos(val: float64): float64 {.importc: "acos", header: "<math.h>".}
proc cAtan2(yVal, xVal: float64): float64 {.importc: "atan2", header: "<math.h>".}
when declared(csize_t):
  type BufSize = csize_t
else:
  type BufSize = csize
proc cSnprintf(buf: cstring, cap: BufSize, fmt: cstring): cint {.importc: "snprintf", header: "<stdio.h>", varargs.}

type
  RawCircle = object
    key: int64
    x: int64
    y: int64
    r: int64

  Circle = object
    x: int64
    y: int64
    r: int64
    mul: int32

  ArcEvent = object
    angle: float64
    cosVal: float64
    sinVal: float64
    delta: int32

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len:
    let ch = data[pos]
    if (ch >= '0' and ch <= '9') or ch == '-' or ch == '+':
      break
    pos += 1
  var sign: int64 = 1
  if pos < data.len and (data[pos] == '-' or data[pos] == '+'):
    if data[pos] == '-':
      sign = -1
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  return sign * value

var outputBuffer = ""

proc clampUnit(val: float64): float64 {.inline.} =
  if val > 1.0:
    return 1.0
  if val < -1.0:
    return -1.0
  return val

proc sortRawCircles(items: var seq[RawCircle]) =
  let count = items.len
  if count <= 1:
    return
  for i in 1..<count:
    let current = items[i]
    var j = i - 1
    while j >= 0 and items[j].key > current.key:
      items[j + 1] = items[j]
      j -= 1
    items[j + 1] = current

proc sortEvents(items: var seq[ArcEvent], scratch: var seq[ArcEvent]) =
  let count = items.len
  if count <= 1:
    return
  if scratch.len < count:
    scratch.setLen count
  var width = 1
  var srcIsItems = true
  while width < count:
    let step = width + width
    var left = 0
    while left < count:
      let mid = min(left + width, count)
      let right = min(left + step, count)
      var i = left
      var j = mid
      var dst = left
      if srcIsItems:
        while i < mid and j < right:
          if items[i].angle <= items[j].angle:
            scratch[dst] = items[i]
            i += 1
          else:
            scratch[dst] = items[j]
            j += 1
          dst += 1
        while i < mid:
          scratch[dst] = items[i]
          i += 1
          dst += 1
        while j < right:
          scratch[dst] = items[j]
          j += 1
          dst += 1
      else:
        while i < mid and j < right:
          if scratch[i].angle <= scratch[j].angle:
            items[dst] = scratch[i]
            i += 1
          else:
            items[dst] = scratch[j]
            j += 1
          dst += 1
        while i < mid:
          items[dst] = scratch[i]
          i += 1
          dst += 1
        while j < right:
          items[dst] = scratch[j]
          j += 1
          dst += 1
      left += step
    srcIsItems = not srcIsItems
    width = step
  if not srcIsItems:
    for i in 0..<count:
      items[i] = scratch[i]

proc addInterval(
    events: var seq[ArcEvent],
    baseCount: var int32,
    weight: int32,
    rawStart: float64,
    cosStart: float64,
    sinStart: float64,
    rawEnd: float64,
    cosEnd: float64,
    sinEnd: float64
) {.inline.} =
  var startAng = rawStart
  if startAng < -piValue:
    startAng += tauValue
  if startAng >= piValue:
    startAng -= tauValue
  var endAng = rawEnd
  if endAng >= piValue:
    endAng -= tauValue
  if endAng < -piValue:
    endAng += tauValue
  if startAng < endAng:
    events.add(ArcEvent(angle: startAng, cosVal: cosStart, sinVal: sinStart, delta: weight))
    events.add(ArcEvent(angle: endAng, cosVal: cosEnd, sinVal: sinEnd, delta: -weight))
  elif startAng > endAng:
    baseCount += weight
    events.add(ArcEvent(angle: endAng, cosVal: cosEnd, sinVal: sinEnd, delta: -weight))
    events.add(ArcEvent(angle: startAng, cosVal: cosStart, sinVal: sinStart, delta: weight))

let totalCircles = int(nextInt(inputData, scanPos))
if totalCircles <= 0:
  quit(0)

var rawCircles = newSeq[RawCircle](totalCircles)
var minX: int64 = 1000000
var maxX: int64 = -1000000
var minY: int64 = 1000000
var maxY: int64 = -1000000
for i in 0..<totalCircles:
  let xVal = nextInt(inputData, scanPos)
  let yVal = nextInt(inputData, scanPos)
  let rVal = nextInt(inputData, scanPos)
  if xVal < minX: minX = xVal
  if xVal > maxX: maxX = xVal
  if yVal < minY: minY = yVal
  if yVal > maxY: maxY = yVal
  let keyVal = ((xVal + 10000) shl 32) or ((yVal + 10000) shl 16) or rVal
  rawCircles[i] = RawCircle(key: keyVal, x: xVal, y: yVal, r: rVal)

let shiftX = (minX + maxX) div 2
let shiftY = (minY + maxY) div 2

sortRawCircles(rawCircles)

var circles = newSeq[Circle](0)
var writeIdx = 0
while writeIdx < totalCircles:
  var endIdx = writeIdx + 1
  while endIdx < totalCircles and rawCircles[endIdx].key == rawCircles[writeIdx].key:
    endIdx += 1
  let item = rawCircles[writeIdx]
  circles.add(Circle(
    x: item.x - shiftX,
    y: item.y - shiftY,
    r: item.r,
    mul: int32(endIdx - writeIdx)
  ))
  writeIdx = endIdx

let uniqueCount = circles.len
var events = newSeq[seq[ArcEvent]](uniqueCount)
var baseCover = newSeq[int32](uniqueCount)

for i in 0..<uniqueCount:
  let ci = circles[i]
  let ri = ci.r
  let riSq = ri * ri
  let riF = float64(ri)
  let mi = ci.mul
  for j in (i + 1)..<uniqueCount:
    let cj = circles[j]
    let rj = cj.r
    let dx = cj.x - ci.x
    let dy = cj.y - ci.y
    let distSq = dx * dx + dy * dy
    let sumR = ri + rj
    if distSq >= sumR * sumR:
      continue
    let diffR = ri - rj
    if distSq <= diffR * diffR:
      if ri > rj:
        baseCover[j] += mi
      else:
        baseCover[i] += cj.mul
      continue
    let rjSq = rj * rj
    let rjF = float64(rj)
    let distSqF = float64(distSq)
    let dist = cSqrt(distSqF)
    let invDist = 1.0 / dist
    let dxF = float64(dx)
    let dyF = float64(dy)
    let ux = dxF * invDist
    let uy = dyF * invDist
    let centerAngI = cAtan2(dyF, dxF)
    let centerAngJ = if centerAngI >= 0.0: centerAngI - piValue else: centerAngI + piValue
    let cosAlphaI = clampUnit(float64(distSq + riSq - rjSq) * (0.5 * invDist / riF))
    let sinAlphaI = cSqrt(max(0.0, 1.0 - cosAlphaI * cosAlphaI))
    let alphaI = cAcos(cosAlphaI)
    let cosAlphaJ = clampUnit(float64(distSq + rjSq - riSq) * (0.5 * invDist / rjF))
    let sinAlphaJ = cSqrt(max(0.0, 1.0 - cosAlphaJ * cosAlphaJ))
    let alphaJ = cAcos(cosAlphaJ)

    addInterval(
      events[i],
      baseCover[i],
      cj.mul,
      centerAngI - alphaI,
      ux * cosAlphaI + uy * sinAlphaI,
      uy * cosAlphaI - ux * sinAlphaI,
      centerAngI + alphaI,
      ux * cosAlphaI - uy * sinAlphaI,
      uy * cosAlphaI + ux * sinAlphaI
    )
    addInterval(
      events[j],
      baseCover[j],
      mi,
      centerAngJ - alphaJ,
      -ux * cosAlphaJ - uy * sinAlphaJ,
      -uy * cosAlphaJ + ux * sinAlphaJ,
      centerAngJ + alphaJ,
      -ux * cosAlphaJ + uy * sinAlphaJ,
      -uy * cosAlphaJ - ux * sinAlphaJ
    )

var regionArea = newSeq[float64](totalCircles + 2)
var scratch = newSeq[ArcEvent](0)

for i in 0..<uniqueCount:
  let ci = circles[i]
  let riF = float64(ci.r)
  let xiF = float64(ci.x)
  let yiF = float64(ci.y)
  let mi = int(ci.mul)
  if events[i].len == 0:
    let fullArea = riF * riF * piValue
    let depth = int(baseCover[i])
    regionArea[depth + mi] += fullArea
    if depth >= 1:
      regionArea[depth] -= fullArea
    continue
  sortEvents(events[i], scratch)
  var curDepth = int(baseCover[i])
  var prevAng = -piValue
  var prevSin = 0.0
  var prevCos = -1.0
  for j in 0..<events[i].len:
    let ev = events[i][j]
    if ev.angle > prevAng:
      let arcArea = 0.5 * riF * (
        riF * (ev.angle - prevAng) +
        xiF * (ev.sinVal - prevSin) -
        yiF * (ev.cosVal - prevCos)
      )
      regionArea[curDepth + mi] += arcArea
      if curDepth >= 1:
        regionArea[curDepth] -= arcArea
      prevAng = ev.angle
      prevSin = ev.sinVal
      prevCos = ev.cosVal
    curDepth += int(ev.delta)
  if piValue > prevAng:
    let arcArea = 0.5 * riF * (
      riF * (piValue - prevAng) +
      xiF * (0.0 - prevSin) -
      yiF * (-1.0 - prevCos)
    )
    regionArea[curDepth + mi] += arcArea
    if curDepth >= 1:
      regionArea[curDepth] -= arcArea

var fmtBuf: array[64, char]
for k in 1..totalCircles:
  var areaVal = regionArea[k]
  if areaVal <= 0.0:
    areaVal = 0.0
  let written = int(cSnprintf(cast[cstring](addr fmtBuf[0]), BufSize(64), "[%d] = %.3f\n", cint(k), areaVal))
  for j in 0..<written:
    outputBuffer.add fmtBuf[j]
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0
