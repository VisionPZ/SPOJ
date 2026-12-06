#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    int testCount;
    cin >> testCount;
    while (testCount--) {
        int itemTypes, shipCount, shipVolume;
        long long commissionCost;
        cin >> itemTypes >> shipCount >> shipVolume >> commissionCost;
        
        vector<long long> bestVolume(18, 0);
        long long period = 1;
        for (int i = 0; i < itemTypes; i++) {
            long long itemWeight;
            int itemVolume;
            cin >> itemWeight >> itemVolume;
            if (bestVolume[itemVolume] < itemWeight) {
                bestVolume[itemVolume] = itemWeight;
            }
            period = period / __gcd(period, (long long)itemVolume) * itemVolume;
        }
        
        vector<long long> bestWeight(period + 1, 0);
        for (long long vol = 1; vol <= period; vol++) {
            for (int v = 1; v <= 17; v++) {
                if (bestVolume[v] > 0 && v <= vol) {
                    long long candidate = bestWeight[vol - v] + bestVolume[v];
                    if (bestWeight[vol] < candidate) {
                        bestWeight[vol] = candidate;
                    }
                }
            }
        }
        
        long long periodWeight = bestWeight[period];
        auto profitForShips = [&](int ns) -> long long {
            long long totalVolume = (long long)ns * shipVolume;
            long long result = periodWeight * (totalVolume / period) + bestWeight[totalVolume % period];
            return result - (ns - 1) * commissionCost;
        };
        
        vector<long long> dp(shipCount + 1, 0);
        for (int i = 1; i <= shipCount; i++) {
            for (int ns = 1; ns <= i; ns++) {
                long long candidate = dp[i - ns] + profitForShips(ns);
                if (dp[i] < candidate) {
                    dp[i] = candidate;
                }
            }
        }
        
        cout << dp[shipCount] << '\n';
    }
    return 0;
}