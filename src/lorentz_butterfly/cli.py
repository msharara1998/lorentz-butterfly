"""Command line interface."""

import argparse
import math
from collections.abc import Callable, Sequence
from pathlib import Path

from lorentz_butterfly.output import (
    FORMATS,
    check_size,
    resolve_output,
    save_image,
)
from lorentz_butterfly.rendering import RenderSettings, render_wallpaper
from lorentz_butterfly.simulation import LorenzParameters, simulate
from lorentz_butterfly.themes import DEFAULT_THEME, THEMES

DEFAULT_WIDTH = 1920
DEFAULT_HEIGHT = 1080

RESOLUTIONS = {"1k": (1920, 1080), "2k": (2560, 1440), "4k": (3840, 2160)}

# An 8K image at the default scale needs about 133 million pixels, which is
# already more than 1 GB of memory.
MAX_CANVAS_PIXELS = 150_000_000


def main(argv: Sequence[str] | None = None) -> None:
    """Create one wallpaper from command line options.

    Args:
        argv: Options to use instead of the ones from the command line.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)
    given = vars(args)
    try:
        width, height = _image_size(args)
        output = resolve_output(
            given.get("output"), given.get("format"), "lorenz_wallpaper"
        )
        check_size(output, width, height)
    except ValueError as error:
        parser.error(str(error))
    if width * height * args.scale**2 > MAX_CANVAS_PIXELS:
        parser.error("the image is too large; use a smaller size or a lower --scale")

    parameters = LorenzParameters(sigma=args.sigma, rho=args.rho, beta=args.beta)
    settings = RenderSettings(
        width=width,
        height=height,
        scale=args.scale,
        rotation=args.rotation,
        theme=THEMES[args.theme],
    )
    try:
        trajectories = simulate(parameters, args.trajectories, args.steps)
    except ValueError as error:
        parser.error(str(error))

    image = render_wallpaper(trajectories, settings)
    try:
        save_image(image, output)
    except OSError as error:
        parser.error(f"cannot save {output}: {error.strerror or error}")
    print(f"Saved {output} ({width}x{height})")


def _image_size(args: argparse.Namespace) -> tuple[int, int]:
    """Decide the image size from the preset, or from the width and height.

    Args:
        args: Parsed options.

    Returns:
        Width and height in pixels.

    Raises:
        ValueError: If a preset is combined with a width or height.
    """
    given = vars(args)
    if "resolution" not in given:
        return given.get("width", DEFAULT_WIDTH), given.get("height", DEFAULT_HEIGHT)
    if "width" in given or "height" in given:
        raise ValueError("use either --resolution or --width and --height, not both")
    return RESOLUTIONS[args.resolution]


def _build_parser() -> argparse.ArgumentParser:
    """Describe all command line options."""
    parser = argparse.ArgumentParser(
        prog="lorentz-butterfly",
        description="Create a wallpaper from the Lorenz attractor.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    defaults = LorenzParameters()

    image = parser.add_argument_group("image")
    image.add_argument(
        "--output",
        type=Path,
        default=argparse.SUPPRESS,
        help="file to write; an existing file is replaced (default: lorenz_wallpaper)",
    )
    image.add_argument(
        "--format",
        type=str.lower,
        choices=FORMATS,
        default=argparse.SUPPRESS,
        help="image type (default: the ending of --output, or png)",
    )
    image.add_argument(
        "--resolution",
        type=str.lower,
        choices=RESOLUTIONS,
        default=argparse.SUPPRESS,
        help="size preset: "
        + ", ".join(f"{name} is {w}x{h}" for name, (w, h) in RESOLUTIONS.items()),
    )
    image.add_argument(
        "--width",
        type=_whole_number(100, 16384),
        default=argparse.SUPPRESS,
        help=f"width in pixels, instead of --resolution (default: {DEFAULT_WIDTH})",
    )
    image.add_argument(
        "--height",
        type=_whole_number(100, 16384),
        default=argparse.SUPPRESS,
        help=f"height in pixels, instead of --resolution (default: {DEFAULT_HEIGHT})",
    )
    image.add_argument(
        "--scale",
        type=_whole_number(1, 8),
        default=2,
        help="draw this many times larger, then shrink; higher is smoother but slower",
    )

    look = parser.add_argument_group("look")
    look.add_argument(
        "--theme", choices=THEMES, default=DEFAULT_THEME, help="colour theme"
    )
    look.add_argument(
        "--rotation",
        type=_finite_number,
        default=20.0,
        help="counter-clockwise rotation in degrees",
    )
    look.add_argument(
        "--trajectories",
        type=_whole_number(1, 200),
        default=14,
        help="number of lines",
    )
    look.add_argument(
        "--steps",
        type=_whole_number(100, 20000),
        default=3000,
        help="length of each line",
    )

    shape = parser.add_argument_group("shape (constants of the Lorenz equations)")
    for name in ("sigma", "rho", "beta"):
        shape.add_argument(
            f"--{name}",
            type=_positive_number,
            default=getattr(defaults, name),
            help=f"value of {name}",
        )
    return parser


def _whole_number(low: int, high: int) -> Callable[[str], int]:
    """Create an option type that accepts whole numbers from low to high."""

    def parse(text: str) -> int:
        try:
            value = int(text)
        except ValueError:
            value = None
        if value is None or not low <= value <= high:
            msg = f"{text!r} is not a whole number from {low} to {high}"
            raise argparse.ArgumentTypeError(msg)
        return value

    return parse


def _finite_number(text: str) -> float:
    """Parse a number and reject text, "nan" and "inf"."""
    try:
        value = float(text)
    except ValueError:
        value = math.nan
    if not math.isfinite(value):
        msg = f"{text!r} is not a number"
        raise argparse.ArgumentTypeError(msg)
    return value


def _positive_number(text: str) -> float:
    """Parse a number above zero."""
    value = _finite_number(text)
    if value <= 0:
        msg = f"{text!r} is not above zero"
        raise argparse.ArgumentTypeError(msg)
    return value
