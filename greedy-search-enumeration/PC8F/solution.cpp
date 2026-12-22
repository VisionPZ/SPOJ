#include <cstdio>
#include <cstring>
#include <algorithm>
#include <climits>
using namespace std;

static const int machineCount = 3;
static const int contestMinutes = 300;
static const int maxProblems = 15;
static const int loadRange = contestMinutes + 1;
static const int loadSquare = loadRange * loadRange;
static const long long infinitePenalty = (long long)1 << 60;

int problemTime[maxProblems];
int problemLabel[maxProblems];
int prefixTime[maxProblems + 1];
int solvedCount;

long long bestPenalty;
char bestSequence[maxProblems + 1];
int bestLength;

int groupJob[maxProblems][maxProblems];
int groupSize[machineCount];

int memoStamp[maxProblems + 1][loadSquare];
long long memoPenalty[maxProblems + 1][loadSquare];
int currentStamp;

inline long long suffixPenalty(int position, int firstLoad, int secondLoad) {
    if (position == solvedCount) return 0;
    int thirdLoad = prefixTime[position] - firstLoad - secondLoad;
    int cell = firstLoad * loadRange + secondLoad;
    if (memoStamp[position][cell] == currentStamp) return memoPenalty[position][cell];
    long long best = infinitePenalty;
    int loads[machineCount] = {firstLoad, secondLoad, thirdLoad};
    for (int machine = 0; machine < machineCount; ++machine) {
        if (machine > 0 && loads[machine] == loads[machine - 1]) continue;
        if (loads[machine] + problemTime[position] > contestMinutes) continue;
        int nextLoads[machineCount] = {firstLoad, secondLoad, thirdLoad};
        nextLoads[machine] += problemTime[position];
        sort(nextLoads, nextLoads + machineCount);
        long long rest = suffixPenalty(position + 1, nextLoads[0], nextLoads[1]);
        if (rest == infinitePenalty) continue;
        long long total = loads[machine] + problemTime[position] + rest;
        if (total < best) best = total;
    }
    memoStamp[position][cell] = currentStamp;
    memoPenalty[position][cell] = best;
    return best;
}

void collectSequence(char *sequence) {
    int eventCount = 0;
    int eventTime[maxProblems];
    int eventLabel[maxProblems];
    for (int group = 0; group < machineCount; ++group) {
        int load = 0;
        for (int index = 0; index < groupSize[group]; ++index) {
            int job = groupJob[group][index];
            load += problemTime[job];
            eventTime[eventCount] = load;
            eventLabel[eventCount] = problemLabel[job];
            ++eventCount;
        }
    }
    for (int left = 0; left < eventCount; ++left) {
        for (int right = left + 1; right < eventCount; ++right) {
            bool shouldSwap = eventTime[right] < eventTime[left] ||
                        (eventTime[right] == eventTime[left] && eventLabel[right] < eventLabel[left]);
            if (shouldSwap) {
                swap(eventTime[left], eventTime[right]);
                swap(eventLabel[left], eventLabel[right]);
            }
        }
    }
    for (int index = 0; index < eventCount; ++index) sequence[index] = char('A' + eventLabel[index]);
    sequence[eventCount] = 0;
}

void searchSchedule(int position, int firstLoad, int secondLoad, long long score, int largestGroup) {
    int thirdLoad = prefixTime[position] - firstLoad - secondLoad;
    int sortedLoads[machineCount] = {firstLoad, secondLoad, thirdLoad};
    sort(sortedLoads, sortedLoads + machineCount);
    long long bound = suffixPenalty(position, sortedLoads[0], sortedLoads[1]);
    if (bound == infinitePenalty) return;
    if (score + bound > bestPenalty) return;
    if (position == solvedCount) {
        char sequence[maxProblems + 1];
        collectSequence(sequence);
        if (bestLength == 0 || strcmp(sequence, bestSequence) < 0) {
            strcpy(bestSequence, sequence);
            bestLength = solvedCount;
        }
        return;
    }
    int loads[machineCount] = {firstLoad, secondLoad, thirdLoad};
    for (int group = 0; group <= largestGroup + 1 && group < machineCount; ++group) {
        if (loads[group] + problemTime[position] > contestMinutes) continue;
        bool sameLoadBefore = false;
        for (int earlier = 0; earlier < group; ++earlier)
            if (loads[earlier] == loads[group]) sameLoadBefore = true;
        if (sameLoadBefore) continue;
        loads[group] += problemTime[position];
        groupJob[group][groupSize[group]++] = position;
        searchSchedule(position + 1, loads[0], loads[1], score + loads[group],
                       largestGroup > group ? largestGroup : group);
        --groupSize[group];
        loads[group] = (group == 0 ? firstLoad : group == 1 ? secondLoad : thirdLoad);
    }
}

bool packSearch(int depth, int count, int firstLoad, int secondLoad, int thirdLoad) {
    if (depth == count) return true;
    int loads[machineCount] = {firstLoad, secondLoad, thirdLoad};
    for (int machine = 0; machine < machineCount; ++machine) {
        if (machine > 0 && loads[machine] == loads[machine - 1]) continue;
        if (loads[machine] + problemTime[depth] > contestMinutes) continue;
        int nextLoads[machineCount] = {firstLoad, secondLoad, thirdLoad};
        nextLoads[machine] += problemTime[depth];
        sort(nextLoads, nextLoads + machineCount);
        if (packSearch(depth + 1, count, nextLoads[0], nextLoads[1], nextLoads[2])) return true;
    }
    return false;
}

bool canPack(int count) {
    return packSearch(0, count, 0, 0, 0);
}

int main() {
    static char inputData[1 << 20];
    int inputLength = (int)fread(inputData, 1, sizeof(inputData), stdin);
    int scanPos = 0;
    auto nextInt = [&]() -> int {
        while (scanPos < inputLength && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) ++scanPos;
        int value = 0;
        while (scanPos < inputLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
            value = value * 10 + (inputData[scanPos] - '0');
            ++scanPos;
        }
        return value;
    };
    int dataSetCount = nextInt();
    static char outputData[1 << 20];
    int outputLength = 0;
    for (int dataSet = 1; dataSet <= dataSetCount; ++dataSet) {
        int problemCount = nextInt();
        int ordered[maxProblems];
        for (int index = 0; index < problemCount; ++index) {
            problemTime[index] = nextInt();
            problemLabel[index] = index;
            ordered[index] = index;
        }
        sort(ordered, ordered + problemCount, [](int left, int right) {
            if (problemTime[left] != problemTime[right]) return problemTime[left] < problemTime[right];
            return problemLabel[left] < problemLabel[right];
        });
        int sortedTime[maxProblems];
        int sortedLabel[maxProblems];
        for (int index = 0; index < problemCount; ++index) {
            sortedTime[index] = problemTime[ordered[index]];
            sortedLabel[index] = problemLabel[ordered[index]];
        }
        for (int index = 0; index < problemCount; ++index) {
            problemTime[index] = sortedTime[index];
            problemLabel[index] = sortedLabel[index];
        }
        int packable = 0;
        for (int count = 1; count <= problemCount; ++count) {
            if (canPack(count)) packable = count;
            else break;
        }
        solvedCount = packable;
        prefixTime[0] = 0;
        for (int index = 0; index < solvedCount; ++index) prefixTime[index + 1] = prefixTime[index] + problemTime[index];
        ++currentStamp;
        groupSize[0] = groupSize[1] = groupSize[2] = 0;
        bestPenalty = suffixPenalty(0, 0, 0);
        bestLength = 0;
        bestSequence[0] = 0;
        searchSchedule(0, 0, 0, 0, 0);
        outputLength += sprintf(outputData + outputLength, "Data set %d:", dataSet);
        for (int index = 0; index < bestLength; ++index)
            outputLength += sprintf(outputData + outputLength, " %c", bestSequence[index]);
        outputLength += sprintf(outputData + outputLength, " %d %lld\n", solvedCount, bestPenalty);
    }
    fwrite(outputData, 1, outputLength, stdout);
    return 0;
}
