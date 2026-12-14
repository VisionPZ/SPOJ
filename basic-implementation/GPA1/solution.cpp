#include <algorithm>
#include <cstdio>
#include <cstdlib>

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    for (int s = 0; s < n; ++s) {
        long long credits[6];
        for (int i = 0; i < 6; ++i) {
            if (scanf("%lld", &credits[i]) != 1) return 0;
        }
        long long weighted = 0;
        long long creditSum = 0;
        bool failed = false;
        for (int i = 0; i < 6; ++i) {
            double marks[5];
            for (int j = 0; j < 5; ++j) {
                char token[64];
                if (scanf("%63s", token) != 1) return 0;
                char *end = nullptr;
                double value = strtod(token, &end);
                if (end == token) value = 0.0;
                marks[j] = value;
            }
            double best2 = marks[0] + marks[1] + marks[2]
                           - std::min({marks[0], marks[1], marks[2]});
            double total = best2 * 45.0 / 40.0 + marks[3] * 50.0 / 100.0;
            double attendance = marks[4];
            if (attendance < 51.0) total += 5.0;
            else if (attendance < 61.0) total += 4.0;
            else if (attendance < 71.0) total += 3.0;
            else if (attendance < 81.0) total += 2.0;
            else if (attendance < 91.0) total += 1.0;
            const double eps = 1e-9;
            int points;
            if (total >= 91.0 - eps) points = 10;
            else if (total >= 81.0 - eps) points = 9;
            else if (total >= 71.0 - eps) points = 8;
            else if (total >= 61.0 - eps) points = 7;
            else if (total > 50.0 + eps) points = 6;
            else if (total > 50.0 - eps) points = 5;
            else points = 0;
            if (points == 0) failed = true;
            weighted += credits[i] * points;
            creditSum += credits[i];
        }
        double gpa = creditSum > 0
                         ? static_cast<double>(weighted) / static_cast<double>(creditSum)
                         : 0.0;
        printf("%s, %.2f\n", failed ? "FAILED" : "PASSED", gpa);
    }
    return 0;
}
