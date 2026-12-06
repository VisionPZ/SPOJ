#include <algorithm>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

static const int flushBlockBytes = 1 << 17;
static const int rowCells = 128;

static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static void appendOutput(std::string &outputBuffer, const char *text, size_t len) {
  outputBuffer.append(text, len);
  if (static_cast<int>(outputBuffer.size()) >= flushBlockBytes) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}

static void appendStr(std::string &outputBuffer, const std::string &text) {
  appendOutput(outputBuffer, text.data(), text.size());
}

static void appendLit(std::string &outputBuffer, const char *text) {
  size_t len = 0;
  while (text[len] != '\0') {
    len++;
  }
  appendOutput(outputBuffer, text, len);
}

static std::pair<int, int> findCrossIndex(const std::string &horizontalWord,
                                          const std::string &verticalWord) {
  for (int h = 0; h < static_cast<int>(horizontalWord.size()); h++) {
    for (int v = 0; v < static_cast<int>(verticalWord.size()); v++) {
      if (horizontalWord[h] == verticalWord[v]) {
        return std::make_pair(h, v);
      }
    }
  }
  return std::make_pair(-1, -1);
}

static void appendCrossRow(std::string &outputBuffer,
                           int leftColumn,
                           char leftCharacter,
                           int rightColumn,
                           char rightCharacter) {
  char row[rowCells];
  for (int i = 0; i < rowCells; i++) {
    row[i] = ' ';
  }
  int lastColumn = -1;
  if (leftCharacter != '\0') {
    row[leftColumn] = leftCharacter;
    lastColumn = leftColumn;
  }
  if (rightCharacter != '\0') {
    row[rightColumn] = rightCharacter;
    if (rightColumn > lastColumn) {
      lastColumn = rightColumn;
    }
  }
  if (lastColumn >= 0) {
    appendOutput(outputBuffer, row, static_cast<size_t>(lastColumn + 1));
  }
  appendLit(outputBuffer, "\n");
}

int main() {
  std::string inputData = readInputBytes();
  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes);

  size_t scanPos = 0;
  bool printedAny = false;
  while (scanPos < inputData.size()) {
    size_t lineStart = scanPos;
    while (scanPos < inputData.size() && inputData[scanPos] != '\n') {
      scanPos++;
    }
    size_t lineEnd = scanPos;
    if (scanPos < inputData.size()) {
      scanPos++;
    }
    while (lineEnd > lineStart &&
           (inputData[lineEnd - 1] == '\r' || inputData[lineEnd - 1] == ' ' ||
            inputData[lineEnd - 1] == '\t')) {
      lineEnd--;
    }
    while (lineStart < lineEnd &&
           (inputData[lineStart] == ' ' || inputData[lineStart] == '\t')) {
      lineStart++;
    }
    if (lineEnd == lineStart) {
      continue;
    }
    if (lineEnd - lineStart == 1 && inputData[lineStart] == '#') {
      break;
    }

    std::vector<std::string> words;
    size_t tokenStart = lineStart;
    while (tokenStart < lineEnd && words.size() < 4) {
      while (tokenStart < lineEnd &&
             (inputData[tokenStart] == ' ' || inputData[tokenStart] == '\t')) {
        tokenStart++;
      }
      size_t tokenEnd = tokenStart;
      while (tokenEnd < lineEnd && inputData[tokenEnd] != ' ' &&
             inputData[tokenEnd] != '\t') {
        tokenEnd++;
      }
      if (tokenEnd > tokenStart) {
        words.push_back(inputData.substr(tokenStart, tokenEnd - tokenStart));
      }
      tokenStart = tokenEnd;
    }
    if (words.size() != 4) {
      continue;
    }

    if (printedAny) {
      appendLit(outputBuffer, "\n");
    }
    printedAny = true;

    appendStr(outputBuffer, words[0]);
    appendLit(outputBuffer, " ");
    appendStr(outputBuffer, words[1]);
    appendLit(outputBuffer, " ");
    appendStr(outputBuffer, words[2]);
    appendLit(outputBuffer, " ");
    appendStr(outputBuffer, words[3]);
    appendLit(outputBuffer, "\n");

    std::pair<int, int> firstCross = findCrossIndex(words[0], words[1]);
    std::pair<int, int> secondCross = findCrossIndex(words[2], words[3]);
    if (firstCross.first < 0 || secondCross.first < 0) {
      appendLit(outputBuffer, "Unable to make two crosses\n");
      continue;
    }

    int firstColumn = firstCross.first;
    int firstVerticalIndex = firstCross.second;
    int secondColumn = secondCross.first;
    int secondVerticalIndex = secondCross.second;
    int rightColumn = static_cast<int>(words[0].size()) + 3 + secondColumn;

    int aboveCount = std::max(firstVerticalIndex, secondVerticalIndex);
    for (int rowOffset = 0; rowOffset < aboveCount; rowOffset++) {
      int firstIndex = rowOffset - (aboveCount - firstVerticalIndex);
      int secondIndex = rowOffset - (aboveCount - secondVerticalIndex);
      char leftCharacter = firstIndex >= 0 ? words[1][firstIndex] : '\0';
      char rightCharacter = secondIndex >= 0 ? words[3][secondIndex] : '\0';
      appendCrossRow(outputBuffer, firstColumn, leftCharacter, rightColumn, rightCharacter);
    }

    appendStr(outputBuffer, words[0]);
    appendLit(outputBuffer, "   ");
    appendStr(outputBuffer, words[2]);
    appendLit(outputBuffer, "\n");

    int belowFirst = static_cast<int>(words[1].size()) - firstVerticalIndex - 1;
    int belowSecond = static_cast<int>(words[3].size()) - secondVerticalIndex - 1;
    int belowCount = std::max(belowFirst, belowSecond);
    for (int rowOffset = 0; rowOffset < belowCount; rowOffset++) {
      int firstIndex = firstVerticalIndex + 1 + rowOffset;
      int secondIndex = secondVerticalIndex + 1 + rowOffset;
      char leftCharacter =
          firstIndex < static_cast<int>(words[1].size()) ? words[1][firstIndex] : '\0';
      char rightCharacter =
          secondIndex < static_cast<int>(words[3].size()) ? words[3][secondIndex] : '\0';
      appendCrossRow(outputBuffer, firstColumn, leftCharacter, rightColumn, rightCharacter);
    }
  }

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
