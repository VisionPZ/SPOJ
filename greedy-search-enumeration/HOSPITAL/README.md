# HOSPITAL — Use of Hospital Facilities (SPOJ)

<https://www.spoj.com/problems/HOSPITAL/>

## Problem

Simulate one day of surgeries and recovery stays for a hospital roster, giving each patient the lowest-numbered free room and bed. Print every patient's room and bed schedule followed by a daily utilization table for all facilities.

Input holds blank-line-separated runs until EOF, each starting with `roomCount`, `bedCount`, `startHour`, `transportMinutes`, `roomPrepMinutes`, `bedPrepMinutes`, and `patientCount`. Next come `patientCount` two-line records: the patient's last name, then `surgeryDuration` and `recoveryDuration` in minutes. Output prints two fixed-width tables per run (`H:MM` times and two-decimal `% Used` values) plus one trailing blank line.

The statement specifies these bounds and judge limits:

| Item | Bound |
|---|---|
| Operating rooms (`roomCount`) | 1 to 10 |
| Recovery beds (`bedCount`) | 1 to 30, sufficient without queuing |
| Surgery patients (`patientCount`) | 1 to 100, last name up to 8 characters |
| Simulated clock window | `0:00` to `24:00` (0 to 1440 minutes) |
| Judge limits | 129 ms, 1536 MB, 50000 B source |

The 129 ms limit across multi-run inputs requires one-pass scanning and block-flushed output.

The verbatim sample input and output from the statement:

```
5 12 07 5 15 10 16
Jones
28 140
Smith
120 200
Thompson
23 75
Albright
19 82
Poucher
133 209
Comer
74 101
Perry
93 188
Page
111 223
Roggio
69 122
Brigham
42 79
Nute
22 71
Young
38 140
Bush
26 121
Cates
120 248
Johnson
86 181
White
92 140
```

```
 Patient          Operating Room          Recovery Room
 #  Name     Room#  Begin   End      Bed#  Begin    End
 ------------------------------------------------------
 1  Jones      1    7:00    7:28      3    7:33    9:53
 2  Smith      2    7:00    9:00      1    9:05   12:25
 3  Thompson   3    7:00    7:23      2    7:28    8:43
 4  Albright   4    7:00    7:19      1    7:24    8:46
 5  Poucher    5    7:00    9:13      5    9:18   12:47
 6  Comer      4    7:34    8:48      4    8:53   10:34
 7  Perry      3    7:38    9:11      2    9:16   12:24
 8  Page       1    7:43    9:34      6    9:39   13:22
 9  Roggio     4    9:03   10:12      9   10:17   12:19
10  Brigham    2    9:15    9:57      8   10:02   11:21
11  Nute       3    9:26    9:48      7    9:53   11:04
12  Young      5    9:28   10:06      3   10:11   12:31
13  Bush       1    9:49   10:15     10   10:20   12:21
14  Cates      3   10:03   12:03      8   12:08   16:16
15  Johnson    2   10:12   11:38      4   11:43   14:44
16  White      5   10:21   11:53      7   11:58   14:18

Facility Utilization
Type  # Minutes  % Used
-------------------------
Room  1     165   29.68
Room  2     248   44.60
Room  3     258   46.40
Room  4     162   29.14
Room  5     263   47.30
Bed   1     282   50.72
Bed   2     263   47.30
Bed   3     280   50.36
Bed   4     282   50.72
Bed   5     209   37.59
Bed   6     223   40.11
Bed   7     211   37.95
Bed   8     327   58.81
Bed   9     122   21.94
Bed  10     121   21.76
Bed  11       0    0.00
Bed  12       0    0.00

```

Patient rows stay in roster order while facility utilization spans from `7:00` to the final recovery exit at `16:16`.

## Idea

Split the day into two separate passes, like assigning check-in desks by line order and baggage carousels by landing time. Two-pass greedy scheduling with insertion sort processes each patient in at most 90 comparisons across rooms, peers, and beds. Stepping a clock minute by minute is slower because it inspects all rooms and beds across 1440 daily ticks. Jumping straight from patient to patient keeps the runtime proportional to the roster size.

## Why It Works

Three invariants prove that two passes match exact clock order.

1. All patients wait from `startMinute` and never queue for beds, so operating rooms never sit idle before the roster empties. Picking the earliest `roomReadyMinute[roomIndex]` with lowest `roomIndex` gives simultaneous openings to earlier patients in lower-numbered rooms.
2. Recovery beds are claimed at `surgeryEnd[patientIndex]`, before hallway transport begins. Sorting patients by `surgeryEnd` and then `assignedRoom` resolves simultaneous surgery exits from lowest room number upward.
3. Bed `bedIndex` is available at `leaveMinute` if and only if `bedReadyMinute[bedIndex] <= leaveMinute`. Transport still shifts bed occupancy start to `leaveMinute + transportMinutes`.

The core state formulas across both passes:

| Term | Meaning |
|---|---|
| `startMinute` | `startHour * minutesPerHour`, initial ready minute for all operating rooms |
| `roomReadyMinute[chosenRoom]` | `endMinute + roomPrepMinutes`, next minute the room can begin surgery |
| `bedReadyMinute[chosenBed]` | `recoveryEnd[patientIndex] + bedPrepMinutes`, minute when bed preparation finishes |
| `availableMinutes` | `lastRecoveryEnd - startMinute`, window from first surgery to final recovery exit |
| `percentHundredths` | `usedMinutes * 10000 div availableMinutes` rounded half-to-even for two-decimal output |

Closed-form ready timestamps advance each room and bed without stepping through idle minutes.

A script-traced walkthrough of the first six surgery completions in the sample:

```
Sample first 6 surgery completions (transport=5m, roomPrep=15m, bedPrep=10m):
  # 4 Albright Room 4  7:00.. 7:19 | at  7:19 [B1:free B2:free B3:free B4:free] -> Bed 1  7:24.. 8:46 (ready  8:56)
  # 3 Thompson Room 3  7:00.. 7:23 | at  7:23 [B1:8:56 B2:free B3:free B4:free] -> Bed 2  7:28.. 8:43 (ready  8:53)
  # 1 Jones    Room 1  7:00.. 7:28 | at  7:28 [B1:8:56 B2:8:53 B3:free B4:free] -> Bed 3  7:33.. 9:53 (ready 10:03)
  # 6 Comer    Room 4  7:34.. 8:48 | at  8:48 [B1:8:56 B2:8:53 B3:10:03 B4:free] -> Bed 4  8:53..10:34 (ready 10:44)
  # 2 Smith    Room 2  7:00.. 9:00 | at  9:00 [B1:8:56 B2:8:53 B3:10:03 B4:10:44] -> Bed 1  9:05..12:25 (ready 12:35)
  # 7 Perry    Room 3  7:38.. 9:11 | at  9:11 [B1:12:35 B2:8:53 B3:10:03 B4:10:44] -> Bed 2  9:16..12:24 (ready 12:34)
Last recovery end: 16:16 (#14 Cates) -> availableMinutes = 976 - 420 = 556
```

Comer leaves surgery at `8:48` before Bed 2 finishes preparation at `8:53`, so Comer takes Bed 4 despite arriving at `8:53`.

## Code

**Bulk input and token scanners.** Read all of `stdin` into `inputData`, then scan integers and last names by index.

```nim
proc skipWhitespace(data: string, pos: var int) =
  while pos < data.len and data[pos] <= ' ':
    pos += 1

proc nextInt(data: string, pos: var int): int =
  skipWhitespace(data, pos)
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  skipWhitespace(data, pos)
  let startPos = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  return substr(data, startPos, pos - 1)
```

`skipWhitespace` crosses spaces and blank lines between runs in one pass. `nextInt` parses leading-zero hours like `07` without splitting tokens. Scanning the full stream takes one linear pass over `inputData.len` bytes.

**Direct buffer formatters.** Format `H:MM` clock strings and half-to-even percentages straight into `outputBuffer`.

```nim
proc appendClockTime(totalMinutes: int) =
  let hourValue = totalMinutes div minutesPerHour
  let minuteValue = totalMinutes mod minutesPerHour
  appendRightAlignedInt(hourValue, 2)
  outputBuffer.add ':'
  appendTwoDigits(minuteValue)

proc appendPercentage(usedMinutes, availableMinutes: int) =
  var percentHundredths = 0
  if availableMinutes > 0:
    let scaledUsed = usedMinutes * 10000
    percentHundredths = scaledUsed div availableMinutes
    let remainder = scaledUsed mod availableMinutes
    if remainder * 2 > availableMinutes or
       (remainder * 2 == availableMinutes and (percentHundredths and 1) == 1):
      percentHundredths += 1
  appendRightAlignedInt(percentHundredths div 100, 3)
  outputBuffer.add '.'
  appendTwoDigits(percentHundredths mod 100)
```

`appendClockTime` pads single-digit hours with a space and zero-pads minutes to two digits. `appendPercentage` guards `availableMinutes > 0` and reproduces IEEE-754 tie-to-even rounding with integer math. Each call writes fixed-width characters with zero heap allocations.

**Operating-room pass.** Assign each patient in roster order to the earliest ready operating room.

```nim
  for patientIndex in 0 ..< patientCount:
    var chosenRoom = 1
    for roomIndex in 2 .. roomCount:
      if roomReadyMinute[roomIndex] < roomReadyMinute[chosenRoom]:
        chosenRoom = roomIndex
    let beginMinute = roomReadyMinute[chosenRoom]
    let endMinute = beginMinute + surgeryDuration[patientIndex]
    assignedRoom[patientIndex] = chosenRoom
    surgeryBegin[patientIndex] = beginMinute
    surgeryEnd[patientIndex] = endMinute
    roomUsedMinutes[chosenRoom] += surgeryDuration[patientIndex]
    roomReadyMinute[chosenRoom] = endMinute + roomPrepMinutes
    departureOrder[patientIndex] = patientIndex
```

The inner loop checks `2 .. roomCount` (at most 9 rooms) and updates `chosenRoom` only on strict `<`. Strict inequality preserves the lowest room number when several rooms finish preparation simultaneously. Pass 1 performs `patientCount * roomCount` comparisons per run.

**Surgery-exit sort and recovery-bed pass.** Sort patients by surgery completion and assign the lowest prepared bed at exit time.

```nim
  for orderIndex in 1 ..< patientCount:
    let currentPatient = departureOrder[orderIndex]
    var insertPos = orderIndex
    while insertPos > 0 and leavesSurgeryEarlier(currentPatient, departureOrder[insertPos - 1]):
      departureOrder[insertPos] = departureOrder[insertPos - 1]
      insertPos -= 1
    departureOrder[insertPos] = currentPatient

  for bedIndex in 1 .. bedCount:
    bedReadyMinute[bedIndex] = 0
    bedUsedMinutes[bedIndex] = 0

  var lastRecoveryEnd = startMinute
  for orderIndex in 0 ..< patientCount:
    let patientIndex = departureOrder[orderIndex]
    let leaveMinute = surgeryEnd[patientIndex]
    var chosenBed = 1
    for bedIndex in 1 .. bedCount:
      if bedReadyMinute[bedIndex] <= leaveMinute:
        chosenBed = bedIndex
        break
    assignedBed[patientIndex] = chosenBed
    recoveryBegin[patientIndex] = leaveMinute + transportMinutes
    recoveryEnd[patientIndex] = recoveryBegin[patientIndex] + recoveryDuration[patientIndex]
    bedUsedMinutes[chosenBed] += recoveryDuration[patientIndex]
    bedReadyMinute[chosenBed] = recoveryEnd[patientIndex] + bedPrepMinutes
    if recoveryEnd[patientIndex] > lastRecoveryEnd:
      lastRecoveryEnd = recoveryEnd[patientIndex]
```

Insertion sort runs at most 4950 comparisons for `maxPatients = 100`. Testing `bedReadyMinute[bedIndex] <= leaveMinute` avoids checking availability after hallway transport at `recoveryBegin`. Tracking `lastRecoveryEnd` across all patients handles earlier patients who outstay the final roster patient.

**Block-flushed table writer.** Append the utilization summary to `outputBuffer` and flush whenever the buffer reaches `flushBlockBytes`.

```nim
  let availableMinutes = lastRecoveryEnd - startMinute
  outputBuffer.add facilityTableHeader
  for roomIndex in 1 .. roomCount:
    outputBuffer.add "Room "
    appendRightAlignedInt(roomIndex, 2)
    outputBuffer.add ' '
    appendRightAlignedInt(roomUsedMinutes[roomIndex], 7)
    appendSpaces(2)
    appendPercentage(roomUsedMinutes[roomIndex], availableMinutes)
    outputBuffer.add '\n'
  for bedIndex in 1 .. bedCount:
    outputBuffer.add "Bed  "
    appendRightAlignedInt(bedIndex, 2)
    outputBuffer.add ' '
    appendRightAlignedInt(bedUsedMinutes[bedIndex], 7)
    appendSpaces(2)
    appendPercentage(bedUsedMinutes[bedIndex], availableMinutes)
    outputBuffer.add '\n'
  outputBuffer.add '\n'
  flushIfFull()
```

The two loops write `roomCount` room lines and `bedCount` bed lines (at most 40 rows) plus the trailing blank line. Reusing `outputBuffer` with `setLen 0` inside `flushIfFull` caps memory at 128 KiB and avoids per-line flushes.

## Complexity

Let `N` be the run count, `P` be `patientCount`, `R` be `roomCount`, and `B` be `bedCount`.

| Phase | Time | Space |
|---|---|---|
| Input read and scan | One pass over input bytes | Input byte length |
| Pass 1 (operating rooms) | `N * P * R` comparisons | Fixed arrays of `maxRooms + 1` and `maxPatients` |
| Pass 2 (sort and recovery beds) | `N * (P^2 / 2 + P * B)` steps | Fixed array of `maxBeds + 1` |
| Table formatting and output | One pass over output bytes, flushed per 128 KiB | 128 KiB `outputBuffer` |

Fixed global arrays reuse under 8 KB of working state across every simulation run.

The asymptotic time and space bounds across `N` runs:

| Measure | Big O |
|---|---|
| Time | `O(N * (P^2 + P * (R + B)))` plus input and output bytes |
| Space | `O(R + B + P)` working state plus input buffer and 128 KiB output block |

Minute-by-minute simulation takes `O(N * T * (R + B))` steps (`T <= 1440`), while two-pass scheduling scales with `P`.
