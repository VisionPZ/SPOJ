#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <vector>

const int coordOffset = 1000000;
const int maxCoord = 2000000;
const int bitsetWords = (maxCoord >> 5) + 1;
const unsigned int hashCapacity = 1u << 19;
const unsigned int hashMask = hashCapacity - 1u;
const std::size_t inputChunkBytes = 1u << 18;

struct Point {
  int y;
  int x;
};

struct RowSpan {
  int y;
  int start;
  int end;
};

bool comparePointByYX(const Point& first, const Point& second) {
  if (first.y != second.y) return first.y < second.y;
  return first.x < second.x;
}

class RowSizeGreater {
 public:
  explicit RowSizeGreater(const std::vector<RowSpan>& rows) : rows_(rows) {}

  bool operator()(int firstIndex, int secondIndex) const {
    int firstSize = rows_[firstIndex].end - rows_[firstIndex].start;
    int secondSize = rows_[secondIndex].end - rows_[secondIndex].start;
    if (firstSize != secondSize) return firstSize > secondSize;
    return rows_[firstIndex].y < rows_[secondIndex].y;
  }

 private:
  const std::vector<RowSpan>& rows_;
};

class InputReader {
 public:
  InputReader() : buffer_(inputChunkBytes), position_(0), length_(0) {}

  bool nextInt(int& value) {
    int ch = readByte();
    while (ch != -1 && ch != '-' && ch != '+' && (ch < '0' || ch > '9')) {
      ch = readByte();
    }
    if (ch == -1) return false;
    bool negative = false;
    if (ch == '-' || ch == '+') {
      negative = (ch == '-');
      ch = readByte();
    }
    int result = 0;
    while (ch >= '0' && ch <= '9') {
      result = result * 10 + (ch - '0');
      ch = readByte();
    }
    value = negative ? -result : result;
    return true;
  }

 private:
  int readByte() {
    if (position_ == length_) {
      length_ = std::fread(&buffer_[0], 1, buffer_.size(), stdin);
      position_ = 0;
      if (length_ == 0) return -1;
    }
    return static_cast<unsigned char>(buffer_[position_++]);
  }

  std::vector<char> buffer_;
  std::size_t position_;
  std::size_t length_;
};

unsigned int mixBits(unsigned int value) {
  value ^= value >> 16;
  value *= 0x7feb352du;
  value ^= value >> 15;
  value *= 0x846ca68bu;
  value ^= value >> 16;
  return value;
}

unsigned int hashCoords(int coordX, int coordY, unsigned int salt) {
  unsigned int combined = static_cast<unsigned int>(coordX) * 0x9e3779b1u;
  combined ^= static_cast<unsigned int>(coordY) * 0x85ebca77u + salt;
  return mixBits(combined) & hashMask;
}

void hashInsert(std::vector<int>& tableX,
                std::vector<int>& tableY,
                int coordX,
                int coordY,
                unsigned int salt) {
  unsigned int slot = hashCoords(coordX, coordY, salt);
  while (tableY[slot] != -1) {
    slot = (slot + 1u) & hashMask;
  }
  tableX[slot] = coordX;
  tableY[slot] = coordY;
}

bool hashContains(const std::vector<int>& tableX,
                  const std::vector<int>& tableY,
                  int coordX,
                  int coordY,
                  unsigned int salt) {
  unsigned int slot = hashCoords(coordX, coordY, salt);
  while (tableY[slot] != -1) {
    if (tableX[slot] == coordX && tableY[slot] == coordY) {
      return true;
    }
    slot = (slot + 1u) & hashMask;
  }
  return false;
}

void writeAnswer(unsigned int answer) {
  char outputBuffer[32];
  std::size_t digitCount = 0;
  if (answer == 0u) {
    outputBuffer[digitCount++] = '0';
  } else {
    char reversed[32];
    std::size_t revCount = 0;
    while (answer > 0u) {
      reversed[revCount++] = static_cast<char>('0' + (answer % 10u));
      answer /= 10u;
    }
    while (revCount > 0u) {
      outputBuffer[digitCount++] = reversed[--revCount];
    }
  }
  outputBuffer[digitCount++] = '\n';
  std::fwrite(outputBuffer, 1, digitCount, stdout);
}

int main() {
  InputReader reader;
  int pointCount = 0;
  if (!reader.nextInt(pointCount)) {
    return 0;
  }
  if (pointCount < 4) {
    writeAnswer(0u);
    return 0;
  }

  std::vector<Point> points(static_cast<std::size_t>(pointCount));
  unsigned int hashSalt = static_cast<unsigned int>(pointCount) * 0x9e3779b1u;
  for (int idx = 0; idx < pointCount; ++idx) {
    int rawX = 0;
    int rawY = 0;
    reader.nextInt(rawX);
    reader.nextInt(rawY);
    int shiftedX = rawX + coordOffset;
    int shiftedY = rawY + coordOffset;
    points[static_cast<std::size_t>(idx)].x = shiftedX;
    points[static_cast<std::size_t>(idx)].y = shiftedY;
    hashSalt = hashSalt * 131u + static_cast<unsigned int>(shiftedX);
    hashSalt ^= static_cast<unsigned int>(shiftedY) * 0x85ebca77u;
  }

  std::sort(points.begin(), points.end(), comparePointByYX);

  int heavyThreshold = 1;
  while (heavyThreshold * heavyThreshold < pointCount) {
    ++heavyThreshold;
  }
  if (heavyThreshold < 2) {
    heavyThreshold = 2;
  }

  std::vector<RowSpan> rows;
  rows.reserve(static_cast<std::size_t>(pointCount / 2 + 1));
  std::vector<unsigned char> rowKind(static_cast<std::size_t>(maxCoord + 1), 0);
  std::vector<int> heavyRows;
  std::vector<int> lightRows;
  std::vector<int> tableX(hashCapacity, 0);
  std::vector<int> tableY(hashCapacity, -1);

  int maxLightRowY = 0;
  int startIdx = 0;
  while (startIdx < pointCount) {
    int currentY = points[static_cast<std::size_t>(startIdx)].y;
    int endIdx = startIdx + 1;
    while (endIdx < pointCount &&
           points[static_cast<std::size_t>(endIdx)].y == currentY) {
      ++endIdx;
    }
    int rowLength = endIdx - startIdx;
    if (rowLength >= 2) {
      int rowIndex = static_cast<int>(rows.size());
      RowSpan span;
      span.y = currentY;
      span.start = startIdx;
      span.end = endIdx;
      rows.push_back(span);
      if (rowLength >= heavyThreshold) {
        rowKind[static_cast<std::size_t>(currentY)] = 2;
        heavyRows.push_back(rowIndex);
      } else {
        rowKind[static_cast<std::size_t>(currentY)] = 1;
        lightRows.push_back(rowIndex);
        if (currentY > maxLightRowY) {
          maxLightRowY = currentY;
        }
        for (int pos = startIdx; pos < endIdx; ++pos) {
          hashInsert(tableX,
                     tableY,
                     points[static_cast<std::size_t>(pos)].x,
                     currentY,
                     hashSalt);
        }
      }
    }
    startIdx = endIdx;
  }

  unsigned int squareCount = 0u;

  std::size_t lightCount = lightRows.size();
  for (std::size_t listPos = 0; listPos < lightCount; ++listPos) {
    const RowSpan& row = rows[static_cast<std::size_t>(lightRows[listPos])];
    int rowY = row.y;
    for (int leftIdx = row.start; leftIdx < row.end; ++leftIdx) {
      int leftX = points[static_cast<std::size_t>(leftIdx)].x;
      for (int rightIdx = leftIdx + 1; rightIdx < row.end; ++rightIdx) {
        int rightX = points[static_cast<std::size_t>(rightIdx)].x;
        int upperY = rowY + (rightX - leftX);
        if (upperY > maxLightRowY) {
          break;
        }
        if (rowKind[static_cast<std::size_t>(upperY)] != 1) {
          continue;
        }
        if (hashContains(tableX, tableY, leftX, upperY, hashSalt) &&
            hashContains(tableX, tableY, rightX, upperY, hashSalt)) {
          ++squareCount;
        }
      }
    }
  }

  if (!heavyRows.empty()) {
    std::sort(heavyRows.begin(), heavyRows.end(), RowSizeGreater(rows));
    std::vector<unsigned int> inRow(static_cast<std::size_t>(bitsetWords), 0u);
    std::size_t rowCount = rows.size();
    std::size_t heavyCount = heavyRows.size();

    for (std::size_t heavyPos = 0; heavyPos < heavyCount; ++heavyPos) {
      const RowSpan& heavyRow =
          rows[static_cast<std::size_t>(heavyRows[heavyPos])];
      int heavyY = heavyRow.y;
      int minHeavyX = points[static_cast<std::size_t>(heavyRow.start)].x;
      int maxHeavyX = points[static_cast<std::size_t>(heavyRow.end - 1)].x;
      int heavySpan = maxHeavyX - minHeavyX;

      for (int pos = heavyRow.start; pos < heavyRow.end; ++pos) {
        unsigned int coordX =
            static_cast<unsigned int>(points[static_cast<std::size_t>(pos)].x);
        inRow[coordX >> 5] |= 1u << (coordX & 31u);
      }

      rowKind[static_cast<std::size_t>(heavyY)] = 3;

      for (std::size_t otherPos = 0; otherPos < rowCount; ++otherPos) {
        const RowSpan& otherRow = rows[otherPos];
        int otherY = otherRow.y;
        if (rowKind[static_cast<std::size_t>(otherY)] == 3) {
          continue;
        }
        int side = otherY > heavyY ? otherY - heavyY : heavyY - otherY;
        if (side > heavySpan) {
          continue;
        }
        int minOtherX = points[static_cast<std::size_t>(otherRow.start)].x;
        int maxOtherX = points[static_cast<std::size_t>(otherRow.end - 1)].x;
        if (side > maxOtherX - minOtherX) {
          continue;
        }
        if (maxOtherX < minHeavyX || minOtherX > maxHeavyX) {
          continue;
        }

        int rightIdx = otherRow.start;
        for (int leftIdx = otherRow.start; leftIdx < otherRow.end; ++leftIdx) {
          int leftX = points[static_cast<std::size_t>(leftIdx)].x;
          if (leftX < minHeavyX) {
            continue;
          }
          int rightX = leftX + side;
          if (rightX > maxHeavyX) {
            break;
          }
          unsigned int uLeft = static_cast<unsigned int>(leftX);
          if (((inRow[uLeft >> 5] >> (uLeft & 31u)) & 1u) == 0u) {
            continue;
          }
          unsigned int uRight = static_cast<unsigned int>(rightX);
          if (((inRow[uRight >> 5] >> (uRight & 31u)) & 1u) == 0u) {
            continue;
          }
          while (rightIdx < otherRow.end &&
                 points[static_cast<std::size_t>(rightIdx)].x < rightX) {
            ++rightIdx;
          }
          if (rightIdx < otherRow.end &&
              points[static_cast<std::size_t>(rightIdx)].x == rightX) {
            ++squareCount;
          }
        }
      }

      for (int pos = heavyRow.start; pos < heavyRow.end; ++pos) {
        unsigned int coordX =
            static_cast<unsigned int>(points[static_cast<std::size_t>(pos)].x);
        inRow[coordX >> 5] = 0u;
      }
    }
  }

  writeAnswer(squareCount);
  return 0;
}
