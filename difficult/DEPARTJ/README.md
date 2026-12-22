# DEPARTJ — Department (SPOJ)

Problem URL: https://www.spoj.com/problems/DEPARTJ/

## Problem

Agents visit rooms in a multi-floor building with one-person rooms and a paternoster elevator (a loop of cabins arriving every 5 seconds). Given each agent's code, entry time, and sorted room list with stay lengths, print each agent's full timeline in ascending code order.

Input lists zero or more agent visits and ends with a single dot `.`. Each visit gives a letter code `A` through `Z`, entry time `HH:MM:SS`, then `xxyy duration` lines ending with `0`. Output sorts blocks by code, printing the code, `START END MESSAGE` lines, and a blank line between blocks.

The table below lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Agent codes | Distinct letters `A` through `Z` (at most 26) |
| Room codes | `xxyy` (floor `xx`, room `yy`, sample reaches `0110`) |
| Entry and exit | 30 s through reception |
| Same-floor transfer | 10 s between rooms or elevator |
| Elevator cadence and speed | 1 entry per floor every 5 s, 30 s per floor |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

All visits finish within one day, and smaller letter codes win every queue tie.

Sample input:

```text
A 10:00:00
0101 100
0110 50
0202 90
0205 50
0
B 10:01:00
0105 100
0201 5
0205 200
0
.
```

Sample output:

```text
A
10:00:00 10:00:30 Entry
10:00:30 10:02:10 Stay in room 0101
10:02:10 10:02:20 Transfer from room 0101 to room 0110
10:02:20 10:03:10 Stay in room 0110
10:03:10 10:03:20 Transfer from room 0110 to elevator
10:03:20 10:03:50 Stay in elevator
10:03:50 10:04:00 Transfer from elevator to room 0202
10:04:00 10:05:30 Stay in room 0202
10:05:30 10:05:40 Transfer from room 0202 to room 0205
10:05:40 10:07:40 Waiting in front of room 0205
10:07:40 10:08:30 Stay in room 0205
10:08:30 10:08:40 Transfer from room 0205 to elevator
10:08:40 10:09:10 Stay in elevator
10:09:10 10:09:40 Exit

B
10:01:00 10:01:30 Entry
10:01:30 10:03:10 Stay in room 0105
10:03:10 10:03:20 Transfer from room 0105 to elevator
10:03:20 10:03:25 Waiting in elevator queue
10:03:25 10:03:55 Stay in elevator
10:03:55 10:04:05 Transfer from elevator to room 0201
10:04:05 10:04:10 Stay in room 0201
10:04:10 10:04:20 Transfer from room 0201 to room 0205
10:04:20 10:07:40 Stay in room 0205
10:07:40 10:07:50 Transfer from room 0205 to elevator
10:07:50 10:08:20 Stay in elevator
10:08:20 10:08:50 Exit
```

## Idea

Jump straight to the next moment an agent acts, like reading only marked dates on a wall calendar. This is an event-driven simulation over at most 26 agents sorted by code. Each step scans active agents in `A`..`Z` order in O(A) time, skipping all idle seconds instead of ticking through 86,400 seconds.

Event jumping skips idle seconds while still matching second-by-second queues.

## Why It Works

Four facts guarantee the event-driven loop produces the exact same timeline as a 1-second simulation.

1. No agent can act before its own earliest legal time. Therefore no state changes, no resource frees early, and no new agent joins a queue before `bestTime`.
2. Scanning `agentIndex` from `0` to `25` with strict `<` breaks every tie in favor of the smallest letter code.
3. Assigning a room sets `roomFreeAt[currentRoom]` to `leaveRoomTime`, and assigning an elevator sets `elevFreeAt[curFloor]` to `bestTime + 5`. This blocks lower-seniority agents from using the same slot at `bestTime`.
4. Rounding `waitBase` up to the next multiple of `5` models cabins arriving at every floor at multiples of 5 seconds.

The table below lists each state transition rule in the simulation.

| Phase | Earliest action time | State update |
| --- | --- | --- |
| `stateEntry` | `readyTime` | Log `Entry`, move to first room if on floor 1 else floor 1 elevator |
| `stateWaitRoom` | `max(readyTime, roomFreeAt[currentRoom])` | Log wait if delayed, log stay, set room free time, advance to next room, elevator, or exit |
| `stateWaitElev` | `nextElevTime(max(readyTime, elevFreeAt[currentFloor]))` | Log wait if delayed, reserve floor slot for 5 s, ride to target floor, transfer or exit |

Every action moves the agent forward or completes the visit, so the loop terminates cleanly.

In the sample, both `A` and `B` reach the floor 1 elevator at `10:03:20`. `A` wins the tie and boards at `10:03:20`, pushing `elevFreeAt[1]` to `10:03:25`.

`B` waits from `10:03:20` to `10:03:25`, then enters room `0205` at `10:04:20` until `10:07:40`. When `A` reaches room `0205` at `10:05:40`, `roomFreeAt[0205]` is `10:07:40`, so `A` waits two minutes.

## Code

Each snippet below comes verbatim from `solution.nim`.

Role: round elevator entry requests up to the next 5-second cabin slot.

```nim
proc nextElevTime(baseTime: int): int =
  let remainder = baseTime mod elevPeriodSeconds
  if remainder == 0:
    result = baseTime
  else:
    result = baseTime + elevPeriodSeconds - remainder
```

`baseTime` already combines arrival time and `elevFreeAt[currentFloor]`. Returning `baseTime` directly when `remainder == 0` avoids adding an extra 5-second wait. This helper runs in O(1).

Role: select the earliest legal event across active agents in seniority order.

```nim
    var bestTime = neverTime
    var bestAgent = -1
    for agentIndex in 0 .. maxAgents - 1:
      if not agents[agentIndex].present or agents[agentIndex].phase == stateDone:
        continue
      var earliestTime = neverTime
      let phase = agents[agentIndex].phase
      if phase == stateEntry:
        earliestTime = agents[agentIndex].readyTime
      elif phase == stateWaitRoom:
        let freeAt = roomFreeAt[agents[agentIndex].currentRoom]
        if agents[agentIndex].readyTime > freeAt:
          earliestTime = agents[agentIndex].readyTime
        else:
          earliestTime = freeAt
      else:
        let freeAt = elevFreeAt[agents[agentIndex].currentFloor]
        let waitBase = if agents[agentIndex].readyTime > freeAt: agents[agentIndex].readyTime else: freeAt
        earliestTime = nextElevTime(waitBase)
      if earliestTime < bestTime:
        bestTime = earliestTime
        bestAgent = agentIndex
```

The loop bound is fixed at `26` (`maxAgents - 1`). Strict `<` guarantees higher-seniority agents win ties without a separate priority queue. Each iteration runs in O(A).

Role: execute a room entry, update room availability, and schedule the next step.

```nim
      let waitStart = agents[bestAgent].readyTime
      let currentRoom = agents[bestAgent].currentRoom
      if bestTime > waitStart:
        appendRoomMsg(agents[bestAgent].outputLog, waitStart, bestTime, "Waiting in front of room ", currentRoom)
      let roomIdx = agents[bestAgent].nextRoomIndex
      let stayDuration = agents[bestAgent].stays[roomIdx]
      let leaveRoomTime = bestTime + stayDuration
      appendRoomMsg(agents[bestAgent].outputLog, bestTime, leaveRoomTime, "Stay in room ", currentRoom)
      roomFreeAt[currentRoom] = leaveRoomTime
```

The guard `bestTime > waitStart` avoids emitting zero-length waiting lines. Updating `roomFreeAt[currentRoom]` before advancing lets another agent hand off at the exact exit second. This block runs in O(1).

Role: write completed agent timelines in buffered blocks sorted by agent code.

```nim
  var outputBuffer = ""
  var wroteAny = false
  for agentIndex in 0 .. maxAgents - 1:
    if agents[agentIndex].present:
      if wroteAny:
        outputBuffer.add '\n'
      wroteAny = true
      outputBuffer.add agents[agentIndex].code
      outputBuffer.add '\n'
      outputBuffer.add agents[agentIndex].outputLog
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
```

Iterating `agentIndex` from `0` to `25` orders output blocks automatically. Flushing at `flushBlockBytes` (256 KiB) caps stream writes and prevents per-line overhead. Total output cost is linear in output bytes.

## Complexity

Let `A` be the agent count (at most `26`) and `V` be total room visits. Let `R` be room table size (`10000`) and `L` be output bytes.

The table below gives time and space cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | O(input bytes) | O(input bytes + V) |
| Event simulation | O(A * V) | O(A + R + L) |
| Buffered output | O(L) | O(flushBlockBytes) |
| Total | O(A * V + L) | O(R + L) |

With `A <= 26`, the event scan takes far less work than a full-day tick loop over 86,400 seconds.

Event jumping over 26 agents keeps both runtime and memory tiny while matching exact second-level queue rules.
