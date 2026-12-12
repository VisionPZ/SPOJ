#include <cstdio>
#include <vector>

static int sectorCount;
static long long* fenwick;
static int* showerLeft;
static int* showerRight;
static long long* showerAmount;
static int* stateStart;
static int* groupedSectors;
static long long* remaining;
static int* answer;
static int* ids;

static inline void addRange(int left, int right, long long value) {
  int first = left;
  int second = right + 1;
  long long firstValue = value;
  long long secondValue = -value;
  while (first <= sectorCount || second <= sectorCount) {
    if (first == second) break;
    if (second > sectorCount || (first <= sectorCount && first < second)) {
      fenwick[first] += firstValue;
      first += first & -first;
    } else {
      fenwick[second] += secondValue;
      second += second & -second;
    }
  }
}

static inline void apply(int time, long long sign) {
  long long value = sign * showerAmount[time];
  if (showerLeft[time] <= showerRight[time]) {
    addRange(showerLeft[time], showerRight[time], value);
  } else {
    addRange(showerLeft[time], sectorCount, value);
    addRange(1, showerRight[time], value);
  }
}

static inline long long query(int index) {
  long long total = 0;
  while (index > 0) {
    total += fenwick[index];
    index -= index & -index;
  }
  return total;
}

static void solve(int low, int high, int begin, int end) {
  if (begin >= end) return;
  if (low == high) {
    for (int index = begin; index < end; index++) answer[ids[index]] = low;
    return;
  }
  int mid = low + (high - low) / 2;
  for (int time = low; time <= mid; time++) apply(time, 1);
  int leftEnd = begin;
  int rightEnd = end;
  int index = begin;
  while (index < rightEnd) {
    int id = ids[index];
    long long collected = 0;
    for (int position = stateStart[id]; position < stateStart[id + 1]; position++) {
      collected += query(groupedSectors[position]);
      if (collected >= remaining[id]) break;
    }
    if (collected >= remaining[id]) {
      int swapped = ids[leftEnd];
      ids[leftEnd] = id;
      ids[index] = swapped;
      leftEnd++;
      index++;
    } else {
      remaining[id] -= collected;
      rightEnd--;
      int swapped = ids[rightEnd];
      ids[rightEnd] = id;
      ids[index] = swapped;
    }
  }
  for (int time = low; time <= mid; time++) apply(time, -1);
  solve(low, mid, begin, leftEnd);
  solve(mid + 1, high, leftEnd, end);
}

int main() {
  int stateCount;
  int totalSectors;
  if (std::scanf("%d %d", &stateCount, &totalSectors) != 2) return 0;
  sectorCount = totalSectors;
  std::vector<int> owner(totalSectors + 1);
  for (int sector = 1; sector <= totalSectors; sector++) {
    if (std::scanf("%d", &owner[sector]) != 1) return 0;
  }
  std::vector<long long> need(stateCount + 1);
  for (int state = 1; state <= stateCount; state++) {
    if (std::scanf("%lld", &need[state]) != 1) return 0;
  }
  int showerCount;
  if (std::scanf("%d", &showerCount) != 1) return 0;
  std::vector<int> leftStorage(showerCount + 1);
  std::vector<int> rightStorage(showerCount + 1);
  std::vector<long long> amountStorage(showerCount + 1);
  for (int time = 1; time <= showerCount; time++) {
    if (std::scanf("%d %d %lld", &leftStorage[time], &rightStorage[time],
                   &amountStorage[time]) != 3) {
      return 0;
    }
  }
  showerLeft = leftStorage.data();
  showerRight = rightStorage.data();
  showerAmount = amountStorage.data();
  std::vector<int> startStorage(stateCount + 2, 0);
  for (int sector = 1; sector <= totalSectors; sector++) startStorage[owner[sector] + 1]++;
  for (int state = 1; state <= stateCount + 1; state++) {
    startStorage[state] += startStorage[state - 1];
  }
  std::vector<int> position(startStorage.begin(), startStorage.end() - 1);
  std::vector<int> groupedStorage(totalSectors);
  for (int sector = 1; sector <= totalSectors; sector++) {
    groupedStorage[position[owner[sector]]++] = sector;
  }
  stateStart = startStorage.data();
  groupedSectors = groupedStorage.data();
  std::vector<long long> difference(totalSectors + 2, 0);
  for (int time = 1; time <= showerCount; time++) {
    int left = showerLeft[time];
    int right = showerRight[time];
    long long amount = showerAmount[time];
    if (left <= right) {
      difference[left] += amount;
      difference[right + 1] -= amount;
    } else {
      difference[left] += amount;
      difference[1] += amount;
      difference[right + 1] -= amount;
    }
  }
  std::vector<long long> totalPerSector(totalSectors + 1, 0);
  for (int sector = 1; sector <= totalSectors; sector++) {
    totalPerSector[sector] = totalPerSector[sector - 1] + difference[sector];
  }
  std::vector<long long> totalPerState(stateCount + 1, 0);
  for (int sector = 1; sector <= totalSectors; sector++) {
    int state = owner[sector];
    if (totalPerState[state] < need[state]) totalPerState[state] += totalPerSector[sector];
  }
  std::vector<int> answerStorage(stateCount + 1, 0);
  std::vector<long long> remainingStorage(need.begin(), need.end());
  std::vector<int> idStorage;
  idStorage.reserve(stateCount);
  for (int state = 1; state <= stateCount; state++) {
    if (totalPerState[state] >= remainingStorage[state]) idStorage.push_back(state);
  }
  std::vector<long long> fenwickStorage(totalSectors + 1, 0);
  answer = answerStorage.data();
  remaining = remainingStorage.data();
  ids = idStorage.data();
  fenwick = fenwickStorage.data();
  if (!idStorage.empty()) solve(1, showerCount, 0, static_cast<int>(idStorage.size()));
  for (int state = 1; state <= stateCount; state++) {
    if (answer[state] == 0) {
      std::printf("NIE\n");
    } else {
      std::printf("%d\n", answer[state]);
    }
  }
  return 0;
}
