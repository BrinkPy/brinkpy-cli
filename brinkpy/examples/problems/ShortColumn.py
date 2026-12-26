# Description: Short column design: a column with a rectangular cross section b x h under an axial load and a bending
# moment. The objective is to minimize the area of the cross section for a target reliability index of 2.5.
# Kuschel and Rackwitz (1997), Two basic problems in reliability-based structural optimization,
# Mathematical Methods of Operations Research 46(3), 309-333: https://doi.org/10.1007/BF01194859
# The aspect ratio constraint 1/2 <= b/h <= 2 is from the version of this column by Royset et al. (2001), as given in
# Dubourg, Sudret and Bourinet (2011), https://arxiv.org/abs/1104.3667
import numpy as np


def Problem():
    Problem = {
        "Name": "Short Column",
        "LimitStateFunction": short_column_func,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": False,
        "LSFreturnsHessian": False,
        "LSFreturnsLandR": False,
        "DeterministicVariables": {
            "name": ["b", "h"],  # Width and height of the cross section, the design variables
            "value": [10.0, 20.0],
        },
        "StochasticVariables": {
            "name": ["Y", "M", "P"],  # Yield stress, bending moment, axial load
            "type": ["lognormal", "normal", "normal"],
            "mean": [5.0, 2000.0, 500.0],
            "std": [0.5, 400.0, 100.0],
            "cor": [
                [1.0, 0.0, 0.0],
                [0.0, 1.0, 0.5],
                [0.0, 0.5, 1.0],
            ],
        },
        "DesignProblem": {
            "DesignObjectiveFunction": DOF,
            "DOFisVectorized": True,
            "DOFisSmooth": True,
            "DOFreturnsGradient": True,
            "DOFreturnsHessian": True,
            "DesignVariables": ["b", "h"],
            "InitialGuess": [10.0, 20.0],
            "lb": [5.0, 15.0],
            "ub": [15.0, 25.0],
            "TargetBeta": 2.5,
        },
    }

    return Problem


def DOF(d, D):
    # Objective function, gradient vector and Hessian matrix
    # Area of the cross section
    b, h = d
    f = b * h
    g = []
    H = []
    if np.ndim(d) == 1:
        g = np.array([h, b])
        H = np.array([[0.0, 1.0], [1.0, 0.0]])

    return f, g, H


# b_over_h and its derivatives are used only when the DesignConstraints key is added (see the walkthrough)
def b_over_h(d, D):
    # Aspect ratio of the cross section
    # d is a (n,) design variable array where n is the number of design variables
    # D is a (m,) array of the deterministic variables excluding the design variables, a number when m = 1
    b, h = d
    return b / h


def b_over_h_jacobian(d, D):
    # Jacobian of the constraint function with respect to the design variables
    b, h = d
    return np.array([[1.0 / h, -b / h**2]])


def b_over_h_hessian(d, v, D):
    # Hessian of np.dot(b_over_h, v)
    # v is a (p,) Lagrange multiplier array where p is the number of outputs (here 1)
    b, h = d
    return v * np.array([[0.0, -1.0 / h**2], [-1.0 / h**2, 2.0 * b / h**3]])


def short_column_func(X, D):
    # X is a nxs matrix where n is the number of stochastic variables and s is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1
    # A vectorized LSF drawing the LSF plot gets a (n, m) array instead, one column per point ((m,) when n = 1)
    Y, M, P = X
    b, h = D

    # Fails when the combined bending and axial stress reaches the yield stress (elastic-perfectly plastic material)
    g = 1.0 - 4.0 * M / (b * h**2 * Y) - P**2 / (b**2 * h**2 * Y**2)

    Load = []
    Resistance = []
    gg = []
    gh = []

    return g, gg, gh, Load, Resistance
