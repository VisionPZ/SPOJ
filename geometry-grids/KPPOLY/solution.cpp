#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

static std::vector<char> inputData;
static size_t scanPos;

static int nextInt() {
  while (scanPos < inputData.size() && (inputData[scanPos] < '0' || inputData[scanPos] > '9')
         && inputData[scanPos] != '-') {
    scanPos++;
  }
  int sign = 1;
  if (scanPos < inputData.size() && inputData[scanPos] == '-') {
    sign = -1;
    scanPos++;
  }
  int value = 0;
  while (scanPos < inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    scanPos++;
  }
  return sign * value;
}

struct Point {
  double x, y;
};

static std::vector<Point> points;
static const double halfPi = 1.5707963267948966;

static std::pair<double, double> supportVector(double angle) {
  const double dx = std::cos(angle);
  const double dy = std::sin(angle);
  double highest = -1e300, lowest = 1e300;
  double highX = 0, highY = 0, lowX = 0, lowY = 0;
  for (const Point &p : points) {
    const double projection = p.x * dx + p.y * dy;
    if (projection > highest) {
      highest = projection;
      highX = p.x;
      highY = p.y;
    }
    if (projection < lowest) {
      lowest = projection;
      lowX = p.x;
      lowY = p.y;
    }
  }
  return {highX - lowX, highY - lowY};
}

static double width(double angle) {
  const double dx = std::cos(angle);
  const double dy = std::sin(angle);
  double highest = -1e300, lowest = 1e300;
  for (const Point &p : points) {
    const double projection = p.x * dx + p.y * dy;
    if (projection > highest) highest = projection;
    if (projection < lowest) lowest = projection;
  }
  return highest - lowest;
}

static double extentSum(double angle) {
  return width(angle) + width(angle + halfPi);
}

int main() {
  char chunk[1 << 16];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.insert(inputData.end(), chunk, chunk + got);
  }
  const int vertexCount = nextInt();
  for (int i = 0; i < vertexCount; i++) {
    const int x = nextInt();
    const int y = nextInt();
    points.push_back({double(x), double(y)});
  }

  std::vector<double> critical;
  for (int i = 0; i < vertexCount; i++) {
    const int nxt = (i + 1) % vertexCount;
    const double dx = points[nxt].x - points[i].x;
    const double dy = points[nxt].y - points[i].y;
    double angle = std::atan2(dy, dx);
    angle = angle - std::floor(angle / halfPi) * halfPi;
    critical.push_back(angle);
  }
  std::sort(critical.begin(), critical.end());
  critical.push_back(critical[0] + halfPi);

  double minimumValue = 1e300;
  double maximumValue = -1e300;
  auto consider = [&](double angle) {
    const double value = extentSum(angle);
    if (value < minimumValue) minimumValue = value;
    if (value > maximumValue) maximumValue = value;
  };

  for (size_t index = 0; index + 1 < critical.size(); index++) {
    const double low = critical[index];
    const double high = critical[index + 1];
    consider(low);
    consider(high);
    const double middle = 0.5 * (low + high);
    const auto first = supportVector(middle);
    const auto second = supportVector(middle + halfPi);
    const double coefficientA = first.first + second.second;
    const double coefficientB = first.second - second.first;
    for (int turn = 0; turn <= 1; turn++) {
      double angle = std::atan2(coefficientB, coefficientA) + double(turn) * M_PI;
      while (angle < low) angle += M_PI;
      while (angle > high) angle -= M_PI;
      if (angle >= low && angle <= high) {
        const double value = coefficientA * std::cos(angle) + coefficientB * std::sin(angle);
        if (value < minimumValue) minimumValue = value;
        if (value > maximumValue) maximumValue = value;
      }
    }
  }
  std::printf("%.9f %.9f\n", minimumValue, maximumValue);
  return 0;
}
