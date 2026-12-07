# EXAMPLE — Example (SPOJ)

<https://www.spoj.com/problems/EXAMPLE/>

## Problem

Decode an English paragraph that describes a sample input and produce the sample text itself. Each sentence names how many lines to write and which pieces fill each line. A piece is a spelled number, a quoted string, or a space, and a factor sets its repeat count. The input is free-flow text, so words may be split by spaces or newlines. No whitespace follows the final full stop.

The bounds from the statement:

| Item | Bound |
|---|---|
| Input size | at most 1 MB |
| Output size | at most 1 MB |
| Number words | zero through ninety nine, plus hundred, thousand, million |
| Judge limit | 500 ms, 1536 MB |

Both streams stay under one megabyte, so a linear pass is enough.

The sample case:

```
The first line contains four
numbers twenty eight. The next
line is empty. The next two
lines contain six strings '-'.
The next line contains number
four followed by number seventy
seven followed by string 'meat'
followed by three strings "!".
```

```
28 28 28 28

------
------
4 77 meat!!!
```

The sample shows four numbers, one empty line, two dash lines, and one mixed line.

## Idea

Picture the paragraph as a recipe card, where each sentence says how many servings to plate. The tokenizer splits words, quoted strings, and full stops into sentences of tokens. A cursor then walks each sentence once and expands every piece at once. A number piece repeats with a space between copies, while strings and spaces repeat directly. The join rule reads only the two neighboring piece kinds, so each decision stays local. Repeated rewrites of the raw text would rescan the whole paragraph many times. One token pass is enough, so the total cost stays linear.

## Why It Works

1. A full stop outside a quoted string ends exactly one sentence.
2. A quoted string may contain dots and keeps its original characters.
3. The header before `line` or `lines` fixes the number of identical output lines.
4. A number word before a plural designator sets its repetition factor.
5. Repeated numbers gain one space, while repeated strings and spaces concatenate directly.
6. `needsSpace` joins a number to a number, a number to a string, and a string to a number.
7. An empty sentence writes only a newline for every requested line.
8. A tens word plus a units word forms one number, such as seventy seven.

The decoder tracks a small set of named values:

| Term | Meaning |
|---|---|
| `Token` | one word or quoted string inside a sentence |
| `Piece` | one decoded fragment with its kind and text |
| `wordValue` | value of one spelled word, or `-1` when it is not a number |
| `parseNumber` | reads a whole cardinal number from the token list |
| `designatorKind` | maps `number`, `string`, or `space` to kind 0, 1, or 2 |
| `needsSpace` | decides the implicit space between two neighboring kinds |
| `lineCount` | number of identical lines a sentence requests |

Each name has one job, so the join rule depends on two pieces only.

A script split the sample into sentences and decoded each line:

```
sentences:
  The first line contains four numbers twenty eight
  The next line is empty
  The next two lines contain six strings '-'
  The next line contains number four followed by number seventy seven followed by string 'meat' followed by three strings "!"
expected lines:
  line 1: '28 28 28 28'
  line 2: ''
  line 3: '------'
  line 4: '------'
  line 5: '4 77 meat!!!'
```

The four numbers and six dashes match their factors, and the last line joins three kinds.

## Code

Each block below is copied verbatim from `solution.cpp`.

**Token model.** Constants, token kinds, and the two record types come first.

```cpp
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

const size_t flushBlockBytes = 1u << 17;
const long long noNumber = -(1LL << 60);

enum TokenKind { wordToken, stringToken };

struct Token {
  int kind;
  std::string text;
};

struct Piece {
  int kind;
  std::string text;
};

static bool isSeparator(char character) {
  return character == ' ' || character == '\n' || character == '\r' ||
         character == '\t' || character == '\v' || character == '\f';
}

static bool isLetter(char character) {
  return (character >= 'a' && character <= 'z') ||
         (character >= 'A' && character <= 'Z');
}
```

`Token` holds one word or string, and `Piece` holds one decoded fragment.

**Number words.** `wordValue` maps a spelled word to its value.

```cpp
static long long wordValue(const std::string &wordText) {
  static const char *const smallNames[20] = {
      "zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
      "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
      "sixteen", "seventeen", "eighteen", "nineteen"};
  for (int index = 0; index < 20; ++index) {
    if (wordText == smallNames[index]) return index;
  }
  static const char *const tensNames[8] = {
      "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty",
      "ninety"};
  for (int index = 0; index < 8; ++index) {
    if (wordText == tensNames[index]) return 20 + index * 10;
  }
  if (wordText == "fourty") return 40;
  return -1;
}
```

A value of `-1` marks a word that is not a number.

**Counting and spacing.** `parseNumber` reads a full cardinal, and `needsSpace` applies the join rule.

```cpp
static long long parseNumber(const std::vector<Token> &sentence, int &position) {
  int startPosition = position;
  bool negative = false;
  if (position < (int)sentence.size() && sentence[position].kind == wordToken &&
      (sentence[position].text == "minus" ||
       sentence[position].text == "negative")) {
    negative = true;
    ++position;
  }
  long long total = 0;
  long long current = 0;
  bool seenNumber = false;
  while (position < (int)sentence.size() &&
         sentence[position].kind == wordToken) {
    const std::string &wordText = sentence[position].text;
    long long value = wordValue(wordText);
    if (value >= 0) {
      current += value;
      seenNumber = true;
      ++position;
    } else if (wordText == "hundred") {
      if (current == 0) current = 1;
      current *= 100;
      seenNumber = true;
      ++position;
    } else if (wordText == "thousand") {
      if (current == 0) current = 1;
      total += current * 1000;
      current = 0;
      seenNumber = true;
      ++position;
    } else if (wordText == "million") {
      if (current == 0) current = 1;
      total += current * 1000000;
      current = 0;
      seenNumber = true;
      ++position;
    } else if (wordText == "and") {
      ++position;
    } else {
      break;
    }
  }
  if (!seenNumber) {
    position = startPosition;
    return noNumber;
  }
  total += current;
  return negative ? -total : total;
}

static int designatorKind(const std::string &wordText) {
  if (wordText == "number" || wordText == "numbers") return 0;
  if (wordText == "string" || wordText == "strings") return 1;
  if (wordText == "space" || wordText == "spaces") return 2;
  return -1;
}

static bool needsSpace(int previousKind, int currentKind) {
  if (previousKind == 0 && (currentKind == 0 || currentKind == 1)) return true;
  if (previousKind == 1 && currentKind == 0) return true;
  return false;
}
```

`designatorKind` maps the three designators to kinds 0, 1, and 2.

**Tokenizer.** `tokenizeSentences` splits the stream at dots outside quotes.

```cpp
static std::vector<std::vector<Token>> tokenizeSentences(
    const std::string &inputData) {
  std::vector<std::vector<Token>> sentences;
  std::vector<Token> currentSentence;
  size_t scanPosition = 0;
  while (scanPosition < inputData.size()) {
    char currentChar = inputData[scanPosition];
    if (isSeparator(currentChar)) {
      ++scanPosition;
    } else if (currentChar == '.') {
      sentences.push_back(currentSentence);
      currentSentence.clear();
      ++scanPosition;
    } else if (currentChar == '"' || currentChar == '\'') {
      char quoteChar = currentChar;
      ++scanPosition;
      std::string stringText;
      while (scanPosition < inputData.size() &&
             inputData[scanPosition] != quoteChar) {
        char character = inputData[scanPosition];
        if (character == '\r') {
          ++scanPosition;
          continue;
        }
        stringText.push_back(character == '\n' ? ' ' : character);
        ++scanPosition;
      }
      if (scanPosition < inputData.size()) ++scanPosition;
      currentSentence.push_back(Token{stringToken, stringText});
    } else {
      size_t wordStart = scanPosition;
      while (scanPosition < inputData.size()) {
        char character = inputData[scanPosition];
        if (isSeparator(character) || character == '.' || character == '-' ||
            character == '"' || character == '\'') {
          break;
        }
        ++scanPosition;
      }
      size_t wordEnd = scanPosition;
      while (wordStart < wordEnd && !isLetter(inputData[wordStart])) ++wordStart;
      while (wordEnd > wordStart && !isLetter(inputData[wordEnd - 1])) --wordEnd;
      std::string wordText;
      for (size_t index = wordStart; index < wordEnd; ++index) {
        char character = inputData[index];
        wordText.push_back(isLetter(character) && character <= 'Z'
                               ? (char)(character + 32)
                               : character);
      }
      if (!wordText.empty()) {
        currentSentence.push_back(Token{wordToken, wordText});
      }
      if (scanPosition < inputData.size() && inputData[scanPosition] == '-') {
        ++scanPosition;
      }
    }
  }
  if (!currentSentence.empty()) sentences.push_back(currentSentence);
  return sentences;
}
```

Quoted text keeps its case, and word tokens are lowercased for matching.

**Sequence decoder.** `parseSequence` expands each piece and joins the pieces.

```cpp
static std::string parseSequence(const std::vector<Token> &sentence,
                                 int startPosition) {
  int position = startPosition;
  std::vector<Piece> pieces;
  while (position < (int)sentence.size()) {
    if (sentence[position].kind == wordToken &&
        (sentence[position].text == "a" || sentence[position].text == "an")) {
      int afterArticle = position + 1;
      if (afterArticle < (int)sentence.size() &&
          sentence[afterArticle].kind == wordToken &&
          designatorKind(sentence[afterArticle].text) >= 0) {
        position = afterArticle;
      }
    }
    long long factor = 1;
    int designator = -1;
    int afterProbe = position;
    long long probeValue = parseNumber(sentence, afterProbe);
    if (probeValue >= 0 && afterProbe < (int)sentence.size() &&
        sentence[afterProbe].kind == wordToken &&
        designatorKind(sentence[afterProbe].text) >= 0) {
      factor = probeValue;
      designator = designatorKind(sentence[afterProbe].text);
      position = afterProbe + 1;
    } else if (position < (int)sentence.size() &&
               sentence[position].kind == wordToken &&
               designatorKind(sentence[position].text) >= 0) {
      designator = designatorKind(sentence[position].text);
      ++position;
    } else {
      break;
    }
    std::string content;
    if (designator == 0) {
      int afterValue = position;
      long long value = parseNumber(sentence, afterValue);
      if (value == noNumber) {
        content = "0";
      } else {
        content = std::to_string(value);
        position = afterValue;
      }
    } else if (designator == 1) {
      if (position < (int)sentence.size() &&
          sentence[position].kind == stringToken) {
        content = sentence[position].text;
        ++position;
      }
    } else {
      content = " ";
    }
    if (factor > 0) {
      std::string pieceText;
      for (long long repeatIndex = 0; repeatIndex < factor; ++repeatIndex) {
        if (designator == 0 && repeatIndex > 0) pieceText.push_back(' ');
        pieceText += content;
      }
      pieces.push_back(Piece{designator, pieceText});
    }
    if (position < (int)sentence.size() &&
        sentence[position].kind == wordToken &&
        sentence[position].text == "followed") {
      ++position;
      if (position < (int)sentence.size() &&
          sentence[position].kind == wordToken &&
          sentence[position].text == "by") {
        ++position;
      }
    } else {
      break;
    }
  }
  std::string lineText;
  for (size_t index = 0; index < pieces.size(); ++index) {
    if (index > 0 && needsSpace(pieces[index - 1].kind, pieces[index].kind)) {
      lineText.push_back(' ');
    }
    lineText += pieces[index].text;
  }
  return lineText;
}
```

A probe reads multiword factors such as twenty one before the designator.

**Main loop.** `main` finds the line header and writes buffered output.

```cpp
int main() {
  std::string inputData;
  {
    char chunk[1 << 16];
    size_t got = 0;
    while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
      inputData.append(chunk, got);
    }
  }
  std::vector<std::vector<Token>> sentences = tokenizeSentences(inputData);
  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes + 256);
  for (size_t sentenceIndex = 0; sentenceIndex < sentences.size();
       ++sentenceIndex) {
    const std::vector<Token> &sentence = sentences[sentenceIndex];
    if (sentence.empty()) continue;
    int position = 0;
    if (sentence[0].kind == wordToken && sentence[0].text == "the") position = 1;
    int linePosition = -1;
    for (int index = position; index < (int)sentence.size(); ++index) {
      if (sentence[index].kind == wordToken &&
          (sentence[index].text == "line" ||
           sentence[index].text == "lines")) {
        linePosition = index;
        break;
      }
    }
    long long lineCount = 1;
    int bodyPosition = position;
    if (linePosition >= 0) {
      for (int start = position; start < linePosition; ++start) {
        int afterNumber = start;
        long long countValue = parseNumber(sentence, afterNumber);
        if (countValue >= 0 && afterNumber == linePosition) {
          lineCount = countValue;
          break;
        }
      }
      bodyPosition = linePosition + 1;
    }
    long long emitCount = 0;
    bool isEmptyLine = false;
    std::string lineText;
    if (bodyPosition < (int)sentence.size() &&
        sentence[bodyPosition].kind == wordToken) {
      const std::string &verbText = sentence[bodyPosition].text;
      if (verbText == "is" || verbText == "are") {
        isEmptyLine = true;
        emitCount = lineCount;
      } else if (verbText == "contains" || verbText == "contain") {
        lineText = parseSequence(sentence, bodyPosition + 1);
        emitCount = lineCount;
      }
    }
    for (long long lineIndex = 0; lineIndex < emitCount; ++lineIndex) {
      if (!isEmptyLine) outputBuffer += lineText;
      outputBuffer.push_back('\n');
      if (outputBuffer.size() >= flushBlockBytes) {
        fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
        outputBuffer.clear();
      }
    }
  }
  if (!outputBuffer.empty()) {
    fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  fflush(stdout);
  return 0;
}
```

The buffer flushes at `flushBlockBytes`, so the output uses block writes.

## Complexity

Tokenizing and decoding visit each input character a constant number of times.

| Phase | Time | Space |
|---|---|---|
| Tokenize | O(input size) | O(input size) for tokens |
| Decode | O(tokens + output size) | O(one line) |
| Output | O(output size) | O(block buffer) |

The repetition loops write only the decoded output size.

The overall bounds:

| Measure | Big O |
|---|---|
| Time | O(input size + output size) |
| Space | O(input size) |

A single token pass avoids repeated rewrites of the paragraph.
