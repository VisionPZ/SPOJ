#include <cstdio>
#include <cstring>

static char typed[1000005];
static char leftBuf[1000005];
static char rightBuf[1000005];

int main() {
    int t;
    if (scanf("%d", &t) != 1) {
        return 0;
    }
    for (int tc = 0; tc < t; ++tc) {
        if (scanf("%s", typed) != 1) {
            return 0;
        }
        int n = static_cast<int>(strlen(typed));
        int leftCount = 0;
        int rightCount = 0;
        for (int i = 0; i < n; ++i) {
            char key = typed[i];
            if (key == '<') {
                if (leftCount > 0) {
                    rightBuf[rightCount++] = leftBuf[--leftCount];
                }
            } else if (key == '>') {
                if (rightCount > 0) {
                    leftBuf[leftCount++] = rightBuf[--rightCount];
                }
            } else if (key == '-') {
                if (leftCount > 0) {
                    --leftCount;
                }
            } else {
                leftBuf[leftCount++] = key;
            }
        }
        fwrite(leftBuf, 1, static_cast<size_t>(leftCount), stdout);
        while (rightCount > 0) {
            putchar(rightBuf[--rightCount]);
        }
        putchar('\n');
    }
    return 0;
}
