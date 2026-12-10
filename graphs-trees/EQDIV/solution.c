#include <stdio.h>
#include <string.h>
#include <stdlib.h>

#define MAX_N 100

int grid[MAX_N][MAX_N];
int visited[MAX_N][MAX_N];
int queue[MAX_N * MAX_N][2];
char inputBuffer[65536];

int parseLine(int gridSize, int regionId) {
    if (fgets(inputBuffer, sizeof(inputBuffer), stdin) == NULL) return 0;
    int length = strlen(inputBuffer);
    int pos = 0;
    int pairsPlaced = 0;
    while (pos < length && pairsPlaced < gridSize) {
        while (pos < length && (inputBuffer[pos] == ' ' || inputBuffer[pos] == '\t')) pos++;
        if (pos >= length || inputBuffer[pos] == '\n' || inputBuffer[pos] == '\r') break;
        int value = 0;
        while (pos < length && inputBuffer[pos] >= '0' && inputBuffer[pos] <= '9') {
            value = value * 10 + (inputBuffer[pos] - '0');
            pos++;
        }
        while (pos < length && (inputBuffer[pos] == ' ' || inputBuffer[pos] == '\t')) pos++;
        if (pos >= length || inputBuffer[pos] == '\n' || inputBuffer[pos] == '\r') break;
        int value2 = 0;
        while (pos < length && inputBuffer[pos] >= '0' && inputBuffer[pos] <= '9') {
            value2 = value2 * 10 + (inputBuffer[pos] - '0');
            pos++;
        }
        if (value >= 1 && value <= gridSize && value2 >= 1 && value2 <= gridSize) {
            grid[value - 1][value2 - 1] = regionId;
            pairsPlaced++;
        }
    }
    return 1;
}

int bfsConnectedCount(int startRow, int startCol, int regionId, int gridSize) {
    memset(visited, 0, sizeof(visited));
    int head = 0, tail = 0;
    visited[startRow][startCol] = 1;
    queue[tail][0] = startRow;
    queue[tail][1] = startCol;
    tail++;
    int count = 0;
    while (head < tail) {
        int row = queue[head][0];
        int col = queue[head][1];
        head++;
        count++;
        if (row > 0 && grid[row - 1][col] == regionId && !visited[row - 1][col]) {
            visited[row - 1][col] = 1;
            queue[tail][0] = row - 1;
            queue[tail][1] = col;
            tail++;
        }
        if (row + 1 < gridSize && grid[row + 1][col] == regionId && !visited[row + 1][col]) {
            visited[row + 1][col] = 1;
            queue[tail][0] = row + 1;
            queue[tail][1] = col;
            tail++;
        }
        if (col > 0 && grid[row][col - 1] == regionId && !visited[row][col - 1]) {
            visited[row][col - 1] = 1;
            queue[tail][0] = row;
            queue[tail][1] = col - 1;
            tail++;
        }
        if (col + 1 < gridSize && grid[row][col + 1] == regionId && !visited[row][col + 1]) {
            visited[row][col + 1] = 1;
            queue[tail][0] = row;
            queue[tail][1] = col + 1;
            tail++;
        }
    }
    return count;
}

int main() {
    int n;
    while (1) {
        if (fgets(inputBuffer, sizeof(inputBuffer), stdin) == NULL) break;
        n = atoi(inputBuffer);
        if (n == 0) break;
        for (int row = 0; row < n; row++) {
            for (int col = 0; col < n; col++) {
                grid[row][col] = n;
            }
        }
        for (int regionId = 1; regionId < n; regionId++) {
            parseLine(n, regionId);
        }
        int goodFlag = 1;
        for (int checkRegion = 1; checkRegion <= n && goodFlag; checkRegion++) {
            int startRow = -1, startCol = -1;
            for (int row = 0; row < n && startRow == -1; row++) {
                for (int col = 0; col < n && startRow == -1; col++) {
                    if (grid[row][col] == checkRegion) {
                        startRow = row;
                        startCol = col;
                    }
                }
            }
            if (startRow == -1) {
                goodFlag = 0;
                break;
            }
            int cellCount = bfsConnectedCount(startRow, startCol, checkRegion, n);
            if (cellCount != n) {
                goodFlag = 0;
            }
        }
        if (goodFlag) {
            printf("good\n");
        } else {
            printf("wrong\n");
        }
    }
    return 0;
}