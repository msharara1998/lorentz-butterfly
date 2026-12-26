"""Command line interface."""

import argparse
import math
from collections.abc import Callable, Sequence
from pathlib import Path

from lorentz_butterfly.rendering import RenderSettings, render_wallpaper
from lorentz_butterfly.simulation import LorenzParameters, simulate
from lorentz_butterfly.themes import DEFAULT_THEME, THEMES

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
    if args.width * args.height * args.scale**2 > MAX_CANVAS_PIXELS:
        parser.error("the image is too large; use a smaller size or a lower --scale")

    parameters = LorenzParameters(sigma=args.sigma, rho=args.rho, beta=args.beta)
    settings = RenderSettings(
        width=args.width,
        height=args.height,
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
        args.output.parent.mkdir(parents=True, exist_ok=True)
        image.save(args.output)
    except OSError as error:
        parser.error(f"cannot save {args.output}: {error.strerror or error}")
    print(f"Saved {args.output} ({args.width}x{args.height})")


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
        type=_png_path,
        default=Path("lorenz_wallpaper.png"),
        help="PNG file to write; an existing file is replaced",
    )
    image.add_argument(
        "--width", type=_whole_number(100, 16384), default=1920, help="width in pixels"
    )
    image.add_argument(
        "--height",
        type=_whole_number(100, 16384),
        default=1080,
        help="height in pixels",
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


def _png_path(text: str) -> Path:
    """Parse an output path and check that it names a PNG file."""
    path = Path(text)
    if path.suffix.lower() != ".png":
        msg = f"{text!r} does not end in .png"
        raise argparse.ArgumentTypeError(msg)
    return path
