{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var readChunk: array[65536, char]
var inputData = newString(0)
while true:
  let bytesRead = stdin.readBuffer(addr readChunk[0], readChunk.len)
  if bytesRead <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen(oldLen + bytesRead)
  copyMem(addr inputData[oldLen], addr readChunk[0], bytesRead)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + ord(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextCell(data: string, pos: var int): int8 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '2'):
    pos += 1
  let cellVal = int8(ord(data[pos]) - firstDigitValue)
  pos += 1
  return cellVal

proc parity64(value: uint64): uint64 {.inline.} =
  var bits = value
  bits = bits xor (bits shr 32)
  bits = bits xor (bits shr 16)
  bits = bits xor (bits shr 8)
  bits = bits xor (bits shr 4)
  bits = bits xor (bits shr 2)
  bits = bits xor (bits shr 1)
  return bits and 1'u64

let rowCount = nextInt(inputData, scanPos)
let colCount = nextInt(inputData, scanPos)
let cellCount = rowCount * colCount

var grid = newSeq[int8](cellCount)
for idx in 0..<cellCount:
  grid[idx] = nextCell(inputData, scanPos)

var rowSegId = newSeq[int](cellCount)
var colSegId = newSeq[int](cellCount)
for idx in 0..<cellCount:
  rowSegId[idx] = -1
  colSegId[idx] = -1

var rowSegLen = newSeq[int](0)
var rowSegParity = newSeq[int8](0)
var hCount = 0

for r in 0..<rowCount:
  let rowOffset = r * colCount
  var inSegment = false
  var segIdx = -1
  for c in 0..<colCount:
    let cellState = grid[rowOffset + c]
    if cellState == 2:
      inSegment = false
    else:
      if not inSegment:
        segIdx = hCount
        hCount += 1
        rowSegLen.add 0
        rowSegParity.add 0
        inSegment = true
      rowSegId[rowOffset + c] = segIdx
      rowSegLen[segIdx] += 1
      rowSegParity[segIdx] = rowSegParity[segIdx] xor cellState

var colSegLen = newSeq[int](0)
var colSegParity = newSeq[int8](0)
var vCount = 0

for c in 0..<colCount:
  var inSegment = false
  var segIdx = -1
  for r in 0..<rowCount:
    let idx = r * colCount + c
    let cellState = grid[idx]
    if cellState == 2:
      inSegment = false
    else:
      if not inSegment:
        segIdx = vCount
        vCount += 1
        colSegLen.add 0
        colSegParity.add 0
        inSegment = true
      colSegId[idx] = segIdx
      colSegLen[segIdx] += 1
      colSegParity[segIdx] = colSegParity[segIdx] xor cellState

let totalVars = hCount + vCount
let numWords = (totalVars + 64) shr 6
var solutionBits = newSeq[uint64](numWords)

if totalVars > 0:
  let rhsWord = totalVars shr 6
  let rhsBit = totalVars and 63
  let rhsMask = 1'u64 shl rhsBit

  var matrix = newSeq[uint64](totalVars * numWords)
  var rowOrder = newSeq[int](totalVars)
  for i in 0..<totalVars:
    rowOrder[i] = i

  for h in 0..<hCount:
    let base = h * numWords
    if (rowSegLen[h] and 1) == 0:
      matrix[base + (h shr 6)] = matrix[base + (h shr 6)] or (1'u64 shl (h and 63))
    if rowSegParity[h] == 1:
      matrix[base + rhsWord] = matrix[base + rhsWord] or rhsMask

  for v in 0..<vCount:
    let eqIdx = hCount + v
    let base = eqIdx * numWords
    if (colSegLen[v] and 1) == 0:
      matrix[base + (eqIdx shr 6)] = matrix[base + (eqIdx shr 6)] or (1'u64 shl (eqIdx and 63))
    if colSegParity[v] == 1:
      matrix[base + rhsWord] = matrix[base + rhsWord] or rhsMask

  for idx in 0..<cellCount:
    if grid[idx] != 2:
      let h = rowSegId[idx]
      let v = hCount + colSegId[idx]
      let hBase = h * numWords
      let vBase = v * numWords
      matrix[hBase + (v shr 6)] = matrix[hBase + (v shr 6)] or (1'u64 shl (v and 63))
      matrix[vBase + (h shr 6)] = matrix[vBase + (h shr 6)] or (1'u64 shl (h and 63))

  var pivotCol = newSeq[int](totalVars)
  var rank = 0

  for col in 0..<totalVars:
    let wordIdx = col shr 6
    let bitMask = 1'u64 shl (col and 63)
    var pivot = -1
    for r in rank..<totalVars:
      if (matrix[rowOrder[r] * numWords + wordIdx] and bitMask) != 0'u64:
        pivot = r
        break
    if pivot == -1:
      continue
    swap(rowOrder[rank], rowOrder[pivot])
    let pivotBase = rowOrder[rank] * numWords
    pivotCol[rank] = col
    for r in (rank + 1)..<totalVars:
      let targetBase = rowOrder[r] * numWords
      if (matrix[targetBase + wordIdx] and bitMask) != 0'u64:
        for w in wordIdx..<numWords:
          matrix[targetBase + w] = matrix[targetBase + w] xor matrix[pivotBase + w]
    rank += 1
    if rank == totalVars:
      break

  for r in countdown(rank - 1, 0):
    let pcol = pivotCol[r]
    let base = rowOrder[r] * numWords
    var acc = 0'u64
    for w in (pcol shr 6)..<numWords:
      acc = acc xor (matrix[base + w] and solutionBits[w])
    let rhsVal = (matrix[base + rhsWord] shr rhsBit) and 1'u64
    if (parity64(acc) xor rhsVal) != 0'u64:
      solutionBits[pcol shr 6] = solutionBits[pcol shr 6] or (1'u64 shl (pcol and 63))

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var lineBuffer = newString(colCount + 1)
lineBuffer[colCount] = '\n'

for r in 0..<rowCount:
  let rowOffset = r * colCount
  for c in 0..<colCount:
    let idx = rowOffset + c
    let cellState = grid[idx]
    if cellState == 2:
      lineBuffer[c] = '0'
    else:
      let h = rowSegId[idx]
      let v = hCount + colSegId[idx]
      let rowBit = (solutionBits[h shr 6] shr (h and 63)) and 1'u64
      let colBit = (solutionBits[v shr 6] shr (v and 63)) and 1'u64
      let flip = int(cellState) xor int(rowBit) xor int(colBit)
      lineBuffer[c] = chr(firstDigitValue + flip)
  appendOutput(lineBuffer)

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
