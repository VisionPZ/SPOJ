#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <unordered_map>
#include <vector>

static const int maxFiles = 250;

struct File {
  int length;
  char text[10];
};

static File files[maxFiles];
static bool deletable[maxFiles];
static uint16_t characterMask[maxFiles][128];
static uint16_t completeMask[9];
static int fileCount;

static std::unordered_map<std::string, int> memo;

static int lowestBit(uint16_t value) {
  int index = 0;
  while ((value & 1) == 0) {
    value >>= 1;
    index++;
  }
  return index;
}

static int search(int patternLength, int lastClass, const uint16_t *masks) {
  std::string key;
  key.reserve(3 + fileCount * 2);
  key.push_back(static_cast<char>(patternLength));
  key.push_back(static_cast<char>(lastClass));
  for (int index = 0; index < fileCount; index++) {
    key.push_back(static_cast<char>(masks[index] & 0xff));
    key.push_back(static_cast<char>(masks[index] >> 8));
  }
  const auto known = memo.find(key);
  if (known != memo.end()) return known->second;

  int matchedDeletable = 0;
  int matchedKept = 0;
  int aliveDeletable = 0;
  for (int index = 0; index < fileCount; index++) {
    if (masks[index] == 0) continue;
    if (deletable[index]) aliveDeletable++;
    if ((masks[index] >> files[index].length) & 1) {
      if (deletable[index]) matchedDeletable++;
      else matchedKept++;
    }
  }

  int best = 0;
  if (patternLength >= 1 && matchedKept == 0) best = matchedDeletable;

  if (patternLength < 8 && aliveDeletable > best) {
    bool present[128];
    std::memset(present, 0, sizeof(present));
    for (int index = 0; index < fileCount; index++) {
      uint16_t mask = masks[index];
      while (mask) {
        const int position = lowestBit(mask);
        mask = static_cast<uint16_t>(mask & (mask - 1));
        if (position < files[index].length) {
          present[static_cast<unsigned char>(files[index].text[position])] = true;
        }
      }
    }
    std::vector<uint16_t> next(fileCount);
    for (int character = 0; character < 128; character++) {
      if (!present[character]) continue;
      int alive = 0;
      for (int index = 0; index < fileCount; index++) {
        const uint16_t mask = masks[index];
        next[index] = mask
            ? static_cast<uint16_t>((mask & characterMask[index][character]) << 1)
            : 0;
        if (next[index] && deletable[index]) alive++;
      }
      if (alive == 0) continue;
      best = std::max(best, search(patternLength + 1, 0, next.data()));
    }
    if (lastClass != 2) {
      int alive = 0;
      for (int index = 0; index < fileCount; index++) {
        const uint16_t mask = masks[index];
        next[index] = mask
            ? static_cast<uint16_t>((mask << 1) & completeMask[files[index].length])
            : 0;
        if (next[index] && deletable[index]) alive++;
      }
      if (alive > 0) best = std::max(best, search(patternLength + 1, 1, next.data()));

      alive = 0;
      for (int index = 0; index < fileCount; index++) {
        const uint16_t mask = masks[index];
        if (mask) {
          const int start = lowestBit(mask);
          next[index] = static_cast<uint16_t>(completeMask[files[index].length] &
                                             ~((1u << start) - 1));
          if (deletable[index]) alive++;
        } else {
          next[index] = 0;
        }
      }
      if (alive > 0) best = std::max(best, search(patternLength + 1, 2, next.data()));
    }
  }

  memo.emplace(std::move(key), best);
  return best;
}

static int solveDataset() {
  memo.clear();
  memo.reserve(1 << 16);
  std::vector<uint16_t> masks(fileCount, 1);
  const int result = search(0, 0, masks.data());
  return std::max(result, 1);
}

int main() {
  for (int length = 0; length <= 8; length++) {
    completeMask[length] = static_cast<uint16_t>((1u << (length + 1)) - 1);
  }
  int datasetCount;
  if (std::scanf("%d", &datasetCount) != 1) return 0;
  int line = std::fgetc(stdin);
  while (line != '\n' && line != EOF) line = std::fgetc(stdin);
  for (int dataset = 0; dataset < datasetCount; dataset++) {
    fileCount = 0;
    char buffer[64];
    while (std::fgets(buffer, sizeof(buffer), stdin)) {
      int length = static_cast<int>(std::strlen(buffer));
      while (length > 0 && (buffer[length - 1] == '\n' || buffer[length - 1] == '\r')) {
        buffer[--length] = 0;
      }
      if (length == 0) {
        if (fileCount > 0) break;
        continue;
      }
      bool blank = true;
      for (int position = 0; position < length; position++) {
        if (buffer[position] != ' ' && buffer[position] != '\t') {
          blank = false;
          break;
        }
      }
      if (blank) {
        if (fileCount > 0) break;
        continue;
      }
      if (fileCount == maxFiles) break;
      int signPosition = length - 1;
      while (signPosition > 0 && (buffer[signPosition] == ' ' || buffer[signPosition] == '\t')) {
        signPosition--;
      }
      int nameEnd = signPosition;
      while (nameEnd > 0 && (buffer[nameEnd - 1] == ' ' || buffer[nameEnd - 1] == '\t')) {
        nameEnd--;
      }
      File &file = files[fileCount];
      file.length = nameEnd;
      std::memcpy(file.text, buffer, file.length);
      file.text[file.length] = 0;
      deletable[fileCount] = buffer[signPosition] == '+';
      std::memset(characterMask[fileCount], 0, sizeof(characterMask[fileCount]));
      for (int position = 0; position < file.length; position++) {
        characterMask[fileCount][static_cast<unsigned char>(file.text[position])] |=
            static_cast<uint16_t>(1u << position);
      }
      fileCount++;
    }
    std::printf("%d\n", solveDataset());
  }
  return 0;
}
