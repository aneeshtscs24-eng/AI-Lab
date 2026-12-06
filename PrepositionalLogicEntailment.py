import itertools

def implies(p, q):
    return (not p) or q

def kb_true(model):
    # Knowledge Base:
    # 1. P -> Q
    # 2. Q -> R
    # 3. P
    P, Q, R = model['P'], model['Q'], model['R']
    rule1 = implies(P, Q)
    rule2 = implies(Q, R)
    fact1 = P
    return rule1 and rule2 and fact1

def query_true(model):
    # Query: R
    return model['R']

def check_entailment(symbols):
    print("P\tQ\tR\t|\tKB\tQuery")
    print("-" * 42)
    entails = True

    for values in itertools.product([False, True], repeat=len(symbols)):
        model = dict(zip(symbols, values))
        kb_val = kb_true(model)
        q_val = query_true(model)
        print(f"{model['P']}\t{model['Q']}\t{model['R']}\t|\t{kb_val}\t{q_val}")

        if kb_val and not q_val:
            entails = False

    print("-" * 42)
    if entails:
        print("Result: KB entails the Query (KB |= Query).")
    else:
        print("Result: KB does NOT entail the Query.")

if __name__ == "__main__":
    symbols = ['P', 'Q', 'R']
    check_entailment(symbols)
