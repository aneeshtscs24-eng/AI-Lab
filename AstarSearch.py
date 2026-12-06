import heapq
import math

def reconstruct_path(came_from, current):
  path = [current]
  while current in came_from:
    current = came_from[current]
    path.append(current)
  return path[::-1]


def a_star_search(start, goal, get_neighbors, heuristic):

  counter = 0  # Tie-breaker so heapq never compares nodes directly
  open_set = [(heuristic(start, goal), counter, start)]

  came_from = {}
  g_score = {start: 0}
  closed_set = set()

  while open_set:
    _, _, current = heapq.heappop(open_set)

    if current == goal:
      return reconstruct_path(came_from, current), g_score[current]

    if current in closed_set:
      continue
    closed_set.add(current)

    for neighbor, cost in get_neighbors(current):
      if neighbor in closed_set:
        continue

      tentative_g = g_score[current] + cost
      if tentative_g < g_score.get(neighbor, math.inf):
        came_from[neighbor] = current
        g_score[neighbor] = tentative_g
        f_score = tentative_g + heuristic(neighbor, goal)
        counter += 1
        heapq.heappush(open_set, (f_score, counter, neighbor))

  return None, math.inf


def manhattan_distance(a, b):
  return abs(a[0] - b[0]) + abs(a[1] - b[1])


def make_grid_neighbors(grid):
  rows, cols = len(grid), len(grid[0])

  def get_neighbors(pos):
    r, c = pos
    neighbors = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
      nr, nc = r + dr, c + dc
      if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
        neighbors.append(((nr, nc), 1))
    return neighbors

  return get_neighbors


if __name__ == "__main__":
  grid = [
      [0, 0, 0, 0, 0],
      [0, 1, 1, 1, 0],
      [0, 0, 0, 1, 0],
      [1, 1, 0, 0, 0],
      [0, 0, 0, 1, 0],
  ]
  start = (0, 0)
  goal = (4, 4)

  path, cost = a_star_search(
      start, goal, make_grid_neighbors(grid), manhattan_distance
  )

  print(f"Shortest Path: {path}")
  print(f"Total Cost   : {cost}\n")

  # Visualize grid with '*' marking the optimal path
  path_set = set(path or [])
  for r in range(len(grid)):
    row_str = []
    for c in range(len(grid[0])):
      if (r, c) == start:
        row_str.append("S")