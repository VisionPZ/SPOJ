{.push checks: off.}
{.passC: "-O3".}

const
  maxPrice = 1000
  heapCapacity = maxPrice + 4
  asciiZero = 48
  readBlockBytes = 1 shl 16
  flushBlockBytes = 1 shl 18

var
  sellShares: array[maxPrice + 1, int]
  buyShares: array[maxPrice + 1, int]
  inSellHeap: array[maxPrice + 1, bool]
  inBuyHeap: array[maxPrice + 1, bool]
  sellHeap: array[heapCapacity, int]
  buyHeap: array[heapCapacity, int]
  sellSize: int
  buySize: int

proc pushSellMin(price: int) =
  var idx = sellSize
  inc(sellSize)
  while idx > 0:
    let parentIdx = (idx - 1) shr 1
    if sellHeap[parentIdx] <= price:
      break
    sellHeap[idx] = sellHeap[parentIdx]
    idx = parentIdx
  sellHeap[idx] = price

proc popSellMin() =
  let removedPrice = sellHeap[0]
  inSellHeap[removedPrice] = false
  dec(sellSize)
  if sellSize == 0:
    return
  let movedPrice = sellHeap[sellSize]
  var idx = 0
  while true:
    let leftIdx = (idx shl 1) + 1
    if leftIdx >= sellSize:
      break
    var bestIdx = leftIdx
    let rightIdx = leftIdx + 1
    if rightIdx < sellSize and sellHeap[rightIdx] < sellHeap[leftIdx]:
      bestIdx = rightIdx
    if movedPrice <= sellHeap[bestIdx]:
      break
    sellHeap[idx] = sellHeap[bestIdx]
    idx = bestIdx
  sellHeap[idx] = movedPrice

proc pushBuyMax(price: int) =
  var idx = buySize
  inc(buySize)
  while idx > 0:
    let parentIdx = (idx - 1) shr 1
    if buyHeap[parentIdx] >= price:
      break
    buyHeap[idx] = buyHeap[parentIdx]
    idx = parentIdx
  buyHeap[idx] = price

proc popBuyMax() =
  let removedPrice = buyHeap[0]
  inBuyHeap[removedPrice] = false
  dec(buySize)
  if buySize == 0:
    return
  let movedPrice = buyHeap[buySize]
  var idx = 0
  while true:
    let leftIdx = (idx shl 1) + 1
    if leftIdx >= buySize:
      break
    var bestIdx = leftIdx
    let rightIdx = leftIdx + 1
    if rightIdx < buySize and buyHeap[rightIdx] > buyHeap[leftIdx]:
      bestIdx = rightIdx
    if movedPrice >= buyHeap[bestIdx]:
      break
    buyHeap[idx] = buyHeap[bestIdx]
    idx = bestIdx
  buyHeap[idx] = movedPrice

proc clearBook() =
  while sellSize > 0:
    dec(sellSize)
    let price = sellHeap[sellSize]
    sellShares[price] = 0
    inSellHeap[price] = false
  while buySize > 0:
    dec(buySize)
    let price = buyHeap[buySize]
    buyShares[price] = 0
    inBuyHeap[price] = false

proc addBuyOrder(shares: int, price: int) =
  buyShares[price] += shares
  if not inBuyHeap[price]:
    inBuyHeap[price] = true
    pushBuyMax(price)

proc addSellOrder(shares: int, price: int) =
  sellShares[price] += shares
  if not inSellHeap[price]:
    inSellHeap[price] = true
    pushSellMin(price)

proc matchOrders(lastStock: var int) =
  while buySize > 0 and sellSize > 0:
    let bestBid = buyHeap[0]
    let bestAsk = sellHeap[0]
    if bestBid < bestAsk:
      break
    let traded = min(buyShares[bestBid], sellShares[bestAsk])
    buyShares[bestBid] -= traded
    sellShares[bestAsk] -= traded
    lastStock = bestAsk
    if buyShares[bestBid] == 0:
      popBuyMax()
    if sellShares[bestAsk] == 0:
      popSellMin()

proc readBulkInput(): string =
  result = newStringOfCap(1 shl 20)
  var chunk: array[readBlockBytes, char]
  while true:
    let got = readBuffer(stdin, addr(chunk[0]), readBlockBytes)
    if got <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + got)
    copyMem(addr(result[prevLen]), addr(chunk[0]), got)

proc skipWhitespace(inputData: string, scanPos: var int) =
  let dataLen = inputData.len
  while scanPos < dataLen and ord(inputData[scanPos]) <= 32:
    inc(scanPos)

proc nextIsBuy(inputData: string, scanPos: var int): bool =
  skipWhitespace(inputData, scanPos)
  let dataLen = inputData.len
  result = false
  if scanPos < dataLen:
    let firstCh = inputData[scanPos]
    result = firstCh == 'b' or firstCh == 'B'
    while scanPos < dataLen and ord(inputData[scanPos]) > 32:
      inc(scanPos)

proc skipToken(inputData: string, scanPos: var int) =
  skipWhitespace(inputData, scanPos)
  let dataLen = inputData.len
  while scanPos < dataLen and ord(inputData[scanPos]) > 32:
    inc(scanPos)

proc nextInt(inputData: string, scanPos: var int): int =
  skipWhitespace(inputData, scanPos)
  let dataLen = inputData.len
  var value = 0
  while scanPos < dataLen:
    let digitVal = ord(inputData[scanPos]) - asciiZero
    if digitVal < 0 or digitVal > 9:
      break
    value = value * 10 + digitVal
    inc(scanPos)
  result = value

proc appendPrice(outputBuffer: var string, price: int) =
  if price == 0:
    outputBuffer.add('-')
    return
  var digits: array[4, char]
  var count = 0
  var remaining = price
  while remaining > 0:
    digits[count] = chr(asciiZero + (remaining mod 10))
    remaining = remaining div 10
    inc(count)
  while count > 0:
    dec(count)
    outputBuffer.add(digits[count])

proc appendStateLine(outputBuffer: var string, lastStock: int) =
  let askPrice = if sellSize > 0: sellHeap[0] else: 0
  let bidPrice = if buySize > 0: buyHeap[0] else: 0
  appendPrice(outputBuffer, askPrice)
  outputBuffer.add(' ')
  appendPrice(outputBuffer, bidPrice)
  outputBuffer.add(' ')
  appendPrice(outputBuffer, lastStock)
  outputBuffer.add('\n')

proc main() =
  let inputData = readBulkInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)

  for caseIdx in 0..<testCount:
    clearBook()
    var lastStock = 0
    let orderCount = nextInt(inputData, scanPos)
    for orderIdx in 0..<orderCount:
      let isBuy = nextIsBuy(inputData, scanPos)
      let shares = nextInt(inputData, scanPos)
      skipToken(inputData, scanPos)
      skipToken(inputData, scanPos)
      let price = nextInt(inputData, scanPos)
      if isBuy:
        addBuyOrder(shares, price)
      else:
        addSellOrder(shares, price)
      matchOrders(lastStock)
      appendStateLine(outputBuffer, lastStock)
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
