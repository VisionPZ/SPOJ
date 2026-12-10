#include <cstdio>
#include <cstdlib>
#include <cctype>
#include <cmath>
#include <set>
#include <string>
#include <vector>
#include <utility>
#include <algorithm>
using namespace std;

const double PI = acos(-1.0);
const long double TWO_PI = acosl(-1.0L) * 2.0L;
const long double TWO_PI_FRACTION = TWO_PI - 6.0L;
const int SMALL_REMAINDER = 200;
const int CANDIDATE_REACH = 4;

struct TestCase {
  int firstFunction;
  int secondFunction;
  int thirdFunction;
  int direction;
  int total;
};

int maxTotal;
vector<double> sineValue;
vector<double> cosineValue;
vector<long double> peakFraction;

void prepareFractions() {
  int largestPeakIndex = (int)((long double)maxTotal / TWO_PI) + 4;
  peakFraction.assign(largestPeakIndex + 1, 0.0L);
  for (int index = 0; index <= largestPeakIndex; index++) {
    long double raw = fmodl((long double)index * TWO_PI_FRACTION, 1.0L);
    if (raw < 0) raw += 1.0L;
    peakFraction[index] = raw;
  }
}

void pairPhase(int secondFunction, int thirdFunction, int remainder, long double &phase, bool &sineType) {
  long double r = remainder;
  if (secondFunction == 0 && thirdFunction == 0) {
    long double amplitude = 2.0L * sinl(r / 2.0L);
    phase = fmodl(r / 2.0L + (amplitude < 0 ? (long double)PI : 0.0L), TWO_PI);
    sineType = false;
  } else if (secondFunction == 1 && thirdFunction == 1) {
    long double amplitude = 2.0L * cosl(r / 2.0L);
    phase = fmodl(r / 2.0L + (amplitude < 0 ? (long double)PI : 0.0L), TWO_PI);
    sineType = false;
  } else {
    long double delta = atan2l(cosl(r), 1.0L + sinl(r));
    phase = fmodl(-delta, TWO_PI);
    if (phase < 0) phase += TWO_PI;
    sineType = secondFunction == 0 && thirdFunction == 1;
  }
}

void computePairExtremum(int secondFunction, int thirdFunction, int direction, int limit, vector<double> &extremum) {
  extremum.assign(limit + 1, 0.0);
  const vector<double> &secondValue = secondFunction == 0 ? sineValue : cosineValue;
  const vector<double> &thirdValue = thirdFunction == 0 ? sineValue : cosineValue;
  set<pair<long double, int> > activeFractions;
  activeFractions.insert(make_pair(1.0L - peakFraction[1], -1));
  int insertedPeak = -1;
  for (int remainder = 2; remainder <= limit; remainder++) {
    int peakLimit = (int)((long double)(remainder - 1) / TWO_PI) + 1;
    while (insertedPeak < peakLimit) {
      insertedPeak++;
      activeFractions.insert(make_pair(peakFraction[insertedPeak], insertedPeak));
    }
    if (remainder <= SMALL_REMAINDER) {
      double best = direction == 0 ? -1e100 : 1e100;
      for (int second = 1; second <= remainder - 1; second++) {
        double value = secondValue[second] + thirdValue[remainder - second];
        if (direction == 0 ? value > best : value < best) best = value;
      }
      extremum[remainder] = best;
      continue;
    }
    long double phase;
    bool sineType;
    pairPhase(secondFunction, thirdFunction, remainder, phase, sineType);
    long double target = sineType ? (long double)PI / 2.0L : 0.0L;
    if (direction == 1) target += (long double)PI;
    long double shifted = phase + target;
    long double unit = shifted - floorl(shifted);
    long double wanted = 1.0L - unit;
    if (wanted >= 1.0L) wanted -= 1.0L;
    double best = secondValue[1] + thirdValue[remainder - 1];
    double edgeValue = secondValue[remainder - 1] + thirdValue[1];
    if (direction == 0 ? edgeValue > best : edgeValue < best) best = edgeValue;
    set<pair<long double, int> >::iterator center = activeFractions.lower_bound(make_pair(wanted, -1000000000));
    set<pair<long double, int> >::iterator forward = center;
    if (forward == activeFractions.end()) forward = activeFractions.begin();
    set<pair<long double, int> >::iterator backward = forward;
    if (backward == activeFractions.begin()) { backward = activeFractions.end(); --backward; }
    else --backward;
    pair<long double, int> candidates[32];
    int candidateCount = 0;
    for (int step = 0; step < 2 * CANDIDATE_REACH; step++) {
      if (step % 2 == 0) {
        candidates[candidateCount++] = *forward;
        if (forward == activeFractions.end()) forward = activeFractions.begin(); else ++forward;
      } else {
        candidates[candidateCount++] = *backward;
        if (backward == activeFractions.begin()) { backward = activeFractions.end(); --backward; }
        else --backward;
      }
    }
    long double bestDistance = 1.0L;
    for (int index = 0; index < candidateCount; index++) {
      long double gap = fabsl(candidates[index].first - wanted);
      bestDistance = min(bestDistance, min(gap, 1.0L - gap));
    }
    if (min(wanted, 1.0L - wanted) < bestDistance) {
      set<pair<long double, int> >::iterator low = activeFractions.begin();
      for (int index = 0; index < 8 && low != activeFractions.end(); index++, ++low) candidates[candidateCount++] = *low;
      set<pair<long double, int> >::reverse_iterator high = activeFractions.rbegin();
      for (int index = 0; index < 8 && high != activeFractions.rend(); index++, ++high) candidates[candidateCount++] = *high;
    }
    for (int index = 0; index < candidateCount; index++) {
      long long second = llroundl(shifted + TWO_PI * (long double)candidates[index].second);
      if (second >= 1 && second <= remainder - 1) {
        double value = secondValue[(int)second] + thirdValue[remainder - (int)second];
        if (direction == 0 ? value > best : value < best) best = value;
      }
    }
    extremum[remainder] = best;
  }
}

vector<char> inputBytes;

bool nextToken(int &position, const char *&start, int &length) {
  while (position < (int)inputBytes.size() && isspace((unsigned char)inputBytes[position])) position++;
  if (position >= (int)inputBytes.size()) return false;
  start = &inputBytes[position];
  while (position < (int)inputBytes.size() && !isspace((unsigned char)inputBytes[position])) position++;
  length = (int)(&inputBytes[position] - start);
  return true;
}

int functionCode(const char *token) {
  return token[0] == 's' ? 0 : 1;
}

int main() {
  char buffer[1 << 16];
  size_t got;
  while ((got = fread(buffer, 1, sizeof(buffer), stdin)) > 0) inputBytes.insert(inputBytes.end(), buffer, buffer + got);
  inputBytes.push_back(0);
  int position = 0;
  const char *token;
  int tokenLength;
  nextToken(position, token, tokenLength);
  int caseCount = atoi(token);
  vector<TestCase> cases(caseCount);
  maxTotal = 3;
  for (int index = 0; index < caseCount; index++) {
    nextToken(position, token, tokenLength);
    cases[index].firstFunction = functionCode(token);
    nextToken(position, token, tokenLength);
    cases[index].secondFunction = functionCode(token);
    nextToken(position, token, tokenLength);
    cases[index].thirdFunction = functionCode(token);
    nextToken(position, token, tokenLength);
    cases[index].direction = token[0] == 'm' && token[1] == 'a' ? 0 : 1;
    nextToken(position, token, tokenLength);
    cases[index].total = atoi(token);
    maxTotal = max(maxTotal, cases[index].total);
  }
  sineValue.assign(maxTotal + 2, 0.0);
  cosineValue.assign(maxTotal + 2, 0.0);
  for (int index = 1; index <= maxTotal + 1; index++) {
    sineValue[index] = sin((double)index);
    cosineValue[index] = cos((double)index);
  }
  prepareFractions();
  static vector<double> pairCache[2][2][2];
  static bool pairReady[2][2][2] = {};
  static int pairLimit[2][2][2] = {};
  for (int index = 0; index < caseCount; index++) {
    int second = cases[index].secondFunction;
    int third = cases[index].thirdFunction;
    int direction = cases[index].direction;
    pairLimit[second][third][direction] = max(pairLimit[second][third][direction], cases[index].total);
  }
  string output;
  output.reserve((size_t)caseCount * 16);
  char line[64];
  for (int index = 0; index < caseCount; index++) {
    int first = cases[index].firstFunction;
    int second = cases[index].secondFunction;
    int third = cases[index].thirdFunction;
    int direction = cases[index].direction;
    int total = cases[index].total;
    if (!pairReady[second][third][direction]) {
      computePairExtremum(second, third, direction, pairLimit[second][third][direction], pairCache[second][third][direction]);
      pairReady[second][third][direction] = true;
    }
    const vector<double> &firstValue = first == 0 ? sineValue : cosineValue;
    const vector<double> &pairValue = pairCache[second][third][direction];
    double answer = direction == 0 ? -1e100 : 1e100;
    for (int firstArgument = 1; firstArgument <= total - 2; firstArgument++) {
      double value = firstValue[firstArgument] + pairValue[total - firstArgument];
      if (direction == 0 ? value > answer : value < answer) answer = value;
    }
    snprintf(line, sizeof(line), "%.10f\n", answer);
    output += line;
  }
  fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
