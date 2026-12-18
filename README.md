# PCValley theme for the PS4

A static PS4 theme in PCValley's pixel art: the valley by day behind the home screen, and at night behind the function
screen. Menus are focused in PCValley's yellow. It's for consoles with homebrew enabled (such as with GoldHEN).

## Install

1. Build it with `./build.sh` (or take `PCValley-Theme.pkg` from a release).
2. Copy `PCValley-Theme.pkg` to the PS4 and install it with GoldHEN's Package Installer.
3. Choose it in **Settings > Themes > Select Theme > PCValley**.

## Build

`./build.sh` draws the pictures (`make-art.py`), writes `theme.xml` and `param.sfo`, and packs everything into
`PCValley-Theme.pkg`. It needs git, the .NET SDK 8 or newer, and Python 3 with Pillow. The package tool is
[LibOrbisPkg](https://github.com/OpenOrbis/LibOrbisPkg)'s PkgTool, built from source on the first run, with one line
added so it accepts theme projects.

The pictures are drawn from PCValley's sprites in `art/`, so they match the game pixel for pixel.

| File | Size | What it is |
|---|---|---|
| `texture/background/homescreen.png` | 1920×1080 | The valley by day |
| `texture/background/functionscreen.png` | 1920×1080 | The valley at night |
| `sce_sys/pic1.png` | 1920×1080 | The valley with the title |
| `texture/preview.png` | 740×416 | The preview in Settings > Themes |
| `sce_sys/icon0.png` | 512×512 | The logo |
