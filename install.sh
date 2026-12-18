#!/usr/bin/env bash
# Instalador do Blaster — multi-distro (Debian/Ubuntu/Mint, Fedora/RHEL, Arch/Manjaro)
#
# Uso:
#   ./install.sh               instala (ou atualiza) o Blaster
#   ./install.sh --uninstall   remove o Blaster (mantém ~/.config/blaster)
#   ./install.sh --yes         não faz perguntas (assume "sim")

set -euo pipefail

INSTALL_DIR="/opt/Blaster"
BIN_LINK="/usr/local/bin/blaster"
DESKTOP_FILE="/usr/share/applications/blaster.desktop"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ARQUIVOS=(main.py daemon.py blaster.svg)

ACAO="instalar"
ASSUME_SIM=0
for arg in "$@"; do
    case "$arg" in
        --uninstall) ACAO="desinstalar" ;;
        --yes|-y)    ASSUME_SIM=1 ;;
        -h|--help)   sed -n '2,8p' "${BASH_SOURCE[0]}"; exit 0 ;;
        *) echo "Opção desconhecida: $arg"; exit 1 ;;
    esac
done

info() { printf '\033[1;34m[Blaster]\033[0m %s\n' "$*"; }
aviso() { printf '\033[1;33m[Blaster]\033[0m %s\n' "$*"; }
erro() { printf '\033[1;31m[Blaster]\033[0m %s\n' "$*" >&2; }

perguntar() {
    # perguntar "texto" -> retorna 0 para sim
    [[ $ASSUME_SIM -eq 1 ]] && return 0
    local resp
    read -r -p "$1 [S/n] " resp
    [[ -z "$resp" || "$resp" =~ ^[sSyY] ]]
}

# --- Root ---------------------------------------------------------------------
if [[ $EUID -ne 0 ]]; then
    if command -v sudo >/dev/null 2>&1; then
        info "Pedindo permissão de administrador..."
        exec sudo --preserve-env=HOME bash "${BASH_SOURCE[0]}" "$@"
    fi
    erro "Execute como root (ou instale o sudo)."
    exit 1
fi

# Usuário real (quem chamou o sudo)
USUARIO="${SUDO_USER:-}"
if [[ -z "$USUARIO" || "$USUARIO" == "root" ]]; then
    USUARIO=""
    aviso "Não consegui identificar o usuário comum; passos por-usuário serão pulados."
fi
HOME_USUARIO=""
[[ -n "$USUARIO" ]] && HOME_USUARIO="$(getent passwd "$USUARIO" | cut -d: -f6)"

# --- Detecção da distro -------------------------------------------------------
detectar_familia() {
    # shellcheck disable=SC1091
    . /etc/os-release
    local ids=" ${ID:-} ${ID_LIKE:-} "
    case "$ids" in
        *" arch "*)                            echo "arch" ;;
        *" fedora "*|*" rhel "*|*" centos "*)  echo "fedora" ;;
        *" debian "*|*" ubuntu "*)             echo "debian" ;;
        *)                                     echo "desconhecida" ;;
    esac
}

instalar_dependencias() {
    local familia="$1"
    case "$familia" in
        debian)
            info "Instalando dependências (apt)..."
            apt-get update
            apt-get install -y python3 python3-pyqt6 python3-evdev libnotify-bin xdg-utils
            apt-get install -y playerctl qt6-wayland || aviso "Pacotes opcionais (playerctl, qt6-wayland) não instalados."
            ;;
        fedora)
            info "Instalando dependências (dnf)..."
            dnf install -y python3 python3-pyqt6 python3-evdev libnotify xdg-utils
            dnf install -y playerctl qt6-qtwayland || aviso "Pacotes opcionais (playerctl, qt6-qtwayland) não instalados."
            ;;
        arch)
            info "Instalando dependências (pacman)..."
            pacman -S --needed --noconfirm python python-pyqt6 python-evdev libnotify xdg-utils
            pacman -S --needed --noconfirm playerctl qt6-wayland || aviso "Pacotes opcionais (playerctl, qt6-wayland) não instalados."
            ;;
        *)
            erro "Distro não reconhecida. Instale manualmente: python3, PyQt6, python-evdev, libnotify (notify-send), xdg-utils."
            erro "Depois rode de novo com as dependências prontas (o script segue sem tentar instalá-las)."
            return 1
            ;;
    esac
}

# --- Desinstalação ------------------------------------------------------------
desinstalar() {
    info "Removendo o Blaster..."
    pkill -f "$INSTALL_DIR/daemon.py" 2>/dev/null || true
    pkill -f "$INSTALL_DIR/main.py" 2>/dev/null || true
    rm -rf "$INSTALL_DIR"
    rm -f "$BIN_LINK" "$DESKTOP_FILE"
    if [[ -n "$HOME_USUARIO" ]]; then
        rm -f "$HOME_USUARIO/.config/autostart/blaster_daemon.desktop"
    fi
    command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database /usr/share/applications || true
    info "Pronto. Seus atalhos em ~/.config/blaster foram mantidas."
    exit 0
}

[[ "$ACAO" == "desinstalar" ]] && desinstalar

# --- Instalação ---------------------------------------------------------------
for f in "${ARQUIVOS[@]}"; do
    if [[ ! -f "$SRC_DIR/$f" ]]; then
        erro "Arquivo '$f' não encontrado ao lado do install.sh ($SRC_DIR)."
        exit 1
    fi
done

FAMILIA="$(detectar_familia)"
info "Família de distro detectada: $FAMILIA"
instalar_dependencias "$FAMILIA" || aviso "Seguindo sem instalar dependências automaticamente."

info "Copiando arquivos para $INSTALL_DIR..."
install -d -m 755 "$INSTALL_DIR"
install -m 755 "$SRC_DIR/main.py"     "$INSTALL_DIR/main.py"
install -m 755 "$SRC_DIR/daemon.py"   "$INSTALL_DIR/daemon.py"
install -m 644 "$SRC_DIR/blaster.svg" "$INSTALL_DIR/blaster.svg"

info "Criando o comando 'blaster'..."
cat > "$BIN_LINK" <<EOF
#!/bin/sh
exec python3 "$INSTALL_DIR/main.py" "\$@"
EOF
chmod 755 "$BIN_LINK"

info "Criando entrada no menu de aplicativos..."
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Blaster
GenericName=Gamepad Combo Generator
Comment=Crie atalhos no Linux usando controles de videogame
Exec=$BIN_LINK
Icon=$INSTALL_DIR/blaster.svg
Terminal=false
Categories=Utility;Settings;
StartupWMClass=blaster
EOF
chmod 644 "$DESKTOP_FILE"
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database /usr/share/applications || true

# --- Permissão de leitura dos controles (/dev/input) ---------------------------
if [[ -n "$USUARIO" ]] && ! id -nG "$USUARIO" | tr ' ' '\n' | grep -qx input; then
    aviso "Para ler o controle, o usuário '$USUARIO' pode precisar estar no grupo 'input'."
    aviso "Atenção: esse grupo dá acesso de leitura a TODOS os dispositivos de entrada (inclusive teclado)."
    if perguntar "Adicionar '$USUARIO' ao grupo 'input'?"; then
        usermod -aG input "$USUARIO"
        PRECISA_RELOGIN=1
    fi
fi

echo
info "Instalação concluída!"
info "Abra pelo menu de aplicativos ou rodando: blaster"
info "Na primeira abertura, o app configura o daemon para iniciar com o sistema."
[[ "${PRECISA_RELOGIN:-0}" -eq 1 ]] && aviso "Saia da sessão e entre de novo (ou reinicie) para o grupo 'input' valer."
exit 0
