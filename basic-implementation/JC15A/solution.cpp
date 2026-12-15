#include <cstdio>

int main() {
    int cp = 0;
    int tp = 0;
    int cbs = 0;
    int ws = 0;
    char wd = 'L';
    if (std::scanf("%d %d %d %d %c", &cp, &tp, &cbs, &ws, &wd) != 5) {
        return 0;
    }
    int wind = (wd == 'L') ? -ws : ws;
    int dx = tp - cp;
    if (dx == 0) {
        std::printf("0.000000\n");
        return 0;
    }
    int speed = (dx > 0) ? wind + cbs : cbs - wind;
    if (speed <= 0) {
        std::printf("Impossible\n");
        return 0;
    }
    double t = static_cast<double>(dx > 0 ? dx : -dx) / speed;
    std::printf("%.6f\n", t);
    return 0;
}
