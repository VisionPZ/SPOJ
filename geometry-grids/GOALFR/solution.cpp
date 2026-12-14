#include <cstdio>

struct Point {
    long double x, y;
};

static bool reaches(const Point &ball, const Point &goal, const Point &keeper,
                    long double radius) {
    long double dx = goal.x - ball.x;
    long double dy = goal.y - ball.y;
    long double wx = keeper.x - ball.x;
    long double wy = keeper.y - ball.y;
    long double len2 = dx * dx + dy * dy;
    long double dist2;
    if (len2 <= 0.0L) {
        dist2 = wx * wx + wy * wy;
    } else {
        long double t = (wx * dx + wy * dy) / len2;
        if (t <= 0.0L) {
            dist2 = wx * wx + wy * wy;
        } else if (t >= 1.0L) {
            long double vx = keeper.x - goal.x;
            long double vy = keeper.y - goal.y;
            dist2 = vx * vx + vy * vy;
        } else {
            long double c = dx * wy - dy * wx;
            dist2 = c * c / len2;
        }
    }
    long double rr = radius * radius;
    long double eps = 1e-12L * (1.0L + rr + dist2);
    return dist2 <= rr + eps;
}

int main() {
    int cases;
    if (std::scanf("%d", &cases) != 1) {
        return 0;
    }
    Point lower = {52.5L, -3.66L};
    Point upper = {52.5L, 3.66L};
    for (int i = 0; i < cases; ++i) {
        Point ball, keeper;
        long double radius;
        if (std::scanf("%Lf %Lf", &ball.x, &ball.y) != 2) {
            return 0;
        }
        if (std::scanf("%Lf %Lf %Lf", &keeper.x, &keeper.y, &radius) != 3) {
            return 0;
        }
        bool blocked = reaches(ball, lower, keeper, radius) &&
                       reaches(ball, upper, keeper, radius);
        std::printf("%s\n", blocked ? "No goal..." : "Goal!");
    }
    return 0;
}
