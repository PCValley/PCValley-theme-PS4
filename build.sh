#!/bin/sh
# Packs the two PCValley themes, PCValley-Day.pkg and PCValley-Night.pkg, for PS4 consoles with homebrew enabled (such
# as with GoldHEN). Install them with GoldHEN's Package Installer, then pick one in Settings > Themes > Select Theme.
#
# Needs git, the .NET SDK 8 or newer and Python 3 with Pillow. The package tool (LibOrbisPkg's PkgTool) is built from
# source once, from a fixed commit, into the cache PCValley's tools/package-ps4.sh uses too.
# Usage: ./build.sh   (the cache defaults to ~/.cache/pcvalley-ps4)
set -eu

ROOT=$(cd "$(dirname "$0")" && pwd)
CACHE="${PCVALLEY_CACHE:-$HOME/.cache/pcvalley-ps4}"
BUILD="$ROOT/build"
mkdir -p "$CACHE" "$BUILD"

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

# 2. One theme: build_theme <day|night> <name> <title ID> <the content ID's last 16 characters> <system colour>
#
# The PS4 only installs themes with Sony-style IDs: a UP9000 content ID and a CUSA title ID. With homebrew-style ones
# (IV0000, PCVL...) it stays at "Waiting to install...". The CUSA numbers here are made up. Each theme has IDs of its
# own, so both can be installed at once.
build_theme() {
    variant=$1 name=$2 title_id=$3 content_id="UP9000-$3_00-$4" colour=$5
    stage="$BUILD/$variant"
    rm -rf "$stage"
    python3 "$ROOT/make-art.py" "$variant" "$stage"

    # theme.xml: the colours of the PS4's menus. Colours are #AARRGGBB. The focus is PCValley's yellow. A dimmer of
    # #00FFFFFF leaves the background as it is. themecolor is the colour of the screens a theme has no picture for
    # (0 blue, 3 navy). The label may only have letters, digits, "-" and "_".
    cat > "$stage/theme.xml" <<XML
<?xml version="1.0" encoding="utf-8"?>
<theme>
  <format-version>4.0</format-version>
  <themecolor>$colour</themecolor>
  <label>$(echo "$name" | tr ' ' '-')</label>
  <fontcolor>#FFFFFFFF</fontcolor>
  <fontshadowcolor>#FF1A1C26</fontshadowcolor>
  <focuscolor>#FFFFDC78</focuscolor>
  <homescreen-dimmer>#00FFFFFF</homescreen-dimmer>
  <functionscreen-dimmer>#00FFFFFF</functionscreen-dimmer>
  <titlename-dimmer>#00FFFFFF</titlename-dimmer>
  <homebgm-enable>False</homebgm-enable>
</theme>
XML

    # param.sfo. IRO_TAG 2 is what makes it a theme: without it the PS4 installs the package as an app.
    sfo_file="$stage/sce_sys/param.sfo"
    pkgtool sfo_new "$sfo_file"
    sfo() { pkgtool sfo_setentry "$sfo_file" "$1" --type "$2" --maxsize "$3" --value "$4" > /dev/null; }
    sfo ATTRIBUTE Integer 4 0
    sfo CATEGORY Utf8 4 ac
    sfo CONTENT_ID Utf8 48 "$content_id"
    sfo FORMAT Utf8 4 obs
    sfo IRO_TAG Integer 4 2
    sfo TITLE Utf8 128 "$name"
    sfo TITLE_ID Utf8 12 "$title_id"
    sfo VERSION Utf8 8 01.00
    sfo CONTENT_VER Utf8 8 01.00
    sfo PUBTOOLINFO Utf8 512 "c_date=$(date -u +%Y%m%d)"
    sfo PROVIDER Utf8 128 "PCValley"

    # The package's project file (.gp4): every folder and file. It goes next to the staging folder, so it doesn't
    # list itself.
    {
        echo '<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
        echo '<psproject fmt="gp4" version="1000">'
        echo '  <volume>'
        echo '    <volume_type>pkg_ps4_theme</volume_type>'
        echo '    <volume_id></volume_id>'
        echo "    <volume_ts>$(date -u '+%Y-%m-%d %H:%M:%S')</volume_ts>"
        echo "    <package content_id=\"$content_id\" passcode=\"00000000000000000000000000000000\" />"
        echo '  </volume>'
        echo '  <files img_no="0">'
        (cd "$stage" && find . -type f | sed 's#^\./##' | sort) | while read -r file; do
            echo "    <file targ_path=\"$file\" orig_path=\"$variant/$file\" />"
        done
        echo '  </files>'
        echo '  <rootdir>'
        (cd "$stage" && gp4_dirs . "    ")
        echo '  </rootdir>'
        echo '</psproject>'
    } > "$BUILD/$variant.gp4"
    (cd "$BUILD" && pkgtool pkg_build "$variant.gp4" . > "$variant.log") || { cat "$BUILD/$variant.log"; exit 1; }
    # It says no to some projects, but still exits 0.
    if [ ! -f "$BUILD/$content_id.pkg" ]; then cat "$BUILD/$variant.log" >&2; exit 1; fi
    out="$ROOT/$(echo "$name" | tr ' ' '-').pkg"
    mv "$BUILD/$content_id.pkg" "$out"
    echo "Packed: $out"
}

build_theme day "PCValley Day" CUSA99902 PCVALLEYDAY00000 0
build_theme night "PCValley Night" CUSA99903 PCVALLEYNIGHT000 3

# 3. Icons for apps a theme can't change (the PS Store, GoldHEN). They aren't in either package: copy them onto the
# console by hand.
python3 "$ROOT/make-art.py" apps "$BUILD/app-icons"
echo "App icons: $BUILD/app-icons"
