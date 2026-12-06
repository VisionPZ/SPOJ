#include <stdio.h>
#include <stdlib.h>

int cmp(const void *left, const void *right) {
    return *(int*)left - *(int*)right;
}

int main() {
    int testCount;
    scanf("%d", &testCount);
    while (testCount--) {
        int landmarkCount;
        scanf("%d", &landmarkCount);
        int angles[1000];
        for (int i = 0; i < landmarkCount; ++i) {
            char name[41];
            double degree;
            scanf("%s %lf", name, &degree);
            angles[i] = (int)(degree * 100.0 + 0.5);
        }
        qsort(angles, landmarkCount, sizeof(int), cmp);
        int maxGap = 0;
        for (int i = 1; i < landmarkCount; ++i) {
            int gap = angles[i] - angles[i - 1];
            if (gap > maxGap) {
                maxGap = gap;
            }
        }
        int wrapGap = (angles[0] + 36000) - angles[landmarkCount - 1];
        if (wrapGap > maxGap) {
            maxGap = wrapGap;
        }
        int span = 36000 - maxGap;
        int answer = (span * 12 + 99) / 100;
        printf("%d\n", answer);
    }
    return 0;
}