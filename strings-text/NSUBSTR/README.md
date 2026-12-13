# NSUBSTR — Substring (SPOJ)

<https://www.spoj.com/problems/NSUBSTR>

## Problem

For every length x from 1 to |S|, output F(x): the maximum number of occurrences in S of any substring of length x. The input is a single string S of at most 250000 lowercase Latin letters. The output is |S| lines, the i-th line holding F(i).

| Quantity | Bound |
|---|---|
| String length | at most 250000 |
| Alphabet | lowercase Latin letters |
| Time limit | 0.100 s - 1 s |
| Memory limit | 1536 MB |
| Source limit | 44444 B |

Sample input:

```text
ababa
```

Sample output:

```text
3
2
2
1
1
```

The sample's F(3) is 2 because `aba` occurs twice.

## Idea

A suffix automaton compresses every substring of S into states that share one set of end positions. Each state owns a range of lengths, from one more than its suffix link's longest length up to its own longest length, and every substring in that range occurs exactly as many times as the state has end positions. Mark the state created for each prefix with count 1, then push counts along suffix links in decreasing length order: a state's count is added to its link's count. Afterwards each state with count c and longest length L gives F(L) >= c, and a sweep from the longest length down to 1 fills every shorter length with the best value seen at a longer one, because F never increases with length.

## Why It Works

1. Every substring is a path from the root of the automaton, and the end-position set of a state is exactly the set of places its substrings end.
2. A state covers the lengths `longestLength[link] + 1` through `longestLength`, and all of them share the same end-position set, so they all occur the same number of times.
3. Counting sort by `longestLength` processes a state after all states that link to it, so one pass accumulates complete end-position counts.
4. `F(i) >= F(i + 1)`: a substring of length i + 1 has a prefix of length i occurring at least as often. Taking the maximum over states with `longestLength >= i` and sweeping downward is therefore exact.
5. Counts are at most 250000 and fit in `int`; the answer is printed from the same array, so no 64-bit arithmetic is needed.

## Code

**Storage.** Fixed arrays sized for the worst case: at most `2 * n + 2` states, 26 transitions per state, and one output line per length.

```cpp
static const int alphabetSize = 26;
static const int maxTextLength = 250000;
static const int maxStates = 2 * maxTextLength + 2;

static char text[maxTextLength + 5];
static int longestLength[maxStates];
static int suffixLink[maxStates];
static int occurrence[maxStates];
static int transitions[maxStates * alphabetSize];
static int order[maxStates];
static int bucket[maxTextLength + 2];
static int best[maxTextLength + 2];
static char output[(maxTextLength + 1) * 7];
```

**One character.** The first loop adds the new transition while walking suffix links. The clone branch repairs a length gap and redirects the transitions that pointed at the old state.

```cpp
  for (int position = 0; position < textLength; ++position) {
    int symbol = text[position] - 'a';
    int current = ++stateCount;
    longestLength[current] = longestLength[lastState] + 1;
    occurrence[current] = 1;
    int p = lastState;
    while (p != 0 && transitions[p * alphabetSize + symbol] == 0) {
      transitions[p * alphabetSize + symbol] = current;
      p = suffixLink[p];
    }
    if (p == 0) {
      suffixLink[current] = 1;
    } else {
      int q = transitions[p * alphabetSize + symbol];
      if (longestLength[p] + 1 == longestLength[q]) {
        suffixLink[current] = q;
      } else {
        int clone = ++stateCount;
        longestLength[clone] = longestLength[p] + 1;
        memcpy(&transitions[clone * alphabetSize],
               &transitions[q * alphabetSize],
               sizeof(int) * alphabetSize);
        suffixLink[clone] = suffixLink[q];
        while (p != 0 && transitions[p * alphabetSize + symbol] == q) {
          transitions[p * alphabetSize + symbol] = clone;
          p = suffixLink[p];
        }
        suffixLink[q] = clone;
        suffixLink[current] = clone;
      }
    }
    lastState = current;
  }
```

**Counts and answer.** Counting sort orders states by length, the reverse pass accumulates end positions, and the downward sweep spreads each length's best count to shorter lengths.

```cpp
  for (int state = 1; state <= stateCount; ++state) ++bucket[longestLength[state]];
  for (int length = 1; length <= textLength; ++length) bucket[length] += bucket[length - 1];
  for (int state = stateCount; state >= 1; --state) {
    order[bucket[longestLength[state]]] = state;
    --bucket[longestLength[state]];
  }
  for (int index = stateCount; index >= 1; --index) {
    int state = order[index];
    if (suffixLink[state] != 0) occurrence[suffixLink[state]] += occurrence[state];
  }
  for (int state = 1; state <= stateCount; ++state) {
    int length = longestLength[state];
    if (occurrence[state] > best[length]) best[length] = occurrence[state];
  }
  for (int length = textLength - 1; length >= 1; --length) {
    if (best[length + 1] > best[length]) best[length] = best[length + 1];
  }
```

**Output.** One buffer holds all |S| lines; each count is written digit by digit and then flushed once.

```cpp
  char* cursor = output;
  for (int length = 1; length <= textLength; ++length) {
    int value = best[length];
    char digits[8];
    int digitCount = 0;
    while (value > 0) {
      digits[digitCount++] = (char)('0' + value % 10);
      value /= 10;
    }
    while (digitCount > 0) *cursor++ = digits[--digitCount];
    *cursor++ = '\n';
  }
  if (cursor != output) fwrite(output, 1, (size_t)(cursor - output), stdout);
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Build the automaton | O(n) amortized | O(n · 26) |
| Counting sort | O(n) | O(n) |
| Accumulate and sweep | O(n) | O(n) |
| Format output | O(n log n) digits | O(n) |

For n = |S|: the automaton has at most 2n + 2 states, each with 26 transitions, so the table is about 52 MB at n = 250000, well inside the 1536 MB limit. The 0.1 s lower time limit rules out an O(n log n) suffix-array solution, and the linear automaton passes it with margin.
