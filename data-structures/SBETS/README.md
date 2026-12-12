# SBETS - World Cup (SPOJ)

<https://www.spoj.com/problems/SBETS/>

## Problem

Sixteen matches of a World Cup knockout stage are given in random order. Each line holds two three-letter team names and their goals; the winner of a match is the team with more goals. The champion is the team that wins the final.

| item | bound |
|---|---|
| test cases c | 1 to 100 |
| matches per case | 16 |
| goals | 0 to 10, never equal |

Sample:

```
1
ITA URU 2 0
ITA IRE 1 0
ITA ARG 3 4
YUG ARG 2 3
GER CZE 1 0
ENG GER 3 4
ITA ENG 2 1
CAM COL 2 1
ENG CAM 3 2
ENG BEL 1 0
GER ARG 1 0
CZE CRC 4 1
NET GER 1 2
BRZ ARG 0 1
SPA YUG 1 2
ROM IRE 4 5
```

Output:

```
GER
```

## Idea

Count the matches each team has won. The champion wins the round of 16, the quarter-final, the semi-final and the final, so it has exactly four wins. No other team reaches four: the runner-up and the third-placed team stop at three, because each of them loses one match.

Scan the 16 matches, tally wins per team, and print the team whose tally is four.

## Why It Works

1. Sixteen teams play a single-elimination bracket of 15 matches plus the third-place match, so every test case holds exactly 16 lines.
2. The champion plays four matches and wins all of them.
3. Every other team loses at least once: the runner-up loses the final, the third-placed team loses its semi-final, the fourth-placed team loses the semi-final and the third-place match.
4. Hence the team with four wins is unique and is exactly the champion.

| term | meaning |
|---|---|
| `wins[team]` | matches won by a team |
| `teamCount` | distinct teams seen so far |

## Code

```cpp
      std::string winner = firstGoals > secondGoals ? first : second;
```

```cpp
      if (wins[team] == 4) std::printf("%s\n", teams[team].c_str());
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(16 * 16) | O(16) |

| measure | Big O |
|---|---|
| time | O(c) with a constant 256 comparisons per case |
| space | O(1) |
