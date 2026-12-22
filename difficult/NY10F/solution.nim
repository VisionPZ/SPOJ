{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  asciiZero = 48
  hexAlphabet = "0123456789ABCDEF"

type
  BusState = enum
    stWaitStart
    stReadAddr
    stReadRw
    stReadAddrAck
    stReadDataBit
    stReadDataAck
    stDone

  OutcomeKind = enum
    okRead
    okWrite
    errNoStart
    errNoStop
    errNoAddrAck
    errNoDataAck

proc readStdinAll(): string =
  var buffer = newString(readChunkBytes)
  var totalLen = 0
  while true:
    if totalLen + readChunkBytes > buffer.len:
      buffer.setLen(buffer.len * 2)
    let bytesRead = stdin.readBuffer(addr buffer[totalLen], readChunkBytes)
    if bytesRead <= 0:
      break
    totalLen += bytesRead
  buffer.setLen(totalLen)
  result = buffer

proc nextInt(data: string, pos: var int): int =
  let dataLen = data.len
  while pos < dataLen and ord(data[pos]) <= 32:
    inc(pos)
  var value = 0
  while pos < dataLen:
    let digit = ord(data[pos]) - asciiZero
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc(pos)
  result = value

proc nextBit(data: string, pos: var int): int =
  let dataLen = data.len
  while pos < dataLen and ord(data[pos]) <= 32:
    inc(pos)
  if pos >= dataLen:
    return 0
  result = ord(data[pos]) - asciiZero
  inc(pos)

proc appendHexByte(buffer: var string, value: int) =
  buffer.add(hexAlphabet[(value shr 4) and 15])
  buffer.add(hexAlphabet[value and 15])

proc appendResult(
    buffer: var string,
    caseNum: int,
    outcome: OutcomeKind,
    byteCount: int,
    slaveAddr: int
) =
  buffer.add($caseNum)
  case outcome
  of okRead:
    buffer.add(" READ OF ")
    buffer.add($byteCount)
    buffer.add(" BYTES FROM SLAVE ")
    appendHexByte(buffer, slaveAddr)
  of okWrite:
    buffer.add(" WRITE OF ")
    buffer.add($byteCount)
    buffer.add(" BYTES TO SLAVE ")
    appendHexByte(buffer, slaveAddr)
  of errNoStart:
    buffer.add(" ERROR NO START BIT")
  of errNoStop:
    buffer.add(" ERROR NO STOP BIT")
  of errNoAddrAck:
    buffer.add(" ERROR NO ACK FROM SLAVE ")
    appendHexByte(buffer, slaveAddr)
  of errNoDataAck:
    buffer.add(" ERROR NO ACK FOR DATA")
  buffer.add('\n')

proc main() =
  let rawInput = readStdinAll()
  var scanPos = 0
  let datasetCount = nextInt(rawInput, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)

  for datasetIdx in 0..<datasetCount:
    let caseNum = nextInt(rawInput, scanPos)
    let sampleCount = nextInt(rawInput, scanPos)

    var busState = stWaitStart
    var outcome = errNoStart
    var prevScl = 0
    var prevSda = 0
    var sclLowRun = 0
    var slaveAddr = 0
    var readMode = 0
    var bitCount = 0
    var byteCount = 0

    for sampleIdx in 0..<sampleCount:
      let curScl = nextBit(rawInput, scanPos)
      let curSda = nextBit(rawInput, scanPos)

      if sampleIdx > 0 and busState != stDone:
        if busState == stWaitStart:
          if prevScl == 1 and curScl == 1 and prevSda == 1 and curSda == 0:
            busState = stReadAddr
            slaveAddr = 0
            bitCount = 0
            sclLowRun = 0
        else:
          if curScl == 0:
            inc(sclLowRun)
          else:
            if prevScl == 1 and prevSda == 0 and curSda == 1:
              if busState == stReadDataBit or busState == stReadDataAck:
                outcome = if readMode == 1: okRead else: okWrite
              else:
                outcome = errNoStop
              busState = stDone
            elif prevScl == 0:
              let isWaitReady = (
                busState == stReadDataBit and
                bitCount == 0 and
                curSda == 0 and
                sclLowRun >= 2
              )
              if not isWaitReady:
                case busState
                of stReadAddr:
                  slaveAddr = (slaveAddr shl 1) or curSda
                  inc(bitCount)
                  if bitCount == 7:
                    busState = stReadRw
                of stReadRw:
                  readMode = curSda
                  busState = stReadAddrAck
                of stReadAddrAck:
                  if curSda == 1:
                    outcome = errNoAddrAck
                    busState = stDone
                  else:
                    bitCount = 0
                    byteCount = 0
                    busState = stReadDataBit
                of stReadDataBit:
                  inc(bitCount)
                  if bitCount == 8:
                    busState = stReadDataAck
                of stReadDataAck:
                  if curSda == 1:
                    outcome = errNoDataAck
                    busState = stDone
                  else:
                    inc(byteCount)
                    bitCount = 0
                    busState = stReadDataBit
                else:
                  discard
            sclLowRun = 0

      prevScl = curScl
      prevSda = curSda

    if busState == stWaitStart:
      outcome = errNoStart
    elif busState != stDone:
      outcome = errNoStop

    appendResult(outputBuffer, caseNum, outcome, byteCount, slaveAddr)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
