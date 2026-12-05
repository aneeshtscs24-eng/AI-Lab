import itertools


def negate_literal(lit):
  """Returns the complementary literal ('P' -> '~P', '~P' -> 'P')."""
  return lit[1:] if lit.startswith("~") else f"~{lit}"


def format_clause(clause):
  if not clause:
    return "EMPTY_CLAUSE (False)"
  return " | ".join(sorted(clause))


def pl_resolve(ci, cj):
  """Resolves two clauses if they share complementary literals."""
  resolvents = []
  for lit in ci:
    comp = negate_literal(lit)
    if comp in cj:
      new_clause = (ci - {lit}) | (cj - {comp})
      # Discard tautological clauses (e.g., A | ~A)
      if not any(negate_literal(x) in new_clause for x in new_clause):
        resolvents.append(new_clause)
  return resolvents


def pl_resolution(kb_clauses, negated_query_clauses):
  """
    Proves KB |= Query via Resolution Refutation.
    Args:
        kb_clauses: List of sets/frozensets representing KB in CNF.
        negated_query_clauses: List of sets/frozensets representing ~Query in CNF.
    """
  clauses = {frozenset(c) for c in kb_clauses} | {
      frozenset(c) for c in negated_query_clauses
  }
  step = 0

  print("Initial CNF Clauses:")
  for c in clauses:
    print(f"  {format_clause(c)}")
  print("\nResolution Steps:")

  while True:
    new_clauses = set()
    for ci, cj in itertools.combinations(clauses, 2):
      for resolvent in pl_resolve(ci, cj):
        if resolvent not in clauses and resolvent not in new_clauses:
          step += 1
          print(
              f"  [Step {step}] ({format_clause(ci)})  +  ({format_clause(cj)})"
              f"  ==>  {format_clause(resolvent)}"
          )
          if len(resolvent) == 0:
            return True  # Contradiction found => Query is entailed
          new_clauses.add(resolvent)

    if new_clauses.issubset(clauses):
      return False  # No new clauses generated => Query is NOT entailed

    clauses |= new_clauses


if __name__ == "__main__":
  # Example in CNF:
  # 1. (~P | R)
  # 2. (~Q | R)
  # 3. (P)
  kb_cnf = [
      {"~P", "R"},
      {"~Q", "R"},
      {"P"},
  ]
  # Query is 'R', so negated query (~R) is:
  negated_query_cnf = [
      {"~R"},
  ]

  result = pl_resolution(kb_cnf, negated_query_cnf)
  print(f"\nEntailed: {result}")