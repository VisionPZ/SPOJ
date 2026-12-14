#include <algorithm>
#include <cstdio>

int main() {
    int testCount = 0;
    if (scanf("%d", &testCount) != 1) {
        return 0;
    }
    double probabilityByHeads[1001];
    for (int caseIndex = 0; caseIndex < testCount; ++caseIndex) {
        int coinCount = 0;
        int headCount = 0;
        if (scanf("%d %d", &coinCount, &headCount) != 2) {
            return 0;
        }
        for (int heads = 0; heads <= headCount; ++heads) {
            probabilityByHeads[heads] = 0.0;
        }
        probabilityByHeads[0] = 1.0;
        for (int coinIndex = 0; coinIndex < coinCount; ++coinIndex) {
            double headProbability = 0.0;
            if (scanf("%lf", &headProbability) != 1) {
                return 0;
            }
            double tailProbability = 1.0 - headProbability;
            int highestReachable = std::min(coinIndex + 1, headCount);
            for (int heads = highestReachable; heads >= 1; --heads) {
                probabilityByHeads[heads] = probabilityByHeads[heads] * tailProbability
                    + probabilityByHeads[heads - 1] * headProbability;
            }
            probabilityByHeads[0] *= tailProbability;
        }
        printf("%.10f\n", probabilityByHeads[headCount]);
    }
    return 0;
}
