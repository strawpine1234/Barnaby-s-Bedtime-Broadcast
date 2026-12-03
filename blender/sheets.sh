cd "$(dirname "$0")"
a=(); for f in preview/pose_*.png; do a+=("$(cygpath -w "$PWD/$f")"); done
out() { cygpath -w "$PWD/preview/$1"; }
powershell -NoProfile -ExecutionPolicy Bypass -File sheet.ps1 "$(out sheet_0.png)" "${a[@]:0:8}" 2>&1 | head -5
powershell -NoProfile -ExecutionPolicy Bypass -File sheet.ps1 "$(out sheet_1.png)" "${a[@]:8}" 2>&1 | head -5
