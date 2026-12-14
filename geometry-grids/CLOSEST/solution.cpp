#include <algorithm>
#include <cmath>
#include <cstdio>
#include <unordered_map>
#include <vector>

struct Point {
    int x;
    int y;
};

static long long squared_distance(const Point& a, const Point& b) {
    long long dx = static_cast<long long>(a.x) - b.x;
    long long dy = static_cast<long long>(a.y) - b.y;
    return dx * dx + dy * dy;
}

static long double perimeter(long long ab, long long ac, long long bc) {
    return sqrtl(static_cast<long double>(ab)) +
           sqrtl(static_cast<long double>(ac)) +
           sqrtl(static_cast<long double>(bc));
}

int main() {
    std::vector<Point> points;
    for (;;) {
        int n = 0;
        if (scanf("%d", &n) != 1) {
            return 0;
        }
        if (n == -1) {
            break;
        }
        points.resize(static_cast<size_t>(n));
        for (int i = 0; i < n; ++i) {
            if (scanf("%d %d", &points[i].x, &points[i].y) != 2) {
                return 1;
            }
        }
        std::sort(points.begin(), points.end(), [](const Point& a, const Point& b) {
            if (a.x != b.x) {
                return a.x < b.x;
            }
            return a.y < b.y;
        });
        long double best = perimeter(squared_distance(points[0], points[1]),
                                     squared_distance(points[0], points[2]),
                                     squared_distance(points[1], points[2]));
        for (int i = 0; i + 2 < n; ++i) {
            long double current =
                perimeter(squared_distance(points[i], points[i + 1]),
                          squared_distance(points[i], points[i + 2]),
                          squared_distance(points[i + 1], points[i + 2]));
            if (current < best) {
                best = current;
            }
        }
        long double cell = best / 2.0L;
        std::unordered_map<long long, std::vector<int>> grid;
        grid.reserve(static_cast<size_t>(n) * 2);
        auto key_of = [](long long cx, long long cy) {
            return cx * 4000037LL + cy;
        };
        for (int i = 0; i < n; ++i) {
            if (best < cell) {
                cell = best / 2.0L;
                grid.clear();
                for (int j = 0; j < i; ++j) {
                    long long cx = static_cast<long long>(floorl(points[j].x / cell));
                    long long cy = static_cast<long long>(floorl(points[j].y / cell));
                    grid[key_of(cx, cy)].push_back(j);
                }
            }
            long long cx = static_cast<long long>(floorl(points[i].x / cell));
            long long cy = static_cast<long long>(floorl(points[i].y / cell));
            std::vector<int> candidates;
            std::vector<long double> distances;
            for (long long ax = cx - 1; ax <= cx + 1; ++ax) {
                for (long long ay = cy - 1; ay <= cy + 1; ++ay) {
                    auto found = grid.find(key_of(ax, ay));
                    if (found == grid.end()) {
                        continue;
                    }
                    for (int q : found->second) {
                        long long dx = static_cast<long long>(points[q].x) - points[i].x;
                        long long dy = static_cast<long long>(points[q].y) - points[i].y;
                        if (2.0L * fabsl(static_cast<long double>(dx)) >= best ||
                            2.0L * fabsl(static_cast<long double>(dy)) >= best) {
                            continue;
                        }
                        long double distance =
                            sqrtl(static_cast<long double>(dx * dx + dy * dy));
                        if (2.0L * distance >= best) {
                            continue;
                        }
                        candidates.push_back(q);
                        distances.push_back(distance);
                    }
                }
            }
            for (size_t a = 0; a < candidates.size(); ++a) {
                if (2.0L * distances[a] >= best) {
                    continue;
                }
                for (size_t b = a + 1; b < candidates.size(); ++b) {
                    if (2.0L * distances[b] >= best) {
                        continue;
                    }
                    long double current =
                        distances[a] + distances[b] +
                        sqrtl(static_cast<long double>(squared_distance(
                            points[candidates[a]], points[candidates[b]])));
                    if (current < best) {
                        best = current;
                    }
                }
            }
            grid[key_of(cx, cy)].push_back(i);
        }
        long long scaled = static_cast<long long>(floorl(best * 1000.0L + 0.5L));
        printf("%lld.%03lld\n", scaled / 1000, scaled % 1000);
    }
    return 0;
}
