{.push checks: off.}
{.passC: "-O3".}
{.passL: "-lm".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  lineReserveBytes = 128
  fieldsPerCase = 9

type
  CFile {.importc: "FILE", header: "<stdio.h>".} = object
  Real {.importc: "long double", nodecl.} = object

var cStdin {.importc: "stdin", header: "<stdio.h>".}: ptr CFile
var cStdout {.importc: "stdout", header: "<stdio.h>".}: ptr CFile

proc cFread(
  dst: pointer,
  elemSize: uint,
  elemCount: uint,
  stream: ptr CFile
): uint {.importc: "fread", header: "<stdio.h>".}

proc cFwrite(
  src: pointer,
  elemSize: uint,
  elemCount: uint,
  stream: ptr CFile
): uint {.importc: "fwrite", header: "<stdio.h>".}

proc cStrtold(
  nptr: cstring,
  endptr: ptr cstring
): Real {.importc: "strtold", header: "<stdlib.h>".}

proc cSnprintf(
  buf: cstring,
  cap: uint,
  fmt: cstring
): cint {.importc: "snprintf", header: "<stdio.h>", varargs.}

proc cSqrtL(val: Real): Real {.importc: "sqrtl", header: "<math.h>".}
proc cHypotL(dx, dy: Real): Real {.importc: "hypotl", header: "<math.h>".}

proc `+`(left, right: Real): Real {.inline.} =
  {.emit: [result, " = ", left, " + ", right, ";"].}

proc `-`(left, right: Real): Real {.inline.} =
  {.emit: [result, " = ", left, " - ", right, ";"].}

proc `*`(left, right: Real): Real {.inline.} =
  {.emit: [result, " = ", left, " * ", right, ";"].}

proc `/`(left, right: Real): Real {.inline.} =
  {.emit: [result, " = ", left, " / ", right, ";"].}

proc `-`(val: Real): Real {.inline.} =
  {.emit: [result, " = -", val, ";"].}

proc `<`(left, right: Real): bool {.inline.} =
  {.emit: [result, " = ", left, " < ", right, ";"].}

proc `<=`(left, right: Real): bool {.inline.} =
  {.emit: [result, " = ", left, " <= ", right, ";"].}

proc `==`(left, right: Real): bool {.inline.} =
  {.emit: [result, " = ", left, " == ", right, ";"].}

proc toReal(val: float64): Real {.inline.} =
  {.emit: [result, " = (long double)", val, ";"].}

proc readAllInput(): string =
  result = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if result.len - totalBytes < readChunkBytes:
      result.setLen(result.len * 2)
    let availBytes = uint(result.len - totalBytes)
    let gotBytes = int(cFread(addr result[totalBytes], 1'u, availBytes, cStdin))
    if gotBytes == 0:
      break
    totalBytes += gotBytes
  result.setLen(totalBytes + 1)
  result[totalBytes] = '\0'

proc flushOutput(outputBuf: var string, writePos: var int) =
  if writePos > 0:
    discard cFwrite(addr outputBuf[0], 1'u, uint(writePos), cStdout)
    writePos = 0

proc solvePositiveRoot(quadCoeff, halfLinear, negConst: Real): Real {.inline.} =
  let zeroVal = toReal(0.0)
  let rootTerm = cSqrtL(halfLinear * halfLinear + quadCoeff * negConst)
  if halfLinear <= zeroVal:
    result = (-halfLinear + rootTerm) / quadCoeff
  else:
    result = negConst / (halfLinear + rootTerm)

proc solveHuntingTime(
  lycanStartX, lycanStartY, sniperStartX, sniperStartY: Real,
  velX, velY, sniperSpeed, bulletSpeed, maxRange: Real
): Real =
  let zeroVal = toReal(0.0)
  let twoVal = toReal(2.0)
  let flightTime = maxRange / bulletSpeed
  let relX = (lycanStartX - sniperStartX) + velX * flightTime
  let relY = (lycanStartY - sniperStartY) + velY * flightTime
  let distToHit = cHypotL(relX, relY)
  let lycanSpeed = cHypotL(velX, velY)
  let speedGapSq = (sniperSpeed - lycanSpeed) * (sniperSpeed + lycanSpeed)
  let dotRelVel = relX * velX + relY * velY
  var waitTime = zeroVal
  if maxRange < distToHit:
    let halfLinear = sniperSpeed * maxRange - dotRelVel
    let distGapSq = (distToHit - maxRange) * (distToHit + maxRange)
    waitTime = solvePositiveRoot(speedGapSq, halfLinear, distGapSq)
  elif distToHit < maxRange:
    let halfLinear = sniperSpeed * maxRange + dotRelVel
    let distGapSq = (maxRange - distToHit) * (maxRange + distToHit)
    let linearSq = halfLinear * halfLinear
    let quadProduct = speedGapSq * distGapSq
    if quadProduct * twoVal <= linearSq:
      let rootTerm = cSqrtL(linearSq - quadProduct)
      waitTime = distGapSq / (halfLinear + rootTerm)
    else:
      let maxWait = maxRange / sniperSpeed
      let shiftX = relX + velX * maxWait
      let shiftY = relY + velY * maxWait
      let shiftSq = shiftX * shiftX + shiftY * shiftY
      var backTime = zeroVal
      if zeroVal < shiftSq:
        let shiftDot = shiftX * velX + shiftY * velY
        backTime = solvePositiveRoot(speedGapSq, shiftDot, shiftSq)
      waitTime = maxWait - backTime
      if waitTime < zeroVal:
        waitTime = zeroVal
  result = waitTime + flightTime
  if result < zeroVal:
    result = zeroVal

proc main() =
  let inputData = readAllInput()
  var cursor = cast[cstring](unsafeAddr inputData[0])
  var nextCursor: cstring = nil
  var outputBuf = newString(flushBlockBytes + lineReserveBytes)
  var writePos = 0
  let zeroVal = toReal(0.0)
  var fields: array[fieldsPerCase, Real]
  while true:
    var readCount = 0
    for idx in 0 ..< fieldsPerCase:
      fields[idx] = cStrtold(cursor, addr nextCursor)
      if nextCursor == cursor:
        break
      cursor = nextCursor
      readCount += 1
    if readCount < fieldsPerCase:
      break
    var allZero = true
    for idx in 0 ..< fieldsPerCase:
      if not (fields[idx] == zeroVal):
        allZero = false
        break
    if allZero:
      break
    var bulletDist = fields[8]
    if bulletDist < zeroVal:
      bulletDist = zeroVal
    let totalTime = solveHuntingTime(
      fields[0], fields[1], fields[2], fields[3],
      fields[4], fields[5], fields[6], fields[7], bulletDist
    )
    let availBytes = uint(outputBuf.len - writePos)
    var written = int(cSnprintf(
      cast[cstring](addr outputBuf[writePos]),
      availBytes,
      "%.3Lf %.3Lf\n",
      bulletDist + zeroVal,
      totalTime + zeroVal
    ))
    if written >= int(availBytes):
      flushOutput(outputBuf, writePos)
      written = int(cSnprintf(
        cast[cstring](addr outputBuf[0]),
        uint(outputBuf.len),
        "%.3Lf %.3Lf\n",
        bulletDist + zeroVal,
        totalTime + zeroVal
      ))
    if written > 0:
      writePos += written
    if writePos >= flushBlockBytes:
      flushOutput(outputBuf, writePos)
  flushOutput(outputBuf, writePos)

main()
