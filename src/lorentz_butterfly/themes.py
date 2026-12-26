"""Colour themes for the wallpapers."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Theme:
    """Colours of one wallpaper, as hex strings.

    Attributes:
        background: Fill colour of the whole image.
        axis: Colour of the faint centre axis. Keep it close to the background.
        lines: Two colours that the paths use in turn.
        glows: Colours of the two glowing points.
    """

    background: str
    axis: str
    lines: tuple[str, str]
    glows: tuple[str, str]


DEFAULT_THEME = "classic"

THEMES = {
    DEFAULT_THEME: Theme(
        background="#0b1020",
        axis="#192238",
        lines=("#00c7d8", "#e5ad00"),
        glows=("#00c7d8", "#ffc400"),
    ),
    "ember": Theme(
        background="#140a0a",
        axis="#2c1816",
        lines=("#ff5a36", "#ffb347"),
        glows=("#ff7a5c", "#ffd08a"),
    ),
    "aurora": Theme(
        background="#04141a",
        axis="#0f2a32",
        lines=("#2ee6a6", "#7a7cff"),
        glows=("#7dffd0", "#a9aaff"),
    ),
    "neon": Theme(
        background="#0d0718",
        axis="#21153a",
        lines=("#ff3d9a", "#4cc9f0"),
        glows=("#ff7dbb", "#8be0ff"),
    ),
    "moonlight": Theme(
        background="#0c0e12",
        axis="#1d2129",
        lines=("#e8ecf4", "#6f86a8"),
        glows=("#ffffff", "#9fb6d8"),
    ),
    "paper": Theme(
        background="#f5efe3",
        axis="#e2d9c6",
        lines=("#1f3a5f", "#c8553d"),
        glows=("#1f3a5f", "#c8553d"),
    ),
}
