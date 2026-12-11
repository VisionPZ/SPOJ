# CODCHESS - Chess (SPOJ)

<https://www.spoj.com/problems/CODCHESS/>

## Problem

Players A and B alternately put knights on an n x n board so that no two knights attack each other; a player unable to move loses. A starts and both play optimally. For each of T boards print 0 when A wins and 1 when B wins.

| item | bound |
|---|---|
| boards T | up to 10^4 |
| board size n | up to 10^5 |
| judge limit | 1 s, 1536 MB |

Sample:

```
2
2
1
```

Output:

```
1
0
```

## Idea

A knight always attacks a square of the opposite colour, so the board is split into two independent colour classes and the game is a placement game on a bipartite graph. Pair every square with its 180-degree rotation: the rotation preserves attacks. When n is even, no square is its own image, so the second player answers each move with its rotated square and always has a reply. When n is odd, the centre is fixed: A takes it first and then mirrors, so A always has the reply. The winner depends only on the parity of n.

## Why It Works

1. The 180-degree rotation maps the board onto itself and preserves knight attacks.
2. If a position is symmetric and a move is legal, its rotated move is legal too: an attacker of the rotated square would rotate back to an attacker of the played square.
3. For even n every square has a distinct partner, so B mirrors and wins.
4. For odd n the centre is the only fixed square; A plays it and afterwards mirrors, so A wins.

| term | meaning |
|---|---|
| n even | B wins, output 1 |
| n odd | A wins, output 0 |

## Code

```cpp
        int n = 0;
        if (std::scanf("%d", &n) != 1) {
            break;
        }
```

```cpp
        std::printf("%d\n", (n % 2 == 1) ? 0 : 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one board | O(1) | O(1) |
| all boards | O(T) | O(1) |
