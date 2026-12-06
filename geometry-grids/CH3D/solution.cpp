#include <cstdio>
#include <cmath>
#include <vector>
#include <algorithm>
using namespace std;

static const double EPS = 1e-9;

struct Vec3 {
  double x, y, z;
  Vec3() : x(0), y(0), z(0) {}
  Vec3(double x, double y, double z) : x(x), y(y), z(z) {}
  Vec3 operator-(const Vec3 &other) const {
    return Vec3(x - other.x, y - other.y, z - other.z);
  }
  Vec3 cross(const Vec3 &other) const {
    return Vec3(y * other.z - z * other.y, z * other.x - x * other.z,
                x * other.y - y * other.x);
  }
  double dot(const Vec3 &other) const {
    return x * other.x + y * other.y + z * other.z;
  }
  double length() const { return sqrt(x * x + y * y + z * z); }
};

struct Face {
  int vertex[3];
  int neighbour[3];
  double normalX, normalY, normalZ, planeOffset;
};

struct HorizonEdge {
  int start, end, outsideFace, outsideEdge;
};

int pointCount;
vector<Vec3> point;
vector<char> isInitialCorner;
vector<Face> faceSlot;
vector<char> slotAlive;
vector<int> freeSlot;

void setFacePlane(Face &face) {
  Vec3 a = point[face.vertex[0]];
  Vec3 b = point[face.vertex[1]];
  Vec3 c = point[face.vertex[2]];
  Vec3 normal = (b - a).cross(c - a);
  face.normalX = normal.x;
  face.normalY = normal.y;
  face.normalZ = normal.z;
  face.planeOffset = normal.dot(a);
}

double sideOf(const Face &face, const Vec3 &p) {
  return face.normalX * p.x + face.normalY * p.y + face.normalZ * p.z
         - face.planeOffset;
}

int newSlot() {
  if (!freeSlot.empty()) {
    int slot = freeSlot.back();
    freeSlot.pop_back();
    return slot;
  }
  int slot = (int)faceSlot.size();
  faceSlot.push_back(Face());
  slotAlive.push_back(0);
  return slot;
}

bool buildInitialHull() {
  int first = 0;
  int second = -1;
  double bestDistance = 1e-18;
  for (int i = 1; i < pointCount; i++) {
    Vec3 delta = point[i] - point[first];
    double distance = delta.dot(delta);
    if (distance > bestDistance) {
      bestDistance = distance;
      second = i;
    }
  }
  if (second < 0) return false;

  Vec3 lineDirection = point[second] - point[first];
  int third = -1;
  double bestArea = 1e-12;
  for (int i = 0; i < pointCount; i++) {
    double area = lineDirection.cross(point[i] - point[first]).length();
    if (area > bestArea) {
      bestArea = area;
      third = i;
    }
  }
  if (third < 0) return false;

  Vec3 baseNormal = lineDirection.cross(point[third] - point[first]);
  int fourth = -1;
  double bestVolume = 1e-9;
  for (int i = 0; i < pointCount; i++) {
    double volume = fabs(baseNormal.dot(point[i] - point[first]));
    if (volume > bestVolume) {
      bestVolume = volume;
      fourth = i;
    }
  }
  if (fourth < 0) return false;

  int corner[4] = {first, second, third, fourth};
  isInitialCorner.assign(pointCount, 0);
  for (int i = 0; i < 4; i++) isInitialCorner[corner[i]] = 1;
  int triangle[4][3] = {{0, 1, 2}, {0, 1, 3}, {0, 2, 3}, {1, 2, 3}};
  int opposite[4] = {3, 2, 1, 0};

  faceSlot.clear();
  slotAlive.clear();
  freeSlot.clear();
  for (int t = 0; t < 4; t++) {
    Face face;
    for (int i = 0; i < 3; i++) {
      face.vertex[i] = corner[triangle[t][i]];
      face.neighbour[i] = -1;
    }
    Vec3 a = point[face.vertex[0]];
    Vec3 b = point[face.vertex[1]];
    Vec3 c = point[face.vertex[2]];
    Vec3 normal = (b - a).cross(c - a);
    if (normal.dot(point[corner[opposite[t]]] - a) > 0) {
      swap(face.vertex[1], face.vertex[2]);
    }
    setFacePlane(face);
    faceSlot.push_back(face);
    slotAlive.push_back(1);
  }

  for (int f = 0; f < 4; f++) {
    for (int i = 0; i < 3; i++) {
      int a = faceSlot[f].vertex[i];
      int b = faceSlot[f].vertex[(i + 1) % 3];
      bool linked = false;
      for (int g = 0; g < 4 && !linked; g++) {
        if (g == f) continue;
        for (int j = 0; j < 3; j++) {
          if (faceSlot[g].vertex[j] == b
              && faceSlot[g].vertex[(j + 1) % 3] == a) {
            faceSlot[f].neighbour[i] = g;
            faceSlot[g].neighbour[j] = f;
            linked = true;
            break;
          }
        }
      }
      if (!linked) return false;
    }
  }
  return true;
}

vector<char> visibleMark;
vector<int> visibleFaces;
vector<int> edgeStartIndex;
vector<int> edgeStartStamp;
int currentStamp = 0;

bool addPoint(int index) {
  int slotCount = (int)faceSlot.size();
  Vec3 p = point[index];

  visibleMark.assign(slotCount, 0);
  visibleFaces.clear();
  for (int f = 0; f < slotCount; f++) {
    if (!slotAlive[f]) continue;
    if (sideOf(faceSlot[f], p) > EPS) {
      visibleMark[f] = 1;
      visibleFaces.push_back(f);
    }
  }
  if (visibleFaces.empty()) return true;

  vector<HorizonEdge> horizon;
  horizon.reserve(visibleFaces.size() * 3);
  for (size_t v = 0; v < visibleFaces.size(); v++) {
    int f = visibleFaces[v];
    for (int i = 0; i < 3; i++) {
      int neighbour = faceSlot[f].neighbour[i];
      if (neighbour < 0 || !slotAlive[neighbour]) return false;
      if (visibleMark[neighbour]) continue;
      int a = faceSlot[f].vertex[i];
      int b = faceSlot[f].vertex[(i + 1) % 3];
      int edge = -1;
      for (int j = 0; j < 3; j++) {
        if (faceSlot[neighbour].vertex[j] == b
            && faceSlot[neighbour].vertex[(j + 1) % 3] == a) {
          edge = j;
          break;
        }
      }
      if (edge < 0) return false;
      HorizonEdge entry;
      entry.start = a;
      entry.end = b;
      entry.outsideFace = neighbour;
      entry.outsideEdge = edge;
      horizon.push_back(entry);
    }
  }

  int horizonCount = (int)horizon.size();
  if (horizonCount < 3) return false;

  currentStamp++;
  for (int k = 0; k < horizonCount; k++) {
    int start = horizon[k].start;
    if (edgeStartStamp[start] == currentStamp) return false;
    edgeStartStamp[start] = currentStamp;
    edgeStartIndex[start] = k;
  }

  vector<int> order;
  order.reserve(horizonCount);
  vector<char> used(horizonCount, 0);
  int cursor = 0;
  for (int step = 0; step < horizonCount; step++) {
    if (used[cursor]) return false;
    used[cursor] = 1;
    order.push_back(cursor);
    int end = horizon[cursor].end;
    if (edgeStartStamp[end] != currentStamp) return false;
    cursor = edgeStartIndex[end];
  }
  if (cursor != 0) return false;

  for (size_t v = 0; v < visibleFaces.size(); v++) {
    slotAlive[visibleFaces[v]] = 0;
    freeSlot.push_back(visibleFaces[v]);
  }

  vector<int> newFaceIndex(horizonCount);
  for (int k = 0; k < horizonCount; k++) {
    newFaceIndex[order[k]] = newSlot();
  }
  for (int k = 0; k < horizonCount; k++) {
    HorizonEdge &entry = horizon[order[k]];
    int slot = newFaceIndex[order[k]];
    Face &face = faceSlot[slot];
    face.vertex[0] = entry.start;
    face.vertex[1] = entry.end;
    face.vertex[2] = index;
    face.neighbour[0] = entry.outsideFace;
    face.neighbour[1] = newFaceIndex[order[(k + 1) % horizonCount]];
    face.neighbour[2] =
        newFaceIndex[order[(k + horizonCount - 1) % horizonCount]];
    setFacePlane(face);
    slotAlive[slot] = 1;
  }
  for (int k = 0; k < horizonCount; k++) {
    HorizonEdge &entry = horizon[order[k]];
    faceSlot[entry.outsideFace].neighbour[entry.outsideEdge] =
        newFaceIndex[order[k]];
  }
  return true;
}

void solveCase() {
  faceSlot.clear();
  slotAlive.clear();
  freeSlot.clear();
  edgeStartIndex.assign(pointCount, -1);
  edgeStartStamp.assign(pointCount, 0);
  currentStamp = 0;
  if (pointCount < 4) {
    printf("0.0000 0.0000\n");
    return;
  }
  if (!buildInitialHull()) {
    printf("0.0000 0.0000\n");
    return;
  }

  for (int i = 0; i < pointCount; i++) {
    if (!isInitialCorner[i]) addPoint(i);
  }

  Vec3 center(0, 0, 0);
  for (int i = 0; i < pointCount; i++) {
    center.x += point[i].x;
    center.y += point[i].y;
    center.z += point[i].z;
  }
  center.x /= pointCount;
  center.y /= pointCount;
  center.z /= pointCount;

  double area = 0.0;
  double volume = 0.0;
  for (size_t f = 0; f < faceSlot.size(); f++) {
    if (!slotAlive[f]) continue;
    Vec3 a = point[faceSlot[f].vertex[0]];
    Vec3 b = point[faceSlot[f].vertex[1]];
    Vec3 c = point[faceSlot[f].vertex[2]];
    area += 0.5 * (b - a).cross(c - a).length();
    volume += (a - center).dot((b - center).cross(c - center)) / 6.0;
  }
  if (volume < 0) volume = -volume;
  printf("%.4f %.4f\n", area, volume);
}

int main() {
  int testCount;
  if (scanf("%d", &testCount) != 1) return 0;
  for (int test = 0; test < testCount; test++) {
    if (scanf("%d", &pointCount) != 1) return 0;
    point.resize(pointCount);
    for (int i = 0; i < pointCount; i++) {
      scanf("%lf%lf%lf", &point[i].x, &point[i].y, &point[i].z);
    }
    solveCase();
  }
  return 0;
}
