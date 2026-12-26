# Description: Partial factor calibration of a cantilever beam with two failure modes, bending stress and deflection,
# as a series system defined by one limit state function that returns both components and their loads and
# resistances. A made-up example: the variables come from the cantilever beam design problem below, with the width
# b and height h random instead of designed, their means near the series system optimum.
# https://www.tandfonline.com/doi/full/10.1080/0305215X.2018.1440292
import numpy as np


def Problem():
    Problem = {
        "Name": "Cantilever Beam Calibration",
        "SystemProblem": {
            "logic": "series",
            "components": ["stress", "deflection"],
            "LimitStateFunction": cantilever_beam_func,
            "LSFisVectorized": True,
            "LSFisSmooth": True,
            "LSFisParallelizable": True,
            "LSFreturnsGradient": False,
            "LSFreturnsHessian": False,
            "LSFreturnsLandR": True,
        },
        "DeterministicVariables": {
            "name": ["L", "Do"],
            "value": [100.0, 2.25],
        },
        "StochasticVariables": {
            "name": ["b", "h", "Px", "Py", "E", "Sy"],
            "type": ["normal", "normal", "normal", "normal", "normal", "normal"],
            "mean": [2.3, 3.9, 500.0, 1000.0, 2.9e7, 3.9e4],
            "std": [0.01, 0.01, 50.0, 100.0, 1e5, 500.0],
            "lb": [1e-3, 1e-3, 1e-3, 1e-3, 1e-3, 1e-3],
            "ub": [np.inf, np.inf, np.inf, np.inf, np.inf, np.inf],
        },
        "DesignProblem": {
            "TargetPf": 1.35e-3,
            "fractiles": [0.5, 0.5, 0.95, 0.95, 0.05, 0.05],
        },
        "RFADplot": {
            "x_var": "b",
            "x_param": "mean",
            "x_lim": [2.1, 2.6],
            "y_var": "h",
            "y_param": "mean",
            "y_lim": [3.6, 4.2],
        },
    }

    return Problem


def cantilever_beam_func(X, D):
    # X is a (n, m) matrix where n is the number of stochastic variables and m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1
    # A vectorized LSF drawing the LSF plot gets a (n, m) array instead, one column per point ((m,) when n = 1)
    b, h, Px, Py, E, Sy = X
    L, Do = D

    # Load of each component: the bending stress at the fixed end and the deflection at the free end
    stress = (6 * L) / (b * h) * (Px / b + Py / h)
    deflection = (4 * L**3 / E) * ((Px / (b**3 * h)) ** 2 + (Py / (b * h**3)) ** 2) ** 0.5

    # Resistance of each component: the yield strength and the allowed deflection
    yield_strength = np.full_like(stress, Sy)
    allowed_deflection = np.full_like(deflection, Do)

    # Limit state of each component, in the order of "components"
    g = [yield_strength - stress, allowed_deflection - deflection]

    # Load and resistance of each component
    L = [stress, deflection]
    R = [yield_strength, allowed_deflection]

    # Gradient and Hessian of limit state
    gg = []
    gh = []

    return g, gg, gh, L, R
