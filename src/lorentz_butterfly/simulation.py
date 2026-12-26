"""Numerical simulation of the Lorenz system."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

type FloatArray = NDArray[np.float64]

TIME_STEP = 0.005
# Steps thrown away at the start, so that only the attractor itself is drawn
# and not the path that leads to it.
BURN_IN_STEPS = 3000

# The standard attractor is about 40 units wide. Paths that move less than this
# have stopped at a fixed point and would leave the picture empty.
MIN_MOVEMENT = 1.0


@dataclass(frozen=True, slots=True)
class LorenzParameters:
    """The three constants of the Lorenz equations.

    Attributes:
        sigma: How fast x follows y.
        rho: The driving force. The motion is chaotic at the default value.
        beta: How fast z fades.
    """

    sigma: float = 10.0
    rho: float = 28.0
    beta: float = 8.0 / 3.0


def simulate(parameters: LorenzParameters, trajectories: int, steps: int) -> FloatArray:
    """Follow several paths that start very close to each other.

    Args:
        parameters: Constants of the Lorenz equations.
        trajectories: Number of paths.
        steps: Number of points to record on each path.

    Returns:
        Array of shape (trajectories, steps, 3) that holds x, y and z.

    Raises:
        ValueError: If the paths fly off to infinity or stop moving.
    """
    state = _initial_state(trajectories)
    history = np.empty((steps, 3, trajectories))

    # Overflow is reported once below instead of as a stream of warnings.
    with np.errstate(over="ignore", invalid="ignore"):
        for _ in range(BURN_IN_STEPS):
            state = _rk4_step(state, parameters)
        for step in range(steps):
            state = _rk4_step(state, parameters)
            history[step] = state

    if not np.isfinite(state).all():
        msg = "the paths fly off to infinity; use smaller sigma, rho or beta values"
        raise ValueError(msg)
    if np.ptp(history, axis=0).max() < MIN_MOVEMENT:
        msg = "the paths stop at a single point; try a rho value of 25 or more"
        raise ValueError(msg)
    return history.transpose(2, 0, 1)


def _initial_state(trajectories: int) -> FloatArray:
    """Return evenly spaced starting points, one per column."""
    index = np.arange(1, trajectories + 1)
    # Divide by whole numbers instead of adding up 0.1 and 0.05. That gives the
    # closest float to each decimal value, and in a chaotic system even the last
    # digit of the start changes the final picture.
    return np.array([index / 10, np.ones(trajectories), (20 + index) / 20])


def _derivatives(state: FloatArray, parameters: LorenzParameters) -> FloatArray:
    """Evaluate the Lorenz equations for every column of the state."""
    x, y, z = state
    return np.array(
        [
            parameters.sigma * (y - x),
            x * (parameters.rho - z) - y,
            x * y - parameters.beta * z,
        ]
    )


def _rk4_step(state: FloatArray, parameters: LorenzParameters) -> FloatArray:
    """Advance the state by one fourth-order Runge-Kutta step."""
    dt = TIME_STEP
    k1 = _derivatives(state, parameters)
    k2 = _derivatives(state + 0.5 * dt * k1, parameters)
    k3 = _derivatives(state + 0.5 * dt * k2, parameters)
    k4 = _derivatives(state + dt * k3, parameters)
    return state + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
