{ pkgs, lib, config, ... }:
let
  # This is the only external book-resource version/hash inventory.
  assets = builtins.fromJSON (builtins.readFile ./scripts/ci-assets.json);
  fetch = entry: pkgs.fetchurl {
    inherit (entry) url sha256;
    curlOptsList = [ "--connect-timeout" "20" "--max-time" "300" ];
  };
  fontEntries = lib.filterAttrs (_: entry: entry ? fonts) assets;
  bookFonts = pkgs.runCommand "martial-book-fonts" {
    nativeBuildInputs = [ pkgs.unzip ];
  } (''
    mkdir -p "$out/share/fonts/opentype"
  '' + lib.concatStringsSep "\n" (lib.mapAttrsToList (_: entry:
    if lib.hasSuffix ".zip" entry.url then
      lib.concatMapStringsSep "\n" (font: ''
        unzip -p ${fetch entry} '*/${font}' > "$out/share/fonts/opentype/${font}"
        test -s "$out/share/fonts/opentype/${font}"
      '') entry.fonts
    else ''
      cp ${fetch entry} "$out/share/fonts/opentype/${builtins.head entry.fonts}"
    '') fontEntries));
  epubcheck = pkgs.runCommand "epubcheck-${assets.epubcheck.version}" {
    nativeBuildInputs = [ pkgs.unzip ];
  } ''
    mkdir -p "$out"
    unzip -q ${fetch assets.epubcheck} -d "$out"
  '';
  tex = pkgs.texliveSmall.withPackages (ps: with ps; [
      collection-langchinese collection-xetex
      ctex xecjk fontspec xcolor emptypage bookmark needspace caption tocloft
      eso-pic pgf ragged2e wrapfig ulem capt-of geometry hyperref
      amsmath amsfonts lm tex-gyre unicode-math
  ]);
  fontConfig = pkgs.writeText "book-fonts.conf" ''
    <?xml version="1.0"?>
    <!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
    <fontconfig>
      <dir>${bookFonts}/share/fonts</dir>
      <dir>${pkgs.tex-gyre.pagella}/share/fonts</dir>
      <dir>${pkgs.dejavu_fonts}/share/fonts</dir>
      <cachedir prefix="xdg">fontconfig</cachedir>
    </fontconfig>
  '';
in {
  packages = with pkgs; [
    emacs-nox tex calibre python3 poppler-utils imagemagick fontconfig
    jre_headless gnumake git coreutils findutils gnused glibcLocales
  ];
  env = {
    LANG = "C.UTF-8";
    LC_ALL = "C.UTF-8";
    QT_QPA_PLATFORM = "offscreen";
    FONTCONFIG_FILE = "${fontConfig}";
    FONTCONFIG_PATH = "${pkgs.emptyDirectory}";
    EPUBCHECK_JAR = "${epubcheck}/epubcheck-${assets.epubcheck.version}/epubcheck.jar";
    BOOK_FONT_DIRS = lib.concatStringsSep ":" [ "${bookFonts}/share/fonts" "${pkgs.tex-gyre.pagella}/share/fonts" "${pkgs.dejavu_fonts}/share/fonts" ];
    LOCALE_ARCHIVE = "${pkgs.glibcLocales}/lib/locale/locale-archive";
    SOURCE_DATE_EPOCH = "1796428800";
  };
  enterShell = ''
    # stdenv unsets TZ during initialization; set it after that hook.
    export TZ=UTC
    export HOME="$DEVENV_ROOT/build/runtime/home"
    export XDG_CONFIG_HOME="$HOME/.config"
    export XDG_CACHE_HOME="$HOME/.cache"
    export XDG_DATA_HOME="$HOME/.local/share"
    export CALIBRE_CONFIG_DIRECTORY="$XDG_CONFIG_HOME/calibre"
    export TMPDIR="$DEVENV_ROOT/build/runtime/tmp"
    export TEXMFHOME="$HOME/texmf"
    export TEXMFVAR="$XDG_CACHE_HOME/texmf-var"
    export TEXMFCONFIG="$XDG_CONFIG_HOME/texmf"
    mkdir -p "$HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$XDG_DATA_HOME" \
      "$CALIBRE_CONFIG_DIRECTORY" "$TMPDIR" "$TEXMFHOME" "$TEXMFVAR" "$TEXMFCONFIG"
    unset PYTHONPATH PYTHONHOME QT_PLUGIN_PATH QT_QPA_FONTDIR
  '';
}
