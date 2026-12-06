#include <stdio.h>
#include <stdlib.h>

#define MAX_LANDMARKS 1000
#define FULL_TURN 36000
#define CLOSE_TIME 864000

static int angles[MAX_LANDMARKS];
static int distanceTo[MAX_LANDMARKS];
static int componentLeft[MAX_LANDMARKS];
static int componentRight[MAX_LANDMARKS];

static int compareAngles(const void *leftPointer, const void *rightPointer) {
    int leftValue = *(const int *)leftPointer;
    int rightValue = *(const int *)rightPointer;
    return (leftValue > rightValue) - (leftValue < rightValue);
}

static int parseAngle(const char *text) {
    int position = 0;
    int hundredths = 0;
    while (text[position] >= '0' && text[position] <= '9') {
        hundredths = hundredths * 10 + (text[position] - '0');
        position++;
    }
    hundredths *= 100;
    if (text[position] == '.') {
        position++;
        int place = 100;
        while (text[position] >= '0' && text[position] <= '9') {
            place /= 10;
            hundredths += (text[position] - '0') * place;
            position++;
        }
    }
    return hundredths;
}

static long long bestPhotoForStart(int landmarkCount, int start, long long minimumGap,
                                   long long chargeTicks) {
    for (int offset = 0; offset < landmarkCount; offset++) {
        int source = start + offset;
        if (source >= landmarkCount) {
            distanceTo[offset] = angles[source - landmarkCount] + FULL_TURN - angles[start];
        } else {
            distanceTo[offset] = angles[source] - angles[start];
        }
    }

    int componentCount = 0;
    int position = 0;
    while (position < landmarkCount) {
        int end = position;
        while (end + 1 < landmarkCount &&
               distanceTo[end + 1] - distanceTo[end] < minimumGap) {
            end++;
        }
        componentLeft[componentCount] = position;
        componentRight[componentCount] = end;
        componentCount++;
        position = end + 1;
    }

    for (int component = 0; component < componentCount; component++) {
        int left = componentLeft[component];
        int right = componentRight[component];
        for (int index = left; index + 2 <= right; index++) {
            if (distanceTo[index + 2] - distanceTo[index] < minimumGap) {
                return -1;
            }
        }
    }

    int firstLong = 0;
    while (firstLong < componentCount &&
           componentLeft[firstLong] == componentRight[firstLong]) {
        firstLong++;
    }
    if (firstLong == componentCount) {
        long long photoTime = 12LL * distanceTo[landmarkCount - 1];
        if (photoTime + chargeTicks <= CLOSE_TIME) return photoTime;
        return -1;
    }

    int firstTwoChoices[2][3];
    int choiceCount;
    if (firstLong == 0) {
        firstTwoChoices[0][0] = 1;
        firstTwoChoices[0][1] = 0;
        firstTwoChoices[0][2] = 1;
        choiceCount = 1;
    } else {
        int longLeft = componentLeft[firstLong];
        firstTwoChoices[0][0] = longLeft;
        firstTwoChoices[0][1] = firstLong;
        firstTwoChoices[0][2] = 2;
        firstTwoChoices[1][0] = longLeft + 1;
        firstTwoChoices[1][1] = firstLong;
        firstTwoChoices[1][2] = 1;
        choiceCount = 2;
    }

    long long bestPhotoTime = -1;
    for (int choice = 0; choice < choiceCount; choice++) {
        int firstTwo = firstTwoChoices[choice][0];
        int fixedComponent = firstTwoChoices[choice][1];
        int fixedBase = firstTwoChoices[choice][2];

        long long lastOneLimit = FULL_TURN + distanceTo[firstTwo] - minimumGap;
        int low = 0;
        int high = landmarkCount;
        while (low < high) {
            int middle = (low + high) / 2;
            if (distanceTo[middle] <= lastOneLimit) low = middle + 1;
            else high = middle;
        }
        int lastOneMaximum = low - 1;

        int maximumLastOne = -1;
        int maximumLastTwo = -1;
        int feasible = 1;
        for (int component = 0; component < componentCount; component++) {
            int left = componentLeft[component];
            int right = componentRight[component];
            if (component == fixedComponent) {
                int colorAtRight = fixedBase;
                if (((right - left) & 1) != 0) colorAtRight = 3 - fixedBase;
                if (colorAtRight == 1) {
                    if (right > maximumLastOne) maximumLastOne = right;
                    if (right > left && right - 1 > maximumLastTwo) maximumLastTwo = right - 1;
                } else {
                    if (right > maximumLastTwo) maximumLastTwo = right;
                    if (right > left && right - 1 > maximumLastOne) maximumLastOne = right - 1;
                }
            } else if (component < fixedComponent) {
                if (right > maximumLastOne) maximumLastOne = right;
            } else if (right > lastOneMaximum) {
                if (right == left) {
                    if (right > maximumLastTwo) maximumLastTwo = right;
                } else {
                    if (right - 1 > lastOneMaximum) {
                        feasible = 0;
                        break;
                    }
                    if (right > maximumLastTwo) maximumLastTwo = right;
                }
            } else {
                if (right > maximumLastOne) maximumLastOne = right;
                if (right != left && right - 1 > maximumLastTwo) maximumLastTwo = right - 1;
            }
        }

        if (!feasible || maximumLastOne > lastOneMaximum) continue;
        if (maximumLastTwo < 0) continue;
        if (432000 - chargeTicks < 0) continue;
        long long maximumDistance = (432000 - chargeTicks) / 12;
        if (distanceTo[maximumLastTwo] > maximumDistance) continue;
        long long photoTime = 12LL * (FULL_TURN + distanceTo[maximumLastTwo]);
        if (photoTime + chargeTicks <= CLOSE_TIME &&
            (bestPhotoTime < 0 || photoTime < bestPhotoTime)) {
            bestPhotoTime = photoTime;
        }
    }
    return bestPhotoTime;
}

int main(void) {
    int testCount;
    if (scanf("%d", &testCount) != 1) return 0;
    while (testCount-- > 0) {
        int landmarkCount;
        if (scanf("%d", &landmarkCount) != 1) return 0;
        for (int index = 0; index < landmarkCount; index++) {
            char angleText[32];
            if (scanf("%*s %31s", angleText) != 1) return 0;
            angles[index] = parseAngle(angleText);
        }
        long long chargeTime;
        if (scanf("%lld", &chargeTime) != 1) return 0;
        if (chargeTime > 8640) {
            printf("not possible\n");
            continue;
        }
        qsort(angles, (size_t)landmarkCount, sizeof(int), compareAngles);
        long long chargeTicks = chargeTime * 100;
        long long minimumGap = (chargeTicks + 11) / 12;
        long long bestPhotoTime = -1;
        for (int start = 0; start < landmarkCount; start++) {
            long long photoTime = bestPhotoForStart(landmarkCount, start, minimumGap, chargeTicks);
            if (photoTime >= 0 && (bestPhotoTime < 0 || photoTime < bestPhotoTime)) {
                bestPhotoTime = photoTime;
            }
        }
        if (bestPhotoTime < 0) {
            printf("not possible\n");
        } else {
            printf("%lld\n", (bestPhotoTime + chargeTicks + 99) / 100);
        }
    }
    return 0;
}
