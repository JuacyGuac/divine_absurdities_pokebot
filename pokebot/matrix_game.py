import numpy as np
from scipy.optimize import linprog

def solve_matrix_game(A):
    """A[i, j] = my payoff for my action i vs their action j.
    Returns (mixed strategy over my actions, game value)."""
    m, n = A.shape
    # variables: x_1..x_m, v ; minimize -v
    c = np.zeros(m + 1); c[-1] = -1
    # v - sum_i A[i,j] x_i <= 0  for each j
    A_ub = np.hstack([-A.T, np.ones((n, 1))])
    b_ub = np.zeros(n)
    A_eq = np.zeros((1, m + 1)); A_eq[0, :m] = 1
    b_eq = [1]
    bounds = [(0, None)] * m + [(None, None)]
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                  bounds=bounds, method="highs")
    x = np.clip(res.x[:m], 0, None)
    return x / x.sum(), res.x[-1]