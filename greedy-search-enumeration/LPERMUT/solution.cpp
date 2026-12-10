#include <cstdio>
#include <algorithm>

const int maxN = 200010;
int n;
int arr[maxN];
int prevPos[maxN];
int nextPos[maxN];
int lastSeen[maxN];
long long prefSum[maxN];
int segMax[maxN];
int segPrev[maxN];
int answer;

inline int readInt() {
    int val = 0;
    char ch = getchar_unlocked();
    while (ch >= '0' && ch <= '9') {
        val = val * 10 + (ch - '0');
        ch = getchar_unlocked();
    }
    return val;
}

void processSegment(int segL, int segR, int onePos) {
    if (segL > segR) return;
    if (answer == 0) answer = 1;
    segMax[onePos] = 1;
    segPrev[onePos] = prevPos[onePos];
    for (int i = onePos - 1; i >= segL; i--) {
        segMax[i] = segMax[i + 1];
        if (arr[i] > segMax[i]) segMax[i] = arr[i];
        segPrev[i] = prevPos[i];
        if (segPrev[i + 1] > segPrev[i]) segPrev[i] = segPrev[i + 1];
    }
    for (int i = onePos + 1; i <= segR; i++) {
        segMax[i] = segMax[i - 1];
        if (arr[i] > segMax[i]) segMax[i] = arr[i];
        segPrev[i] = prevPos[i];
        if (segPrev[i - 1] > segPrev[i]) segPrev[i] = segPrev[i - 1];
    }
    for (int i = onePos - 1; i >= segL; i--) {
        if (segPrev[i] >= i) continue;
        int segmentLen = segMax[i];
        int rightEnd = i + segmentLen - 1;
        if (rightEnd > segR) continue;
        if (segPrev[rightEnd] >= i) continue;
        if (segMax[rightEnd] >= segMax[i]) continue;
        if (segmentLen <= answer) continue;
        long long sumCheck = prefSum[rightEnd] - prefSum[i - 1];
        if (sumCheck != (long long)segmentLen * (segmentLen + 1) / 2) continue;
        answer = segmentLen;
    }
    for (int i = onePos + 1; i <= segR; i++) {
        if (segPrev[i] >= onePos) continue;
        int segmentLen = segMax[i];
        int leftEnd = i - segmentLen + 1;
        if (leftEnd < segL) continue;
        if (segPrev[leftEnd] >= leftEnd) continue;
        if (segPrev[i] >= leftEnd) continue;
        if (segMax[leftEnd] >= segMax[i]) continue;
        if (segmentLen <= answer) continue;
        long long sumCheck = prefSum[i] - prefSum[leftEnd - 1];
        if (sumCheck != (long long)segmentLen * (segmentLen + 1) / 2) continue;
        answer = segmentLen;
    }
}

int main() {
    n = readInt();
    for (int i = 1; i <= n; i++) {
        arr[i] = readInt();
    }
    for (int i = 1; i <= n; i++) {
        prevPos[i] = lastSeen[arr[i]];
        lastSeen[arr[i]] = i;
    }
    for (int i = 1; i <= n; i++) lastSeen[i] = n + 1;
    for (int i = n; i >= 1; i--) {
        nextPos[i] = lastSeen[arr[i]];
        lastSeen[arr[i]] = i;
    }
    for (int i = 1; i <= n; i++) {
        prefSum[i] = prefSum[i - 1] + arr[i];
    }
    answer = 0;
    for (int i = 1; i <= n; i++) {
        if (arr[i] == 1) {
            processSegment(prevPos[i] + 1, nextPos[i] - 1, i);
        }
    }
    printf("%d\n", answer);
    return 0;
}