# Description: Remaining life of a pressurized pipeline with an active corrosion defect. The failure pressure of the
# pipe, from the hoop stress at failure with the flow strength sy + 68.95 MPa and the Folias factor M, must exceed the
# fluid pressure pa:
#   g = 2 (sy + 68.95) (t / Dp) (1 - d / t) / (1 - d / (t M)) - pa
# The defect grows linearly from its last inspection at T0 = 10 years: its depth is d = d0 + Rd (T - T0) and its
# length L = L0 + RL (T - T0). The design finds the longest exposure period T with a reliability index of at least 3.
# Ahammed considers defects deeper than 0.8 times the wall thickness unsafe, so a constraint on the stochastic
# variables keeps the design point at d / t <= 0.8.
# Ahammed (1998), Probabilistic estimation of remaining life of a pipeline in the presence of active corrosion defects,
# International Journal of Pressure Vessels and Piping 75(4), 321-329: https://doi.org/10.1016/S0308-0161(98)00006-4
# The paper reports beta = 5.442, 3.777, 2.226, and 0.973 at T = 20, 30, 40, and 50 years. In its Table 2, the
# contribution of d0 at T = 20 years reads 14.8, a misprint for 14.08 (the column then adds up to 100%).
import numpy as np


def Problem():
    Problem = {
        "Name": "Corroded Pipe Remaining Life",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFisParallelizable": True,
        "LSFreturnsGradient": False,
        "LSFreturnsHessian": False,
        "LSFreturnsLandR": True,
        "DeterministicVariables": {
            "name": ["T", "T0"],  # exposure period and time of the last inspection (years)
            "value": [20.0, 10.0],
        },
        "StochasticVariables": {
            # d0: defect depth (mm), Dp: pipe diameter (mm), L0: defect length (mm), pa: fluid pressure (MPa),
            # Rd: radial corrosion rate (mm/yr), RL: longitudinal corrosion rate (mm/yr), sy: yield strength (MPa),
            # t: wall thickness (mm)
            "name": ["d0", "Dp", "L0", "pa", "Rd", "RL", "sy", "t"],
            "type": ["normal", "normal", "normal", "normal", "normal", "normal", "lognormal", "normal"],
            "mean": [3.0, 600.0, 200.0, 5.0, 0.10, 0.10, 423.0, 10.0],
            "cv": [0.10, 0.03, 0.05, 0.10, 0.20, 0.20, 0.067, 0.05],
            "constraints": [
                {"fun": depth_ratio, "lb": [0.0], "ub": [0.8], "jac": depth_ratio_jacobian, "hess": depth_ratio_hessian},
            ],
        },
        "DesignProblem": {
            "DesignObjectiveFunction": DOF,
            "DOFisVectorized": True,
            "DOFisSmooth": True,
            "DOFreturnsGradient": True,
            "DOFreturnsHessian": True,
            "DesignVariables": ["T"],
            "InitialGuess": [20.0],
            "lb": [10.0],
            "ub": [60.0],
            "TargetBeta": 3.0,
        },
    }

    return Problem


def LSF(X, D):
    # X is a (n, m) matrix where n is the number of stochastic variables and m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1
    # A vectorized LSF drawing the LSF plot gets a (n, m) array instead, one column per point ((m,) when n = 1)
    d0, Dp, L0, pa, Rd, RL, sy, t = X
    T, T0 = D

    # Defect depth and length at the exposure period T
    d = d0 + Rd * (T - T0)
    L = L0 + RL * (T - T0)

    # Folias factor (Kiefner and Vieth)
    r = L**2 / (Dp * t)
    M = np.where(r <= 50, np.sqrt(np.abs(1 + 0.6275 * r - 0.003375 * r**2)), 0.032 * r + 3.3)

    # Failure pressure (resistance) and fluid pressure (load)
    Resistance = 2 * (sy + 68.95) * t / Dp * (1 - d / t) / (1 - d / (t * M))
    Load = pa

    g = Resistance - Load

    # Gradient and Hessian of limit state
    gg = []
    gh = []

    return g, gg, gh, Load, Resistance


def depth_ratio(X, D):
    # Ratio of the defect depth at the exposure period T to the wall thickness
    d0, Dp, L0, pa, Rd, RL, sy, t = X
    T, T0 = D

    return np.array([(d0 + Rd * (T - T0)) / t])  # (1,) or (1, m)


def depth_ratio_jacobian(X, D):
    # Jacobian of depth_ratio with respect to the stochastic variables
    d0, Dp, L0, pa, Rd, RL, sy, t = X
    T, T0 = D
    d = d0 + Rd * (T - T0)

    return np.array([[1.0 / t, 0.0, 0.0, 0.0, (T - T0) / t, 0.0, 0.0, -d / t**2]])  # (1, 8)


def depth_ratio_hessian(X, v, D):
    # Hessian of np.dot(depth_ratio, v) with respect to the stochastic variables
    d0, Dp, L0, pa, Rd, RL, sy, t = X
    T, T0 = D
    d = d0 + Rd * (T - T0)

    H = np.zeros((8, 8))
    H[0, 7] = H[7, 0] = -v[0] / t**2
    H[4, 7] = H[7, 4] = -v[0] * (T - T0) / t**2
    H[7, 7] = v[0] * 2 * d / t**3

    return H  # (8, 8)


def DOF(d, D):
    # The design maximizes the exposure period T, so it minimizes -T
    T = d[0] if np.ndim(d) == 1 else d
    f = -T
    g = []
    h = []
    if np.ndim(d) == 1:
        g = np.array([-1.0])
        h = np.array([[0.0]])

    return f, g, h


# Path: problems/CorrodedPipeRemainingLife.py
