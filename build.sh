#!/bin/sh
# Packs the theme into PCValley-Theme.pkg, for PS4 consoles with homebrew enabled (such as with GoldHEN). Install it
# with GoldHEN's Package Installer, then pick it in Settings > Themes > Select Theme.
#
# Needs git, the .NET SDK 8 or newer and Python 3 with Pillow. The package tool (LibOrbisPkg's PkgTool) is built from
# source once, from a fixed commit, into the cache PCValley's tools/package-ps4.sh uses too.
# Usage: ./build.sh   (the cache defaults to ~/.cache/pcvalley-ps4)
set -eu

ROOT=$(cd "$(dirname "$0")" && pwd)
CACHE="${PCVALLEY_CACHE:-$HOME/.cache/pcvalley-ps4}"
STAGE="$ROOT/theme"
OUT="$ROOT/${THEME_OUT:-PCValley-Theme.pkg}"
mkdir -p "$CACHE"

# What the PS4 shows and keeps the theme under. The PS4 only installs themes with Sony-style IDs (a UP9000 content
# ID and a CUSA title ID): with homebrew-style ones (IV0000, PCVL...) it stays at "Waiting to install...". CUSA99902 is
# made up. THEME_TITLE_ID and THEME_PREFIX change them.
TITLE="PCValley"
TITLE_ID="${THEME_TITLE_ID:-CUSA99902}"
CONTENT_ID="${THEME_PREFIX:-UP9000}-${TITLE_ID}_00-PCVALLEYTHEME000"
VERSION="01.00"

# 1. The package tool, built for the .NET installed here. Its builder knows themes, but its check of the project
# file doesn't let them through yet, so one line is added to that check. That makes it a different program from the
# one PCValley's tools/package-ps4.sh builds, so it goes in a folder of its own.
PKGTOOL_COMMIT=92a4e7f8e5914cb06b52ba3ae6b0675da438a051
PATCHES=2  # raise this when the changes below change, so the tool is built again
TOOLDIR="$CACHE/pkgtool-theme"
PKGTOOL="$TOOLDIR/out/PkgTool.Core.dll"
if [ ! -f "$PKGTOOL" ] || [ "$(cat "$TOOLDIR/commit" 2>/dev/null)" != "$PKGTOOL_COMMIT+$PATCHES" ]; then
    rm -rf "$TOOLDIR"
    git clone -q https://github.com/OpenOrbis/LibOrbisPkg "$TOOLDIR/src"
    git -C "$TOOLDIR/src" checkout -q "$PKGTOOL_COMMIT"
    DOTNET_MAJOR=$(dotnet --list-sdks | tail -n 1 | cut -d. -f1)
    sed -i "s#<TargetFramework>net8.0</TargetFramework>#<TargetFramework>net$DOTNET_MAJOR.0</TargetFramework>#" \
        "$TOOLDIR/src/Directory.Build.props"
    # The first "case VolumeType.pkg_ps4_ac_nodata:" is in the list of package types it accepts.
    sed -i '0,/case VolumeType.pkg_ps4_ac_nodata:/s//&\n        case VolumeType.pkg_ps4_theme:/' \
        "$TOOLDIR/src/LibOrbisPkg/GP4/Gp4Validator.cs"
    # The package's header has its own theme mark (iro_tag) besides the one in param.sfo, and PkgTool always writes 0
    # ("not a theme") there. 2 is a system theme, 1 a SHAREfactory theme.
    sed -i 's/iro_tag = IROTag.None,/iro_tag = volType == GP4.VolumeType.pkg_ps4_theme ? IROTag.SS_THEME : volType == GP4.VolumeType.pkg_ps4_sf_theme ? IROTag.SF_THEME : IROTag.None,/' \
        "$TOOLDIR/src/LibOrbisPkg/PKG/PkgBuilder.cs"
    DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 dotnet publish -v quiet "$TOOLDIR/src/PkgTool.Core/PkgTool.Core.csproj" \
        -c Release -p:InvariantGlobalization=true -o "$TOOLDIR/out"
    echo "$PKGTOOL_COMMIT+$PATCHES" > "$TOOLDIR/commit"
fi
pkgtool() { DOTNET_CLI_TELEMETRY_OPTOUT=1 dotnet "$PKGTOOL" "$@"; }

# 2. The pictures.
rm -rf "$STAGE"
python3 "$ROOT/make-art.py"

# 3. theme.xml: the colours of the PS4's menus. Colours are #AARRGGBB. The focus is PCValley's yellow. A dimmer of
# #00FFFFFF leaves the background as it is.
cat > "$STAGE/theme.xml" <<EOF
<?xml version="1.0" encoding="utf-8"?>
<theme>
  <format-version>4.0</format-version>
  <themecolor>0</themecolor>
  <label>PCValley</label>
  <fontcolor>#FFFFFFFF</fontcolor>
  <fontshadowcolor>#FF1A1C26</fontshadowcolor>
  <focuscolor>#FFFFDC78</focuscolor>
  <homescreen-dimmer>#00FFFFFF</homescreen-dimmer>
  <functionscreen-dimmer>#00FFFFFF</functionscreen-dimmer>
  <titlename-dimmer>#00FFFFFF</titlename-dimmer>
  <homebgm-enable>False</homebgm-enable>
</theme>
EOF

# 4. param.sfo. IRO_TAG 2 is what makes it a theme: without it the PS4 installs the package as an app.
SFO="$STAGE/sce_sys/param.sfo"
pkgtool sfo_new "$SFO"
sfo() { pkgtool sfo_setentry "$SFO" "$1" --type "$2" --maxsize "$3" --value "$4" > /dev/null; }
sfo ATTRIBUTE Integer 4 0
sfo CATEGORY Utf8 4 ac
sfo CONTENT_ID Utf8 48 "$CONTENT_ID"
sfo FORMAT Utf8 4 obs
sfo IRO_TAG Integer 4 2
sfo TITLE Utf8 128 "$TITLE"
sfo TITLE_ID Utf8 12 "$TITLE_ID"
sfo VERSION Utf8 8 "$VERSION"
sfo CONTENT_VER Utf8 8 "$VERSION"
sfo PUBTOOLINFO Utf8 512 "c_date=$(date -u +%Y%m%d)"
sfo PROVIDER Utf8 128 "PCValley"

# 5. The package's project file (.gp4): every folder and file. It goes next to the staging folder, so it doesn't
# list itself.
cd "$STAGE"
gp4_dirs() {  # the folders inside $1, each with the folders inside it
    for dir in $(find "$1" -mindepth 1 -maxdepth 1 -type d | sort); do
        if find "$dir" -mindepth 1 -maxdepth 1 -type d | grep -q .; then
            echo "$2<dir targ_name=\"$(basename "$dir")\">"
            gp4_dirs "$dir" "$2  "
            echo "$2</dir>"
        else
            echo "$2<dir targ_name=\"$(basename "$dir")\" />"
        fi
    done
}
{
    echo '<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
    echo '<psproject fmt="gp4" version="1000">'
    echo '  <volume>'
    echo '    <volume_type>pkg_ps4_theme</volume_type>'
    echo '    <volume_id></volume_id>'
    echo "    <volume_ts>$(date -u '+%Y-%m-%d %H:%M:%S')</volume_ts>"
    echo "    <package content_id=\"$CONTENT_ID\" passcode=\"00000000000000000000000000000000\" />"
    echo '  </volume>'
    echo '  <files img_no="0">'
    find . -type f | sed 's#^\./##' | sort | while read -r file; do
        echo "    <file targ_path=\"$file\" orig_path=\"theme/$file\" />"
    done
    echo '  </files>'
    echo '  <rootdir>'
    gp4_dirs . "    "
    echo '  </rootdir>'
    echo '</psproject>'
} > "$ROOT/theme.gp4"
cd "$ROOT"
pkgtool pkg_build theme.gp4 . > "$ROOT/build.log" || { cat "$ROOT/build.log"; exit 1; }
if [ ! -f "$CONTENT_ID.pkg" ]; then cat "$ROOT/build.log" >&2; exit 1; fi  # it says no on some errors, but exits 0
mv "$CONTENT_ID.pkg" "$OUT"
echo "Packed: $OUT"
