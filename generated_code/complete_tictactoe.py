#!/usr/bin/env python3
"""
Complete Tic-Tac-Toe Game with Minimax AI
Combines the best parts from AgentMesh-generated code
"""

import math

class TicTacToeGame:
    def __init__(self):
        self.board = [[' ' for _ in range(3)] for _ in range(3)]
        self.human_player = 'O'
        self.ai_player = 'X'

    def print_board(self):
        """Display the current board state"""
        print("\n   0   1   2")
        for i in range(3):
            print(f"{i}  {self.board[i][0]} | {self.board[i][1]} | {self.board[i][2]}")
            if i < 2:
                print("  ---|---|---")

    def is_moves_left(self):
        """Check if there are moves left"""
        for row in self.board:
            if ' ' in row:
                return True
        return False

    def evaluate(self):
        """Evaluate board state for minimax"""
        # Check rows
        for row in self.board:
            if row[0] == row[1] == row[2] != ' ':
                return 10 if row[0] == self.ai_player else -10

        # Check columns
        for col in range(3):
            if self.board[0][col] == self.board[1][col] == self.board[2][col] != ' ':
                return 10 if self.board[0][col] == self.ai_player else -10

        # Check diagonals
        if self.board[0][0] == self.board[1][1] == self.board[2][2] != ' ':
            return 10 if self.board[0][0] == self.ai_player else -10
        if self.board[0][2] == self.board[1][1] == self.board[2][0] != ' ':
            return 10 if self.board[0][2] == self.ai_player else -10

        return 0

    def minimax(self, depth, is_maximizing):
        """Minimax algorithm implementation"""
        score = self.evaluate()

        # Terminal states
        if score == 10:
            return score - depth
        if score == -10:
            return score + depth
        if not self.is_moves_left():
            return 0

        if is_maximizing:
            best_score = -math.inf
            for i in range(3):
                for j in range(3):
                    if self.board[i][j] == ' ':
                        self.board[i][j] = self.ai_player
                        score = self.minimax(depth + 1, False)
                        self.board[i][j] = ' '
                        best_score = max(score, best_score)
            return best_score
        else:
            best_score = math.inf
            for i in range(3):
                for j in range(3):
                    if self.board[i][j] == ' ':
                        self.board[i][j] = self.human_player
                        score = self.minimax(depth + 1, True)
                        self.board[i][j] = ' '
                        best_score = min(score, best_score)
            return best_score

    def find_best_move(self):
        """Find the best move for AI using minimax"""
        best_score = -math.inf
        best_move = None

        for i in range(3):
            for j in range(3):
                if self.board[i][j] == ' ':
                    self.board[i][j] = self.ai_player
                    score = self.minimax(0, False)
                    self.board[i][j] = ' '
                    if score > best_score:
                        best_score = score
                        best_move = (i, j)

        return best_move

    def is_valid_move(self, row, col):
        """Check if move is valid"""
        return 0 <= row <= 2 and 0 <= col <= 2 and self.board[row][col] == ' '

    def make_move(self, row, col, player):
        """Make a move on the board"""
        if self.is_valid_move(row, col):
            self.board[row][col] = player
            return True
        return False

    def check_winner(self):
        """Check if there's a winner"""
        score = self.evaluate()
        if score == 10:
            return self.ai_player
        elif score == -10:
            return self.human_player
        elif not self.is_moves_left():
            return 'Tie'
        return None

    def play(self):
        """Main game loop"""
        print("🎮 Welcome to Tic-Tac-Toe!")
        print(f"You are '{self.human_player}', AI is '{self.ai_player}'")
        print("Enter your move as 'row col' (0-2 for each)")

        while True:
            self.print_board()

            # Human player's turn
            try:
                move = input("\nYour move (row col): ").strip().split()
                if len(move) != 2:
                    print("Please enter two numbers separated by space!")
                    continue

                row, col = int(move[0]), int(move[1])

                if not self.is_valid_move(row, col):
                    print("Invalid move! Try again.")
                    continue

                self.make_move(row, col, self.human_player)

            except ValueError:
                print("Please enter valid numbers!")
                continue
            except KeyboardInterrupt:
                print("\n\nThanks for playing! 👋")
                break

            # Check for game end
            winner = self.check_winner()
            if winner:
                self.print_board()
                if winner == 'Tie':
                    print("\n🤝 It's a tie!")
                elif winner == self.human_player:
                    print(f"\n🎉 You won! Great job!")
                else:
                    print(f"\n🤖 AI won! Better luck next time!")
                break

            # AI's turn
            print("\n🤖 AI is thinking...")
            ai_move = self.find_best_move()
            if ai_move:
                self.make_move(ai_move[0], ai_move[1], self.ai_player)
                print(f"AI chose: {ai_move[0]} {ai_move[1]}")

            # Check for game end after AI move
            winner = self.check_winner()
            if winner:
                self.print_board()
                if winner == 'Tie':
                    print("\n🤝 It's a tie!")
                elif winner == self.human_player:
                    print(f"\n🎉 You won! Great job!")
                else:
                    print(f"\n🤖 AI won! Better luck next time!")
                break

if __name__ == "__main__":
    game = TicTacToeGame()
    game.play()
