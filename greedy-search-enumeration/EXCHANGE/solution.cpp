#pragma GCC optimize("O3")
#include <cstdio>
#include <cstddef>
#include <algorithm>
#include <vector>
#include <sys/stat.h>
#include <unistd.h>

namespace
{
const size_t readChunkBytes = size_t(1) << 16;
const size_t outputBlockBytes = size_t(1) << 17;

double powerOfTen[19] = {
    1.0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9,
    1e10, 1e11, 1e12, 1e13, 1e14, 1e15, 1e16, 1e17, 1e18};

struct TokenScanner
{
  const char *cursor;
  const char *finish;

  void skipBlanks()
  {
    while (cursor < finish && static_cast<unsigned char>(*cursor) <= ' ')
      ++cursor;
  }

  long long readInteger()
  {
    skipBlanks();
    long long value = 0;
    while (cursor < finish && *cursor >= '0' && *cursor <= '9')
    {
      value = value * 10 + (*cursor - '0');
      ++cursor;
    }
    return value;
  }

  double readReal()
  {
    skipBlanks();
    bool negative = false;
    if (cursor < finish && (*cursor == '-' || *cursor == '+'))
    {
      negative = (*cursor == '-');
      ++cursor;
    }
    unsigned long long mantissa = 0;
    int fractionDigits = 0;
    while (cursor < finish && *cursor >= '0' && *cursor <= '9')
    {
      if (mantissa <= 1844674407370955161ULL)
        mantissa = mantissa * 10 + static_cast<unsigned long long>(*cursor - '0');
      ++cursor;
    }
    if (cursor < finish && *cursor == '.')
    {
      ++cursor;
      while (cursor < finish && *cursor >= '0' && *cursor <= '9')
      {
        if (mantissa <= 1844674407370955161ULL)
          mantissa = mantissa * 10 + static_cast<unsigned long long>(*cursor - '0');
        ++fractionDigits;
        ++cursor;
      }
    }
    double value = static_cast<double>(mantissa);
    while (fractionDigits > 18)
    {
      value /= powerOfTen[18];
      fractionDigits -= 18;
    }
    if (fractionDigits > 0)
      value /= powerOfTen[fractionDigits];
    if (cursor < finish && (*cursor == 'e' || *cursor == 'E'))
    {
      ++cursor;
      bool negativeExponent = false;
      if (cursor < finish && (*cursor == '-' || *cursor == '+'))
      {
        negativeExponent = (*cursor == '-');
        ++cursor;
      }
      int exponent = 0;
      while (cursor < finish && *cursor >= '0' && *cursor <= '9')
      {
        exponent = exponent * 10 + (*cursor - '0');
        ++cursor;
      }
      if (exponent > 0 && exponent <= 18)
        value = negativeExponent ? value / powerOfTen[exponent]
                                 : value * powerOfTen[exponent];
    }
    return negative ? -value : value;
  }
};

struct TradeDay
{
  double monePrice;
  double luckPrice;
  double shareLimit;
};

struct ReturnLine
{
  double slope;
  double intercept;
};

struct HullTree
{
  const double *coordinates;
  int firstLeaf;
  int coordinateCount;
  std::vector<ReturnLine> nodes;

  void reset(const double *values, int count)
  {
    coordinates = values;
    coordinateCount = count;
    int leafCount = 1;
    while (leafCount < count)
      leafCount <<= 1;
    firstLeaf = leafCount;
    nodes.assign(static_cast<size_t>(leafCount) * 2, ReturnLine{0.0, 0.0});
  }

  void insertLine(ReturnLine incoming)
  {
    int nodeIndex = 1;
    int leftIndex = 0;
    int rightIndex = coordinateCount - 1;
    while (true)
    {
      int middleIndex = (leftIndex + rightIndex) >> 1;
      double middleValue = coordinates[middleIndex];
      if (incoming.slope * middleValue + incoming.intercept >
          nodes[nodeIndex].slope * middleValue + nodes[nodeIndex].intercept)
        std::swap(nodes[nodeIndex], incoming);
      if (leftIndex == rightIndex)
        return;
      if (incoming.slope == nodes[nodeIndex].slope)
        return;
      if (incoming.slope > nodes[nodeIndex].slope)
      {
        nodeIndex = nodeIndex * 2 + 1;
        leftIndex = middleIndex + 1;
      }
      else
      {
        nodeIndex = nodeIndex * 2;
        rightIndex = middleIndex;
      }
    }
  }

  double queryBest(int pointIndex, double target) const
  {
    double best = 0.0;
    int nodeIndex = 1;
    int leftIndex = 0;
    int rightIndex = coordinateCount - 1;
    while (true)
    {
      double value = nodes[nodeIndex].slope * target + nodes[nodeIndex].intercept;
      if (value > best)
        best = value;
      if (leftIndex == rightIndex)
        return best;
      int middleIndex = (leftIndex + rightIndex) >> 1;
      if (pointIndex <= middleIndex)
      {
        nodeIndex = nodeIndex * 2;
        rightIndex = middleIndex;
      }
      else
      {
        nodeIndex = nodeIndex * 2 + 1;
        leftIndex = middleIndex + 1;
      }
    }
  }
};

int locateCoordinate(const double *values, int count, double target)
{
  int lowIndex = 0;
  int highIndex = count - 1;
  while (lowIndex <= highIndex)
  {
    int middleIndex = (lowIndex + highIndex) >> 1;
    double middleValue = values[middleIndex];
    if (middleValue == target)
      return middleIndex;
    if (middleValue < target)
      lowIndex = middleIndex + 1;
    else
      highIndex = middleIndex - 1;
  }
  return lowIndex < count ? lowIndex : count - 1;
}

bool loadStandardInput(std::vector<char> &storage)
{
  size_t capacity = readChunkBytes;
  struct stat info;
  if (fstat(STDIN_FILENO, &info) == 0 && info.st_size > 0)
    capacity = static_cast<size_t>(info.st_size) + readChunkBytes;
  storage.resize(capacity);
  size_t used = 0;
  while (true)
  {
    if (used + readChunkBytes > storage.size())
      storage.resize(storage.size() * 2);
    ssize_t got = ::read(STDIN_FILENO, storage.data() + used, storage.size() - used);
    if (got <= 0)
      break;
    used += static_cast<size_t>(got);
  }
  storage.resize(used + 1);
  storage[used] = '\0';
  return used > 0;
}
}

int main()
{
  std::vector<char> inputStorage;
  if (!loadStandardInput(inputStorage))
    return 0;
  TokenScanner scanner{inputStorage.data(),
                       inputStorage.data() + inputStorage.size() - 1};

  long long caseCount = scanner.readInteger();
  std::vector<TradeDay> days;
  std::vector<double> dayRatios;
  std::vector<double> coordinateStorage;
  HullTree tree;

  char outputBuffer[outputBlockBytes];
  size_t outputUsed = 0;

  for (long long caseIndex = 0; caseIndex < caseCount; ++caseIndex)
  {
    long long dayCount = scanner.readInteger();
    double cash = scanner.readReal();
    days.resize(static_cast<size_t>(dayCount));
    dayRatios.resize(static_cast<size_t>(dayCount));
    coordinateStorage.clear();
    for (long long dayIndex = 0; dayIndex < dayCount; ++dayIndex)
    {
      TradeDay &day = days[static_cast<size_t>(dayIndex)];
      day.monePrice = scanner.readReal();
      day.luckPrice = scanner.readReal();
      day.shareLimit = scanner.readReal();
      if (day.luckPrice > 0.0)
      {
        double ratio = day.monePrice / day.luckPrice;
        dayRatios[static_cast<size_t>(dayIndex)] = ratio;
        coordinateStorage.push_back(ratio);
      }
    }

    std::sort(coordinateStorage.begin(), coordinateStorage.end());
    size_t uniqueCount = 0;
    for (size_t index = 0; index < coordinateStorage.size(); ++index)
      if (index == 0 || coordinateStorage[index] != coordinateStorage[uniqueCount - 1])
        coordinateStorage[uniqueCount++] = coordinateStorage[index];
    coordinateStorage.resize(uniqueCount);
    int coordinateCount = static_cast<int>(uniqueCount);
    if (coordinateCount > 0)
      tree.reset(coordinateStorage.data(), coordinateCount);

    double highestSlope = 0.0;
    for (long long dayIndex = 0; dayIndex < dayCount; ++dayIndex)
    {
      const TradeDay &day = days[static_cast<size_t>(dayIndex)];
      double candidateCash = cash;
      if (day.luckPrice > 0.0)
      {
        if (coordinateCount > 0)
        {
          double target = dayRatios[static_cast<size_t>(dayIndex)];
          int pointIndex = locateCoordinate(coordinateStorage.data(), coordinateCount,
                                            target);
          double soldCash = tree.queryBest(pointIndex, target) * day.luckPrice;
          if (soldCash > candidateCash)
            candidateCash = soldCash;
        }
      }
      else if (day.monePrice > 0.0)
      {
        double soldCash = highestSlope * day.monePrice;
        if (soldCash > candidateCash)
          candidateCash = soldCash;
      }
      cash = candidateCash;

      double exchangeValue = day.monePrice * day.shareLimit + day.luckPrice;
      if (exchangeValue > 0.0 && cash > 0.0)
      {
        double intercept = cash / exchangeValue;
        double slope = intercept * day.shareLimit;
        if (slope > highestSlope)
          highestSlope = slope;
        if (coordinateCount > 0)
          tree.insertLine(ReturnLine{slope, intercept});
      }
    }

    if (outputUsed + 64 > outputBlockBytes)
    {
      std::fwrite(outputBuffer, 1, outputUsed, stdout);
      outputUsed = 0;
    }
    int written = std::snprintf(outputBuffer + outputUsed, outputBlockBytes - outputUsed,
                                "%.3f\n", cash);
    if (written > 0)
      outputUsed += static_cast<size_t>(written);
  }

  std::fwrite(outputBuffer, 1, outputUsed, stdout);
  return 0;
}
