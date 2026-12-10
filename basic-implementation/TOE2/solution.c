#include <stdio.h>
#include <string.h>

static int hasWon(const char board[9], char player)
{
    if (board[0] == player && board[1] == player && board[2] == player) return 1;
    if (board[3] == player && board[4] == player && board[5] == player) return 1;
    if (board[6] == player && board[7] == player && board[8] == player) return 1;
    if (board[0] == player && board[3] == player && board[6] == player) return 1;
    if (board[1] == player && board[4] == player && board[7] == player) return 1;
    if (board[2] == player && board[5] == player && board[8] == player) return 1;
    if (board[0] == player && board[4] == player && board[8] == player) return 1;
    if (board[2] == player && board[4] == player && board[6] == player) return 1;
    return 0;
}

int main()
{
    char line[16];
    while (1)
    {
        if (scanf("%15s", line) != 1) break;
        if (line[0] == 'e' && line[1] == 'n' && line[2] == 'd') break;

        int xCount = 0, oCount = 0;
        for (int i = 0; i < 9; i++)
        {
            if (line[i] == 'X') xCount++;
            else if (line[i] == 'O') oCount++;
        }

        int xWins = hasWon(line, 'X');
        int oWins = hasWon(line, 'O');

        int valid = 1;
        if (oCount > xCount) valid = 0;
        else if (xCount - oCount > 1) valid = 0;
        else if (xWins && oWins) valid = 0;
        else if (xWins && xCount != oCount + 1) valid = 0;
        else if (oWins && xCount != oCount) valid = 0;
        else if (!xWins && !oWins && xCount + oCount != 9) valid = 0;

        puts(valid ? "valid" : "invalid");
    }
    return 0;
}