#!/usr/bin/env bash
# Yılan oyununu sanal ortamdan başlatır.
# Ortam yoksa oluşturur, pygame-ce eksikse kurar, argümanları main.py'ye geçirir.
set -euo pipefail

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$SCRIPT_DIR"

SUPPORTED_HINT="Python 3.11, 3.12 veya 3.13 gerekli"
REQUIREMENTS="requirements.txt"

# Verilen ikilinin desteklenen sürüm serisini yazar (3.11/3.12/3.13).
# Desteklenmiyorsa çıktı vermeden 1 döner.
python_series() {
    local out major minor rest
    out=$("$1" --version 2>&1) || return 1
    out=${out#Python }
    major=${out%%.*}
    rest=${out#*.}
    minor=${rest%%.*}
    case "$major.$minor" in
        3.11|3.12|3.13)
            printf '%s.%s' "$major" "$minor"
            return 0
            ;;
    esac
    return 1
}

# Mevcut sanal ortamı bul: venv/ öncelikli, sonra .venv/
VENV=""
for dir in venv .venv; do
    if [ -d "$dir" ]; then
        VENV=$dir
        break
    fi
done

if [ -n "$VENV" ]; then
    PY="$VENV/bin/python"
    if [ ! -x "$PY" ]; then
        printf 'play.sh: %s bozuk görünüyor (%s/bin/python yok).\n' "$VENV" "$VENV" >&2
        printf '         Yeniden oluşturmak için: rm -rf %s && ./play.sh\n' "$VENV" >&2
        exit 1
    fi
    if ! SERIES=$(python_series "$PY"); then
        CURRENT=$("$PY" --version 2>&1)
        printf 'play.sh: %s içindeki %s desteklenmiyor; %s.\n' "$VENV" "$CURRENT" "$SUPPORTED_HINT" >&2
        printf '         Yeniden oluşturmak için: rm -rf %s && ./play.sh\n' "$VENV" >&2
        exit 1
    fi
    printf 'Sanal ortam: %s (%s)\n' "$VENV" "Python $SERIES"
else
    BASE=""
    for name in python3.13 python3.12 python3.11 python3; do
        command -v "$name" >/dev/null 2>&1 || continue
        if python_series "$name" >/dev/null; then
            BASE=$name
            break
        fi
    done

    if [ -z "$BASE" ]; then
        printf 'play.sh: uygun Python bulunamadı; %s.\n' "$SUPPORTED_HINT" >&2
        for name in python3.13 python3.12 python3.11 python3; do
            if command -v "$name" >/dev/null 2>&1; then
                printf '         %-12s %s\n' "$name:" "$("$name" --version 2>&1)" >&2
            fi
        done
        exit 1
    fi

    printf 'Sanal ortam oluşturuluyor: .venv (%s)\n' "$BASE"
    if ! "$BASE" -m venv .venv; then
        printf 'play.sh: sanal ortam oluşturulamadı (%s -m venv .venv).\n' "$BASE" >&2
        printf '         python3-venv / ensurepip paketi eksik olabilir.\n' >&2
        exit 1
    fi
    VENV=.venv
    PY="$VENV/bin/python"
fi

if ! "$PY" -m pip --version >/dev/null 2>&1; then
    printf 'pip bulunamadı, ensurepip ile kuruluyor...\n'
    "$PY" -m ensurepip --upgrade >/dev/null
fi

if ! "$PY" -m pip show pygame-ce >/dev/null 2>&1; then
    printf 'Bağımlılıklar kuruluyor (pygame-ce)...\n'
    if ! "$PY" -m pip install -r "$REQUIREMENTS"; then
        printf 'play.sh: bağımlılık kurulumu başarısız oldu.\n' >&2
        printf '         Python 3.14+ için pygame wheel yayımlanmıyor; %s.\n' "$SUPPORTED_HINT" >&2
        exit 1
    fi
fi

printf 'Oyun başlatılıyor...\n'
exec "$PY" main.py "$@"
