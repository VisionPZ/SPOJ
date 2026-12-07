# EXCHANGE — Exchange (SPOJ)

<https://www.spoj.com/problems/EXCHANGE/>

## Problem

You start with `S` cash and see `n` days of prices. On any day you may turn all cash into two goods, Mone and Luck, or turn goods back into cash at that day's prices. A purchase on day j splits the money in the fixed proportion the statement allows: the Mone part is Rate_j times the Luck part, and the prices a_j and b_j decide how many units the money buys. Report the largest cash reachable after the last day.

The first line gives the number of cases, at most five. Each case starts with n and the starting cash S, then n lines hold a, b and Rate for one day. Print one number with three decimals per case.

| item | bound |
|---|---|
| cases | at most 5 |
| days n | 1 to 100000 |
| a and b | 0 to 10 |
| Rate | 0 to 100 |
| answer | below 1000000000 |
| judge limit | 1000 ms |

Five hundred thousand days in one file drive the design, so the sweep must stay near linear in the day count.

Sample input:

```
1
3 100
1 1 1
1 2 2
2 2 3
```

Sample output:

```
225.000
```

## Idea

A purchase on day j and a sale on day i form a pair, and two numbers describe the whole pair. Keep the best cash after every day in `cash`. Buying on day j with the cash C available at that moment gives Mone = C times Rate divided by the sum a times Rate plus b, and Luck = C divided by the same sum. Selling on day i returns a_i times Mone plus b_i times Luck.

Divide that return by b_i and every purchase becomes a straight line: slope = C times Rate divided by the sum, intercept = C divided by the sum, asked at x = a_i divided by b_i. Each day adds one line and asks one maximum, so a Li Chao tree over the sorted distinct ratios answers each question along one root to leaf path. Checking every buy day against every sell day is quadratic and misses the limit.

## Why It Works

1. A purchase is a fixed split of the money, so one slope and one intercept carry everything a later day needs from that purchase.
2. Selling on day i scores slope times x plus intercept at x = a_i/b_i, then multiplies by b_i, and that product is the cash the pair returns.
3. The cash after day i is the best of the old cash and the best line at x_i, so holding cash needs no extra state.
4. The Li Chao insert keeps the better line at the middle coordinate and pushes the other line to the side where it can still win, so every line stays reachable on the path to the coordinate where it is best.
5. Equal ratios share one coordinate, so duplicate days cost one slot and the tree height stays at the logarithm of the day count.

| term | meaning |
|---|---|
| `TradeDay` | the three numbers of one day |
| `ReturnLine` | slope and intercept of one purchase |
| `HullTree` | Li Chao tree over the sorted ratios |
| `coordinates` | sorted distinct values of a divided by b |
| `highestSlope` | largest slope seen, used when b equals zero |
| `cash` | best cash after the current day |

Each day adds one line and asks one question.

A trace of the sample, printed by the generator script:

```
day  a  b  Rate  cash after day
1    1  1  1     100.000
2    1  2  2     150.000
3    2  2  3     225.000
```

Day 1 buys 50 Mone and 50 Luck. Day 2 sells that holding for 150 cash and buys again on the same day, which gives 75 Mone and 37.5 Luck. Day 3 sells for 225, the sample answer.

## Code

**Number scanner.** One pass over the whole stream, then a sign, digits, a dot and an exponent per number.

```cpp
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
```

The scanner reads bytes in place, so no token is copied and no memory is allocated per number.

**Lines and the tree.** A line holds one purchase, and the tree keeps the best line per interval.

```cpp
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
```

The insert compares two lines at one coordinate and walks into the half where the loser can still win, so each insert costs one path of the tree.

**Day sweep.** Every case resets the tree, queries once per day and then adds the line of that day.

```cpp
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
```

The sweep touches each day once, and a zero b value falls back to the largest slope seen.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over the bytes | one input buffer |
| parse | one scan per number | no token copies |
| coordinate sort | one sort per case | one ratio array |
| day sweep | one insert and one query per day | four tree slots per ratio |
| output | one line per case | one block buffer |

| measure | Big O |
|---|---|
| time | O(n log n) per case |
| space | O(n) per case |

The quadratic pair scan becomes one logarithmic tree walk per day, which keeps the worst legal file far inside the judge limit.
