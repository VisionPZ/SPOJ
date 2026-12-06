# BEANGAME — Help MR BEAN (SPOJ)

<https://www.spoj.com/problems/BEANGAME/>

## Problem

A runner stands on one of three tracks with a starting energy. Each level charges a hurdle on the track he chooses; changing track between consecutive levels earns the single drink between his current track and the adjacent track in the direction of movement. If his energy ever becomes negative, the game ends immediately. Find moves that finish with the most energy, or report `GAME OVER!`.

The input holds one game. The first line gives the start track, the start energy, and the number of levels. The next three lines give the hurdle on each track at every level. The last two lines give the drinks between tracks 1 and 2 and between tracks 2 and 3 at every gap between consecutive levels.

Output `DONE IT!` and then the moves, or `GAME OVER!`. Moves use `L` and `R` for one track, `LL` and `RR` for two tracks, and `U` for staying. A dash separates the move groups of consecutive levels.

| item | bound |
|---|---|
| levels | one game per input |
| tracks | 3 |
| values | 32-bit integers |
| judge limit | 1000 ms, 1536 MB |

Sample input and output:

```
1 6 5
3 2 9 16 3
4 0 7 26 1
1 7 3 30 9
8 19 8 3
10 3 6 4
```

```
DONE IT!
RR-LL-RR-LL-R
```

Each move group moves the runner before the hurdle of the next level.

## Idea

Keep only the best energy for each track after every hurdle, like a runner who remembers only his best time in each lane.

This is dynamic programming over levels and three tracks. From a track, the runner can stay or move to any of the other two tracks, so each level considers all 9 pairs of source and target tracks. When changing track after level 1, the runner takes only the drink between the starting track and the adjacent track in the direction of movement, pays the target hurdle, and keeps the largest non-negative energy on each target track. Storing the previous track for every kept state lets the winning path be reconstructed backwards in linear time.

The program finishes in linear time and recovers one optimal path.

## Why It Works

1. Energy after a level depends only on the track and energy before that level.
2. Two states on the same track with different energy face identical future drinks and hurdles, so only the larger energy can be optimal.
3. Moving right from track 1 (`R` or `RR`) collects `leftDrink`, moving left from track 3 (`L` or `LL`) collects `rightDrink`, and moving from track 2 collects `leftDrink` (going left) or `rightDrink` (going right).
4. The first level has no preceding drink gap, because drinks lie between consecutive levels.
5. Zero energy is still alive; only strictly negative energy ends the game.
6. A parent entry for every kept state reconstructs the optimal move sequence backwards after the last level.

| term | meaning |
|---|---|
| `bestEnergy` | largest non-negative energy after the hurdle at the current level for each track |
| `hurdles` | energy paid on a track at a level |
| `leftDrink` | drink between tracks 1 and 2 at a gap |
| `rightDrink` | drink between tracks 2 and 3 at a gap |
| `parentTrack` | track occupied before each kept state |
| `parentMovedRight` | direction used to reach each kept state |

The sample path gives this energy trace:

| step | action | energy |
|---|---|---|
| start | track 1 | 6 |
| gap 0 | `RR`, then hurdle 1 | 5 |
| gap 1 | `LL` with drink 10, then hurdle 2 | 13 |
| gap 2 | `RR` with drink 19, then hurdle 3 | 29 |
| gap 3 | `LL` with drink 6, then hurdle 16 | 19 |
| gap 4 | `R` with drink 3, then hurdle 1 | 21 |

No other path ends above 21, so `RR-LL-RR-LL-R` is the printed answer.

## Code

**Input buffer and integer scanner.** The whole input is read once; the scanner walks it by index and supports signed integers.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

One read loop loads every line into `inputData`, and scanning never allocates a token string.

```nim
proc nextInt(): int64 =
  while scanPos < inputData.len and not ((inputData[scanPos] >= '0' and inputData[scanPos] <= '9') or inputData[scanPos] == '-'):
    scanPos += 1
  var sign = 1'i64
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1'i64
    scanPos += 1
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  return sign * value
```

Values are stored in 64-bit integers so intermediate energies never overflow or collide with the sentinel.

```nim
  for sourceTrack in 0 .. trackCount - 1:
    if bestEnergy[sourceTrack] < 0:
      continue
    for targetTrack in 0 .. trackCount - 1:
      var energy = bestEnergy[sourceTrack]
      let movedRight = targetTrack > sourceTrack
      if gapIndex > 0 and sourceTrack != targetTrack:
        let boundary = if movedRight: sourceTrack else: sourceTrack - 1
        if boundary == 0:
          energy += leftDrink[gapIndex - 1]
        else:
          energy += rightDrink[gapIndex - 1]
        if energy < 0:
          continue
      energy -= hurdles[targetTrack][gapIndex]
      if energy < 0:
        continue
```

The two loops cover all 9 track pairs, add the single adjacent drink in the direction of movement when changing tracks after level 1, and reject only strictly negative energies.

```nim
  appendOutput("DONE IT!\n")
  appendOutput(moveGroups[0])
  for gapIndex in 1 .. levelCount - 1:
    appendOutput("-")
    appendOutput(moveGroups[gapIndex])
  appendOutput("\n")
```

The path is written after all groups are rebuilt backwards in one buffered pass.

## Complexity

Reading and scanning cost O(input size). Each level processes 9 track pairs in constant time, so the dynamic program and path reconstruction both cost O(levels).

| phase | time | space |
|---|---|---|
| scan input | O(input size) | O(input size) |
| dynamic program | O(9 × levels) | O(levels) for parents |
| path output | O(levels) | O(levels) |

The total is O(input size + levels) time and O(input size + levels) space.
