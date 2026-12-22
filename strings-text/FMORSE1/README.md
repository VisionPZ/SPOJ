# FMORSE1 — Fractionated morse cipher (SPOJ)

Problem URL: https://www.spoj.com/problems/FMORSE1/

## Problem

Each input line gives a keyword and an uppercase plaintext.
Convert every plaintext letter to Morse code followed by `|`, then group the symbols into threes and drop any leftover tail.
Replace each three-symbol group using the reduced keyword alphabet.

Input contains up to 100 lines ending at EOF, with no leading count.
Each line holds a keyword (uppercase letters `A`–`Z`, length up to 100) and a plaintext (uppercase letters `A`–`Z`, length up to 200).
Output prints one ciphertext line per input line, containing only `A`–`Z` with no spaces.

These bounds set the problem size and judge limits.

| Limit | Value |
| --- | --- |
| Test cases per file | Up to 100 (until EOF) |
| Keyword length | Up to 100 letters |
| Plaintext length | Up to 200 letters |
| Time limit | 1 s (minimum of 1 s–5 s range) |
| Memory limit | 1536 MB |
| Source limit | 2000 bytes |

A single keyword line maps cleanly to one ciphertext line.

Sample input:

```text
JIMMORRISON RIDERSONTHESTORMINTOTHISHOUSEWEAREBORN
```

Sample output:

```text
OQVNTNMGVXJNQAWKEHMELHKJQQNJWKSJURUSOUCAHOV
```

## Idea

Think of a ticker tape feeding symbols into a three-slot window: every time the window fills, stamp out one cipher letter and clear the slots.
This program uses a streaming base-3 trigraph encoder paired with a 26-letter keyword table.
Each Morse symbol updates one integer in `O(1)` time without building a full Morse string buffer.

A naive approach concatenates all Morse strings and hashes or scans 26 three-character patterns for every output letter.
Streaming turns every three-symbol window into a direct index from `0` to `25`.

## Why It Works

1. The statement orders trigraphs lexicographically over `.`, `-`, and `|`, which matches base-3 digits `0`, `1`, and `2`.
2. Deduplicating the keyword while keeping first occurrences, then appending unused letters from `A` to `Z`, builds the exact 26-letter table `cipherAlpha`.
3. Every plaintext letter emits its Morse code followed by one `|`, so each `|` is flanked by `.` or `-`.
   Because no two `|` symbols touch, indices `24`–`26` never occur for valid input.
4. When the loop ends, any partial group with `symCount` equal to `1` or `2` is never emitted, matching the truncation rule automatically.
5. A single-letter plaintext such as `E` (`.|`) or `T` (`-|`) leaves `symCount == 2`, so `outLine` stays empty and `puts` emits a blank line.

Each symbol contributes to the trigraph index through these formulas.

| Term | Meaning |
| --- | --- |
| `digit(sym)` | `0` for `.`, `1` for `-`, `2` for `|` (the terminating `'\0'` byte) |
| `trigraph` | `9 * d0 + 3 * d1 + d2`, computed incrementally as `trigraph * 3 + digit` |
| `cipherAlpha[k]` | `k`-th letter of unique `rawKey` letters plus remaining `A`–`Z` letters |
| Output length | `floor(totalMorseSymbols / 3)` |

These four rules uniquely fix every output character.

Trace the statement keyword `ROUNDTABLE` with plaintext `CAT`.
The reduced key is `ROUNDTABLECFGHIJKMPQSVWXYZ`, and the Morse stream is `-.-.|.-|-|` (length 10).

| Step | Input or chunk | Calculation | Output |
| --- | --- | --- | --- |
| Expand `C` | `-.-.` + `|` | 5 symbols | `-.-.|` |
| Expand `A` | `.-` + `|` | 3 symbols | `.-|` |
| Expand `T` | `-` + `|` | 2 symbols | `-|` |
| Chunk 0 | `-.-` | `9*1 + 3*0 + 1 = 10` | `C` |
| Chunk 1 | `.|.` | `9*0 + 3*2 + 0 = 6` | `A` |
| Chunk 2 | `-|-` | `9*1 + 3*2 + 1 = 16` | `K` |
| Tail | `|` | 1 leftover symbol | dropped |

Concatenating the emitted letters yields `CAK`.

## Code

Standard Morse table storing dot-dash patterns for `A` through `Z`.

```cpp
static const char *const morseTable[26] = {
".-","-...","-.-.","-..",".","..-.","--.","....","..",".---","-.-",".-..",
"--","-.","---",".--.","--.-",".-.","...","-","..-","...-",".--","-..-",
"-.--","--.."
};
```

Entry `letter - 'A'` maps each uppercase letter directly in `O(1)` time.
Keeping raw C strings avoids extra bit-packing bugs and keeps the source compact.

Keyword deduplication helper building the 26-letter substitution alphabet.

```cpp
static void buildAlphabet(const char *rawKey, char *cipherAlpha) {
  bool used[26] = {};
  int writePos = 0;
  for (int i = 0; rawKey[i]; ++i) {
    int letter = rawKey[i] - 'A';
    if (!used[letter]) {
      used[letter] = true;
      cipherAlpha[writePos++] = rawKey[i];
    }
  }
  for (int letter = 0; letter < 26; ++letter)
    if (!used[letter]) cipherAlpha[writePos++] = char('A' + letter);
}
```

The first loop visits at most 100 key letters and keeps only unseen characters.
Zero-initializing `used` prevents stale flags across calls, and the second loop always fills the remaining slots up to index 25.

Streaming encoder mapping plaintext letters to cipher letters without a Morse buffer.

```cpp
static void encodeMessage(const char *rawKey, const char *plaintext, char *outLine) {
  char cipherAlpha[26];
  buildAlphabet(rawKey, cipherAlpha);
  int trigraph = 0, symCount = 0, outPos = 0;
  for (int i = 0; plaintext[i]; ++i) {
    const char *code = morseTable[plaintext[i] - 'A'];
    for (int j = 0; ; ++j) {
      int digit = code[j] == '.' ? 0 : (code[j] == '-' ? 1 : 2);
      trigraph = trigraph * 3 + digit;
      if (++symCount == 3) {
        outLine[outPos++] = cipherAlpha[trigraph];
        trigraph = symCount = 0;
      }
      if (!code[j]) break;
    }
  }
  outLine[outPos] = '\0';
}
```

The inner loop runs `len(code) + 1` times, turning the trailing `'\0'` byte into digit `2` (`|`).
Resetting both `trigraph` and `symCount` after every third symbol prevents carry-over, and exiting at EOF drops partial tails.

Buffered driver reading whitespace-separated pairs until EOF and printing one line per case.

```cpp
int main() {
  static char inBuf[1 << 16], outBuf[1 << 16];
  std::setvbuf(stdin, inBuf, _IOFBF, sizeof(inBuf));
  std::setvbuf(stdout, outBuf, _IOFBF, sizeof(outBuf));
  char rawKey[128], plaintext[256], outLine[512];
  while (std::scanf("%127s%255s", rawKey, plaintext) == 2) {
    encodeMessage(rawKey, plaintext, outLine);
    std::puts(outLine);
  }
  return 0;
}
```

64 KiB static stream buffers hold the full 30.2 KB maximum input and 33.4 KB maximum output in one pass.
Width specifiers guard against buffer overflow, and `std::puts` emits a blank newline even when `outLine` is empty.

## Complexity

Let `N` be the number of lines, `K` the keyword length, `M` the plaintext length, and `A = 26` the alphabet size.

| Phase | Time | Space |
| --- | --- | --- |
| Build keyword table | `O(K + A)` per line | `O(A)` |
| Stream Morse and emit trigraphs | `O(M)` per line (at most 5 symbols per letter) | `O(1)` working state |
| Read input and write output | `O(N * (K + M))` total | `O(1)` fixed 64 KiB buffers |
| Total | `O(N * (K + M + A))` | `O(K + M + A)` |

A naive implementation allocates an intermediate Morse string of size `5M` and searches up to 26 trigraph strings per output letter.
Streaming keeps working memory constant and runs in linear time with a small constant factor.
