# MSTRMND — Mastermind (SPOJ)

<https://www.spoj.com/problems/MSTRMND/>

## Problem

The judge holds a secret code of four elements, each one of six values, and repeats are allowed. The program outputs a guess of four numbers in 1..6 and reads four responses: `1` when the value is correct at that position, `0` when the value occurs in the code but at another position, and `-1` when the value is absent. Matching respects multiplicity, so a value can be `0` only while an unmatched copy remains in the code. The code must be found within ten guesses, and the output is flushed after every guess.

The limits from the statement:

| Item | Bound |
|---|---|
| Code length | 4 |
| Values | 1 through 6 |
| Guesses | at most 10 |
| Time limit | 1 s |
| Source limit | 50000 B |
| Memory limit | 1536 MB |

## Idea

The whole space is only 1296 codes, so the program enumerates it once and keeps the codes still consistent with every response. Each turn it plays the first remaining candidate. After the response it keeps a candidate only when two invariants hold: every position answered `1` matches exactly, and the number of `1`s and `0`s equals the score of the candidate against the guess. The score is computed Mastermind-style: exact matches first, then the shared color count `sum(min(count in guess, count in code))` minus the exact matches.

If the judge ever contradicts itself and the filter empties, the program relaxes to exact positions only, and finally to every code except the last guess, so it never stops playing.

## Why It Works

1. A response of `1` at a position is always an exact match, so that position can be fixed.
2. The total number of `0`s is the shared color count minus the exact matches, which does not depend on the order in which the judge assigns white answers to duplicate values.
3. The true code satisfies both invariants for every truthful response, so it is never filtered out.
4. Every wrong guess removes at least itself from the candidate list, so the list strictly shrinks on each miss.
5. An exhaustive simulation over all 1296 secrets takes at most 6 guesses, well inside the limit of 10.

## Code

The score and the consistency test, copied verbatim from `solution.cpp`:

```cpp
static int whiteCount(const Code &guess, const Code &candidate) {
  int shared = 0;
  for (int color = 1; color <= 6; color++) {
    int inGuess = 0;
    int inCandidate = 0;
    for (int i = 0; i < 4; i++) {
      if (guess.digit[i] == color) inGuess++;
      if (candidate.digit[i] == color) inCandidate++;
    }
    shared += inGuess < inCandidate ? inGuess : inCandidate;
  }
  return shared - exactCount(guess, candidate);
}
```

```cpp
static bool matchesCounts(const Code &guess, const int feedback[4],
                          const Code &candidate) {
  int exactFeedback = 0;
  int whiteFeedback = 0;
  for (int i = 0; i < 4; i++) {
    if (feedback[i] == 1) {
      exactFeedback++;
      if (candidate.digit[i] != guess.digit[i]) return false;
    } else if (feedback[i] == 0) {
      whiteFeedback++;
    }
  }
  if (exactCount(guess, candidate) != exactFeedback) return false;
  return whiteCount(guess, candidate) == whiteFeedback;
}
```

The turn loop, copied verbatim:

```cpp
    const Code guess = candidates.front();
    printf("%d %d %d %d\n", guess.digit[0], guess.digit[1], guess.digit[2],
           guess.digit[3]);
    fflush(stdout);
    int feedback[4];
    bool complete = true;
    for (int i = 0; i < 4; i++) {
      if (scanf("%d", &feedback[i]) != 1) {
        complete = false;
        break;
      }
    }
    if (!complete) break;
    if (feedback[0] == 1 && feedback[1] == 1 && feedback[2] == 1 &&
        feedback[3] == 1) {
      break;
    }
```

## Complexity

| Measure | Bound |
|---|---|
| Codes | 1296 |
| Score of one pair | O(4 · 6) |
| Filter of one turn | O(1296 · 4 · 6) |
| Turns | at most 10 |
| Time | O(1), a fixed small constant |
| Space | O(1296) codes |

The space is fixed because the code has four digits from six values, and the ten-turn cap bounds the work regardless of the secret.
