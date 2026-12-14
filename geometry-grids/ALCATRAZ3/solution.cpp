#include <cstdio>

namespace {

constexpr int kMaxSide = 100;
constexpr int kMaxCells = kMaxSide * kMaxSide;

int rows;
int cols;
long long requiredMoves;
char cells[kMaxSide * kMaxSide + kMaxSide + 2];
bool visited[kMaxCells];
int startCell;
bool found;

int unvisitedNeighbors(int cell) {
  int row = cell / cols;
  int col = cell % cols;
  int count = 0;
  if (row > 0 && cells[cell - cols] != '*' && !visited[cell - cols]) ++count;
  if (row + 1 < rows && cells[cell + cols] != '*' && !visited[cell + cols]) ++count;
  if (col > 0 && cells[cell - 1] != '*' && !visited[cell - 1]) ++count;
  if (col + 1 < cols && cells[cell + 1] != '*' && !visited[cell + 1]) ++count;
  return count;
}

void search(int cell, int depth, int arrival) {
  visited[cell] = true;
  int next[4];
  int nextCount = 0;
  int row = cell / cols;
  int col = cell % cols;
  int neighbors[4];
  int neighborCount = 0;
  int order[4] = {arrival, (arrival + 1) % 4, (arrival + 3) % 4, (arrival + 2) % 4};
  for (int slot = 0; slot < 4; ++slot) {
    int dir = order[slot];
    if (dir == 0 && row > 0) neighbors[neighborCount++] = cell - cols;
    if (dir == 1 && col + 1 < cols) neighbors[neighborCount++] = cell + 1;
    if (dir == 2 && row + 1 < rows) neighbors[neighborCount++] = cell + cols;
    if (dir == 3 && col > 0) neighbors[neighborCount++] = cell - 1;
  }
  for (int index = 0; index < neighborCount; ++index) {
    int candidate = neighbors[index];
    if (candidate == startCell) {
      if (depth + 1 >= requiredMoves) {
        found = true;
        visited[cell] = false;
        return;
      }
    } else if (cells[candidate] != '*' && !visited[candidate]) {
      next[nextCount++] = candidate;
    }
  }
  for (int index = 1; index < nextCount; ++index) {
    int value = next[index];
    int options = unvisitedNeighbors(value);
    int position = index - 1;
    while (position >= 1 && unvisitedNeighbors(next[position]) > options) {
      next[position + 1] = next[position];
      --position;
    }
    next[position + 1] = value;
  }
  for (int index = 0; index < nextCount && !found; ++index) {
    int nextRow = next[index] / cols;
    int nextCol = next[index] % cols;
    int dir = nextRow < row ? 0 : (nextCol > col ? 1 : (nextRow > row ? 2 : 3));
    search(next[index], depth + 1, dir);
  }
  visited[cell] = false;
}

int coreComponentSize() {
  int degree[kMaxCells] = {};
  int removed[kMaxCells] = {};
  int queue[kMaxCells];
  int total = rows * cols;
  for (int cell = 0; cell < total; ++cell) {
    removed[cell] = 0;
    degree[cell] = 0;
    if (cells[cell] == '*') continue;
    int row = cell / cols;
    int col = cell % cols;
    if (row > 0 && cells[cell - cols] != '*') ++degree[cell];
    if (row + 1 < rows && cells[cell + cols] != '*') ++degree[cell];
    if (col > 0 && cells[cell - 1] != '*') ++degree[cell];
    if (col + 1 < cols && cells[cell + 1] != '*') ++degree[cell];
  }
  int head = 0;
  int tail = 0;
  for (int cell = 0; cell < total; ++cell) {
    if (cells[cell] != '*' && degree[cell] <= 1) queue[tail++] = cell;
  }
  while (head < tail) {
    int cell = queue[head++];
    if (removed[cell]) continue;
    removed[cell] = 1;
    int row = cell / cols;
    int col = cell % cols;
    int neighbors[4];
    int neighborCount = 0;
    if (row > 0) neighbors[neighborCount++] = cell - cols;
    if (row + 1 < rows) neighbors[neighborCount++] = cell + cols;
    if (col > 0) neighbors[neighborCount++] = cell - 1;
    if (col + 1 < cols) neighbors[neighborCount++] = cell + 1;
    for (int index = 0; index < neighborCount; ++index) {
      int other = neighbors[index];
      if (cells[other] == '*' || removed[other]) continue;
      --degree[other];
      if (degree[other] <= 1) queue[tail++] = other;
    }
  }
  if (removed[startCell]) return 0;
  int component[kMaxCells] = {};
  head = 0;
  tail = 0;
  queue[tail++] = startCell;
  component[startCell] = 1;
  int size = 0;
  while (head < tail) {
    int cell = queue[head++];
    ++size;
    int row = cell / cols;
    int col = cell % cols;
    int neighbors[4];
    int neighborCount = 0;
    if (row > 0) neighbors[neighborCount++] = cell - cols;
    if (row + 1 < rows) neighbors[neighborCount++] = cell + cols;
    if (col > 0) neighbors[neighborCount++] = cell - 1;
    if (col + 1 < cols) neighbors[neighborCount++] = cell + 1;
    for (int index = 0; index < neighborCount; ++index) {
      int other = neighbors[index];
      if (cells[other] == '*' || removed[other] || component[other]) continue;
      component[other] = 1;
      queue[tail++] = other;
    }
  }
  return size;
}

}

int main() {
  if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
  if (std::scanf("%lld", &requiredMoves) != 1) return 0;
  int startRow = 0;
  int startCol = 0;
  if (std::scanf("%d %d", &startRow, &startCol) != 2) return 0;
  if (rows < 1 || rows > kMaxSide || cols < 1 || cols > kMaxSide) {
    std::printf("NO\n");
    return 0;
  }
  for (int row = 0; row < rows; ++row) {
    for (int col = 0; col < cols; ++col) {
      char value = 0;
      if (std::scanf(" %c", &value) != 1) return 0;
      cells[row * cols + col] = value;
    }
  }
  cells[rows * cols] = 0;
  --startRow;
  --startCol;
  if (startRow < 0 || startRow >= rows || startCol < 0 || startCol >= cols) {
    std::printf("NO\n");
    return 0;
  }
  startCell = startRow * cols + startCol;
  cells[startCell] = '.';
  if (requiredMoves <= 0) {
    std::printf("YES\n");
    return 0;
  }
  int openCells = 0;
  for (int cell = 0; cell < rows * cols; ++cell) {
    if (cells[cell] != '*') ++openCells;
  }
  if (requiredMoves > openCells) {
    std::printf("NO\n");
    return 0;
  }
  if (requiredMoves <= 2) {
    std::printf("%s\n", unvisitedNeighbors(startCell) > 0 ? "YES" : "NO");
    return 0;
  }
  if (requiredMoves > coreComponentSize()) {
    std::printf("NO\n");
    return 0;
  }
  search(startCell, 0, 0);
  std::printf("%s\n", found ? "YES" : "NO");
  return 0;
}
