#include <cmath>
#include <cstdio>

int main() {
    int tests = 0;
    if (std::scanf("%d", &tests) != 1) {
        return 0;
    }
    while (tests-- > 0) {
        int speed = 0;
        int distancePoints = 0;
        int heightPoints = 0;
        if (std::scanf("%d %d %d", &speed, &distancePoints, &heightPoints) != 3) {
            return 0;
        }
        const double speedSquared = static_cast<double>(speed) * speed;
        const double k1 = distancePoints;
        const double k2 = heightPoints;
        const double angle = 0.5 * std::atan2(k1, -k2 / 4.0);
        const double points =
            speedSquared / 10.0 * (k2 / 4.0 + std::sqrt(k1 * k1 + k2 * k2 / 16.0));
        std::printf("%.3f %.3f\n", angle, points);
    }
    return 0;
}
