#include <cstdio>

int main() {
    char equation[1100];
    int target = 0;
    if (scanf("%1099[^=]=%d", equation, &target) != 2) return 0;

    const char* digits = equation;
    while (*digits != '\0' && (*digits < '0' || *digits > '9')) digits++;
    int length = 0;
    while (digits[length] >= '0' && digits[length] <= '9') length++;

    const int INF = 1000000000;
    static int dp[5001];
    static int acc[5001];
    static int cur[5001];
    static int blocks[5][5001];
    int entryValue[6];
    int entrySlot[6];
    int entryCount = 0;

    for (int sum = 0; sum <= target; sum++) {
        dp[sum] = INF;
        acc[sum] = INF;
    }
    dp[0] = 0;
    acc[0] = 0;

    if (length > 0 && digits[0] != '0') {
        for (int sum = 0; sum <= target; sum++) blocks[0][sum] = acc[sum];
        for (int sum = 0; sum <= target; sum++) acc[sum] = INF;
    }

    for (int position = 1; position <= length; position++) {
        int digit = digits[position - 1] - '0';

        for (int entry = 0; entry < entryCount;) {
            long long updated = (long long)entryValue[entry] * 10 + digit;
            if (updated > target) {
                entryCount--;
                entryValue[entry] = entryValue[entryCount];
                entrySlot[entry] = entrySlot[entryCount];
            } else {
                entryValue[entry] = (int)updated;
                entry++;
            }
        }
        if (digit != 0) {
            entryValue[entryCount] = digit;
            entrySlot[entryCount] = (position - 1) % 5;
            entryCount++;
        }

        for (int sum = 0; sum <= target; sum++) cur[sum] = INF;
        for (int sum = 0; sum <= target; sum++) {
            if (acc[sum] < INF) cur[sum] = acc[sum] + 1;
        }
        for (int entry = 0; entry < entryCount; entry++) {
            int value = entryValue[entry];
            const int* block = blocks[entrySlot[entry]];
            for (int sum = 0; sum + value <= target; sum++) {
                if (block[sum] < INF && block[sum] + 1 < cur[sum + value]) {
                    cur[sum + value] = block[sum] + 1;
                }
            }
        }
        for (int sum = 0; sum <= target; sum++) dp[sum] = cur[sum];

        for (int sum = 0; sum <= target; sum++) {
            if (dp[sum] < acc[sum]) acc[sum] = dp[sum];
        }
        if (position < length && digits[position] != '0') {
            int slot = position % 5;
            for (int sum = 0; sum <= target; sum++) blocks[slot][sum] = acc[sum];
            for (int sum = 0; sum <= target; sum++) acc[sum] = INF;
        }
    }

    printf("%d\n", dp[target] - 1);
    return 0;
}