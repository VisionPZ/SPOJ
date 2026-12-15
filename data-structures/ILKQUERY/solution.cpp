#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
    int elementCount = 0;
    int queryCount = 0;
    if (std::scanf("%d %d", &elementCount, &queryCount) != 2) {
        return 1;
    }
    std::vector<int> values(elementCount);
    for (int i = 0; i < elementCount; ++i) {
        if (std::scanf("%d", &values[i]) != 1) {
            return 1;
        }
    }
    std::vector<int> sortedValues(values);
    std::sort(sortedValues.begin(), sortedValues.end());
    sortedValues.erase(std::unique(sortedValues.begin(), sortedValues.end()),
                       sortedValues.end());
    int distinctCount = static_cast<int>(sortedValues.size());
    std::vector<int> ranks(elementCount);
    std::vector<std::vector<int>> positions(distinctCount);
    for (int i = 0; i < elementCount; ++i) {
        ranks[i] = static_cast<int>(
            std::lower_bound(sortedValues.begin(), sortedValues.end(), values[i]) -
            sortedValues.begin());
        positions[ranks[i]].push_back(i);
    }
    std::vector<int> firstQuery(elementCount, -1);
    std::vector<int> nextQuery(queryCount, -1);
    std::vector<int> wantedRank(queryCount);
    std::vector<int> wantedOccurrence(queryCount);
    for (int q = 0; q < queryCount; ++q) {
        int k = 0;
        int i = 0;
        int l = 0;
        if (std::scanf("%d %d %d", &k, &i, &l) != 3) {
            return 1;
        }
        wantedRank[q] = k;
        wantedOccurrence[q] = l;
        nextQuery[q] = firstQuery[i];
        firstQuery[i] = q;
    }
    std::vector<int> answers(queryCount, -1);
    std::vector<int> fenwick(distinctCount + 1, 0);
    int highestStep = 1;
    while (highestStep << 1 <= distinctCount) {
        highestStep <<= 1;
    }
    for (int i = 0; i < elementCount; ++i) {
        for (int pos = ranks[i] + 1; pos <= distinctCount; pos += pos & -pos) {
            ++fenwick[pos];
        }
        for (int q = firstQuery[i]; q != -1; q = nextQuery[q]) {
            int target = wantedRank[q];
            int index = 0;
            for (int step = highestStep; step > 0; step >>= 1) {
                int candidate = index + step;
                if (candidate <= distinctCount && fenwick[candidate] < target) {
                    index = candidate;
                    target -= fenwick[candidate];
                }
            }
            if (index < distinctCount) {
                const std::vector<int>& occurrences = positions[index];
                if (wantedOccurrence[q] <= static_cast<int>(occurrences.size())) {
                    answers[q] = occurrences[wantedOccurrence[q] - 1];
                }
            }
        }
    }
    for (int q = 0; q < queryCount; ++q) {
        std::printf("%d\n", answers[q]);
    }
    return 0;
}
