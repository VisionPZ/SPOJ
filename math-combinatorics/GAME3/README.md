# GAME3 - Yet Another Fancy Game (SPOJ)

<https://www.spoj.com/problems/GAME3/>

## Problem

Ivica and Marica start with M = 1. A move replaces M by M + 1 or 2M, never above N, and the girl who makes M = N loses. Ivica moves first; decide the winner for each N.

| item | bound |
|---|---|
| games T | up to 5 |
| N | 2 to 10^15 |

| judge limit | value |
|---|---|
| time | 1 s |
| source | 50000 B |

Sample:

```
4
2
3
4
5
```

Output:

```
Marica
Ivica
Marica
Marica
```

## Idea

Reaching N is a losing move, so the game is ordinary normal play on positions 1 to N-1 with moves +1 and *2: N-1 has no move and the player unable to move loses. Let L(N) be the losing positions.

For even N the positions alternate, so L(N) is exactly the odd numbers and 1 loses. For odd N the whole upper band is forced +1 moves, with the even positions losing. Every position in the middle band can double into that losing band, and below it the recurrence is identical to the game with target ceil(N/4). So 1 is losing for N exactly when 1 is losing for ceil(N/4), and the reduction repeats until N is 5 or less: N = 3 is the only remaining winning value.

## Why It Works

1. Moving to N loses, so N is removed from the board: play on 1..N-1 and the player with no move at N-1 loses.
2. If N is even, N-1 is losing and each step down flips the outcome, so odd positions are losing; hence 1 is losing.
3. If N is odd, positions M >= ceil(N/2) only have the +1 move, so their even values are losing.
4. For K+1 <= M < ceil(N/2), the double move 2M lands in that losing even band, so M is winning.
5. For M <= K with K = (N-1)/4, 2M is either in the winning band or below it, which is exactly the recurrence of the target K+1; by induction L(N) and L(K+1) agree on 1..K.
6. Therefore 1 is losing exactly when repeated N = ceil(N/4) = (N+3)/4 reduction ends at 5 instead of 3.

## Code

```cpp
    while (target > 5 && target % 2 == 1) target = (target + 3) / 4;
```

Each pass divides N by about 4, so at most about 25 passes for 10^15.

```cpp
    std::printf("%s\n", target == 3 ? "Ivica" : "Marica");
```

After the reduction only N = 3 is a first-player win; every even value and N = 5 are losses.

## Complexity

| phase | time | space |
|---|---|---|
| one game | O(log N) | O(1) |
| all games | O(T log N) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in N |
| space | O(1) |
