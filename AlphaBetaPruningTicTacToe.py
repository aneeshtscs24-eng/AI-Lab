import math


def print_ttt_board(board):
  for i in range(0, 9, 3):
    print(" | ".join(board[i : i + 3]))
    if i < 6:
      print("-" * 9)
  print()


def check_ttt_winner(board):
  wins = [
      (0, 1, 2),
      (3, 4, 5),
      (6, 7, 8),  # Rows
      (0, 3, 6),
      (1, 4, 7),
      (2, 5, 8),  # Cols
      (0, 4, 8),
      (2, 4, 6),  # Diagonals
  ]
  for a, b, c in wins:
    if board[a] == board[b] == board[c] and board[a] != " ":
      return board[a]
  return None


def alpha_beta_ttt(board, depth, alpha, beta, is_maximizing):
  winner = check_ttt_winner(board)
  if winner == "O":  # AI wins
    return 10 - depth
  if winner == "X":  # Human wins
    return depth - 10
  if " " not in board:  # Draw
    return 0

  if is_maximizing:
    max_eval = -math.inf
    for i in range(9):
      if board[i] == " ":
        board[i] = "O"
        score = alpha_beta_ttt(board, depth + 1, alpha, beta, False)
        board[i] = " "
        max_eval = max(max_eval, score)
        alpha = max(alpha, score)
        if beta <= alpha:
          break  # Beta cutoff
    return max_eval
  else:
    min_eval = math.inf
    for i in range(9):
      if board[i] == " ":
        board[i] = "X"
        score = alpha_beta_ttt(board, depth + 1, alpha, beta, True)
        board[i] = " "
        min_eval = min(min_eval, score)
        beta = min(beta, score)
        if beta <= alpha:
          break  # Alpha cutoff
    return min_eval


def best_ttt_move(board):
  best_score = -math.inf
  move = -1
  for i in range(9):
    if board[i] == " ":
      board[i] = "O"
      score = alpha_beta_ttt(board, 0, -math.inf, math.inf, False)
      board[i] = " "
      if score > best_score:
        best_score = score
        move = i
  return move


if __name__ == "__main__":
  board = ["X", "O", "X", " ", "O", " ", " ", " ", " "]
  print("Current Tic-Tac-Toe Board:")
  print_ttt_board(board)
  ai_choice = best_ttt_move(board)
  board[ai_choice] = "O"
  print(f"AI ('O') plays position {ai_choice}:")
  print_ttt_board(board)