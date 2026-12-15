#include <algorithm>
#include <cstdio>
#include <vector>

struct Point {
  long long x;
  long long y;
};

static bool pointLess(const Point &first, const Point &second) {
  if (first.x != second.x) return first.x < second.x;
  return first.y < second.y;
}

static bool pointEqual(const Point &first, const Point &second) {
  return first.x == second.x && first.y == second.y;
}

static Point subtract(const Point &first, const Point &second) {
  return {first.x - second.x, first.y - second.y};
}

static Point add(const Point &first, const Point &second) {
  return {first.x + second.x, first.y + second.y};
}

static long long cross(const Point &first, const Point &second) {
  return first.x * second.y - first.y * second.x;
}

static long long dot(const Point &first, const Point &second) {
  return first.x * second.x + first.y * second.y;
}

static std::vector<Point> convexHull(std::vector<Point> points) {
  std::sort(points.begin(), points.end(), pointLess);
  points.erase(std::unique(points.begin(), points.end(), pointEqual), points.end());
  int count = static_cast<int>(points.size());
  if (count <= 2) return points;
  std::vector<Point> hull(static_cast<size_t>(2 * count));
  int size = 0;
  for (int index = 0; index < count; index++) {
    while (size >= 2 &&
           cross(subtract(hull[size - 1], hull[size - 2]),
                 subtract(points[index], hull[size - 2])) <= 0) {
      size--;
    }
    hull[size++] = points[index];
  }
  int lower = size + 1;
  for (int index = count - 2; index >= 0; index--) {
    while (size >= lower &&
           cross(subtract(hull[size - 1], hull[size - 2]),
                 subtract(points[index], hull[size - 2])) <= 0) {
      size--;
    }
    hull[size++] = points[index];
  }
  hull.resize(static_cast<size_t>(size - 1));
  return hull;
}

static void rotateToLowest(std::vector<Point> &polygon) {
  int best = 0;
  for (int index = 1; index < static_cast<int>(polygon.size()); index++) {
    if (polygon[index].y < polygon[best].y ||
        (polygon[index].y == polygon[best].y && polygon[index].x < polygon[best].x)) {
      best = index;
    }
  }
  std::rotate(polygon.begin(), polygon.begin() + best, polygon.end());
}

static std::vector<Point> minkowskiDifference(std::vector<Point> first,
                                              std::vector<Point> second) {
  for (Point &point : second) {
    point.x = -point.x;
    point.y = -point.y;
  }
  rotateToLowest(first);
  rotateToLowest(second);
  int firstCount = static_cast<int>(first.size());
  int secondCount = static_cast<int>(second.size());
  std::vector<Point> result;
  result.reserve(static_cast<size_t>(firstCount + secondCount));
  result.push_back(add(first[0], second[0]));
  int firstIndex = 0;
  int secondIndex = 0;
  while (firstIndex < firstCount || secondIndex < secondCount) {
    Point edge;
    if (secondIndex >= secondCount) {
      edge = subtract(first[(firstIndex + 1) % firstCount], first[firstIndex]);
      firstIndex++;
    } else if (firstIndex >= firstCount) {
      edge = subtract(second[(secondIndex + 1) % secondCount], second[secondIndex]);
      secondIndex++;
    } else {
      Point firstEdge = subtract(first[(firstIndex + 1) % firstCount], first[firstIndex]);
      Point secondEdge = subtract(second[(secondIndex + 1) % secondCount], second[secondIndex]);
      long long area = cross(firstEdge, secondEdge);
      if (area > 0 || (area == 0 && dot(firstEdge, secondEdge) < 0)) {
        edge = firstEdge;
        firstIndex++;
      } else if (area < 0) {
        edge = secondEdge;
        secondIndex++;
      } else {
        edge = add(firstEdge, secondEdge);
        firstIndex++;
        secondIndex++;
      }
    }
    result.push_back(add(result.back(), edge));
  }
  result.pop_back();
  return result;
}

static bool containsOrigin(const std::vector<Point> &polygon) {
  int count = static_cast<int>(polygon.size());
  for (int index = 0; index < count; index++) {
    if (cross(polygon[index], polygon[(index + 1) % count]) < 0) return false;
  }
  return true;
}

int main() {
  int doors = 0;
  int penguins = 0;
  int caseNumber = 0;
  while (std::scanf("%d %d", &doors, &penguins) == 2) {
    if (doors == 0 && penguins == 0) break;
    std::vector<Point> doorPoints;
    std::vector<Point> penguinPoints;
    doorPoints.reserve(static_cast<size_t>(doors) * 4);
    penguinPoints.reserve(static_cast<size_t>(penguins) * 4);
    bool complete = true;
    for (int index = 0; index < doors + penguins; index++) {
      long long x1 = 0;
      long long y1 = 0;
      long long x2 = 0;
      long long y2 = 0;
      if (std::scanf("%lld %lld %lld %lld", &x1, &y1, &x2, &y2) != 4) {
        complete = false;
        break;
      }
      std::vector<Point> &target = index < doors ? doorPoints : penguinPoints;
      target.push_back({x1, y1});
      target.push_back({x1, y2});
      target.push_back({x2, y1});
      target.push_back({x2, y2});
    }
    if (!complete) return 0;
    caseNumber++;
    bool possible = true;
    if (!doorPoints.empty() && !penguinPoints.empty()) {
      std::vector<Point> doorHull = convexHull(doorPoints);
      std::vector<Point> penguinHull = convexHull(penguinPoints);
      std::vector<Point> difference = minkowskiDifference(doorHull, penguinHull);
      possible = !containsOrigin(difference);
    }
    std::printf("Case %d: It is %spossible to separate the two groups of vendors.\n",
                caseNumber, possible ? "" : "not ");
    std::printf("\n");
  }
  return 0;
}
