#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <queue>
#include <vector>

namespace {

const int maxRows = 4;
const int maxCols = 20;
const int maxGroupSize = 16005;
const int infinityMoves = 1000000000;
const double infinityBound = 1e30;
const double infinityDist = 1e30;

const int inputBlockBytes = 1 << 16;
const int outputBlockBytes = 1 << 16;

const int coordOffset = 256;
const int coordBits = 10;
const int coordMask = (1 << coordBits) - 1;
const int maxJumpAbs = 10;
const int maxMitmSteps = 11;
const int maxMitmStates = 250000;
const int hashTableSize = 1 << 20;
const int hashTableMask = hashTableSize - 1;

char inputBlock[inputBlockBytes];
int inputFilled = 0;
int inputCursor = 0;

int nextByte() {
    if (inputCursor == inputFilled) {
        inputFilled = static_cast<int>(std::fread(inputBlock, 1, inputBlockBytes, stdin));
        inputCursor = 0;
        if (inputFilled <= 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputBlock[inputCursor++]);
}

bool readInteger(int &valueOut) {
    int current = nextByte();
    while (current != -1 && (current < '0' || current > '9') && current != '-') {
        current = nextByte();
    }
    if (current == -1) {
        return false;
    }
    int sign = 1;
    if (current == '-') {
        sign = -1;
        current = nextByte();
    }
    int value = 0;
    while (current >= '0' && current <= '9') {
        value = value * 10 + (current - '0');
        current = nextByte();
    }
    valueOut = sign * value;
    return true;
}

char outputBlock[outputBlockBytes];
int outputFilled = 0;

void flushOutput() {
    if (outputFilled > 0) {
        std::fwrite(outputBlock, 1, outputFilled, stdout);
        outputFilled = 0;
    }
}

void writeIntegerLine(int value) {
    if (outputFilled + 32 > outputBlockBytes) {
        flushOutput();
    }
    if (value < 0) {
        outputBlock[outputFilled++] = '-';
        value = -value;
    }
    char digits[16];
    int digitCount = 0;
    if (value == 0) {
        digits[digitCount++] = '0';
    } else {
        while (value > 0) {
            digits[digitCount++] = static_cast<char>('0' + (value % 10));
            value /= 10;
        }
    }
    while (digitCount > 0) {
        outputBlock[outputFilled++] = digits[--digitCount];
    }
    outputBlock[outputFilled++] = '\n';
}

int absInt(int value) {
    return value < 0 ? -value : value;
}

double absDouble(double value) {
    return value < 0.0 ? -value : value;
}

int floorDivInt(int num, int den) {
    int quotient = num / den;
    int remainder = num % den;
    if (remainder != 0 && ((remainder < 0) != (den < 0))) {
        quotient -= 1;
    }
    return quotient;
}

double floorDivDouble(double num, double den) {
    double quotient = std::floor(num / den);
    while (quotient * den > num) {
        quotient -= 1.0;
    }
    while ((quotient + 1.0) * den <= num) {
        quotient += 1.0;
    }
    return quotient;
}

double gcdDouble(double first, double second) {
    first = absDouble(first);
    second = absDouble(second);
    while (second > 0.5) {
        double quotient = floorDivDouble(first, second);
        double remainder = first - quotient * second;
        first = second;
        second = remainder;
    }
    return first;
}

int compareRatio(double numFirst, double denFirst, double numSecond, double denSecond) {
    if (numFirst == numSecond && denFirst == denSecond) {
        return 0;
    }
    int swapSign = 1;
    for (int step = 0; step < 64; ++step) {
        double quotFirst = floorDivDouble(numFirst, denFirst);
        double quotSecond = floorDivDouble(numSecond, denSecond);
        if (quotFirst < quotSecond) {
            return -swapSign;
        }
        if (quotFirst > quotSecond) {
            return swapSign;
        }
        double remFirst = numFirst - quotFirst * denFirst;
        double remSecond = numSecond - quotSecond * denSecond;
        if (remFirst == 0.0 && remSecond == 0.0) {
            return 0;
        }
        if (remFirst == 0.0) {
            return -swapSign;
        }
        if (remSecond == 0.0) {
            return swapSign;
        }
        numFirst = denFirst;
        denFirst = remFirst;
        numSecond = denSecond;
        denSecond = remSecond;
        swapSign = -swapSign;
    }
    return 0;
}

int det3(int sub[3][3]) {
    return sub[0][0] * (sub[1][1] * sub[2][2] - sub[1][2] * sub[2][1])
         - sub[0][1] * (sub[1][0] * sub[2][2] - sub[1][2] * sub[2][0])
         + sub[0][2] * (sub[1][0] * sub[2][1] - sub[1][1] * sub[2][0]);
}

int computeDetAdj(int rank, int basisMat[maxRows][maxRows], int adjOut[maxRows][maxRows]) {
    if (rank == 1) {
        adjOut[0][0] = 1;
        return basisMat[0][0];
    }
    if (rank == 2) {
        adjOut[0][0] = basisMat[1][1];
        adjOut[0][1] = -basisMat[0][1];
        adjOut[1][0] = -basisMat[1][0];
        adjOut[1][1] = basisMat[0][0];
        return basisMat[0][0] * basisMat[1][1] - basisMat[0][1] * basisMat[1][0];
    }
    if (rank == 3) {
        int e00 = basisMat[0][0];
        int e01 = basisMat[0][1];
        int e02 = basisMat[0][2];
        int e10 = basisMat[1][0];
        int e11 = basisMat[1][1];
        int e12 = basisMat[1][2];
        int e20 = basisMat[2][0];
        int e21 = basisMat[2][1];
        int e22 = basisMat[2][2];
        int c00 = e11 * e22 - e12 * e21;
        int c01 = -(e10 * e22 - e12 * e20);
        int c02 = e10 * e21 - e11 * e20;
        int c10 = -(e01 * e22 - e02 * e21);
        int c11 = e00 * e22 - e02 * e20;
        int c12 = -(e00 * e21 - e01 * e20);
        int c20 = e01 * e12 - e02 * e11;
        int c21 = -(e00 * e12 - e02 * e10);
        int c22 = e00 * e11 - e01 * e10;
        adjOut[0][0] = c00;
        adjOut[0][1] = c10;
        adjOut[0][2] = c20;
        adjOut[1][0] = c01;
        adjOut[1][1] = c11;
        adjOut[1][2] = c21;
        adjOut[2][0] = c02;
        adjOut[2][1] = c12;
        adjOut[2][2] = c22;
        return e00 * c00 + e01 * c01 + e02 * c02;
    }
    int det = 0;
    for (int row = 0; row < 4; ++row) {
        for (int col = 0; col < 4; ++col) {
            int sub[3][3];
            int subRow = 0;
            for (int rowIdx = 0; rowIdx < 4; ++rowIdx) {
                if (rowIdx == row) {
                    continue;
                }
                int subCol = 0;
                for (int colIdx = 0; colIdx < 4; ++colIdx) {
                    if (colIdx == col) {
                        continue;
                    }
                    sub[subRow][subCol++] = basisMat[rowIdx][colIdx];
                }
                ++subRow;
            }
            int cofactor = det3(sub);
            if (((row + col) & 1) != 0) {
                cofactor = -cofactor;
            }
            adjOut[col][row] = cofactor;
            if (row == 0) {
                det += basisMat[0][col] * cofactor;
            }
        }
    }
    return det;
}

void computeColumnHnf(int rank, int basisMat[maxRows][maxRows], int hnfOut[maxRows][maxRows]) {
    for (int row = 0; row < rank; ++row) {
        for (int col = 0; col < rank; ++col) {
            hnfOut[row][col] = basisMat[row][col];
        }
    }
    for (int row = 0; row < rank; ++row) {
        for (int col = row + 1; col < rank; ++col) {
            while (hnfOut[row][col] != 0) {
                int quotient = floorDivInt(hnfOut[row][row], hnfOut[row][col]);
                for (int idx = 0; idx < rank; ++idx) {
                    hnfOut[idx][row] -= quotient * hnfOut[idx][col];
                }
                for (int idx = 0; idx < rank; ++idx) {
                    int saved = hnfOut[idx][row];
                    hnfOut[idx][row] = hnfOut[idx][col];
                    hnfOut[idx][col] = saved;
                }
            }
        }
        if (hnfOut[row][row] < 0) {
            for (int idx = 0; idx < rank; ++idx) {
                hnfOut[idx][row] = -hnfOut[idx][row];
            }
        }
        for (int col = 0; col < row; ++col) {
            int quotient = floorDivInt(hnfOut[row][col], hnfOut[row][row]);
            for (int idx = 0; idx < rank; ++idx) {
                hnfOut[idx][col] -= quotient * hnfOut[idx][row];
            }
        }
    }
}

int hnfIndexInt(int rank, int hnf[maxRows][maxRows], const int vec[maxRows]) {
    int work[maxRows];
    for (int idx = 0; idx < rank; ++idx) {
        work[idx] = vec[idx];
    }
    int groupId = 0;
    for (int row = 0; row < rank; ++row) {
        int quotient = floorDivInt(work[row], hnf[row][row]);
        for (int idx = row; idx < rank; ++idx) {
            work[idx] -= quotient * hnf[idx][row];
        }
        groupId = groupId * hnf[row][row] + work[row];
    }
    return groupId;
}

int hnfIndexDouble(int rank, int hnf[maxRows][maxRows], const double vec[maxRows]) {
    double work[maxRows];
    for (int idx = 0; idx < rank; ++idx) {
        work[idx] = vec[idx];
    }
    int groupId = 0;
    for (int row = 0; row < rank; ++row) {
        double quotient = floorDivDouble(work[row], static_cast<double>(hnf[row][row]));
        for (int idx = row; idx < rank; ++idx) {
            work[idx] -= quotient * static_cast<double>(hnf[idx][row]);
        }
        groupId = groupId * hnf[row][row] + static_cast<int>(work[row]);
    }
    return groupId;
}

struct ReducedSystem {
    bool consistent;
    int rowCount;
    int colCount;
    int coeff[maxRows][maxCols];
    int target[maxRows];
};

ReducedSystem reduceFullRank(int fullMat[maxRows][maxCols], int fullRhs[maxRows], int colTotal) {
    ReducedSystem sys;
    sys.consistent = false;
    sys.rowCount = 0;
    sys.colCount = colTotal;
    double work[maxRows][maxCols + 1];
    int origRow[maxRows];
    for (int row = 0; row < maxRows; ++row) {
        origRow[row] = row;
        for (int col = 0; col < colTotal; ++col) {
            work[row][col] = static_cast<double>(fullMat[row][col]);
        }
        work[row][colTotal] = static_cast<double>(fullRhs[row]);
    }
    int rank = 0;
    for (int col = 0; col < colTotal && rank < maxRows; ++col) {
        int pivotRow = -1;
        for (int row = rank; row < maxRows; ++row) {
            if (work[row][col] != 0.0) {
                pivotRow = row;
                break;
            }
        }
        if (pivotRow == -1) {
            continue;
        }
        if (pivotRow != rank) {
            for (int colIdx = 0; colIdx <= colTotal; ++colIdx) {
                double saved = work[rank][colIdx];
                work[rank][colIdx] = work[pivotRow][colIdx];
                work[pivotRow][colIdx] = saved;
            }
            int savedRow = origRow[rank];
            origRow[rank] = origRow[pivotRow];
            origRow[pivotRow] = savedRow;
        }
        double pivotVal = work[rank][col];
        for (int row = rank + 1; row < maxRows; ++row) {
            double rowVal = work[row][col];
            if (rowVal == 0.0) {
                continue;
            }
            double common = gcdDouble(pivotVal, rowVal);
            double scaleRow = pivotVal / common;
            double scalePivot = rowVal / common;
            double rowGcd = 0.0;
            for (int colIdx = col; colIdx <= colTotal; ++colIdx) {
                work[row][colIdx] = work[row][colIdx] * scaleRow - work[rank][colIdx] * scalePivot;
                if (work[row][colIdx] != 0.0) {
                    rowGcd = (rowGcd == 0.0) ? absDouble(work[row][colIdx])
                                             : gcdDouble(rowGcd, work[row][colIdx]);
                }
            }
            if (rowGcd > 1.0) {
                for (int colIdx = col; colIdx <= colTotal; ++colIdx) {
                    work[row][colIdx] /= rowGcd;
                }
            }
        }
        ++rank;
    }
    for (int row = rank; row < maxRows; ++row) {
        if (work[row][colTotal] != 0.0) {
            return sys;
        }
    }
    sys.consistent = true;
    sys.rowCount = rank;
    for (int row = 0; row < rank; ++row) {
        int sourceRow = origRow[row];
        for (int col = 0; col < colTotal; ++col) {
            sys.coeff[row][col] = fullMat[sourceRow][col];
        }
        sys.target[row] = fullRhs[sourceRow];
    }
    return sys;
}

struct LpResult {
    bool feasible;
    int basis[maxRows];
    int status[maxCols];
    int detAbs;
    int invMat[maxRows][maxRows];
    double rhs[maxRows];
    double objNum;
};

int runSimplexPhase(int rank, int totalVars, const int extMat[maxRows][maxCols + maxRows],
                    const double extCap[maxCols + maxRows], const int cost[maxCols + maxRows],
                    const double shiftedRhs[maxRows], int basis[maxRows],
                    int status[maxCols + maxRows], int invMat[maxRows][maxRows],
                    double rhs[maxRows]) {
    int detAbs = 1;
    for (;;) {
        int basisMat[maxRows][maxRows];
        int adj[maxRows][maxRows];
        for (int col = 0; col < rank; ++col) {
            int varIdx = basis[col];
            for (int row = 0; row < rank; ++row) {
                basisMat[row][col] = extMat[row][varIdx];
            }
        }
        int det = computeDetAdj(rank, basisMat, adj);
        if (det < 0) {
            detAbs = -det;
            for (int row = 0; row < rank; ++row) {
                for (int col = 0; col < rank; ++col) {
                    invMat[row][col] = -adj[row][col];
                }
            }
        } else {
            detAbs = det;
            for (int row = 0; row < rank; ++row) {
                for (int col = 0; col < rank; ++col) {
                    invMat[row][col] = adj[row][col];
                }
            }
        }
        double remRhs[maxRows];
        for (int row = 0; row < rank; ++row) {
            remRhs[row] = shiftedRhs[row];
        }
        for (int varIdx = 0; varIdx < totalVars; ++varIdx) {
            if (status[varIdx] == 2) {
                double capVal = extCap[varIdx];
                for (int row = 0; row < rank; ++row) {
                    remRhs[row] -= capVal * static_cast<double>(extMat[row][varIdx]);
                }
            }
        }
        for (int row = 0; row < rank; ++row) {
            double total = 0.0;
            for (int col = 0; col < rank; ++col) {
                total += static_cast<double>(invMat[row][col]) * remRhs[col];
            }
            rhs[row] = total;
        }
        int basisCost[maxRows];
        for (int col = 0; col < rank; ++col) {
            basisCost[col] = cost[basis[col]];
        }
        int enterVar = -1;
        int enterDir = 0;
        int enterCol[maxRows];
        for (int varIdx = 0; varIdx < totalVars; ++varIdx) {
            if (status[varIdx] == 0 || extCap[varIdx] == 0.0) {
                continue;
            }
            int colVec[maxRows];
            int reducedCost = detAbs * cost[varIdx];
            for (int row = 0; row < rank; ++row) {
                int total = 0;
                for (int idx = 0; idx < rank; ++idx) {
                    total += invMat[row][idx] * extMat[idx][varIdx];
                }
                colVec[row] = total;
                reducedCost -= basisCost[row] * total;
            }
            if ((status[varIdx] == 1 && reducedCost < 0) ||
                (status[varIdx] == 2 && reducedCost > 0)) {
                enterVar = varIdx;
                enterDir = (status[varIdx] == 1) ? 1 : -1;
                for (int row = 0; row < rank; ++row) {
                    enterCol[row] = colVec[row];
                }
                break;
            }
        }
        if (enterVar == -1) {
            return detAbs;
        }
        bool hasBest = (extCap[enterVar] < infinityBound * 0.5);
        double bestNum = hasBest ? extCap[enterVar] : 0.0;
        double bestDen = 1.0;
        int leaveRow = -1;
        int leaveSide = 0;
        for (int row = 0; row < rank; ++row) {
            int dirVal = enterDir * enterCol[row];
            int basicVar = basis[row];
            if (dirVal > 0) {
                double num = rhs[row];
                double den = static_cast<double>(dirVal);
                int cmp = hasBest ? compareRatio(num, den, bestNum, bestDen) : -1;
                if (cmp < 0 || (cmp == 0 && (leaveRow == -1 || basicVar < basis[leaveRow]))) {
                    hasBest = true;
                    bestNum = num;
                    bestDen = den;
                    leaveRow = row;
                    leaveSide = 1;
                }
            } else if (dirVal < 0 && extCap[basicVar] < infinityBound * 0.5) {
                double num = static_cast<double>(detAbs) * extCap[basicVar] - rhs[row];
                double den = static_cast<double>(-dirVal);
                int cmp = hasBest ? compareRatio(num, den, bestNum, bestDen) : -1;
                if (cmp < 0 || (cmp == 0 && (leaveRow == -1 || basicVar < basis[leaveRow]))) {
                    hasBest = true;
                    bestNum = num;
                    bestDen = den;
                    leaveRow = row;
                    leaveSide = 2;
                }
            }
        }
        if (leaveRow == -1) {
            status[enterVar] = (enterDir == 1) ? 2 : 1;
        } else {
            int oldVar = basis[leaveRow];
            status[oldVar] = leaveSide;
            status[enterVar] = 0;
            basis[leaveRow] = enterVar;
        }
    }
}

LpResult solveBoundedLp(const ReducedSystem &sys, const double lower[maxCols],
                        const double upper[maxCols]) {
    LpResult lpOut;
    lpOut.feasible = false;
    int rank = sys.rowCount;
    int colTotal = sys.colCount;
    double shiftedRhs[maxRows];
    std::memset(shiftedRhs, 0, sizeof(shiftedRhs));
    for (int row = 0; row < rank; ++row) {
        shiftedRhs[row] = static_cast<double>(sys.target[row]);
    }
    double fixedCost = 0.0;
    double extCap[maxCols + maxRows];
    int extMat[maxRows][maxCols + maxRows];
    std::memset(extCap, 0, sizeof(extCap));
    std::memset(extMat, 0, sizeof(extMat));
    for (int varIdx = 0; varIdx < colTotal; ++varIdx) {
        if (upper[varIdx] < lower[varIdx]) {
            return lpOut;
        }
        fixedCost += lower[varIdx];
        for (int row = 0; row < rank; ++row) {
            extMat[row][varIdx] = sys.coeff[row][varIdx];
            shiftedRhs[row] -= lower[varIdx] * static_cast<double>(sys.coeff[row][varIdx]);
        }
        extCap[varIdx] = (upper[varIdx] > infinityBound * 0.5)
                         ? infinityBound
                         : (upper[varIdx] - lower[varIdx]);
    }
    int status[maxCols + maxRows];
    for (int varIdx = 0; varIdx < colTotal; ++varIdx) {
        status[varIdx] = 1;
    }
    int basis[maxRows];
    for (int row = 0; row < rank; ++row) {
        int artVar = colTotal + row;
        int signVal = (shiftedRhs[row] >= 0.0) ? 1 : -1;
        for (int targetRow = 0; targetRow < rank; ++targetRow) {
            extMat[targetRow][artVar] = (targetRow == row) ? signVal : 0;
        }
        extCap[artVar] = infinityBound;
        status[artVar] = 0;
        basis[row] = artVar;
    }
    int phaseOneCost[maxCols + maxRows];
    std::memset(phaseOneCost, 0, sizeof(phaseOneCost));
    for (int row = 0; row < rank; ++row) {
        phaseOneCost[colTotal + row] = 1;
    }
    int invMat[maxRows][maxRows];
    double rhs[maxRows];
    int detAbs = runSimplexPhase(rank, colTotal + rank, extMat, extCap, phaseOneCost,
                                 shiftedRhs, basis, status, invMat, rhs);
    double artSum = 0.0;
    for (int row = 0; row < rank; ++row) {
        if (basis[row] >= colTotal) {
            artSum += rhs[row];
        }
    }
    if (artSum > 0.0) {
        return lpOut;
    }
    for (int pos = 0; pos < rank; ++pos) {
        if (basis[pos] >= colTotal) {
            int basisMat[maxRows][maxRows];
            int adj[maxRows][maxRows];
            for (int col = 0; col < rank; ++col) {
                for (int row = 0; row < rank; ++row) {
                    basisMat[row][col] = extMat[row][basis[col]];
                }
            }
            int det = computeDetAdj(rank, basisMat, adj);
            int signAdj = (det < 0) ? -1 : 1;
            bool swapped = false;
            for (int varIdx = 0; varIdx < colTotal; ++varIdx) {
                if (status[varIdx] == 0 || extCap[varIdx] == 0.0) {
                    continue;
                }
                int pivotEntry = 0;
                for (int idx = 0; idx < rank; ++idx) {
                    pivotEntry += (signAdj * adj[pos][idx]) * extMat[idx][varIdx];
                }
                if (pivotEntry != 0) {
                    status[basis[pos]] = 1;
                    status[varIdx] = 0;
                    basis[pos] = varIdx;
                    swapped = true;
                    break;
                }
            }
            if (!swapped) {
                extCap[basis[pos]] = 0.0;
            }
        }
    }
    int phaseTwoCost[maxCols + maxRows];
    std::memset(phaseTwoCost, 0, sizeof(phaseTwoCost));
    for (int varIdx = 0; varIdx < colTotal; ++varIdx) {
        phaseTwoCost[varIdx] = 1;
    }
    for (int row = 0; row < rank; ++row) {
        extCap[colTotal + row] = 0.0;
    }
    detAbs = runSimplexPhase(rank, colTotal + rank, extMat, extCap, phaseTwoCost,
                             shiftedRhs, basis, status, invMat, rhs);
    double upperCost = 0.0;
    for (int varIdx = 0; varIdx < colTotal; ++varIdx) {
        if (status[varIdx] == 2) {
            upperCost += extCap[varIdx];
        }
    }
    double rhsSum = 0.0;
    for (int row = 0; row < rank; ++row) {
        rhsSum += rhs[row];
    }
    lpOut.feasible = true;
    lpOut.detAbs = detAbs;
    for (int row = 0; row < rank; ++row) {
        lpOut.basis[row] = basis[row];
        lpOut.rhs[row] = rhs[row];
        for (int col = 0; col < rank; ++col) {
            lpOut.invMat[row][col] = invMat[row][col];
        }
    }
    for (int varIdx = 0; varIdx < colTotal; ++varIdx) {
        lpOut.status[varIdx] = status[varIdx];
    }
    lpOut.objNum = (fixedCost + upperCost) * static_cast<double>(detAbs) + rhsSum;
    return lpOut;
}

double groupDist[maxGroupSize];
int groupPrevState[maxGroupSize];
int groupPrevEdge[maxGroupSize];

struct HeapEntry {
    double dist;
    int state;
    bool operator<(const HeapEntry &other) const {
        return dist > other.dist;
    }
};

struct GroupResult {
    int status;
    double lowerBound;
};

GroupResult solveGroupProblem(const ReducedSystem &sys, const double lower[maxCols],
                              const LpResult &lp) {
    GroupResult grpOut;
    grpOut.status = 0;
    grpOut.lowerBound = 0.0;
    int rank = sys.rowCount;
    int colTotal = sys.colCount;
    int detAbs = lp.detAbs;
    if (detAbs > maxGroupSize - 1) {
        return grpOut;
    }
    int basisMat[maxRows][maxRows];
    for (int col = 0; col < rank; ++col) {
        int varIdx = lp.basis[col];
        for (int row = 0; row < rank; ++row) {
            basisMat[row][col] = sys.coeff[row][varIdx];
        }
    }
    int hnf[maxRows][maxRows];
    computeColumnHnf(rank, basisMat, hnf);
    int radices[maxRows];
    for (int row = 0; row < rank; ++row) {
        radices[row] = hnf[row][row];
    }
    double shiftedRhs[maxRows];
    for (int row = 0; row < rank; ++row) {
        shiftedRhs[row] = static_cast<double>(sys.target[row]);
        for (int varIdx = 0; varIdx < colTotal; ++varIdx) {
            shiftedRhs[row] -= lower[varIdx] * static_cast<double>(sys.coeff[row][varIdx]);
        }
    }
    int targetState = hnfIndexDouble(rank, hnf, shiftedRhs);
    int edgeCount = 0;
    int edgeCol[maxCols][maxRows];
    int edgeOrig[maxCols][maxRows];
    int edgeWeight[maxCols];
    int edgeGroup[maxCols];
    for (int varIdx = 0; varIdx < colTotal; ++varIdx) {
        if (lp.status[varIdx] == 0) {
            continue;
        }
        int colVec[maxRows];
        int colSum = 0;
        for (int row = 0; row < rank; ++row) {
            int total = 0;
            for (int idx = 0; idx < rank; ++idx) {
                total += lp.invMat[row][idx] * sys.coeff[idx][varIdx];
            }
            colVec[row] = total;
            colSum += total;
        }
        int origCol[maxRows];
        for (int row = 0; row < rank; ++row) {
            origCol[row] = sys.coeff[row][varIdx];
        }
        int groupVal = hnfIndexInt(rank, hnf, origCol);
        if (groupVal == 0) {
            continue;
        }
        int weight = detAbs - colSum;
        int matched = -1;
        for (int prev = 0; prev < edgeCount; ++prev) {
            if (edgeGroup[prev] == groupVal) {
                matched = prev;
                break;
            }
        }
        if (matched != -1) {
            if (weight < edgeWeight[matched]) {
                edgeWeight[matched] = weight;
                for (int row = 0; row < rank; ++row) {
                    edgeCol[matched][row] = colVec[row];
                    edgeOrig[matched][row] = origCol[row];
                }
            }
            continue;
        }
        edgeGroup[edgeCount] = groupVal;
        edgeWeight[edgeCount] = weight;
        for (int row = 0; row < rank; ++row) {
            edgeCol[edgeCount][row] = colVec[row];
            edgeOrig[edgeCount][row] = origCol[row];
        }
        ++edgeCount;
    }
    for (int state = 0; state < detAbs; ++state) {
        groupDist[state] = infinityDist;
        groupPrevState[state] = -1;
        groupPrevEdge[state] = -1;
    }
    std::priority_queue<HeapEntry> pq;
    groupDist[0] = 0.0;
    HeapEntry startEntry;
    startEntry.dist = 0.0;
    startEntry.state = 0;
    pq.push(startEntry);
    while (!pq.empty()) {
        HeapEntry top = pq.top();
        pq.pop();
        if (top.dist != groupDist[top.state]) {
            continue;
        }
        if (top.state == targetState) {
            break;
        }
        int stateVec[maxRows];
        int remIdx = top.state;
        for (int row = rank - 1; row >= 0; --row) {
            stateVec[row] = remIdx % radices[row];
            remIdx /= radices[row];
        }
        for (int edgeIdx = 0; edgeIdx < edgeCount; ++edgeIdx) {
            int nextVec[maxRows];
            for (int row = 0; row < rank; ++row) {
                nextVec[row] = stateVec[row] + edgeOrig[edgeIdx][row];
            }
            int nextState = hnfIndexInt(rank, hnf, nextVec);
            double nextDist = top.dist + static_cast<double>(edgeWeight[edgeIdx]);
            if (nextDist < groupDist[nextState]) {
                groupDist[nextState] = nextDist;
                groupPrevState[nextState] = top.state;
                groupPrevEdge[nextState] = edgeIdx;
                HeapEntry nextEntry;
                nextEntry.dist = nextDist;
                nextEntry.state = nextState;
                pq.push(nextEntry);
            }
        }
    }
    if (groupDist[targetState] >= infinityDist * 0.5) {
        grpOut.status = -1;
        return grpOut;
    }
    double remBasic[maxRows];
    for (int row = 0; row < rank; ++row) {
        remBasic[row] = lp.rhs[row];
    }
    int curState = targetState;
    while (curState != 0) {
        int edgeIdx = groupPrevEdge[curState];
        for (int row = 0; row < rank; ++row) {
            remBasic[row] -= static_cast<double>(edgeCol[edgeIdx][row]);
        }
        curState = groupPrevState[curState];
    }
    double totalMoves = (lp.objNum + groupDist[targetState]) / static_cast<double>(detAbs);
    grpOut.lowerBound = totalMoves;
    bool allNonNeg = true;
    for (int row = 0; row < rank; ++row) {
        if (remBasic[row] < 0.0) {
            allNonNeg = false;
            break;
        }
    }
    grpOut.status = allNonNeg ? 1 : 0;
    return grpOut;
}

struct DiffSummary {
    bool possible;
    bool exact;
    double lowerBound;
    double exactMoves;
    ReducedSystem sys;
};

double ceilDivExact(double num, double den) {
    double value = std::ceil(num / den);
    while ((value - 1.0) * den >= num) {
        value -= 1.0;
    }
    while (value * den < num) {
        value += 1.0;
    }
    return value;
}

int findFractionalVar(const ReducedSystem &sys, const LpResult &lp,
                      const double lower[maxCols], double &branchFloor) {
    int chosenVar = -1;
    double bestSpread = -1.0;
    double detVal = static_cast<double>(lp.detAbs);
    for (int row = 0; row < sys.rowCount; ++row) {
        double quotient = floorDivDouble(lp.rhs[row], detVal);
        double remainder = lp.rhs[row] - quotient * detVal;
        if (remainder > 0.0) {
            if (lp.basis[row] >= sys.colCount) {
                continue;
            }
            double spread = (remainder < detVal - remainder) ? remainder : (detVal - remainder);
            if (spread > bestSpread) {
                bestSpread = spread;
                chosenVar = lp.basis[row];
                branchFloor = lower[chosenVar] + quotient;
            }
        }
    }
    return chosenVar;
}

DiffSummary analyzeParityDiff(int fullMat[maxRows][maxCols], int fullRhs[maxRows], int colTotal) {
    DiffSummary summary;
    summary.possible = false;
    summary.exact = false;
    summary.lowerBound = static_cast<double>(infinityMoves);
    summary.exactMoves = static_cast<double>(infinityMoves);
    summary.sys = reduceFullRank(fullMat, fullRhs, colTotal);
    if (!summary.sys.consistent) {
        return summary;
    }
    if (summary.sys.rowCount == 0) {
        summary.possible = true;
        summary.exact = true;
        summary.lowerBound = 0.0;
        summary.exactMoves = 0.0;
        return summary;
    }
    double lower[maxCols];
    double upper[maxCols];
    for (int varIdx = 0; varIdx < colTotal; ++varIdx) {
        lower[varIdx] = 0.0;
        upper[varIdx] = infinityBound;
    }
    LpResult lp = solveBoundedLp(summary.sys, lower, upper);
    if (!lp.feasible) {
        return summary;
    }
    double lpBound = ceilDivExact(lp.objNum, static_cast<double>(lp.detAbs));
    double dummyFloor = 0.0;
    if (findFractionalVar(summary.sys, lp, lower, dummyFloor) == -1) {
        summary.possible = true;
        summary.exact = true;
        summary.lowerBound = lpBound;
        summary.exactMoves = lpBound;
        return summary;
    }
    GroupResult grp = solveGroupProblem(summary.sys, lower, lp);
    if (grp.status == -1) {
        return summary;
    }
    summary.possible = true;
    summary.lowerBound = (grp.lowerBound > lpBound) ? grp.lowerBound : lpBound;
    if (grp.status == 1) {
        summary.exact = true;
        summary.exactMoves = grp.lowerBound;
    }
    return summary;
}

struct BranchNode {
    double lbCost;
    double lpVal;
    double lower[maxCols];
    double upper[maxCols];
    int branchVar;
    double branchFloor;
    bool operator<(const BranchNode &other) const {
        if (lbCost != other.lbCost) {
            return lbCost > other.lbCost;
        }
        return lpVal > other.lpVal;
    }
};

void pushBranchNode(const ReducedSystem &sys, std::priority_queue<BranchNode> &pq,
                    const double lower[maxCols], const double upper[maxCols],
                    double &bestAnswer) {
    LpResult lp = solveBoundedLp(sys, lower, upper);
    if (!lp.feasible) {
        return;
    }
    double detVal = static_cast<double>(lp.detAbs);
    double lbCost = ceilDivExact(lp.objNum, detVal);
    if (lbCost >= bestAnswer) {
        return;
    }
    double branchFloor = 0.0;
    int branchVar = findFractionalVar(sys, lp, lower, branchFloor);
    if (branchVar == -1) {
        bestAnswer = lbCost;
        return;
    }
    bool allUnbounded = true;
    for (int varIdx = 0; varIdx < sys.colCount; ++varIdx) {
        if (upper[varIdx] < infinityBound * 0.5) {
            allUnbounded = false;
            break;
        }
    }
    for (int row = 0; row < sys.rowCount; ++row) {
        if (lp.basis[row] >= sys.colCount) {
            allUnbounded = false;
            break;
        }
    }
    if (allUnbounded) {
        GroupResult grp = solveGroupProblem(sys, lower, lp);
        if (grp.status == -1) {
            return;
        }
        if (grp.lowerBound > lbCost) {
            lbCost = grp.lowerBound;
        }
        if (lbCost >= bestAnswer) {
            return;
        }
        if (grp.status == 1) {
            bestAnswer = grp.lowerBound;
            return;
        }
    }
    BranchNode node;
    node.lbCost = lbCost;
    node.lpVal = lp.objNum / detVal;
    for (int varIdx = 0; varIdx < sys.colCount; ++varIdx) {
        node.lower[varIdx] = lower[varIdx];
        node.upper[varIdx] = upper[varIdx];
    }
    node.branchVar = branchVar;
    node.branchFloor = branchFloor;
    pq.push(node);
}

double solveBranchAndBound(const ReducedSystem &sys, double bestLimit) {
    double bestAnswer = bestLimit;
    std::priority_queue<BranchNode> pq;
    double lower[maxCols];
    double upper[maxCols];
    for (int varIdx = 0; varIdx < sys.colCount; ++varIdx) {
        lower[varIdx] = 0.0;
        upper[varIdx] = infinityBound;
    }
    pushBranchNode(sys, pq, lower, upper, bestAnswer);
    while (!pq.empty()) {
        BranchNode top = pq.top();
        pq.pop();
        if (top.lbCost >= bestAnswer) {
            break;
        }
        int branchVar = top.branchVar;
        double branchFloor = top.branchFloor;
        if (branchFloor < top.upper[branchVar]) {
            double upperLeft[maxCols];
            for (int varIdx = 0; varIdx < sys.colCount; ++varIdx) {
                upperLeft[varIdx] = top.upper[varIdx];
            }
            upperLeft[branchVar] = branchFloor;
            pushBranchNode(sys, pq, top.lower, upperLeft, bestAnswer);
        }
        if (branchFloor + 1.0 > top.lower[branchVar] &&
            branchFloor + 1.0 <= top.upper[branchVar]) {
            double lowerRight[maxCols];
            for (int varIdx = 0; varIdx < sys.colCount; ++varIdx) {
                lowerRight[varIdx] = top.lower[varIdx];
            }
            lowerRight[branchVar] = branchFloor + 1.0;
            pushBranchNode(sys, pq, lowerRight, top.upper, bestAnswer);
        }
    }
    return bestAnswer;
}

unsigned int hashKeys[hashTableSize];
unsigned int hashStamps[hashTableSize];
unsigned int activeStamp = 1;

void nextHashStamp() {
    ++activeStamp;
    if (activeStamp == 0) {
        std::memset(hashStamps, 0, sizeof(hashStamps));
        activeStamp = 1;
    }
}

unsigned int hashKeyIndex(unsigned int key) {
    unsigned int mixed = key * 2654435761U;
    return (mixed >> 12) & static_cast<unsigned int>(hashTableMask);
}

bool hashInsert(unsigned int key) {
    unsigned int slot = hashKeyIndex(key);
    while (hashStamps[slot] == activeStamp) {
        if (hashKeys[slot] == key) {
            return false;
        }
        slot = (slot + 1U) & static_cast<unsigned int>(hashTableMask);
    }
    hashStamps[slot] = activeStamp;
    hashKeys[slot] = key;
    return true;
}

bool hashContains(unsigned int key) {
    unsigned int slot = hashKeyIndex(key);
    while (hashStamps[slot] == activeStamp) {
        if (hashKeys[slot] == key) {
            return true;
        }
        slot = (slot + 1U) & static_cast<unsigned int>(hashTableMask);
    }
    return false;
}

unsigned int packCoord(int coordA, int coordG, int coordV) {
    return static_cast<unsigned int>(coordA + coordOffset)
         | (static_cast<unsigned int>(coordG + coordOffset) << coordBits)
         | (static_cast<unsigned int>(coordV + coordOffset) << (coordBits * 2));
}

int unpackCoord(unsigned int key, int axis) {
    return static_cast<int>((key >> (axis * coordBits)) & static_cast<unsigned int>(coordMask))
         - coordOffset;
}

bool expandLayer(const std::vector<unsigned int> &prevLayer, const int stepVec[maxCols][3],
                 int stepCount, std::vector<unsigned int> &nextLayer) {
    nextLayer.clear();
    nextHashStamp();
    int prevSize = static_cast<int>(prevLayer.size());
    for (int idx = 0; idx < prevSize; ++idx) {
        unsigned int packed = prevLayer[idx];
        int baseA = unpackCoord(packed, 0);
        int baseG = unpackCoord(packed, 1);
        int baseV = unpackCoord(packed, 2);
        for (int moveIdx = 0; moveIdx < stepCount; ++moveIdx) {
            unsigned int nextKey = packCoord(baseA + stepVec[moveIdx][0],
                                             baseG + stepVec[moveIdx][1],
                                             baseV + stepVec[moveIdx][2]);
            if (hashInsert(nextKey)) {
                nextLayer.push_back(nextKey);
                if (static_cast<int>(nextLayer.size()) > maxMitmStates) {
                    return false;
                }
            }
        }
    }
    return true;
}

bool layersMatchTarget(const std::vector<unsigned int> &scanLayer,
                       int scanMaxSteps,
                       const std::vector<unsigned int> &lookupLayer,
                       int lookupMaxSteps, int targetA, int targetG, int targetV) {
    const std::vector<unsigned int> *smallLayer = &scanLayer;
    const std::vector<unsigned int> *bigLayer = &lookupLayer;
    int smallBound = lookupMaxSteps * maxJumpAbs;
    if (lookupLayer.size() < scanLayer.size()) {
        smallLayer = &lookupLayer;
        bigLayer = &scanLayer;
        smallBound = scanMaxSteps * maxJumpAbs;
    }
    nextHashStamp();
    int bigSize = static_cast<int>(bigLayer->size());
    for (int idx = 0; idx < bigSize; ++idx) {
        hashInsert((*bigLayer)[idx]);
    }
    int smallSize = static_cast<int>(smallLayer->size());
    for (int idx = 0; idx < smallSize; ++idx) {
        unsigned int packed = (*smallLayer)[idx];
        int needA = targetA - unpackCoord(packed, 0);
        int needG = targetG - unpackCoord(packed, 1);
        int needV = targetV - unpackCoord(packed, 2);
        if (absInt(needA) > smallBound || absInt(needG) > smallBound || absInt(needV) > smallBound) {
            continue;
        }
        if (hashContains(packCoord(needA, needG, needV))) {
            return true;
        }
    }
    return false;
}

bool tryParityMitm(int targetA, int targetG, int targetV,
                   const int evenVec[maxCols][3], int evenCount,
                   const int oddVec[maxCols][3], int oddCount,
                   const DiffSummary summaries[3], int minBound, int maxAllowed,
                   int &answerOut) {
    if (minBound > maxAllowed || maxAllowed <= 0) {
        return false;
    }
    int stepLimit = (maxAllowed + 1) / 2;
    if (stepLimit > maxMitmSteps) {
        stepLimit = maxMitmSteps;
    }
    std::vector<unsigned int> evenCur(1, packCoord(0, 0, 0));
    std::vector<unsigned int> oddCur(1, packCoord(0, 0, 0));
    std::vector<unsigned int> evenNext;
    std::vector<unsigned int> oddNext;
    evenNext.reserve(4096);
    oddNext.reserve(4096);
    for (int halfSteps = 0; halfSteps <= stepLimit; ++halfSteps) {
        int evenTotal = halfSteps * 2;
        if (evenTotal >= minBound && evenTotal <= maxAllowed &&
            summaries[1].possible && !summaries[1].exact &&
            summaries[1].lowerBound <= static_cast<double>(evenTotal)) {
            if (layersMatchTarget(evenCur, halfSteps, oddCur, halfSteps, targetA, targetG, targetV)) {
                answerOut = evenTotal;
                return true;
            }
        }
        if (evenTotal >= maxAllowed || halfSteps == stepLimit) {
            break;
        }
        bool needEvenNext = (summaries[2].possible && !summaries[2].exact) ||
                            (evenTotal + 2 <= maxAllowed);
        bool needOddNext = (summaries[0].possible && !summaries[0].exact) ||
                           (evenTotal + 2 <= maxAllowed);
        if (needEvenNext) {
            if (!expandLayer(evenCur, evenVec, evenCount, evenNext)) {
                return false;
            }
        } else {
            evenNext.clear();
        }
        if (needOddNext) {
            if (!expandLayer(oddCur, oddVec, oddCount, oddNext)) {
                return false;
            }
        } else {
            oddNext.clear();
        }
        int oddTotal = evenTotal + 1;
        if (oddTotal >= minBound && oddTotal <= maxAllowed) {
            if (summaries[2].possible && !summaries[2].exact &&
                summaries[2].lowerBound <= static_cast<double>(oddTotal)) {
                if (layersMatchTarget(evenNext, halfSteps + 1, oddCur, halfSteps, targetA, targetG, targetV)) {
                    answerOut = oddTotal;
                    return true;
                }
            }
            if (summaries[0].possible && !summaries[0].exact &&
                summaries[0].lowerBound <= static_cast<double>(oddTotal)) {
                if (layersMatchTarget(oddNext, halfSteps + 1, evenCur, halfSteps, targetA, targetG, targetV)) {
                    answerOut = oddTotal;
                    return true;
                }
            }
        }
        evenCur.swap(evenNext);
        oddCur.swap(oddNext);
    }
    return false;
}

int solveCase(int targetA, int targetG, int targetV, int jumpCount,
              const int jumpA[maxCols], const int jumpG[maxCols], const int jumpV[maxCols]) {
    if (targetA == 0 && targetG == 0 && targetV == 0) {
        return 0;
    }
    int fullMat[maxRows][maxCols];
    int uniqueCount = 0;
    int evenVec[maxCols][3];
    int oddVec[maxCols][3];
    int evenCount = 0;
    int oddCount = 0;
    for (int idx = 0; idx < jumpCount; ++idx) {
        int paritySign = ((idx & 1) == 0) ? 1 : -1;
        bool duplicate = false;
        for (int prev = 0; prev < uniqueCount; ++prev) {
            if (fullMat[0][prev] == jumpA[idx] && fullMat[1][prev] == jumpG[idx] &&
                fullMat[2][prev] == jumpV[idx] && fullMat[3][prev] == paritySign) {
                duplicate = true;
                break;
            }
        }
        if (duplicate) {
            continue;
        }
        fullMat[0][uniqueCount] = jumpA[idx];
        fullMat[1][uniqueCount] = jumpG[idx];
        fullMat[2][uniqueCount] = jumpV[idx];
        fullMat[3][uniqueCount] = paritySign;
        ++uniqueCount;
        if (paritySign == 1) {
            evenVec[evenCount][0] = jumpA[idx];
            evenVec[evenCount][1] = jumpG[idx];
            evenVec[evenCount][2] = jumpV[idx];
            ++evenCount;
        } else {
            oddVec[oddCount][0] = jumpA[idx];
            oddVec[oddCount][1] = jumpG[idx];
            oddVec[oddCount][2] = jumpV[idx];
            ++oddCount;
        }
    }
    DiffSummary summaries[3];
    double bestExact = static_cast<double>(infinityMoves);
    double unresolvedLower = static_cast<double>(infinityMoves);
    bool hasUnresolved = false;
    for (int diffIdx = 0; diffIdx < 3; ++diffIdx) {
        int fullRhs[maxRows];
        fullRhs[0] = targetA;
        fullRhs[1] = targetG;
        fullRhs[2] = targetV;
        fullRhs[3] = diffIdx - 1;
        summaries[diffIdx] = analyzeParityDiff(fullMat, fullRhs, uniqueCount);
        if (summaries[diffIdx].exact && summaries[diffIdx].exactMoves < bestExact) {
            bestExact = summaries[diffIdx].exactMoves;
        } else if (summaries[diffIdx].possible && !summaries[diffIdx].exact) {
            hasUnresolved = true;
            if (summaries[diffIdx].lowerBound < unresolvedLower) {
                unresolvedLower = summaries[diffIdx].lowerBound;
            }
        }
    }
    if (!hasUnresolved || unresolvedLower >= bestExact) {
        return (bestExact >= static_cast<double>(infinityMoves) - 0.5)
               ? -1
               : static_cast<int>(bestExact + 0.5);
    }
    int maxMitmLimit = static_cast<int>(bestExact + 0.5) - 1;
    if (maxMitmLimit > maxMitmSteps * 2) {
        maxMitmLimit = maxMitmSteps * 2;
    }
    int minMitmBound = static_cast<int>(unresolvedLower + 0.5);
    if (minMitmBound < 1) {
        minMitmBound = 1;
    }
    int mitmAnswer = -1;
    if (tryParityMitm(targetA, targetG, targetV, evenVec, evenCount, oddVec, oddCount,
                      summaries, minMitmBound, maxMitmLimit, mitmAnswer)) {
        return mitmAnswer;
    }
    double bestAnswer = bestExact;
    for (int diffIdx = 0; diffIdx < 3; ++diffIdx) {
        if (!summaries[diffIdx].possible || summaries[diffIdx].exact) {
            continue;
        }
        if (summaries[diffIdx].lowerBound >= bestAnswer) {
            continue;
        }
        double candidate = solveBranchAndBound(summaries[diffIdx].sys, bestAnswer);
        if (candidate < bestAnswer) {
            bestAnswer = candidate;
        }
    }
    return (bestAnswer >= static_cast<double>(infinityMoves) - 0.5)
           ? -1
           : static_cast<int>(bestAnswer + 0.5);
}

}

int main() {
    int testCount = 0;
    if (!readInteger(testCount)) {
        return 0;
    }
    for (int caseIdx = 0; caseIdx < testCount; ++caseIdx) {
        int startA = 0;
        int startG = 0;
        int startV = 0;
        int endA = 0;
        int endG = 0;
        int endV = 0;
        int jumpCount = 0;
        readInteger(startA);
        readInteger(startG);
        readInteger(startV);
        readInteger(endA);
        readInteger(endG);
        readInteger(endV);
        readInteger(jumpCount);
        int jumpA[maxCols];
        int jumpG[maxCols];
        int jumpV[maxCols];
        for (int idx = 0; idx < jumpCount; ++idx) {
            readInteger(jumpA[idx]);
        }
        for (int idx = 0; idx < jumpCount; ++idx) {
            readInteger(jumpG[idx]);
        }
        for (int idx = 0; idx < jumpCount; ++idx) {
            readInteger(jumpV[idx]);
        }
        writeIntegerLine(solveCase(endA - startA, endG - startG, endV - startV,
                                   jumpCount, jumpA, jumpG, jumpV));
    }
    flushOutput();
    return 0;
}
