# RETO1 — Crazy Computer (SPOJ)

<https://www.spoj.com/problems/RETO1/>

## Problem

Words appear at strictly increasing whole seconds `t_i`. When a new word arrives more than `c` seconds after the previous word, the screen drops every earlier word and keeps only the new one. Otherwise the new word joins the words already shown. Report how many words remain after the last word.

Input begins with `N` and `C` on the first line, followed by `N` strictly increasing timestamps. Output is the final word count, one line per case in the stream. A word count of zero marks the end of the stream.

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

The gap after second `8` is `6`, which exceeds `c = 5`, so the screen clears at `14` and the answer is `3`.

The cost is one pass over the timestamps: `O(N)` time per case and `O(1)` working memory.

## Idea

Keep two values: `remainingCount`, the words now on screen, and `previousTime`, the second of the last word read. The first word starts the count at `1`. Each later word computes `currentTime - previousTime` and compares it with `delay`. A gap above `delay` resets `remainingCount` to `1`; any other gap adds one. A single scan over the packed cases prints one answer line per case.

## Why It Works

1. The screen after a word depends only on that word and the gap to the word before it.
2. A gap above `delay` removes every older word, so only the new word stays and `remainingCount` becomes `1`.
3. A gap at most `delay` keeps the current words and adds the new word, so `remainingCount` grows by one.
4. Word identities never matter, so `remainingCount` describes the screen completely.
5. After the last timestamp of a case, `remainingCount` is the number of visible words.

Trace on `6 5` with `1 3 8 14 19 20`: gaps are `2, 5, 6, 5, 1`, so the count climbs `1 -> 2 -> 3`, resets to `1` at `14`, then climbs to `3`.

Identifiers used in the program:

| term | meaning |
|---|---|
| `wordCount` | number of timestamps `N` for one case |
| `delay` | clearing threshold `C` |
| `previousTime` | second of the last word read |
| `currentTime` | second of the word being read |
| `remainingCount` | words still on screen |
| `scanPosition` | read offset inside the input bytes |
| `outputBuffer` | answers waiting for the next block write |
| `flushBlockBytes` | output size that triggers a write |

## Code

**Scanner.** `readInputBytes` pulls the whole stream in one buffer, `nextInt64` walks it, accepts a leading `-`, and reports whether a number was found, and `flushOutputBuffer` writes a full block.

```cpp
static std::string readInputBytes() {
  std::string inputData;
  char chunk[1u << 16];
  size_t got = 0;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.append(chunk, got);
  }
  return inputData;
}

static bool nextInt64(const std::string &inputData, size_t &scanPosition,
                      int64_t &parsedValue) {
  while (scanPosition < inputData.size() && inputData[scanPosition] != '-' &&
         (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) {
    scanPosition++;
  }
  if (scanPosition >= inputData.size()) {
    return false;
  }
  bool negative = false;
  if (inputData[scanPosition] == '-') {
    negative = true;
    scanPosition++;
  }
  int64_t magnitude = 0;
  while (scanPosition < inputData.size() && inputData[scanPosition] >= '0' &&
         inputData[scanPosition] <= '9') {
    magnitude = magnitude * 10 + static_cast<int64_t>(inputData[scanPosition] - '0');
    scanPosition++;
  }
  parsedValue = negative ? -magnitude : magnitude;
  return true;
}

static void flushOutputBuffer(std::string &outputBuffer) {
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}
```

**Driver.** `main` reads `wordCount` and `delay`, streams the timestamps, and prints one line per case.

```cpp
  int64_t wordCount = 0;
  int64_t delay = 0;
  while (nextInt64(inputData, scanPosition, wordCount) &&
         nextInt64(inputData, scanPosition, delay)) {
    if (wordCount <= 0) {
      break;
    }
    int64_t previousTime = 0;
    if (!nextInt64(inputData, scanPosition, previousTime)) {
      break;
    }
    int64_t remainingCount = 1;
    for (int64_t seenCount = 1; seenCount < wordCount; seenCount++) {
      int64_t currentTime = 0;
      if (!nextInt64(inputData, scanPosition, currentTime)) {
        break;
      }
      if (currentTime - previousTime > delay) {
        remainingCount = 1;
      } else {
        remainingCount++;
      }
      previousTime = currentTime;
    }
    outputBuffer.append(std::to_string(remainingCount));
    outputBuffer.push_back('\n');
    if (outputBuffer.size() >= flushBlockBytes) {
      flushOutputBuffer(outputBuffer);
    }
  }
```

## Complexity

| metric | cost |
|---|---|
| time per case | `O(N)` |
| time for all cases | `O(sum of N)` |
| working memory | `O(1)` counters |
| input storage | `O(total input bytes)` |

Each timestamp is read once and compared once. The output buffer holds at most 128 KiB before a write, so printing adds no extra pass over the data.
