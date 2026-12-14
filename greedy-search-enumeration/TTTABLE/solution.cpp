#include <algorithm>
#include <cstdio>
#include <vector>

static bool readInt(int &value) {
  return std::scanf("%d", &value) == 1;
}

static bool readTime(int &minutes) {
  int hours = 0;
  int mins = 0;
  if (std::scanf("%d:%d", &hours, &mins) != 2) return false;
  minutes = hours * 60 + mins;
  return true;
}

static int freshTrains(const std::vector<int> &departures,
                       const std::vector<int> &ready) {
  std::vector<int> sortedDepartures = departures;
  std::vector<int> sortedReady = ready;
  std::sort(sortedDepartures.begin(), sortedDepartures.end());
  std::sort(sortedReady.begin(), sortedReady.end());
  std::size_t available = 0;
  int fresh = 0;
  for (int departure : sortedDepartures) {
    if (available < sortedReady.size() && sortedReady[available] <= departure) {
      ++available;
    } else {
      ++fresh;
    }
  }
  return fresh;
}

int main() {
  int caseCount = 0;
  if (!readInt(caseCount)) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; ++caseIndex) {
    int turnaround = 0;
    if (!readInt(turnaround)) return 0;
    int countA = 0;
    int countB = 0;
    if (!readInt(countA) || !readInt(countB)) return 0;
    std::vector<int> departFromA;
    std::vector<int> readyAtA;
    std::vector<int> departFromB;
    std::vector<int> readyAtB;
    for (int trip = 0; trip < countA; ++trip) {
      int departure = 0;
      int arrival = 0;
      if (!readTime(departure) || !readTime(arrival)) return 0;
      departFromA.push_back(departure);
      readyAtB.push_back(arrival + turnaround);
    }
    for (int trip = 0; trip < countB; ++trip) {
      int departure = 0;
      int arrival = 0;
      if (!readTime(departure) || !readTime(arrival)) return 0;
      departFromB.push_back(departure);
      readyAtA.push_back(arrival + turnaround);
    }
    int startA = freshTrains(departFromA, readyAtA);
    int startB = freshTrains(departFromB, readyAtB);
    std::printf("Case #%d: %d %d\n", caseIndex, startA, startB);
  }
  return 0;
}
