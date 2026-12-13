# PROSCORE - Problem Set Score (SPOJ)

<https://www.spoj.com/problems/PROSCORE/>

## Problem

A problem set is an N x P matrix where entry (i, j) is 1 when team i solved problem j. Three conditions are evaluated:

1. every problem is solved by at least one team;
2. every team solved at least one problem;
3. every team solved fewer than P problems.

The first condition is the most significant bit, the second the middle bit, the third the least significant bit, and the bits form a decimal score. For each test case print `Case K: score`.

| item | bound |
|---|---|
| teams N | 1 to 10 |
| problems P | 1 to 10 |
| matrix entries | 0 or 1 |

Sample:

```
1
2 3
1 1 1
0 0 0
```

Output:

```
Case 1: 4
```

## Idea

Count the ones in every row and every column while reading the matrix. A column count above zero means its problem was solved; a row count decides the other two conditions, since it is at least one and below P exactly when the team solved something but not everything. The score is then `4 * first + 2 * second + third`.

## Why It Works

1. The statement fixes the bit weights: first condition 4, second 2, third 1.
2. A column sum counts the teams that solved that problem, so it is positive exactly when the problem is solved at least once.
3. A row sum counts the problems solved by that team, so `sum >= 1` is condition two and `sum < P` is condition three.
4. The three conditions are independent, so their bits combine by addition into the decimal score.

## Code

```cpp
        if (state == 1) {
          solvedByTeam[team]++;
          solvedByProblem[problem]++;
        }
```

```cpp
    int score = 4 * everyProblemSolved + 2 * everyTeamSolvedOne + everyTeamBelowMax;
    std::printf("Case %d: %d\n", caseIndex, score);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N*P) | O(N+P) |
| whole input | O(sum of N*P) | O(N+P) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1), at most two arrays of ten counters |
