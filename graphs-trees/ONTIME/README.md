# ONTIME — On Time (SPOJ)

<https://www.spoj.com/problems/ONTIME/>

## Problem

A city runs scheduled shuttles between numbered stations. Students walk from home to one station, then ride as many shuttles as they like, changing lines freely. For each student, find the latest time to leave home and still reach the campus station by 08:15.

Input holds several test cases. Each case starts with `S C R`: the number of stations, shuttle connections and requests. Then `C` shuttle lines follow, each `from to firstRide travelTime frequency`, where `firstRide` is `hh:mm` and a shuttle departs at `firstRide`, `firstRide + frequency`, and so on. Then `R` request lines follow, each `station walkTime`: the station closest to home and the minutes needed to walk there. Campus is station `S`. A case `0 0 0` ends the input and is not evaluated.

For each request, print `Leave no later than hh:mm`, or `Doomed to be late` when no journey works. Print one empty line after each test case.

| Item | Bound |
|---|---|
| Stations `S` | 0 to 100 |
| Connections `C` | 0 to 1,000 |
| Requests `R` | until the `0 0 0` terminator |
| Times | whole minutes, campus deadline 08:15 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
3 2 2
1 3 07:10 50 15
2 3 08:20 5 5
1 3
2 0

3 4 3
2 3 05:30 6 5
1 3 06:11 5 15
1 2 07:01 2 5
3 2 08:00 1 8
1 2
2 1
3 10

0 0 0
```

The sample output:

```
Leave no later than 07:22
Doomed to be late

Leave no later than 07:59
Leave no later than 08:04
Leave no later than 08:05

```

## Idea

Work backward from the campus, the way you read a timetable from the destination back to your own stop to catch the last train.

Give every station one number: `latestAt[station]`, the latest moment you may stand there and still reach campus by 08:15. Campus starts at 08:15. For a shuttle `u -> v` that departs at `firstRide + k * frequency` and rides for `travelTime`, being at `v` by `latestAt[v]` means the departure from `u` must satisfy `departure + travelTime <= latestAt[v]`. The last useful departure is the largest scheduled one below that bound:

`departure = firstRide + ((arriveAllowed - firstRide) div frequency) * frequency`

where `arriveAllowed = latestAt[v] - travelTime`. That candidate raises `latestAt[u]`. Processing stations from the largest `latestAt` downward, like Dijkstra, finalizes each station once. A request at `station` with walk time `walkTime` leaves home at `latestAt[station] - walkTime`.

Each shuttle relaxes in constant time, and each station is settled once, so a case costs `O(S^2 + C)`. Trying every possible leave minute and simulating forward costs `O(495 * R * (S^2 + C))`, which is the naive baseline.

The takeaway: a "latest departure" question is a shortest-path problem run backward, with the timetable folded into the edge weight.

## Why It Works

1. `latestAt[v]` is the latest time at `v` from which campus is reachable, so any earlier arrival at `v` is also safe: waiting is free and transfers take no time.
2. A shuttle `u -> v` can be boarded at departure `d` only if `d + travelTime <= latestAt[v]`, so `d <= arriveAllowed`.
3. Scheduled departures are `firstRide, firstRide + frequency, ...`; the largest one at most `arriveAllowed` is the floor formula above.
4. Standing at `u` by that departure catches it, so `latestAt[u]` is at least the candidate; taking the maximum over all shuttles is exact.
5. Along a backward journey the numbers never increase, so the largest unsettled `latestAt` is final; that is the Dijkstra ordering.
6. The campus value 08:15 seeds the process, and any station left at the sentinel is unreachable.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `latestAt[station]` | latest safe time at a station, -1 when unreachable |
| `arriveAllowed` | `latestAt[pick] - travelTime`, latest acceptable departure |
| `departure` | last scheduled ride not after `arriveAllowed` |
| `campusDeadline` | 08:15, the value seeded at station `S` |
| `leaveTime` | `latestAt[station] - walkTime`, the answer |

A script trace for a small case with three shuttles:

```
case: 3 stations, 3 shuttles, 2 requests
settle station 3 at latest 08:15 (495 min)
  shuttle 1->3: arriveAllowed 475, last departure 07:50 (470)
  shuttle 2->3: arriveAllowed 490, last departure 08:00 (480)
settle station 2 at latest 08:00 (480 min)
  shuttle 1->2: arriveAllowed 476, last departure 07:55 (475)
settle station 1 at latest 07:55 (475 min)
latestAt = ['none', '07:55', '08:00', '08:15']
answers: ['07:55', '08:00']
```

Station 2 is settled before station 1, and the later departure found through station 2 improves station 1 to 07:55.

## Code

**Input scan.** The whole stream is read once, then integers and `hh:mm` times come from one index.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

The scanner skips any separator, so spaces, tabs, blank lines and CRLF all parse.

**Time scan.** An `hh:mm` token becomes minutes after midnight.

```nim
proc nextTime(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var hour = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    hour = hour * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  var minute = 0
  if scanPos < inputData.len and inputData[scanPos] == ':':
    inc scanPos
    while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
      minute = minute * 10 + (int(inputData[scanPos]) - 48)
      inc scanPos
  hour * 60 + minute
```

The colon is consumed only when present, so leading zeros and plain minutes both work.

**Station selection.** Each round settles the unsettled station with the largest safe time.

```nim
  for _ in 0..<stationCount + 1:
    var pick = -1
    var pickValue = unreachable
    for station in 0..stationCount:
      if not settled[station] and latestAt[station] > pickValue:
        pickValue = latestAt[station]
        pick = station
    if pick < 0:
      break
    settled[pick] = true
```

`S` is at most 100, so the linear scan is cheaper than a heap and has no allocation.

**Shuttle relaxation.** Every incoming shuttle to the settled station offers one departure.

```nim
    for shuttle in incomingEdges[pick]:
      if settled[shuttle.fromStation]:
        continue
      let arriveAllowed = latestAt[pick] - shuttle.travelTime
      if arriveAllowed < shuttle.firstRide:
        continue
      var departure = shuttle.firstRide
      if shuttle.frequency > 0:
        departure = shuttle.firstRide +
          ((arriveAllowed - shuttle.firstRide) div shuttle.frequency) * shuttle.frequency
      if departure > latestAt[shuttle.fromStation]:
        latestAt[shuttle.fromStation] = departure
```

The floor formula lands on the last ride at or before the bound. A zero frequency means a single ride at `firstRide`.

**Answer and output.** Each request subtracts the walk time and prints one line.

```nim
  for _ in 0..<requestCount:
    let homeStation = nextInt()
    let walkTime = nextInt()
    var latest = unreachable
    if homeStation >= 0 and homeStation <= stationCount:
      latest = latestAt[homeStation]
    if latest == unreachable:
      outputBuffer.add "Doomed to be late\n"
    else:
      let leaveTime = latest - walkTime
      if leaveTime < 0:
        outputBuffer.add "Doomed to be late\n"
      else:
        outputBuffer.add "Leave no later than "
        appendNumber(leaveTime div 60)
        outputBuffer.add ':'
        appendNumber(leaveTime mod 60)
        outputBuffer.add '\n'
  outputBuffer.add '\n'
```

The buffer collects a whole case, and the empty line after each case matches the sample byte shape.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and scan input | `O(input bytes)` | `O(input bytes)` |
| Backward Dijkstra, per case | `O(S^2 + C)` | `O(S + C)` |
| Answer requests, per case | `O(R)` | `O(R)` output |
| Total | `O(input + sum(S^2 + C + R))` | `O(input + S + C)` |

| Measure | Big O |
|---|---|
| Time | `O(input + sum(S^2 + C + R))` |
| Space | `O(input + S + C)` |

With `S <= 100` and `C <= 1000`, a case costs about ten thousand steps. The naive form, trying each leave minute and simulating forward per request, is `O(495 * R * (S^2 + C))` and grows with the deadline.
