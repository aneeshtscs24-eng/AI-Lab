import math
import random

ROWS = 6
COLS = 7
EMPTY = "."
HUMAN = "X"
AI = "O"


def create_board():
  return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]


def print_c4_board(board):
  for row in board:
    print(" ".join(row))
  print("0 1 2 3 4 5 6\n")


def is_valid_col(board, col):
  return board[0][col] == EMPTY


def get_valid_cols(board):
  # Order columns from center outward (3, 2, 4, 1, 5, 0, 6) for faster Alpha-Beta pruning
  center_order = [3, 2, 4, 1, 5, 0, 6]
  return [c for c in center_order if is_valid_col(board, c)]


def get_next_open_row(board, col):
  for r in range(ROWS - 1, -1, -1):
    if board[r][col] == EMPTY:
      return r
  return None


def winning_move(board, piece):
  # Horizontal
  for r in range(ROWS):
    for c in range(COLS - 3):
      if all(board[r][c + i] == piece for i in range(4)):
        return True
  # Vertical
  for r in range(ROWS - 3):
    for c in range(COLS):
      if all(board[r + i][c] == piece for i in range(4)):
        return True
  # Positive diagonal
  for r in range(ROWS - 3):
    for c in range(COLS - 3):
      if all(board[r + i][c + i] == piece for i in range(4)):
        return True
  # Negative diagonal
  for r in range(3, ROWS):
    for c in range(COLS - 3):
      if all(board[r - i][c + i] == piece for i in range(4)):
        return True
  return False


def evaluate_window(window, piece):
  score = 0
  opp_piece = HUMAN if piece == AI else AI

  if window.count(piece) == 4:
    score += 100
  elif window.count(piece) == 3 and window.count(EMPTY) == 1:
    score += 5
  elif window.count(piece) == 2 and window.count(EMPTY) == 2:
    score += 2

  if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
    score -= 4  # Block opponent's 3-in-a-row threat

  return score


def score_position(board, piece):
  score = 0
  # Center column preference
  center_col = [board[r][COLS // 2] for r in range(ROWS)]
  score += center_col.count(piece) * 3

  # Horizontal windows
  for r in range(ROWS):
    for c in range(COLS - 3):
      score += evaluate_window(board[r][c : c + 4], piece)

  # Vertical windows
  for c in range(COLS):
    col_array = [board[r][c] for r in range(ROWS)]
    for r in range(ROWS - 3):
      score += evaluate_window(col_array[r : r + 4], piece)

  # Diagonals
  for r in range(ROWS - 3):
    for c in range(COLS - 3):
      pos_diag = [board[r + i][c + i] for i in range(4)]
      neg_diag = [board[r + 3 - i][c + i] for i in range(4)]
      score += evaluate_window(pos_diag, piece)
      score += evaluate_window(neg_diag, piece)

  return score


def alpha_beta_c4(board, depth, alpha, beta, is_maximizing):
  valid_cols = get_valid_cols(board)
  is_terminal = (
      winning_move(board, AI)
      or winning_move(board, HUMAN)
      or len(valid_cols) == 0
  )

  if depth == 0 or is_terminal:
    if is_terminal:
      if winning_move(board, AI):
        return (None, 1000000 + depth)
      elif winning_move(board, HUMAN):
        return (None, -1000000 - depth)
      else:
        return (None, 0)  # Draw
    return (None, score_position(board, AI))

  if is_maximizing:
    max_eval = -math.inf
    best_col = random.choice(valid_cols)
    for col in valid_cols:
      row = get_next_open_row(board, col)
      board[row][col] = AI
      _, eval_score = alpha_beta_c4(board, depth - 1, alpha, beta, False)
      board[row][col] = EMPTY

      if eval_score > max_eval:
        max_eval = eval_score
        best_col = col
      alpha = max(alpha, eval_score)
      if beta <= alpha:
        break  # Beta cutoff
    return best_col, max_eval

  else:
    min_eval = math.inf
    best_col = random.choice(valid_cols)
    for col in valid_cols:
      row = get_next_open_row(board, col)
      board[row][col] = HUMAN
      _, eval_score = alpha_beta_c4(board, depth - 1, alpha, beta, True)
      board[row][col] = EMPTY

      if eval_score < min_eval:
        min_eval = eval_score
        best_col = col
      beta = min(beta, eval_score)
      if beta <= alpha:
        break  # Alpha cutoff
    return best_col, min_eval


if __name__ == "__main__":
  board = create_board()
  # Set up a mid-game board where Human threatens 3-in-a-row horizontally
  for c in [1, 2, 3]:
    board[ROWS - 1][c] = HUMAN
  board[ROWS - 2][2] = AI
  board[ROWS - 2][3] = AI

  print("Current Connect 4 Board:")
  print_c4_board(board)

  col, score = alpha_beta_c4(board, depth=5, alpha=-math.inf, beta=math.inf, is_maximizing=True)
  row = get_next_open_row(board, col)
  board[row][col] = AI

  print(f"AI ('O') chooses column {col} (Eval Score: {score}):")
  print_c4_board(board)