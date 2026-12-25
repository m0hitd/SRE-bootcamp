#!/usr/bin/env bash
# Installs docker, docker compose and make for local development.
# Supports Debian and Ubuntu (apt), Fedora (dnf), macOS (Homebrew) and WSL.
# On WSL, Docker Desktop on Windows must provide Docker, so this script only checks for it.
set -euo pipefail

log()  { printf '==> %s\n' "$*"; }
die()  { printf 'error: %s\n' "$*" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }

detect_os() {
  case "$(uname -s)" in
    Darwin) echo macos ;;
    Linux)
      if grep -qi microsoft /proc/version 2>/dev/null; then echo wsl; else echo linux; fi ;;
    *) echo unknown ;;
  esac
}

OS="$(detect_os)"

install_make() {
  if have make; then
    log "make is already installed"
    return
  fi

  case "$OS" in
    linux|wsl)
      if have apt-get; then
        sudo apt-get update && sudo apt-get install -y make
      elif have dnf; then
        sudo dnf install -y make
      else
        die "install make with your package manager"
      fi ;;
    macos)
      die "make comes with the Xcode command line tools. Run: xcode-select --install" ;;
    *)
      die "install make manually" ;;
  esac
}

install_docker() {
  if have docker && docker compose version >/dev/null 2>&1; then
    log "docker and docker compose are already installed"
    return
  fi

  case "$OS" in
    wsl)
      die "install Docker Desktop on Windows, then turn on WSL integration in its settings" ;;
    linux)
      log "installing Docker Engine with the official convenience script"
      curl -fsSL https://get.docker.com | sudo sh
      sudo usermod -aG docker "$USER"
      log "log out and back in so the docker group takes effect" ;;
    macos)
      have brew || die "install Homebrew first: https://brew.sh"
      brew install --cask docker
      log "open Docker.app once to finish setup" ;;
    *)
      die "install Docker Desktop: https://docs.docker.com/get-docker/" ;;
  esac
}

main() {
  log "detected: $OS"
  install_make
  install_docker
  log "done. Check with: make --version && docker compose version"
}

main "$@"