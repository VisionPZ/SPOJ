# BOGGLE - Boggle scoring (SPOJ)

<https://www.spoj.com/problems/BOGGLE/>

## Problem

Each player lists the words they found on the board. A word found by exactly one player scores for that player only: at most 4 letters give 1 point, 5 letters 2, 6 letters 3, 7 letters 5, longer words 11. Print the winning score.

| item | bound |
|---|---|
| players | at most 100 |
| words per player | at most 50 |
| word length | at most 50 |
| word characters | ASCII 33-126 |

Sample:

```
2
one two three
two three four
```

Output:

```
1
```

## Idea

A word is worth points only when exactly one player found it. Track for every distinct word how many distinct players own it and which player was the last owner; a second owner marks the word shared. After reading all players, add the length-based points of every singly-owned word to its owner's score and print the maximum score.

## Why It Works

1. Shared words award nothing to anybody, so ownership per word is enough; occurrences within one line must not count as separate players.
2. A per-player set removes repeated words from a single line before ownership is recorded.
3. Every word owned by one player is credited to exactly that player, so each player's total is the sum of their unique words.
4. The winner is the player with the largest total, and the length thresholds make each word's points an O(1) lookup.

## Code

```cpp
int points(std::size_t length) {
  if (length <= 4) return 1;
  if (length == 5) return 2;
  if (length == 6) return 3;
  if (length == 7) return 5;
  return 11;
}
```

```cpp
      WordOwner& owner = owners[word];
      if (owner.playerCount == 0) {
        owner.playerCount = 1;
        owner.lastPlayer = player;
      } else {
        owner.playerCount = 2;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| reading | O(total input characters) | O(distinct words) |
| scoring | O(distinct words) | O(players) |

| measure | Big O |
|---|---|
| time | expected O(total characters) with hashing |
| space | O(distinct words x word length) |
