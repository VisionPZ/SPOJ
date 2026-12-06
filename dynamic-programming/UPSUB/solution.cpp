#include <iostream>
#include <string>
#include <vector>
#include <set>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int testCases;
    cin >> testCases;
    while (testCases--) {
        string inputString;
        cin >> inputString;
        int stringLength = (int)inputString.size();

        vector<int> lndsLength(stringLength, 1);
        for (int leftIndex = stringLength - 1; leftIndex >= 0; leftIndex--) {
            for (int rightIndex = leftIndex + 1; rightIndex < stringLength; rightIndex++) {
                if (inputString[rightIndex] >= inputString[leftIndex]) {
                    int candidate = 1 + lndsLength[rightIndex];
                    if (candidate > lndsLength[leftIndex]) {
                        lndsLength[leftIndex] = candidate;
                    }
                }
            }
        }

        int maxLen = 0;
        for (int idx = 0; idx < stringLength; idx++) {
            if (lndsLength[idx] > maxLen) {
                maxLen = lndsLength[idx];
            }
        }

        set<string> allSubsequences;
        string currentSubsequence;

        auto reconstruct = [&](auto&& self, int lastPosition, int currentLen, char lastChar) -> void {
            if (currentLen == maxLen) {
                allSubsequences.insert(currentSubsequence);
                return;
            }
            for (int nextPos = lastPosition + 1; nextPos < stringLength; nextPos++) {
                if (inputString[nextPos] >= lastChar &&
                    lndsLength[nextPos] == maxLen - currentLen) {
                    currentSubsequence.push_back(inputString[nextPos]);
                    self(self, nextPos, currentLen + 1, inputString[nextPos]);
                    currentSubsequence.pop_back();
                }
            }
        };

        for (int startPos = 0; startPos < stringLength; startPos++) {
            if (lndsLength[startPos] == maxLen) {
                currentSubsequence.push_back(inputString[startPos]);
                reconstruct(reconstruct, startPos, 1, inputString[startPos]);
                currentSubsequence.pop_back();
            }
        }

        for (const string& subsequence : allSubsequences) {
            cout << subsequence << '\n';
        }
        cout << '\n';
    }
    return 0;
}