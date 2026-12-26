# Lorenz butterfly wallpapers

> **This project moved to [mathscape](https://github.com/msharara1998/mathscape).**
> It makes the same pictures with `mathscape lorenz`, and it has more shapes and colors.
> This repo stays online, but new work happens there.

Create desktop and phone wallpapers from the Lorenz attractor, a famous shape in mathematics that looks like a butterfly.

![Cyan and gold lines that loop around two wings on a dark blue background](images/classic.webp)

## What is this shape?

In 1963, the weather scientist Edward Lorenz wrote three short equations that describe moving air.
If you follow a point that obeys them, it circles around two "wings" forever and never repeats its path.
Two points that start almost at the same place soon move in completely different ways. This is called the **butterfly effect**.

Every line in the picture is one such point. The lines start very close together, and you can see how far apart they end up.

## What you need

- [Git](https://git-scm.com/downloads), to download the project.
- [uv](https://docs.astral.sh/uv/), a free tool that installs Python and everything else for you.

To install uv on Linux or macOS, run this in a terminal:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

On Windows, run this in PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then close the terminal and open a new one. The [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/) lists other ways to install it.

## Quick start

1. Download the project. It is about 11 MB.

   ```bash
   git clone --depth 1 https://github.com/msharara1998/lorentz-butterfly.git
   ```

2. Go into the folder.

   ```bash
   cd lorentz-butterfly
   ```

3. Create your first wallpaper. The first run also downloads the Python packages, so it takes longer. Later runs take a few seconds.

   ```bash
   uv run lorentz-butterfly
   ```

4. Open `lorenz_wallpaper.png` in the same folder. It is the picture at the top of this page.

5. Try your own version.

   ```bash
   uv run lorentz-butterfly --theme ember --rotation 45 --output my_wallpaper.png
   ```

## Gallery

Each command creates the picture above it. The images here are small previews. The command creates the full 1920x1080 picture.

### Ember

![Orange and yellow butterfly with two even wings on a near-black background](images/ember.webp)

```bash
uv run lorentz-butterfly --theme ember --rotation 0 --trajectories 10 --output ember.png
```

### Neon

![Pink and light blue wings, one wide and one tall, on a dark purple background](images/neon.webp)

```bash
uv run lorentz-butterfly --theme neon --rotation 160 --rho 45 --trajectories 10 --output neon.png
```

### Aurora

![Two narrow green and violet wings that stretch to the right on a dark teal background](images/aurora.webp)

```bash
uv run lorentz-butterfly --theme aurora --rotation 200 --sigma 5 --rho 40 --trajectories 8 --output aurora.png
```

### Moonlight

![Thin white and grey-blue loops, one wing above the other, on a black background](images/moonlight.webp)

```bash
uv run lorentz-butterfly --theme moonlight --rotation 90 --beta 1 --trajectories 6 --output moonlight.png
```

### Paper

![Navy and brick red lines on a cream background](images/paper.webp)

```bash
uv run lorentz-butterfly --theme paper --rotation 70 --rho 35 --trajectories 8 --output paper.png
```

Older pictures from this project are in [`images/archive`](images/archive).

## Options

All options are optional. You can combine them in any order.

| Option | Default | What it does |
| --- | --- | --- |
| `--output` | `lorenz_wallpaper.png` | Name of the image file. An existing file with this name is replaced. |
| `--format` | `png` | Image type: `png`, `jpg`, `jpeg` or `webp`. If you leave it out, the ending of `--output` decides. |
| `--resolution` | not set | Ready-made size: `1k` (1920x1080), `2k` (2560x1440) or `4k` (3840x2160). |
| `--width` | `1920` | Width in pixels. Use it instead of `--resolution`. |
| `--height` | `1080` | Height in pixels. Use it instead of `--resolution`. |
| `--scale` | `2` | Draws the picture this many times larger, then shrinks it. Higher values give smoother lines but take longer. |
| `--theme` | `classic` | Colours: `classic`, `ember`, `aurora`, `neon`, `moonlight` or `paper`. |
| `--rotation` | `20` | Turns the butterfly counter-clockwise, in degrees. |
| `--trajectories` | `14` | Number of lines. |
| `--steps` | `3000` | Length of each line. |
| `--sigma` | `10` | First number in the Lorenz equations. |
| `--rho` | `28` | Second number in the equations. It changes the shape the most. |
| `--beta` | `2.667` | Third number in the equations. |

To see this list in the terminal, run `uv run lorentz-butterfly --help`.

## Tips for choosing values

- **Match your screen.** For a 4K screen, use `--resolution 4k`. For a phone, try `--width 1080 --height 2400`.
- **Pick a file type.** PNG keeps every detail but makes the largest files. For a smaller file, add `--format jpg` or `--format webp`.
- **Start with the rotation.** `--rotation 0` gives an upright butterfly. `--rotation 180` turns it upside down.
- **For a calmer picture,** use fewer lines, such as `--trajectories 6`. For a denser one, use 20 or more.
- **Change `--rho` in small steps.** Values from 28 to 60 work well. Below about 25 the lines slowly settle down and the butterfly disappears. Far above 60 the curves can look angular.
- **Change one number at a time.** Small changes can give a very different picture. That is the butterfly effect at work.

## Set it as your wallpaper

- **Windows:** right-click the image and choose *Set as desktop background*.
- **macOS:** right-click the image in Finder and choose *Services*, then *Set Desktop Picture*.
- **Linux (GNOME):** open *Settings*, then *Appearance*, and add the picture.
- **Phone:** send the image to your phone, open it in the photo app and choose the wallpaper option.

## For developers

The code is in `src/lorentz_butterfly`:

- `simulation.py` calculates the paths.
- `rendering.py` draws them.
- `output.py` saves the image file.
- `themes.py` holds the colours. Add an entry there to create a new theme.
- `cli.py` reads the command line options.

Run these checks before you commit a change:

```bash
uv run ruff format
uv run ruff check
uv run ty check
```

## See also

[julia-sets](https://github.com/msharara1998/julia-sets) makes wallpapers from another famous family of shapes in mathematics.

## License

Free to use, change and share under the [MIT License](LICENSE).
