#include <algorithm>
#include <cstdio>
#include <vector>

namespace {

struct Point {
    long long x;
    long long y;
};

struct Segment {
    Point a;
    Point b;
    long long minX;
    long long maxX;
    long long minY;
    long long maxY;
};

long long cross(const Point& origin, const Point& first, const Point& second) {
    return (first.x - origin.x) * (second.y - origin.y) -
           (first.y - origin.y) * (second.x - origin.x);
}

bool withinBox(const Point& a, const Point& b, const Point& p) {
    return std::min(a.x, b.x) <= p.x && p.x <= std::max(a.x, b.x) &&
           std::min(a.y, b.y) <= p.y && p.y <= std::max(a.y, b.y);
}

bool pointOnSegment(const Segment& s, const Point& p) {
    return withinBox(s.a, s.b, p) && cross(s.a, s.b, p) == 0;
}

bool intersect(const Segment& first, const Segment& second) {
    if (first.maxX < second.minX || second.maxX < first.minX ||
        first.maxY < second.minY || second.maxY < first.minY) {
        return false;
    }
    bool firstPoint = first.a.x == first.b.x && first.a.y == first.b.y;
    bool secondPoint = second.a.x == second.b.x && second.a.y == second.b.y;
    if (firstPoint) {
        return pointOnSegment(second, first.a);
    }
    if (secondPoint) {
        return pointOnSegment(first, second.a);
    }
    long long d1 = cross(second.a, second.b, first.a);
    long long d2 = cross(second.a, second.b, first.b);
    if (d1 == 0 && d2 == 0) {
        return true;
    }
    if ((d1 > 0 && d2 > 0) || (d1 < 0 && d2 < 0)) {
        return false;
    }
    long long d3 = cross(first.a, first.b, second.a);
    long long d4 = cross(first.a, first.b, second.b);
    if (d3 == 0 && d4 == 0) {
        return true;
    }
    if ((d3 > 0 && d4 > 0) || (d3 < 0 && d4 < 0)) {
        return false;
    }
    if (d1 != 0 && d2 != 0 && d3 != 0 && d4 != 0) {
        return true;
    }
    if (d1 == 0 && withinBox(second.a, second.b, first.a)) {
        return true;
    }
    if (d2 == 0 && withinBox(second.a, second.b, first.b)) {
        return true;
    }
    if (d3 == 0 && withinBox(first.a, first.b, second.a)) {
        return true;
    }
    if (d4 == 0 && withinBox(first.a, first.b, second.b)) {
        return true;
    }
    return false;
}

class DisjointSet {
public:
    explicit DisjointSet(int count) : parent_(count), weight_(count, 1) {
        for (int i = 0; i < count; ++i) {
            parent_[i] = i;
        }
    }

    int find(int node) {
        while (parent_[node] != node) {
            parent_[node] = parent_[parent_[node]];
            node = parent_[node];
        }
        return node;
    }

    void unite(int first, int second) {
        first = find(first);
        second = find(second);
        if (first == second) {
            return;
        }
        if (weight_[first] < weight_[second]) {
            std::swap(first, second);
        }
        parent_[second] = first;
        weight_[first] += weight_[second];
    }

private:
    std::vector<int> parent_;
    std::vector<int> weight_;
};

}

int main() {
    int tests = 0;
    if (std::scanf("%d", &tests) != 1) {
        return 0;
    }
    std::vector<Segment> segments;
    while (tests-- > 0) {
        int n = 0;
        int m = 0;
        if (std::scanf("%d %d", &n, &m) != 2) {
            return 0;
        }
        segments.resize(static_cast<std::size_t>(n));
        for (int i = 0; i < n; ++i) {
            Segment& s = segments[i];
            if (std::scanf("%lld %lld %lld %lld", &s.a.x, &s.a.y, &s.b.x, &s.b.y) != 4) {
                return 0;
            }
            s.minX = std::min(s.a.x, s.b.x);
            s.maxX = std::max(s.a.x, s.b.x);
            s.minY = std::min(s.a.y, s.b.y);
            s.maxY = std::max(s.a.y, s.b.y);
        }
        DisjointSet groups(n);
        int components = n;
        for (int i = 0; i < n && components > 1; ++i) {
            for (int j = i + 1; j < n && components > 1; ++j) {
                if (groups.find(i) == groups.find(j)) {
                    continue;
                }
                if (intersect(segments[i], segments[j])) {
                    groups.unite(i, j);
                    --components;
                }
            }
        }
        for (int q = 0; q < m; ++q) {
            int x = 0;
            int y = 0;
            if (std::scanf("%d %d", &x, &y) != 2) {
                return 0;
            }
            std::puts(groups.find(x - 1) == groups.find(y - 1) ? "YES" : "NO");
        }
    }
    return 0;
}
