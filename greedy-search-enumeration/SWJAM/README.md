# SWJAM — Swimming Jam (SPOJ)

https://www.spoj.com/problems/SWJAM/

## Problem

A pool has two one-way lanes running in opposite directions. Each swimmer has a constant pace `t_i` per length and plans `c_i` full laps (`2 * c_i` lengths). All swimmers start together at the same end with faster swimmers in front.

Passing is forbidden inside a lane, so a faster swimmer behind a slower one moves at the slower pace until the end. When swimmers reach an end together, they reorder with faster natural paces in front and enter the other lane. Print the time when the last swimmer finishes for each dataset, stopping at `0`.

| Item | Limit |
| :--- | :--- |
| Swimmers `n` | `1 <= n <= 50` |
| Pace `t_i` | `1 <= t_i <= 300` |
| Laps `c_i` | `1 <= c_i <= 250` |
| Time / Memory / Source | 1000 ms / 1536 MB / 50000 B |

Sample input:

```text
2 
10 30 
15 20 
2 
10 240 
15 160 
3 
2 6 
7 2 
8 2 
4 
2 4 
7 2 
8 2 
18 1 
0
```

Sample output:

```text
600 
4800 
36 
40
```

## Idea

Inside one lane, swimmers never pass each other, so their arrival times stay in non-decreasing order. That turns each lane into a plain FIFO queue.

When a swimmer enters a lane at time `now`, it finishes at `now + t_i` unless the swimmer ahead arrives later. Taking `max(now + t_i, lastArrive)` handles every single and chained block directly. At each event time, pop all swimmers leaving either lane, sort each batch by pace, and push survivors into the other lane.

## Why It Works

1. A swimmer's speed inside one lane can only decrease when caught behind a slower swimmer, never increase.
2. Therefore, position versus time for the back swimmer in a lane is concave from its entry time to its arrival.
3. A new swimmer entering at time `now` moves linearly until hitting the back swimmer.
4. If `now + t_i >= lastArrive`, concavity forces the new swimmer to stay behind the whole way and arrive at `now + t_i`.
5. If `now + t_i < lastArrive`, the new swimmer must catch up before the end and arrive together with the group at `lastArrive`.
6. Because events run in increasing time and every same-time batch enters sorted by ascending pace, queue order always matches chronological entry order.
7. Popping both lanes before pushing either lane stops simultaneous arrivals at opposite ends from mixing timestamps.
8. When a swimmer finishes its `2 * c_i`-th length, it leaves the pool and never blocks anyone again.

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  laneCapacity = 64
  laneMask = laneCapacity - 1
  maxSwimmers = 50
  firstDigitCode = 48
  endSentinel = high(int)

type
  SwimmerEntry = object
    arriveTime: int
    pace: int
    remLengths: int

  LaneQueue = object
    items: array[laneCapacity, SwimmerEntry]
    head: int
    tail: int
    lastArrive: int

proc loadInputData(): string =
  result = ""
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    if bytesRead == readChunkBytes:
      result.add chunk
    else:
      for i in 0 ..< bytesRead:
        result.add chunk[i]

proc nextInt(buffer: string, scanPos: var int, hasValue: var bool): int =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  if scanPos >= totalLength:
    hasValue = false
    return 0
  hasValue = true
  var value = 0
  while scanPos < totalLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + (int(buffer[scanPos]) - firstDigitCode)
    inc scanPos
  result = value

proc appendIntLine(target: var string, value: int) =
  var digits: array[24, char]
  var count = 0
  var number = value
  if number == 0:
    digits[0] = '0'
    count = 1
  else:
    while number > 0:
      let nextNumber = number div 10
      digits[count] = char(firstDigitCode + (number - nextNumber * 10))
      number = nextNumber
      inc count
  var idx = count - 1
  while idx >= 0:
    target.add digits[idx]
    dec idx
  target.add '\n'

proc initLane(lane: var LaneQueue) =
  lane.head = 0
  lane.tail = 0
  lane.lastArrive = 0

proc isEmpty(lane: LaneQueue): bool =
  result = lane.head == lane.tail

proc frontArrive(lane: LaneQueue): int =
  if lane.head == lane.tail:
    return endSentinel
  result = lane.items[lane.head and laneMask].arriveTime

proc pushSwimmer(lane: var LaneQueue, nowTime: int, pace: int, remLengths: int) =
  var arrive = nowTime + pace
  if lane.head != lane.tail and lane.lastArrive > arrive:
    arrive = lane.lastArrive
  let slot = lane.tail and laneMask
  lane.items[slot].arriveTime = arrive
  lane.items[slot].pace = pace
  lane.items[slot].remLengths = remLengths
  inc lane.tail
  lane.lastArrive = arrive

proc sortBatchByPace(batch: var array[maxSwimmers, SwimmerEntry], batchLen: int) =
  for i in 1 ..< batchLen:
    let current = batch[i]
    var j = i - 1
    while j >= 0 and batch[j].pace > current.pace:
      batch[j + 1] = batch[j]
      dec j
    batch[j + 1] = current

proc collectArrivals(lane: var LaneQueue, nowTime: int,
                     batch: var array[maxSwimmers, SwimmerEntry],
                     batchLen: var int) =
  batchLen = 0
  while lane.head != lane.tail and lane.items[lane.head and laneMask].arriveTime == nowTime:
    let entry = lane.items[lane.head and laneMask]
    inc lane.head
    let nextRem = entry.remLengths - 1
    if nextRem > 0:
      batch[batchLen].arriveTime = 0
      batch[batchLen].pace = entry.pace
      batch[batchLen].remLengths = nextRem
      inc batchLen
  if lane.head == lane.tail:
    lane.lastArrive = 0

proc solveDataset(initial: var array[maxSwimmers, SwimmerEntry], count: int): int =
  var laneForward: LaneQueue
  var laneReturn: LaneQueue
  initLane(laneForward)
  initLane(laneReturn)
  sortBatchByPace(initial, count)
  for i in 0 ..< count:
    pushSwimmer(laneForward, 0, initial[i].pace, initial[i].remLengths)
  var batchForward: array[maxSwimmers, SwimmerEntry]
  var batchReturn: array[maxSwimmers, SwimmerEntry]
  var lenForward = 0
  var lenReturn = 0
  var finishTime = 0
  while not isEmpty(laneForward) or not isEmpty(laneReturn):
    let nextForward = frontArrive(laneForward)
    let nextReturn = frontArrive(laneReturn)
    let nowTime = if nextForward <= nextReturn: nextForward else: nextReturn
    finishTime = nowTime
    if nextForward == nowTime:
      collectArrivals(laneForward, nowTime, batchForward, lenForward)
    else:
      lenForward = 0
    if nextReturn == nowTime:
      collectArrivals(laneReturn, nowTime, batchReturn, lenReturn)
    else:
      lenReturn = 0
    if lenForward > 1:
      sortBatchByPace(batchForward, lenForward)
    for i in 0 ..< lenForward:
      pushSwimmer(laneReturn, nowTime, batchForward[i].pace, batchForward[i].remLengths)
    if lenReturn > 1:
      sortBatchByPace(batchReturn, lenReturn)
    for i in 0 ..< lenReturn:
      pushSwimmer(laneForward, nowTime, batchReturn[i].pace, batchReturn[i].remLengths)
  result = finishTime

proc main() =
  let inputData = loadInputData()
  var scanPos = 0
  var hasValue = false
  var swimmers: array[maxSwimmers, SwimmerEntry]
  var outputBuffer = ""
  while true:
    let count = nextInt(inputData, scanPos, hasValue)
    if not hasValue or count == 0:
      break
    for i in 0 ..< count:
      let pace = nextInt(inputData, scanPos, hasValue)
      let laps = nextInt(inputData, scanPos, hasValue)
      swimmers[i].arriveTime = 0
      swimmers[i].pace = pace
      swimmers[i].remLengths = laps * 2
    appendIntLine(outputBuffer, solveDataset(swimmers, count))
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
```

## Complexity

Let `S = sum(2 * c_i)` be the total number of half-laps in one dataset. Each half-lap triggers one queue pop and at most one queue push, each taking `O(1)` time. Sorting a batch of size `k` with insertion sort costs `O(k^2)`, and `k <= n <= 50`.

With `n <= 50` and `c_i <= 250`, total time per dataset stays well below `O(n * S)` worst case and much smaller in practice. Space is `O(n)` using two fixed 64-slot arrays plus the I/O buffers. Every timestamp stays within `2 * 250 * 300 = 150000`, so standard integers never overflow.
