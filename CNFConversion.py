import re


def tokenize(expr):
  token_pattern = r"\s*(<->|->|~|&|\||\(|\)|[A-Za-z_][A-Za-z0-9_]*)\s*"
  return [t for t in re.findall(token_pattern, expr) if t]


class LogicParser:
  """Recursive-descent parser building an Abstract Syntax Tree (AST)."""

  def __init__(self, tokens):
    self.tokens = tokens
    self.pos = 0

  def peek(self):
    return self.tokens[self.pos] if self.pos < len(self.tokens) else None

  def consume(self, expected=None):
    tok = self.peek()
    if expected and tok != expected:
      raise ValueError(f"Expected '{expected}', got '{tok}'")
    self.pos += 1
    return tok

  def parse(self):
    return self.parse_iff()

  def parse_iff(self):
    left = self.parse_implies()
    while self.peek() == "<->":
      self.consume("<->")
      right = self.parse_implies()
      left = ("<->", left, right)
    return left

  def parse_implies(self):
    left = self.parse_or()
    if self.peek() == "->":
      self.consume("->")
      right = self.parse_implies()
      return ("->", left, right)
    return left

  def parse_or(self):
    left = self.parse_and()
    while self.peek() == "|":
      self.consume("|")
      right = self.parse_and()
      left = ("|", left, right)
    return left

  def parse_and(self):
    left = self.parse_not()
    while self.peek() == "&":
      self.consume("&")
      right = self.parse_not()
      left = ("&", left, right)
    return left

  def parse_not(self):
    if self.peek() == "~":
      self.consume("~")
      return ("~", self.parse_not())
    return self.parse_atom()

  def parse_atom(self):
    if self.peek() == "(":
      self.consume("(")
      node = self.parse_iff()
      self.consume(")")
      return node
    return self.consume()


def eliminate_implications(node):
  """Step 1: Replace <-> and -> with &, |, and ~."""
  if isinstance(node, str):
    return node
  op = node[0]
  if op == "~":
    return ("~", eliminate_implications(node[1]))
  if op == "<->":
    a, b = eliminate_implications(node[1]), eliminate_implications(node[2])
    return ("&", ("|", ("~", a), b), ("|", ("~", b), a))
  if op == "->":
    a, b = eliminate_implications(node[1]), eliminate_implications(node[2])
    return ("|", ("~", a), b)
  return (op, eliminate_implications(node[1]), eliminate_implications(node[2]))


def move_not_inward(node):
  """Step 2: Apply Double Negation and De Morgan's Laws."""
  if isinstance(node, str):
    return node
  op = node[0]
  if op == "~":
    inner = node[1]
    if isinstance(inner, str):
      return ("~", inner)
    if inner[0] == "~":  # ~~A => A
      return move_not_inward(inner[1])
    if inner[0] == "&":  # ~(A & B) => ~A | ~B
      return (
          "|",
          move_not_inward(("~", inner[1])),
          move_not_inward(("~", inner[2])),
      )
    if inner[0] == "|":  # ~(A | B) => ~A & ~B
      return (
          "&",
          move_not_inward(("~", inner[1])),
          move_not_inward(("~", inner[2])),
      )
  return (op, move_not_inward(node[1]), move_not_inward(node[2]))


def distribute_or(node):
  """Step 3: Distribute OR (|) over AND (&)."""
  if isinstance(node, str) or node[0] == "~":
    return node
  op = node[0]
  left = distribute_or(node[1])
  right = distribute_or(node[2])

  if op == "|":
    if isinstance(left, tuple) and left[0] == "&":
      return (
          "&",
          distribute_or(("|", left[1], right)),
          distribute_or(("|", left[2], right)),
      )
    if isinstance(right, tuple) and right[0] == "&":
      return (
          "&",
          distribute_or(("|", left, right[1])),
          distribute_or(("|", left, right[2])),
      )
  return (op, left, right)


def extract_clauses(node):
  """Step 4: Flatten CNF AST into a list of literal sets."""
  if isinstance(node, str):
    return [{node}]
  if node[0] == "~":
    return [{f"~{node[1]}"}]
  if node[0] == "&":
    return extract_clauses(node[1]) + extract_clauses(node[2])
  if node[0] == "|":
    return [extract_clauses(node[1])[0] | extract_clauses(node[2])[0]]


def convert_to_cnf(formula_str):
  """Full pipeline: Formula String -> List of CNF Clauses."""
  ast = LogicParser(tokenize(formula_str)).parse()
  ast = eliminate_implications(ast)
  ast = move_not_inward(ast)
  ast = distribute_or(ast)
  raw_clauses = extract_clauses(ast)

  # Remove tautological clauses (e.g., P | ~P)
  cnf_clauses = []
  for clause in raw_clauses:
    has_tautology = any(
        (lit[1:] if lit.startswith("~") else f"~{lit}") in clause
        for lit in clause
    )
    if not has_tautology:
      cnf_clauses.append(clause)
  return cnf_clauses


if __name__ == "__main__":
  formulas = [
      "(P | Q) -> R",
      "A <-> (B & C)",
      "~(P -> (Q | R))",
  ]

  for f in formulas:
    clauses = convert_to_cnf(f)
    formatted = " & ".join(f"({' | '.join(sorted(c))})" for c in clauses)
    print(f"Original: {f}")
    print(f"CNF     : {formatted}\n")