# EDDIST — Edit Distance (SPOJ)

<https://www.spoj.com/problems/EDDIST/>

## Problem

Given a budget K and a word S, find the alphabetically first word T whose edit distance from S is at most K. The allowed edits are insert one letter, change one letter, and delete one letter. A word comes after its proper prefix, so the empty word is the smallest of all.

Input holds several lines of `K S`, ending with `-1 *`. Output is one word per case.

| Item | Bound |
|---|---|
| Budget K | 0 to 1000 |
| Word length | 1 to 1200 |
| Letters | lowercase a to z |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
4 abcadef
1000 zero
0 zero
-1 *
```

The sample output:

```
aaaaaadef

zero
```

The second answer is the empty word, printed as an empty line.

## Idea

Imagine editing S into T with a row of counters, one per prefix of S. Counter i holds the distance between `S[0..i)` and the part of T built so far. When T grows by one letter, the row updates in one left-to-right sweep, and the smallest counter is the best distance still reachable by some ending.

The aha moment: the smallest counter never decreases, and appending the rest of S reaches exactly that value. So a completion within K exists exactly when the row minimum is at most K. The program then builds T greedily: it stops the moment the last counter is at most K, because a prefix is alphabetically first, and otherwise it appends the smallest letter that keeps the row minimum at most K.

Each step costs `O(|S|)`, and at most `|S| + K` steps are needed, so a case costs `O(|S| * (|S| + K))`. Trying every possible T costs 26^|T|, which is hopeless even for short words.

The takeaway: a greedy letter choice is exact when a one-number test says whether any completion still fits the budget.

## Why It Works

1. The row `d[i]` is the edit distance between `S[0..i)` and the built prefix of T, with `d[0]` equal to the prefix length.
2. Appending a letter updates the row with the classic recurrence `d'[i] = min(d[i] + 1, d'[i-1] + 1, d[i-1] + (S[i-1] != letter))`.
3. The row minimum never decreases, because every term of the recurrence is at least the old minimum.
4. Appending `S[i..]` for the position i that holds the minimum ends with distance exactly `d[i]`, so the minimum is the best distance any completion can reach.
5. Therefore a completion within K exists exactly when the row minimum is at most K.
6. A word is alphabetically after its proper prefix, so stopping as soon as `d[|S|] <= K` is always the smallest choice.
7. Otherwise the smallest letter that keeps the minimum at most K leads to the smallest answer, because all larger letters start with a larger character.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `distance` | row of edit distances for prefixes of S |
| `nextDistance` | the row after appending one letter |
| `rowMinimum` | smallest entry of the new row, the reachable best |
| `budget` | K, the allowed distance |
| answer | the letters appended until `distance[|S|] <= budget` |

The table names the quantities in the greedy step.

A script trace for the first sample case follows:

```
S=abcadef K=4
start row [0, 1, 2, 3, 4, 5, 6, 7] min 0 d[n]=7
append 'a': row [1, 0, 1, 2, 3, 4, 5, 6] min 0 d[n]=6
append 'a': row [2, 1, 1, 2, 2, 3, 4, 5] min 1 d[n]=5
append 'a': row [3, 2, 2, 2, 2, 3, 4, 5] min 2 d[n]=5
append 'a': row [4, 3, 3, 3, 2, 3, 4, 5] min 2 d[n]=5
append 'a': row [5, 4, 4, 4, 3, 3, 4, 5] min 3 d[n]=5
append 'a': row [6, 5, 5, 5, 4, 4, 4, 5] min 4 d[n]=5
append 'd': row [7, 6, 6, 6, 5, 4, 5, 5] min 4 d[n]=5
append 'e': row [8, 7, 7, 7, 6, 5, 4, 5] min 4 d[n]=5
append 'f': row [9, 8, 8, 8, 7, 6, 5, 4] min 4 d[n]=4
answer aaaaaadef
```

The last row reaches 4, so the answer is `aaaaaadef`.

## Code

**Word scan.** Only lowercase letters belong to S.

```nim
proc nextWord(): string =
  while scanPos < inputData.len and inputData[scanPos] notin {'a'..'z'}:
    inc scanPos
  result = ""
  while scanPos < inputData.len and inputData[scanPos] in {'a'..'z'}:
    result.add inputData[scanPos]
    inc scanPos
```

The scan costs one pass over the word. The `-1` terminator is read as an integer, so the `*` after it is never parsed.

**Row update and greedy choice.** Each candidate letter costs one sweep.

```nim
  while distance[wordLength] > budget:
    for letter in 'a'..'z':
      nextDistance[0] = distance[0] + 1
      var rowMinimum = nextDistance[0]
      for index in 1..wordLength:
        var value = distance[index] + 1
        let insertion = nextDistance[index - 1] + 1
        if insertion < value:
          value = insertion
        let substitution = distance[index - 1] +
          (if word[index - 1] == letter: 0 else: 1)
        if substitution < value:
          value = substitution
        nextDistance[index] = value
        if value < rowMinimum:
          rowMinimum = value
      if rowMinimum <= budget:
        swap(distance, nextDistance)
        answer.add letter
        break
```

The inner loop is the edit recurrence, and `rowMinimum` tracks the feasibility test as it fills. The first feasible letter wins, which is why the answer is the smallest.

**Output.** One word per case, buffered.

```nim
  outputBuffer.add answer
  outputBuffer.add '\n'
  budget = nextInt()
stdout.write outputBuffer
```

The buffer holds at most a few thousand bytes, and one write flushes it.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Scan a case | `O(|S|)` | `O(|S|)` |
| One greedy step | `O(26 * |S|)` | `O(|S|)` |
| Whole case | `O(|S| * (|S| + K))` | `O(|S|)` |
| Output | `O(answer length)` | `O(answer length)` |

The table separates one step from the number of steps.

| Measure | Big O |
|---|---|
| Time | `O(sum over cases of |S| * (|S| + K))` |
| Space | `O(longest word)` |

Enumerating candidate words is `O(26^|T|)`, which is why the row test matters.
