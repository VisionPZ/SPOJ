# CROBOTS — Crashing Robots (SPOJ)

<https://www.spoj.com/problems/CROBOTS/>

## Problem

A rectangular warehouse holds robots on a grid of integer cells. Each robot has a start cell and a facing direction, and each instruction tells one robot to turn left, turn right, or move forward a number of meters. Report the first crash: a robot leaving the warehouse, or a moving robot entering a cell occupied by another robot. If nothing crashes, report `OK`.

Input starts with the test case count K. Each case gives the warehouse size A by B, the robot and instruction counts, one line per robot, and one line per instruction (`robot action repeat`). Output is one line per case.

| Item | Bound |
|---|---|
| Warehouse A, B | 1 to 100 |
| Robots N, instructions M | 1 to 100 |
| Repeat count | 1 to 100 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
4
5 4
2 2
1 1 E
5 4 W
1 F 7
2 F 7
5 4
2 4
1 1 E
5 4 W
1 F 3
2 F 1
1 L 1
1 F 3
5 4
2 2
1 1 E
5 4 W
1 L 96
1 F 2
5 4
2 3
1 1 E
5 4 W
1 F 4
1 L 1
1 F 20
```

The sample output:

```
Robot 1 crashes into the wall
Robot 1 crashes into robot 2
OK
Robot 1 crashes into robot 2
```

Only the first crash of a case is printed.

## Idea

The warehouse is a chessboard, and each robot is a piece that follows orders blindly. Nothing here needs cleverness: the program keeps every robot's cell and direction, keeps a grid marking occupied cells, and replays the instructions in order.

One move forward changes the cell by one step in the facing direction. Before entering, the program checks the walls and the occupancy grid. A turn only changes the direction, and four turns return to the start, so a repeat count reduces modulo 4.

Each instruction step costs `O(1)`, and a case costs `O(N + M * repeat)`, at most a few thousand steps. Simulating every step exactly is the only faithful option, because any two robots can meet.

The takeaway: keep the board state exact and stop at the first collision.

## Why It Works

1. A robot's state is its cell and direction, and every instruction changes only that state.
2. A forward step is `(x + dx, y + dy)` for the direction vector, so the new cell is known before moving.
3. The crash conditions are exactly the statement's: `x = 0`, `x = A + 1`, `y = 0` or `y = B + 1` for a wall, and a non-empty occupancy entry for a robot.
4. The occupancy grid holds at most one robot per cell, because every move updates it when the robot leaves and enters.
5. Turns compose, and four turns are the identity, so `repeat mod 4` turns equal `repeat` turns.
6. Instructions after the first crash change nothing, and the first crash is the one reported.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `robotX`, `robotY` | the robot's current cell |
| `robotDirection` | 0 N, 1 E, 2 S, 3 W |
| `deltaX`, `deltaY` | one step for each direction |
| `occupancy[cell]` | the robot on that cell, or 0 |
| `crashReport` | the first crash message, or empty |

The table names the state the simulation carries.

A script trace of the second sample case follows:

```
start robots: {1: (1, 1, 'E'), 2: (5, 4, 'W')}
robot 1 F -> (2,1)
robot 1 F -> (3,1)
robot 1 F -> (4,1)
robot 2 F -> (4,4)
robot 1 L 1 -> facing N
robot 1 F -> (4,2)
robot 1 F -> (4,3)
robot 1 F -> (4,4) crashes into robot 2
```

The last step enters the cell of robot 2, so the case reports the crash.

## Code

**Scanning.** Two scanners read integers and single letters from one buffer.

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

```nim
proc nextLetter(): char =
  while scanPos < inputData.len and inputData[scanPos] notin {'A'..'Z', 'a'..'z'}:
    inc scanPos
  result = inputData[scanPos]
  inc scanPos
```

The integer scanner skips every non-digit, so any whitespace separates numbers. The letter scanner skips everything that is not a letter. Both cost one pass over the bytes they read.

**Robot setup.** Positions are stored per robot and mirrored into an occupancy grid.

```nim
  for robot in 1..robotCount:
    robotX[robot] = nextInt()
    robotY[robot] = nextInt()
    let directionLetter = nextLetter()
    if directionLetter == 'N':
      robotDirection[robot] = 0
    elif directionLetter == 'E':
      robotDirection[robot] = 1
    elif directionLetter == 'S':
      robotDirection[robot] = 2
    else:
      robotDirection[robot] = 3
    occupancy[robotY[robot] * strideWidth + robotX[robot]] = robot
```

The grid uses `strideWidth = A + 2` so a cell index is one multiplication. The statement guarantees distinct start cells.

**Forward move.** Each meter is checked before it is taken.

```nim
      for _ in 0..<repeatCount:
        let newX = robotX[robot] + deltaX[robotDirection[robot]]
        let newY = robotY[robot] + deltaY[robotDirection[robot]]
        if newX < 1 or newX > warehouseWidth or newY < 1 or newY > warehouseHeight:
          crashReport = "Robot " & $robot & " crashes into the wall"
          break
        let otherRobot = occupancy[newY * strideWidth + newX]
        if otherRobot != 0:
          crashReport = "Robot " & $robot & " crashes into robot " & $otherRobot
          break
        occupancy[robotY[robot] * strideWidth + robotX[robot]] = 0
        robotX[robot] = newX
        robotY[robot] = newY
        occupancy[newY * strideWidth + newX] = robot
```

The wall test runs before the occupancy test, so leaving the warehouse can never index outside the grid. A crash breaks the repeat loop, and later instructions are skipped because `crashReport` is no longer empty.

**Output.** One line per case, with `OK` when nothing crashed.

```nim
  if crashReport.len == 0:
    crashReport = "OK"
  outputBuffer.add crashReport
  outputBuffer.add '\n'
stdout.write outputBuffer
```

The whole output is small, so one buffer and one write are enough.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Scan input | `O(input bytes)` | `O(input bytes)` |
| Setup one case | `O(N + A * B)` | `O(A * B + N)` |
| Replay instructions | `O(M * repeat)` | `O(1)` |
| Output | `O(output bytes)` | `O(output bytes)` |

The table shows the grid cost and the simulation cost separately.

| Measure | Big O |
|---|---|
| Time | `O(total input + K * A * B + total steps)` |
| Space | `O(largest grid + robots)` |

Every step is inspected once, and no shortcut can skip a potential collision.
