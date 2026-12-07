# RETO1 — Crazy Computer (SPOJ)

<https://www.spoj.com/problems/RETO1/>

## Problem

A screen shows words as they arrive. Each word appears at a whole second, and the timestamps rise strictly. When the gap from the previous word exceeds `C` seconds, the screen drops every older word and keeps the new one. Otherwise the new word joins the words already shown. After the last word, report how many words remain.

The input is a stream of cases. A case starts with the word count `N` and the delay `C`, then lists `N` timestamps. A word count of zero ends the stream. Some files put a single case count `T` at the front instead, and the program accepts both layouts. Print one answer line per case.

| item | bound |
|---|---|
| words `N` | `1 <= N <= 100000` |
| delay `C` | `1 <= C <= 10^9` |
| timestamps `t_i` | `1 <= t_i <= 10^9`, strictly increasing |
| judge languages | C, C++, C++14, Java, Python 3 (no Nim) |
| judge limit | 1000 ms, 1536 MB |

Sample input and output:

```
6 5
1 3 8 14 19 20
```

```
3
```

The largest case holds 100000 words, so one linear pass over the timestamps fits the 1000 ms limit.

## Idea

Think of a whiteboard that gets wiped when you pause too long: every new word either joins the board or replaces everything on it.

The program keeps two values for the current case: `remainingCount`, the words on screen, and `previousTime`, the second of the last word read. The first word starts the count at `1`. Each later word takes the gap `currentTime - previousTime`. A gap above `delay` sets `remainingCount` to `1`; any other gap adds one. After the last timestamp, `remainingCount` is the answer.

The reader loads every integer once, then tries two shapes of the same data. `parsePlain` reads repeated `N C times...` cases and stops at a zero word count. `parseLeadingCount` reads a declared case count and then that many cases. Both check the bounds and demand zeros only after the last case. When both shapes parse, the plain shape wins.

The cost is `O(N)` time per case and `O(1)` counters. A version that stores every visible word costs `O(N)` memory per case and gains nothing, so the pair of counters is enough.

## Why It Works

1. A word reacts only to the word before it, so the screen state is one number plus the last timestamp.
2. A gap above `delay` clears every older word, which leaves the new word alone and sets the count to `1`.
3. A gap at most `delay` keeps the current words and adds the new word, which raises the count by one.
4. By induction on the timestamps read so far, `remainingCount` equals the number of visible words.
5. After the last timestamp of a case, that count is the required answer.

The main terms and their roles:

| term | meaning |
|---|---|
| `TypedCase` | one parsed case: `firstTime`, `wordCount`, `delay` |
| `caseIsLegal` | rejects bad `N`, bad `C`, short slices and non-increasing timestamps |
| `onlyTrailingZeros` | accepts zero padding after the last case |
| `parsePlain` | reads repeated cases and stops at a zero `wordCount` |
| `parseLeadingCount` | reads `declaredCases` and then that many cases |
| `remainingWords` | counts the visible words of one `TypedCase` |
| `values` | every integer of the stream in one vector |
| `scanPos` | read offset used by `nextInt64` |
| `outputBuffer` | answers waiting for the next block write |
| `flushBlockBytes` | output size that triggers a write |

The bounds checks matter: a parser returns false instead of reading past the vector or accepting equal timestamps.

A trace of two cases, printed by a small script over the same rule:

```
case 6 5: 1 3 8 14 19 20
  t=1   -                    count=1
  t=3   2 <= 5 -> add        count=2
  t=8   5 <= 5 -> add        count=3
  t=14  6 > 5 -> reset       count=1
  t=19  5 <= 5 -> add        count=2
  t=20  1 <= 5 -> add        count=3
  answer 3
case 5 3: 1 2 10 11 12
  t=1   -                    count=1
  t=2   1 <= 3 -> add        count=2
  t=10  8 > 3 -> reset       count=1
  t=11  1 <= 3 -> add        count=2
  t=12  1 <= 3 -> add        count=3
  answer 3
```

The first case matches the sample answer of `3`; the second shows a reset in the middle.

## Code

**Input buffer and integer scanner.** `readInputBytes` pulls the whole stream in one buffer, and `nextInt64` walks it, accepts a leading minus, and handles any non-digit separator. The read costs one pass over the input bytes.

```cpp
static const int flushBlockBytes = 1 << 17;

static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static bool nextInt64(const std::string &data, size_t &pos, int64_t &value) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9') && data[pos] != '-') {
    pos++;
  }
  if (pos >= data.size()) {
    return false;
  }
  bool negative = false;
  if (data[pos] == '-') {
    negative = true;
    pos++;
  }
  int64_t parsed = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    parsed = parsed * 10 + static_cast<int64_t>(data[pos] - '0');
    pos++;
  }
  value = negative ? -parsed : parsed;
  return true;
}
```

**Case model, validation and both parsers.** `caseIsLegal` checks `wordCount`, `delay`, the slice bounds and strict increase, while `parsePlain` and `parseLeadingCount` build `TypedCase` records. The checks cost `O(N)` per case and prevent a malformed tail from being read.

```cpp
struct TypedCase {
  size_t firstTime;
  int64_t wordCount;
  int64_t delay;
};

static bool caseIsLegal(const std::vector<int64_t> &values, size_t start,
                        int64_t wordCount, int64_t delay) {
  if (wordCount < 1 || wordCount > 100000) {
    return false;
  }
  if (delay < 1 || delay > 1000000000) {
    return false;
  }
  if (start + static_cast<size_t>(wordCount) > values.size()) {
    return false;
  }
  for (int64_t offset = 0; offset < wordCount; offset++) {
    int64_t moment = values[start + offset];
    if (moment < 1 || moment > 1000000000) {
      return false;
    }
    if (offset > 0 && moment <= values[start + offset - 1]) {
      return false;
    }
  }
  return true;
}

static bool onlyTrailingZeros(const std::vector<int64_t> &values, size_t pos) {
  for (; pos < values.size(); pos++) {
    if (values[pos] != 0) {
      return false;
    }
  }
  return true;
}

static bool parsePlain(const std::vector<int64_t> &values, std::vector<TypedCase> &cases) {
  cases.clear();
  size_t pos = 0;
  while (pos < values.size() && values[pos] != 0) {
    if (pos + 1 >= values.size()) {
      return false;
    }
    int64_t wordCount = values[pos];
    int64_t delay = values[pos + 1];
    if (!caseIsLegal(values, pos + 2, wordCount, delay)) {
      return false;
    }
    cases.push_back(TypedCase{pos + 2, wordCount, delay});
    pos += 2 + static_cast<size_t>(wordCount);
  }
  return onlyTrailingZeros(values, pos);
}

static bool parseLeadingCount(const std::vector<int64_t> &values, std::vector<TypedCase> &cases) {
  cases.clear();
  if (values.empty()) {
    return false;
  }
  int64_t declaredCases = values[0];
  if (declaredCases < 1 || declaredCases > 100000) {
    return false;
  }
  size_t pos = 1;
  for (int64_t index = 0; index < declaredCases; index++) {
    if (pos + 1 >= values.size()) {
      return false;
    }
    int64_t wordCount = values[pos];
    int64_t delay = values[pos + 1];
    if (!caseIsLegal(values, pos + 2, wordCount, delay)) {
      return false;
    }
    cases.push_back(TypedCase{pos + 2, wordCount, delay});
    pos += 2 + static_cast<size_t>(wordCount);
  }
  return onlyTrailingZeros(values, pos);
}
```

**Answer for one case.** `remainingWords` walks the stored timestamps of one `TypedCase`; a gap above `delay` resets the run to one, and any other gap extends it. The pass costs `O(N)`.

```cpp
static int64_t remainingWords(const std::vector<int64_t> &values, const TypedCase &current) {
  int64_t remaining = 1;
  int64_t previousTime = values[current.firstTime];
  for (int64_t offset = 1; offset < current.wordCount; offset++) {
    int64_t moment = values[current.firstTime + offset];
    if (moment - previousTime > current.delay) {
      remaining = 1;
    } else {
      remaining++;
    }
    previousTime = moment;
  }
  return remaining;
}
```

**Driver and block output.** `main` scans the integers, chooses the layout, and appends each answer to `outputBuffer`. A full block of `flushBlockBytes` bytes goes out in one `fwrite`, and the final partial block is written at the end. The total cost is `O(sum of N)`.

```cpp
int main() {
  std::string inputData = readInputBytes();
  size_t scanPos = 0;
  std::vector<int64_t> values;
  int64_t parsedValue = 0;
  while (nextInt64(inputData, scanPos, parsedValue)) {
    values.push_back(parsedValue);
  }

  std::vector<TypedCase> plainCases;
  std::vector<TypedCase> countedCases;
  bool plainValid = parsePlain(values, plainCases);
  bool countedValid = parseLeadingCount(values, countedCases);

  std::vector<TypedCase> chosen;
  if (countedValid && !plainValid) {
    chosen = countedCases;
  } else if (plainValid) {
    chosen = plainCases;
  } else if (countedValid) {
    chosen = countedCases;
  } else {
    chosen = plainCases;
    if (chosen.empty() && values.size() >= 2) {
      chosen.push_back(TypedCase{2, values[0], values[1]});
    }
  }

  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes);
  for (const TypedCase &current : chosen) {
    outputBuffer.append(std::to_string(remainingWords(values, current)));
    outputBuffer.push_back('\n');
    if (outputBuffer.size() >= static_cast<size_t>(flushBlockBytes)) {
      std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| input read | `O(input bytes)` | `O(input bytes)` for the buffer |
| parsing | `O(total integers)` | `O(cases)` for `TypedCase` records |
| answers | `O(sum of N)` | `O(1)` counters per case |
| output | `O(answer bytes)` | `O(flushBlockBytes)` buffer |

| measure | Big O |
|---|---|
| time | `O(S)`, where `S` is the input size |
| space | `O(S)` for the input buffer, plus `O(1)` working counters |

Reading one token per call and writing one line per call would add a library call per integer and per line, which is slower on a large stream. The bulk buffer keeps both phases linear, and the answer work is a single scan of the timestamps.
