#include <cstdio>
#include <cmath>
#include <string>
#include <vector>
#include <algorithm>

struct Point {
  int xCoord, yCoord;
};

static double squareDistance(int tx, int ty, const Point &pt) {
  double dx = static_cast<double>(tx - pt.xCoord);
  double dy = static_cast<double>(ty - pt.yCoord);
  return dx * dx + dy * dy;
}

int main() {
  int tx, ty;
  double radius;
  char line[256];
  std::string outputBuffer;

  while (true) {
    if (std::fgets(line, sizeof(line), stdin) == nullptr) break;
    if (std::sscanf(line, "%d %d %lf", &tx, &ty, &radius) < 3) break;
    if (radius < 0) break;

    if (std::fgets(line, sizeof(line), stdin) == nullptr) break;
    int pointCount;
    std::sscanf(line, "%d", &pointCount);

    std::vector<Point> points;
    points.reserve(pointCount);
    double radiusSq = radius * radius;

    for (int i = 0; i < pointCount; ++i) {
      if (std::fgets(line, sizeof(line), stdin) == nullptr) break;
      int px, py;
      std::sscanf(line, "%d %d", &px, &py);
      Point pt = {px, py};
      if (squareDistance(tx, ty, pt) <= radiusSq + 1e-9) {
        points.push_back(pt);
      }
    }

    int withinCount = static_cast<int>(points.size());
    if (withinCount == 0) {
      outputBuffer.push_back('0');
      outputBuffer.push_back('\n');
      if (outputBuffer.size() >= 131072) {
        std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
        outputBuffer.clear();
      }
      continue;
    }

    std::vector<double> angles;
    angles.reserve(withinCount * 2);
    for (int i = 0; i < withinCount; ++i) {
      double angle = std::atan2(
        static_cast<double>(points[i].yCoord - ty),
        static_cast<double>(points[i].xCoord - tx));
      angles.push_back(angle);
      angles.push_back(angle + 2.0 * M_PI);
    }

    std::sort(angles.begin(), angles.end());

    int maxPoints = 0;
    int rightIndex = 0;
    for (int leftIndex = 0; leftIndex < withinCount; ++leftIndex) {
      while (rightIndex < static_cast<int>(angles.size()) &&
             angles[rightIndex] - angles[leftIndex] <= M_PI + 1e-9) {
        ++rightIndex;
      }
      int currentCount = rightIndex - leftIndex;
      if (currentCount > maxPoints) {
        maxPoints = currentCount;
      }
    }

    char numBuf[16];
    int numLen = std::sprintf(numBuf, "%d\n", maxPoints);
    outputBuffer.append(numBuf, numLen);

    if (outputBuffer.size() >= 131072) {
      std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }

  return 0;
}