# PCValley themes for the PS4

Two static PS4 themes in PCValley's pixel art, for consoles with homebrew enabled (such as with GoldHEN):

- **PCValley Day**: the valley by day, with the shop, the pond and Mars the cat.
- **PCValley Night**: the same valley under the stars, with Mars asleep.

Each theme uses its picture behind both the home screen and the function screen. The top row's icons and the
system's tiles (Library, TV & Video, Capture Gallery...) are drawn in the game's style too, mostly from its own
sprites. Selected items are highlighted in PCValley's yellow.

The PS4 can't switch themes by the time of day: a theme has no access to the clock. Install both and switch in
Settings when you like.

## Install

1. Download `PCValley-Day.pkg` and/or `PCValley-Night.pkg` from the [latest release](https://github.com/PCValley/PCValley-theme-PS4/releases/latest), or build them with `./build.sh`.
2. Copy `PCValley-Day.pkg` and/or `PCValley-Night.pkg` to the PS4 and install them with GoldHEN's Package Installer.
3. Choose one in **Settings > Themes > Select Theme**.

## Build

`./build.sh` draws the pictures (`make-art.py`), writes each theme's `theme.xml` and `param.sfo`, and packs them. It
needs git, the .NET SDK 8 or newer, and Python 3 with Pillow. The package tool is
[LibOrbisPkg](https://github.com/OpenOrbis/LibOrbisPkg)'s PkgTool, built from source on the first run with two small
changes: it accepts theme projects, and it marks the package's header as a theme.

The PS4 only installs themes with Sony-style IDs (`UP9000-CUSA…`). With homebrew-style ones (`IV0000-…`) it stays at
"Waiting to install...".

| File | Size | What it is |
|---|---|---|
| `texture/background/homescreen.png` | 1920×1080 | The valley, behind the home screen |
| `texture/background/functionscreen.png` | 1920×1080 | The same, behind the function screen |
| `texture/function_icon/<name>.png` | 128×128 | The top row: Settings, Trophies, Friends... |
| `texture/function_icon/<name>_glow.png` | 152×152 | The same with a yellow glow, when selected |
| `texture/content_icon/<name>.png` | 512×512 | The system's tiles: Library, TV & Video... |
| `sce_sys/pic1.png` | 1920×1080 | The valley with the title |
| `texture/preview.png` | 740×416 | The preview in Settings > Themes |
| `sce_sys/icon0.png` | 512×512 | The logo |

## License

The [GNU LGPL v3](LICENSE) (with the [GNU GPL v3](COPYING) it builds on), like PCValley itself. The pictures use
PCValley's sprites. PlayStation and PS4 are trademarks of Sony Interactive Entertainment; this project is not made or
endorsed by Sony.
