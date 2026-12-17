import numpy as np
from pokebot.matrix_game import solve_matrix_game

def test_rock_paper_scissors_is_uniform():
    A = np.array([[0, -1, 1], [1, 0, -1], [-1, 1, 0]], dtype=float)
    x, v = solve_matrix_game(A)
    assert np.allclose(x, [1/3, 1/3, 1/3], atol=1e-6)
    assert abs(v) < 1e-6

def test_saddle_point_gives_pure_strategy():
    A = np.array([[2, 3], [1, 0]], dtype=float)   # row 0 dominates
    x, v = solve_matrix_game(A)
    assert np.allclose(x, [1, 0], atol=1e-6)
    assert abs(v - 2) < 1e-6

def test_mixed_equilibrium_with_known_value():
    A = np.array([[3, -1], [-2, 2]], dtype=float)  # equalizing at x=(0.5,0.5), value 0.5
    x, v = solve_matrix_game(A)
    assert np.allclose(x, [0.5, 0.5], atol=1e-6)
    assert abs(v - 0.5) < 1e-6

def test_output_is_a_distribution():
    rng = np.random.default_rng(0)
    x, _ = solve_matrix_game(rng.normal(size=(9, 12)))
    assert abs(x.sum() - 1) < 1e-9 and (x >= 0).all()