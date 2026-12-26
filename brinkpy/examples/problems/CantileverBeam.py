# Description: Cantilever beam design. A beam of length L with a horizontal load Px and a vertical load Py at its free
# end fails in bending stress (the stress at the fixed end exceeds the yield strength Sy) or in deflection (the
# deflection at the free end exceeds Do): a series system of two components, defined by one limit state function
# that returns the value of each component. The design finds the mean width mb and height mh with the smallest volume
# for a probability of failure of 1.35e-3 for the beam as a whole. Hu and Du (2019) require that probability of
# each failure mode instead.
# Hu and Du (2019), Efficient reliability-based design with second order approximations, Engineering Optimization
# 51(1), 101-119: https://doi.org/10.1080/0305215X.2018.1440292
import numpy as np


def Problem():
    Problem = {
        "Name": "Cantilever Beam",
        "SystemProblem": {
            "logic": "series",
            "components": ["stress", "deflection"],
            "LimitStateFunction": cantilever_beam_func,
            "LSFisVectorized": True,
            "LSFisSmooth": True,
            "LSFreturnsGradient": False,
            "LSFreturnsHessian": False,
            "LSFreturnsLandR": False,
        },
        "DeterministicVariables": {
            "name": ["mb", "mh", "L", "Do"],  # mb and mh are the mean values of b and h
            "value": [2.0, 4.0, 100.0, 2.25],
        },
        "StochasticVariables": {
            "name": ["b", "h", "Px", "Py", "E", "Sy"],
            "type": ["normal", "normal", "normal", "normal", "normal", "normal"],
            "mean": [0.0, 0.0, 500.0, 1000.0, 2.9e7, 3.9e4],
            "std": [0.01, 0.01, 50.0, 100.0, 1e5, 500.0],
            "lb": [-np.inf, -np.inf, 1e-3, 1e-3, 1e-3, 1e-3],
            "ub": [np.inf, np.inf, np.inf, np.inf, np.inf, np.inf],
        },
        "DesignProblem": {
            "DesignObjectiveFunction": DOF,
            "DOFisVectorized": True,
            "DOFisSmooth": True,
            "DOFreturnsGradient": True,
            "DOFreturnsHessian": True,
            "DesignVariables": ["mb", "mh"],
            "InitialGuess": [1.5, 3.0],
            "lb": [1.0, 1.0],
            "ub": [4.0, 4.0],
            "TargetPf": 1.35e-3,
        },
    }

    return Problem


def DOF(d, D):
    # Objective function, gradient vector and Hessian matrix
    # Volume of the cantilever beam
    mb, mh = d
    L, Do = D
    f = mb * mh * L
    g = []
    h = []
    if d.ndim == 1:
        g = np.array([mh * L, mb * L])
        h = np.array([[0.0, L], [L, 0.0]])

    return f, g, h


def cantilever_beam_func(X, D):
    # X is a nxs matrix where n is the number of stochastic variables and s is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1
    # A vectorized LSF drawing the LSF plot gets a (n, m) array instead, one column per point ((m,) when n = 1)

    b, h, Px, Py, E, Sy = X
    mb, mh, L, Do = D

    b = mb + b  # b is the deviation from the design mean mb
    h = mh + h

    # Limit state of each component, in the order of "components", as fractions of the capacity:
    # 1) Maximum bending stress at the fixed end of the cantilever beam < Sy
    # 2) Maximum deflection at the free end of the cantilever beam < Do
    g1 = (Sy - (6 * L) / (b * h) * (Px / b + Py / h)) / Sy
    g2 = (Do - (4 * L**3 / E) * ((Px / (b**3 * h)) ** 2 + (Py / (b * h**3)) ** 2) ** 0.5) / Do
    g = [g1, g2]

    Load = []
    Resistance = []
    gg = []
    gh = []

    return g, gg, gh, Load, Resistance
