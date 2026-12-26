"""Drawing of simulated Lorenz paths as a wallpaper image."""

import math
from dataclasses import dataclass

import numpy as np
from matplotlib.axes import Axes
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image, ImageFilter

from lorentz_butterfly.simulation import FloatArray
from lorentz_butterfly.themes import Theme

# Line widths and point sizes below were tuned on a 3840x2160 canvas at this DPI.
REFERENCE_DPI = 100
REFERENCE_PIXELS = 3840 * 2160

# Slightly flattens the butterfly.
Z_STRETCH = 0.98

# The outermost 0.5 % on each side is ignored when framing the picture, so that
# a few wide loops do not shrink everything else.
FRAME_PERCENTILES = (0.5, 99.5)
X_PADDING = 0.06
Z_PADDING = 0.08

AXIS_TICKS = 7
# Half the length of a tick, as a share of the attractor width.
TICK_HALF_WIDTH = 0.015

GLOW_RADIUS = 7
# Size relative to GLOW_RADIUS and opacity of each soft ring, outside first.
GLOW_HALOS = ((4.0, 0.07), (2.5, 0.12))
# Path number and position along that path (0 to 1) of the two glowing points.
GLOW_POSITIONS = ((4, 0.43), (7, 0.72))


@dataclass(frozen=True, slots=True)
class RenderSettings:
    """Size and look of the image.

    Attributes:
        width: Width of the final image in pixels.
        height: Height of the final image in pixels.
        scale: The picture is drawn this many times larger and then shrunk,
            which gives smoother lines.
        rotation: Counter-clockwise rotation in degrees.
        theme: Colours to use.
    """

    width: int
    height: int
    scale: int
    rotation: float
    theme: Theme


def render_wallpaper(trajectories: FloatArray, settings: RenderSettings) -> Image.Image:
    """Draw the paths and return the finished image.

    Args:
        trajectories: Array of shape (paths, steps, 3) from the simulation.
        settings: Size and look of the image.

    Returns:
        An RGB image of exactly the requested size.
    """
    figure = _create_figure(settings)
    axes = figure.add_axes((0, 0, 1, 1))
    axes.set_axis_off()

    x = trajectories[..., 0]
    z = trajectories[..., 2] * Z_STRETCH
    rotated_x, rotated_z = _rotate(x, z, settings.rotation)
    axes.set_xlim(_padded_limits(rotated_x, X_PADDING))
    axes.set_ylim(_padded_limits(rotated_z, Z_PADDING))

    _draw_centre_axis(axes, x, z, settings)
    _draw_paths(axes, rotated_x, rotated_z, settings.theme)
    _draw_glowing_points(axes, rotated_x, rotated_z, settings.theme)

    canvas = FigureCanvasAgg(figure)
    canvas.draw()
    image = Image.fromarray(np.asarray(canvas.buffer_rgba())).convert("RGB")
    image = image.resize((settings.width, settings.height), Image.Resampling.LANCZOS)
    # Shrinking softens the thin lines a little; this brings the edges back.
    return image.filter(ImageFilter.UnsharpMask(radius=0.5, percent=45, threshold=2))


def _create_figure(settings: RenderSettings) -> Figure:
    """Create an empty figure at the enlarged drawing size."""
    width = settings.width * settings.scale
    height = settings.height * settings.scale
    # Matplotlib measures lines and points in physical units. Tying the DPI to
    # the canvas size keeps their proportions the same at every resolution.
    dpi = REFERENCE_DPI * math.sqrt(width * height / REFERENCE_PIXELS)
    # Matplotlib rounds the pixel size down. The tiny extra keeps 2560 from
    # turning into 2559.999... and losing a column.
    figsize = ((width + 1e-9) / dpi, (height + 1e-9) / dpi)
    return Figure(figsize=figsize, dpi=dpi, facecolor=settings.theme.background)


def _rotate(
    x: FloatArray, z: FloatArray, angle_degrees: float
) -> tuple[FloatArray, FloatArray]:
    """Rotate points counter-clockwise around the origin."""
    angle = np.radians(angle_degrees)
    cos, sin = np.cos(angle), np.sin(angle)
    return x * cos - z * sin, x * sin + z * cos


def _padded_limits(values: FloatArray, padding: float) -> tuple[float, float]:
    """Return the range of the values, widened by a share of its length."""
    low, high = np.percentile(values, FRAME_PERCENTILES)
    margin = (high - low) * padding
    return float(low - margin), float(high + margin)


def _draw_centre_axis(
    axes: Axes, x: FloatArray, z: FloatArray, settings: RenderSettings
) -> None:
    """Draw the faint line with ticks that runs between the two wings."""
    left, right = _padded_limits(x, X_PADDING)
    bottom, top = _padded_limits(z, Z_PADDING)
    tick = (right - left) * TICK_HALF_WIDTH

    segments = [((0.0, 0.0), (bottom, top), 0.9)]
    segments += [
        ((-tick, tick), (level, level), 0.8)
        for level in np.linspace(bottom, top, AXIS_TICKS)
    ]
    for segment_x, segment_z, alpha in segments:
        axes.plot(
            *_rotate(np.array(segment_x), np.array(segment_z), settings.rotation),
            color=settings.theme.axis,
            linewidth=1.0,
            alpha=alpha,
            zorder=0,
        )


def _draw_paths(axes: Axes, x: FloatArray, z: FloatArray, theme: Theme) -> None:
    """Draw every path, switching between the two line colours."""
    for index, (path_x, path_z) in enumerate(zip(x, z, strict=True)):
        axes.plot(
            path_x,
            path_z,
            color=theme.lines[index % 2],
            linewidth=1.25,
            alpha=0.9,
            solid_capstyle="round",
            solid_joinstyle="round",
            zorder=2,
        )


def _draw_glowing_points(
    axes: Axes, x: FloatArray, z: FloatArray, theme: Theme
) -> None:
    """Mark one position on each of two paths with a soft glow."""
    paths, steps = x.shape
    for (path, position), color in zip(GLOW_POSITIONS, theme.glows, strict=True):
        point = min(path, paths - 1), int(steps * position)
        for size, alpha in GLOW_HALOS:
            axes.scatter(
                x[point],
                z[point],
                s=(GLOW_RADIUS * size) ** 2,
                color=color,
                alpha=alpha,
                linewidths=0,
                zorder=5,
            )
        axes.scatter(
            x[point],
            z[point],
            s=GLOW_RADIUS**2,
            color=color,
            edgecolors="none",
            zorder=6,
        )
