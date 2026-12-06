# SUBST1 — New Distinct Substrings (SPOJ)

<https://www.spoj.com/problems/SUBST1>

## Problem

For each given string, count how many different contiguous substrings it has. Two substrings count once when they match character for character, wherever they occur.

Input: the number of cases T, then T strings, one per line.

Output: one line per case with the count.

| Quantity | Bound |
|---|---|
| Cases T | at most 20 |
| String length | at most 50000 |
| Characters | any byte that is not whitespace; the statement fixes no alphabet |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
2
CCCCC
ABABA
```

Sample output:

```text
5
9
```

The sample uses uppercase, but the statement restricts neither the case nor the alphabet. The program therefore treats every byte that is not whitespace as a symbol.

## Idea

Picture a trie of every substring, then merge the branches that always continue the same way. The merged trie is a suffix automaton (SAM), and one left-to-right pass builds it. Each state stores the longest substring that ends at it (`longestLength`) and a suffix link to the state of its longest proper suffix (`suffixLink`). A state contributes `longestLength[state] - longestLength[suffixLink[state]]` new substrings. The answer is the sum over all states.

The alphabet is relabeled to `0` through `σ - 1` before each build, so a row has one slot per symbol that occurs. The cost is O(n · σ) time per case for a string of n symbols over an alphabet of σ symbols. Listing every substring and hashing it costs O(n²), which is 1.25 billion entries at n = 50000.

## Why It Works

1. Every substring is a path from the root of the automaton, so distinct paths are distinct substrings.
2. States with the same set of end positions merge. A state covers exactly the lengths from one more than `longestLength[suffixLink[state]]` through `longestLength[state]`.
3. Those length ranges are disjoint and cover every distinct substring once. Summing their sizes therefore counts each substring exactly once.
4. Relabeling bytes to `0` through `σ - 1` keeps equal symbols equal and different symbols different, so the count does not change.
5. The upper bound `n(n + 1) / 2` is 1,250,025,000 at n = 50000. The product needs 64 bits, and so does the running total.

The table walks the five non-root states built for `ABABA`.

| State | `longestLength` | `suffixLink` | Link length | New substrings |
|---|---|---|---|---|
| 1 | 1 | 0 | 0 | 1 |
| 2 | 2 | 0 | 0 | 2 |
| 3 | 3 | 1 | 1 | 2 |
| 4 | 4 | 2 | 2 | 2 |
| 5 | 5 | 3 | 3 | 2 |
| total | | | | 9 |

The sum 1 + 2 + 2 + 2 + 2 equals the sample output 9. For `CCCCC` every state links to the state before it, so each state adds 1 and the total is 5.

## Code

**Headers and read block.** `<cstdio>` supplies the bulk read and write, `<vector>` the growable buffers.

```cpp
#include <cstdio>
#include <cstring>
#include <vector>

using namespace std;

static const int inputChunkBytes = 1 << 20;
```

**Automaton storage.** One row of `alphabetSize` slots per state, and at most `2 * textLength + 2` states for a case.

```cpp
struct SuffixAutomaton {
  vector<int> longestLength;
  vector<int> suffixLink;
  vector<int> transitions;
  int alphabetSize;
  int stateCount;
  int lastState;

  void prepare(int textLength, int sigma) {
    int maxStates = 2 * textLength + 2;
    if ((int)longestLength.size() < maxStates) {
      longestLength.resize(maxStates);
      suffixLink.resize(maxStates);
    }
    size_t transitionSlots = (size_t)maxStates * sigma;
    if (transitions.size() < transitionSlots) transitions.resize(transitionSlots);
  }
```

**Start of a case.** The root state represents the empty string and starts with no transitions.

```cpp
  void start(int sigma) {
    alphabetSize = sigma;
    stateCount = 1;
    lastState = 0;
    longestLength[0] = 0;
    suffixLink[0] = -1;
    memset(&transitions[0], 0, sizeof(int) * sigma);
  }
```

**One character.** The first loop adds the new transition while walking suffix links. The clone branch repairs a length gap, then redirects the transitions that pointed at the old state.

```cpp
  void extend(int symbol) {
    int current = stateCount++;
    longestLength[current] = longestLength[lastState] + 1;
    memset(&transitions[(size_t)current * alphabetSize], 0, sizeof(int) * alphabetSize);
    int p = lastState;
    while (p != -1 && !transitions[(size_t)p * alphabetSize + symbol]) {
      transitions[(size_t)p * alphabetSize + symbol] = current;
      p = suffixLink[p];
    }
    if (p == -1) {
      suffixLink[current] = 0;
    } else {
      int q = transitions[(size_t)p * alphabetSize + symbol];
      if (longestLength[p] + 1 == longestLength[q]) {
        suffixLink[current] = q;
      } else {
        int clone = stateCount++;
        longestLength[clone] = longestLength[p] + 1;
        memcpy(&transitions[(size_t)clone * alphabetSize],
               &transitions[(size_t)q * alphabetSize],
               sizeof(int) * alphabetSize);
        suffixLink[clone] = suffixLink[q];
        while (p != -1 && transitions[(size_t)p * alphabetSize + symbol] == q) {
          transitions[(size_t)p * alphabetSize + symbol] = clone;
          p = suffixLink[p];
        }
        suffixLink[q] = suffixLink[current] = clone;
      }
    }
    lastState = current;
  }
```

**Answer.** Each non-root state adds the size of its length range.

```cpp
  long long countDistinct() {
    long long total = 0;
    for (int state = 1; state < stateCount; ++state) {
      total += longestLength[state] - longestLength[suffixLink[state]];
    }
    return total;
  }
```

**Whole input.** Read stdin in one growable buffer, then take whitespace-separated tokens.

```cpp
  size_t capacity = inputChunkBytes;
  inputBuffer.resize(capacity);
  size_t inputSize = 0;
  for (;;) {
    if (inputSize == capacity) {
      capacity *= 2;
      inputBuffer.resize(capacity);
    }
    size_t got = fread(&inputBuffer[inputSize], 1, capacity - inputSize, stdin);
    if (got == 0) break;
    inputSize += got;
  }
```

**Relabel and build.** The first pass maps each byte to a dense symbol and counts the alphabet. The second pass builds the automaton over those symbols.

```cpp
    memset(symbolOfByte, -1, sizeof(symbolOfByte));
    symbols.resize(textLength);
    int sigma = 0;
    for (int i = 0; i < textLength; ++i) {
      unsigned char byte = (unsigned char)inputBuffer[tokenStart + i];
      if (symbolOfByte[byte] < 0) symbolOfByte[byte] = sigma++;
      symbols[i] = symbolOfByte[byte];
    }
    automaton.prepare(textLength, sigma);
    automaton.start(sigma);
    const int* text = &symbols[0];
    for (int i = 0; i < textLength; ++i) automaton.extend(text[i]);
    appendNumber(output, automaton.countDistinct());
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read all input | O(total bytes) | O(total bytes) |
| Relabel one string | O(n) | O(n) |
| Build one automaton | O(n · σ) | O(2n · σ) |
| Sum contributions | O(n) | O(1) |
| All cases | O(N · σ) | O(n_max · σ) |

Here N is the total number of characters and n_max is the longest string. The table stores two rows per input character, with one integer per alphabet symbol. A 50000-character string over 26 letters needs about 10 MB, which fits the 1536 MB limit with room to spare. The naive method stores every substring, so it costs O(n²) time and memory per case. At n = 50000 that is 2.5 GB. The automaton keeps the work linear in the string length times the alphabet size.
