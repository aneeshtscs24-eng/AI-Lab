import math
import random


def calculate_conflicts(board):
  """Energy function: counts pairs of queens attacking each other."""
  n = len(board)
  conflicts = 0
  for i in range(n):
    for j in range(i + 1, n):
      # Check same column or same diagonal
      if board[i] == board[j] or abs(board[i] - board[j]) == abs(i - j):
        conflicts += 1
  return conflicts


def get_random_neighbor(board):
  """Generates a neighbor by moving one random row's queen to a different column."""
  n = len(board)
  neighbor = board[:]
  row = random.randint(0, n - 1)
  new_col = random.randint(0, n - 1)

  while new_col == neighbor[row]:
    new_col = random.randint(0, n - 1)

  neighbor[row] = new_col
  return neighbor


def print_board(board):
  """Prints the 8x8 chessboard with 'Q' for queens and '.' for empty squares."""
  n = len(board)
  print("  " + " ".join(str(c) for c in range(n)))
  print(" +" + "-" * (2 * n - 1))
  for row in range(n):
    row_cells = ["Q" if col == board[row] else "." for col in range(n)]
    print(f"{row}|" + " ".join(row_cells))
  print()


def simulated_annealing_8_queens(
    n=8, initial_temp=100.0, cooling_rate=0.995, min_temp=1e-4, max_steps=100000
):
  """Solves the 8-Queens problem using Simulated Annealing."""
  current_board = [random.randint(0, n - 1) for _ in range(n)]
  current_energy = calculate_conflicts(current_board)
  temperature = initial_temp

  for step in range(1, max_steps + 1):
    if current_energy == 0:
      return current_board, current_energy, step
    if temperature <= min_temp:
      break

    neighbor_board = get_random_neighbor(current_board)
    neighbor_energy = calculate_conflicts(neighbor_board)
    delta_e = neighbor_energy - current_energy

    # Accept better/equal moves, or worse moves with probability exp(-delta_e / T)
    if delta_e <= 0 or random.random() < math.exp(-delta_e / temperature):
      current_board = neighbor_board
      current_energy = neighbor_energy

    temperature *= cooling_rate

  return current_board, current_energy, max_steps


if __name__ == "__main__":
  solution, conflicts, steps = simulated_annealing_8_queens(n=8)

  if conflicts == 0:
    print(f"Solved 8-Queens in {steps} steps! (Conflicts: {conflicts})")
    print(f"Row-to-Column Mapping: {solution}\n")
    print_board(solution)
  else:
    print(
        f"Stopped after {steps} steps with {conflicts} remaining conflict(s):"
    )
    print_board(solution)