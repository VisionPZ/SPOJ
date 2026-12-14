# BOWLING1 - Bowling (SPOJ)

<https://www.spoj.com/problems/BOWLING1/>

## Problem

Ten frames decide one bowling score. A strike scores ten plus the next two deliveries, a spare ten plus the next delivery, and an open frame the pins knocked down. The tenth frame gets bonus deliveries after a strike or a spare, up to three balls.

Input starts with the number of games t. Each game is one line of integers 0 to 10: the pins knocked down after each delivery. Every game is correct. Print the total score of each game.

| item | bound |
|---|---|
| games t | 1 to 1000 |
| pins per delivery | 0 to 10 |
| deliveries per game | 11 to 21 |
| max score | 300 |
| judge limit | 1000 ms, 1536 MB, 50000 B source |

Sample input:

```
3
10 10 10 10 10 10 10 10 10 10 10 10
3 5 1 5 7 1 10 1 6 10 6 2 1 2 0 5 8 1
9 1 5 0 3 0 8 1 6 4 7 2 7 1 6 3 10 4 4
```

Sample output:

```
300
89
101
```

## Idea

Read one game delivery by delivery, following the frame rules, into a 21-slot array. Then walk the first nine frames over that array, adding the two look-ahead rolls after a strike and the one look-ahead roll after a spare. The tenth frame is the sum of whatever remains.

## Why It Works

1. Frames one to nine take one delivery after a strike and two otherwise, so the reader stops at exactly the right token.
2. The tenth frame takes two deliveries, plus two bonus balls after a strike or one after a spare.
3. A strike at position i scores `rolls[i] + rolls[i+1] + rolls[i+2]`, exactly the next two deliveries.
4. A spare at position i scores `rolls[i] + rolls[i+1] + rolls[i+2]`, the next delivery being the bonus.
5. After nine frames the pointer sits on the tenth frame, whose score is the plain sum of its two or three deliveries.

## Code

**Reading one game.** The final frame is the only one with bonus balls.

```cpp
            } else if (first == 10) {
                int bonus1, bonus2;
                ok = readInt(bonus1) && readInt(bonus2);
                if (ok) {
                    rolls[n++] = bonus1;
                    rolls[n++] = bonus2;
                }
            } else {
                int second;
                ok = readInt(second);
                if (!ok) break;
                rolls[n++] = second;
                if (first + second == 10) {
                    int bonus;
                    ok = readInt(bonus);
                    if (ok) rolls[n++] = bonus;
                }
            }
```

**Scoring.** The look-ahead is safe because a game always stores every bonus delivery.

```cpp
        for (int frame = 0; frame < 9; ++frame) {
            if (rolls[pos] == 10) {
                score += 10 + rolls[pos + 1] + rolls[pos + 2];
                pos += 1;
            } else if (rolls[pos] + rolls[pos + 1] == 10) {
                score += 10 + rolls[pos + 2];
                pos += 2;
            } else {
                score += rolls[pos] + rolls[pos + 1];
                pos += 2;
            }
        }
        while (pos < n) score += rolls[pos++];
```

## Complexity

At most 21 deliveries per game, so each game costs constant work.

| measure | Big O |
|---|---|
| time | O(t), one pass over the input |
| space | O(1), a 21-slot array |
