#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sys/stat.h>
#include <string>

static const int maximumSiteCount = 101 * 101;
static const int maximumPassCount = 1000000;

static char* inputData;
static const char* inputCursor;

static int reverseHead[maximumSiteCount];
static int edgeFrom[maximumPassCount + 1];
static int edgeNext[maximumPassCount + 1];
static bool usedSite[maximumSiteCount];
static bool reachable[maximumSiteCount];
static int queueBuffer[maximumSiteCount];

static void loadInput() {
    struct stat status;
    size_t capacity = 1u << 20;
    if (fstat(0, &status) == 0 && S_ISREG(status.st_mode) && status.st_size > 0) {
        capacity = static_cast<size_t>(status.st_size) + 1;
    }
    char* storage = static_cast<char*>(malloc(capacity + 1));
    size_t length = 0;
    for (;;) {
        if (length == capacity) {
            capacity *= 2;
            storage = static_cast<char*>(realloc(storage, capacity + 1));
        }
        size_t got = fread(storage + length, 1, capacity - length, stdin);
        if (got == 0) {
            break;
        }
        length += got;
    }
    storage[length] = '\0';
    inputData = storage;
    inputCursor = storage;
}

static inline int nextInteger() {
    const char* cursor = inputCursor;
    while (true) {
        char symbol = *cursor;
        if (symbol == '\0') {
            break;
        }
        if ((symbol >= '0' && symbol <= '9') || symbol == '-') {
            break;
        }
        ++cursor;
    }
    int sign = 1;
    if (*cursor == '-') {
        sign = -1;
        ++cursor;
    }
    int value = 0;
    while (true) {
        int digit = *cursor - '0';
        if (digit < 0 || digit > 9) {
            break;
        }
        value = value * 10 + digit;
        ++cursor;
    }
    inputCursor = cursor;
    return sign * value;
}

int main() {
    loadInput();
    int caseCount = nextInteger();
    std::string answer;
    answer.reserve(static_cast<size_t>(caseCount) * 4 + 4);
    for (int caseNumber = 0; caseNumber < caseCount; ++caseNumber) {
        int fieldWidth = nextInteger();
        int fieldHeight = nextInteger();
        int passCount = nextInteger();
        int rowLength = fieldHeight + 1;
        int siteCount = (fieldWidth + 1) * rowLength;
        int goalSite = fieldWidth * rowLength + fieldHeight / 2;
        memset(reverseHead, 0, static_cast<size_t>(siteCount) * sizeof(int));
        memset(usedSite, 0, static_cast<size_t>(siteCount) * sizeof(bool));
        memset(reachable, 0, static_cast<size_t>(siteCount) * sizeof(bool));
        bool strong = true;
        int edgeCount = 0;
        for (int passNumber = 0; passNumber < passCount; ++passNumber) {
            int startX = nextInteger();
            int startY = nextInteger();
            int endX = nextInteger();
            int endY = nextInteger();
            if (endX < startX) {
                strong = false;
            }
            int startSite = startX * rowLength + startY;
            int endSite = endX * rowLength + endY;
            usedSite[startSite] = true;
            usedSite[endSite] = true;
            ++edgeCount;
            edgeFrom[edgeCount] = startSite;
            edgeNext[edgeCount] = reverseHead[endSite];
            reverseHead[endSite] = edgeCount;
        }
        if (strong) {
            int queueHead = 0;
            int queueTail = 0;
            reachable[goalSite] = true;
            queueBuffer[queueTail++] = goalSite;
            while (queueHead < queueTail) {
                int currentSite = queueBuffer[queueHead++];
                for (int edgeIndex = reverseHead[currentSite]; edgeIndex != 0;
                     edgeIndex = edgeNext[edgeIndex]) {
                    int previousSite = edgeFrom[edgeIndex];
                    if (!reachable[previousSite]) {
                        reachable[previousSite] = true;
                        queueBuffer[queueTail++] = previousSite;
                    }
                }
            }
            for (int siteIndex = 0; siteIndex < siteCount; ++siteIndex) {
                if (usedSite[siteIndex] && !reachable[siteIndex]) {
                    strong = false;
                    break;
                }
            }
        }
        answer += strong ? "Yes\n" : "No\n";
    }
    fwrite(answer.data(), 1, answer.size(), stdout);
    return 0;
}
