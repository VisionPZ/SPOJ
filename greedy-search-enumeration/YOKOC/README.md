# YOKOC — Cubic Eight-Puzzle (SPOJ)

<https://www.spoj.com/problems/YOKOC/>

## Problem

Eight identical cubes sit on a 3 × 3 board with one empty square. Each cube shows three colors on opposite face pairs, so its visible top is one of three colors. Rolling a cube into the empty square is one step. Given the initial empty square and a target pattern of top colors, print the fewest steps, or `-1` when 30 steps are not enough.

Input is a sequence of datasets ending with `0 0`. Each dataset starts with the empty square coordinates `x y`. Three lines of three characters follow: `W`, `R`, `B`, or `E` for the single empty target square. Output is one answer line per dataset.

| Item | Bound |
|---|---|
| Datasets per input | fewer than 16 |
| Board | 3 × 3, one empty square |
| Answer cap | 30 steps, otherwise `-1` |
| Judge limit | 1.026 s, 1536 MB, 50000 B source |

The 30-step answer cap drives the design: a 21 + 9 meet-in-the-middle split covers every path of length 30.

The sample case:

```
1 2
W W W
E W W
W W W
2 1
R B W
R W W
E W W
3 3
W B W
B R E
R B R
3 3
B W R
B W R
B E R
2 1
B B B
B R B
B R E
1 1
R R R
W W W
R R E
2 1
R R R
B W B
R R E
3 2
R R R
W E W
R R R
0 0
```

```
0
3
13
23
29
30
-1
-1
```

## Idea

The trick is to search from both ends at once and look for a shared square. Two people walking toward each other from opposite ends of a corridor meet sooner than one person walking the whole way.

The program runs a breadth-first search forward from the initial board to depth 21, keeping every reached board in a hash table. It runs a second breadth-first search backward from all target pattern states to depth 9. Any board in both sets gives a path, and the smallest sum of the two distances is the answer. A target pattern fixes only top colors, so each cube has two allowed orientations and the eight cubes give 256 backward starting states.

Each move costs O(1): it rewrites two 3-bit fields of a 27-bit board code. The forward search visits about 3.4 × 10^5 boards per empty-square position. The backward search visits about 1.4 × 10^5 boards per dataset. A one-sided search to depth 30 would visit 8.3 × 10^6 boards per dataset.

Splitting the 30-step budget into 21 and 9 keeps both frontiers small.

## Why It Works

1. Rolling a cube is reversible, so a path can be split at any middle board.
2. Every path of length at most 30 has a board after min(21, length) steps. The rest is at most 9 steps from a target state.
3. So the two searched sets intersect exactly when the answer is at most 30.
4. The smallest meeting distance is the shortest path.

The main terms:

| Term | Meaning |
|---|---|
| `stateMask` | low 27 bits: three bits per square |
| `packed` | board code plus the empty square index in the top bits |
| `cubeAdj` | new cube orientation after one roll |
| `forwardLookup` | distance from the initial board, or -1 |
| `backwardDepth` | steps allowed from the target side, at most 9 |

Each roll rewrites the two touched squares, so a board code is all a move needs.

A worked example from the second sample dataset, traced by a script:

```
empty starts at (2,1), target puts E at (1,3)
step 1: roll cube left -> E B W / W W W / W W W
step 2: roll cube up   -> R B W / E W W / W W W
step 3: roll cube up   -> R B W / R W W / E W W
answer 3
```

The trace matches the sample's second answer line.

## Code

**One roll: rewrite the two squares and carry the new empty index.**

```nim
        let orientation = (state shr (3 * neighbor)) and 7
        let newOrientation = cubeAdj[orientation][direction]
        let newState = (state and not (7 shl (3 * empty)) and
                        not (7 shl (3 * neighbor))) or
                       (newOrientation shl (3 * empty)) or
                       (6 shl (3 * neighbor))
```

The mask clears exactly the source and target fields. The new orientation comes from one table lookup, so a move is a fixed number of bit operations.

**Open-addressed lookup of a forward distance.**

```nim
proc forwardLookup(state: int32): int =
  var slot = (int(state) * hashMultiplier) and slotMask
  while forwardKeys[slot] != -1:
    if forwardKeys[slot] == state:
      return int(forwardDists[slot])
    slot = (slot + 1) and slotMask
  -1
```

The table has 2^20 slots for at most about 3.4 × 10^5 boards, so probe chains stay short. The `-1` key marks an empty slot.

**Meeting check: the smallest forward plus backward distance wins.**

```nim
      let forwardDist = forwardLookup(int32(state))
      if forwardDist >= 0:
        let candidate = forwardDist + depth
        if candidate < best:
          best = candidate
```

The backward search stops at `backwardDepth`, and also stops once the current depth cannot beat `best`.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Parse input | one pass over the input bytes | input bytes |
| Forward search | 4 × 3.4 × 10^5 boards per distinct empty square | 2^20 hash slots |
| Backward search | 4 × 1.4 × 10^5 boards per dataset | 2^27 bits |
| Output | one buffered write | answer lines |

The overall bounds:

| Measure | Big O |
|---|---|
| Time | O(datasets × states to depth 9) plus O(distinct starts × states to depth 21) |
| Space | O(2^20 hash slots + 2^27 bits) |

A one-sided search to depth 30 grows as the 30-step frontier, about 1.8 × 10^6 boards per layer. The meet-in-the-middle split turns that into a 21-step frontier plus a 9-step frontier.
