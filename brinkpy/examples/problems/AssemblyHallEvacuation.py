# Description: Evacuation of an assembly hall during a fire. The time for smoke to fill the room down to 1.6 m above
# the floor, Ms * S, must exceed the time people need to get out: detection MD * D, response R, and movement through
# the doors ME * E. S and D are response surfaces fitted to fire model runs, S = 1.67 alpha^-0.26 H^0.44 A^0.54 and
# D = 5.36 alpha^-0.478 H^0.7, and E = N A / (F W). alpha is the fire growth rate, H the room height, A the floor area,
# N the number of people per square meter, F the flow of people through a door per meter of width, and W the total door
# width. Ms, MD, and ME are model factors. Scenario 6: fire alarm working, no sprinkler, all doors available.
# Magnusson, Frantzich and Harada (1996), Fire safety design based on calculations: Uncertainty analysis and safety
# verification, Fire Safety Journal 27(4), 305-334: https://doi.org/10.1016/S0379-7112(96)00050-1
# Section 6 and Section 7, pp. 320-321. F and the standard deviation of Ms are from the project report the paper
# summarizes: Magnusson, Frantzich and Harada (1995), Report LUTVDG/TVBB--3078--SE, Department of Fire Safety
# Engineering, Lund University, Appendix C, Figure C5, p. 120
import numpy as np


def Problem():

    Problem = {
        "Name": "Assembly Hall Evacuation",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": False,
        "LSFreturnsLandR": True,
        "DeterministicVariables": {
            "name": ["F", "W"],
            "value": [1.0, 4.8],
        },
        "StochasticVariables": {
            "name": ["alpha", "R", "N", "A", "H", "Ms", "MD", "ME"],
            "type": ["uniform", "lognormal", "triangular", "uniform", "uniform", "normal", "normal", "normal"],
            "mean": [None, 130.0, None, None, None, 1.35, 1.0, 1.0],
            "std": [None, 120.0, None, None, None, 0.11, 0.2, 0.3],
            "param1": [None, None, 0.8, None, None, None, None, None],
            "param2": [None, None, None, None, None, None, None, None],
            "lb": [0.001, -np.inf, 0.1, 200.0, 3.0, -np.inf, -np.inf, -np.inf],
            "ub": [0.1, np.inf, 1.0, 1200.0, 12.0, np.inf, np.inf, np.inf],
        },
        "LSFplot": {
            "x_var": "R",
            "x_lim": [0.0, 600.0],
            "y_var": "A",
            "y_lim": [200.0, 1200.0],
            "z_var": "N",
        },
        "ISplot": {
            "x_var": "R",
            "y_var": "A",
        },
    }

    return Problem


def LSF(X, D):
    # X is a (n, m) matrix where n is the number of stochatic variables and
    # m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of
    # stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1
    # A vectorized LSF drawing the LSF plot gets a (n, m) array instead, one column per point ((m,) when n = 1)

    alpha, R, N, A, H, Ms, MD, ME = X
    F, W = D

    S = 1.67 * alpha**-0.26 * H**0.44 * A**0.54  # Smoke filling time [s]
    Dt = 5.36 * alpha**-0.478 * H**0.7  # Detection time [s]
    E = N * A / (F * W)  # Movement time [s]

    Resistance = Ms * S  # Time available
    Load = MD * Dt + R + ME * E  # Time needed to get out

    g = Resistance - Load

    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.array(
            [
                (-0.26 * Ms * S + 0.478 * MD * Dt) / alpha,
                -1.0,
                -ME * A / (F * W),
                0.54 * Ms * S / A - ME * N / (F * W),
                (0.44 * Ms * S - 0.7 * MD * Dt) / H,
                S,
                -Dt,
                -E,
            ]
        )

    return g, gg, gh, Load, Resistance


# Path: problems/AssemblyHallEvacuation.py
