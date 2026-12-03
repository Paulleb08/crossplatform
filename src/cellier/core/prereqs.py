"""Prérequis (Rosetta, Homebrew, Wine/GPTK, Winetricks) : détection, script d'installation et suivi de son état."""

import os
import shlex
from dataclasses import dataclass
from pathlib import Path

from . import paths
from .errors import WineNotFound

TOTAL_STEPS = 4
# Le script écrit son état dans @ETAT@ (statut|pid|étape|total|libellé) pour que l'app suive l'installation.
SCRIPT = """#!/bin/bash
# Généré par Cellier : installe Rosetta 2, Homebrew, Wine (Game Porting Toolkit) et Winetricks.
ETAT=@ETAT@
STEP="Démarrage"
etat() { printf '%s\\n' "$1" > "$ETAT"; }
etape() { STEP="$2"; etat "running|$$|$1|4|$2"; echo; echo "== Étape $1/4 : $2"; }
trap 'c=$?; if [ $c -ne 0 ]; then etat "failed|$$|0|4|$STEP"; echo; echo "ÉCHEC pendant : $STEP (code $c). Corrigez puis relancez depuis Cellier."; fi' EXIT
set -e
etape 1 "Rosetta 2"
softwareupdate --install-rosetta --agree-to-license || true
etape 2 "Homebrew"
if ! command -v brew >/dev/null && [ ! -x /opt/homebrew/bin/brew ]; then
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi
command -v brew >/dev/null || eval "$(/opt/homebrew/bin/brew shellenv)"  # brew déjà dans le PATH : ne pas le remplacer
etape 3 "Wine + D3DMetal (environ 1 Go)"
brew install --cask gcenx/wine/game-porting-toolkit
# Homebrew a retiré --no-quarantine : on lève la quarantaine Gatekeeper sur l'app Wine installée.
xattr -dr com.apple.quarantine /Applications/*Wine*.app "/Applications/Game Porting Toolkit.app" 2>/dev/null || true
etape 4 "Winetricks"
brew install winetricks
etat "done|$$|4|4|Terminé"
echo; echo "Terminé. Cellier détecte l'installation tout seul : vous pouvez fermer ce Terminal."
"""


@dataclass
class InstallState:
    status: str  # running | done | failed | interrupted
    step: int
    total: int
    label: str


def state_file() -> Path:
    return paths.home() / "prerequis.etat"


def status() -> dict[str, Path | None]:
    found: dict[str, Path | None] = {}
    for name, finder in (("wine", paths.wine), ("winetricks", paths.winetricks)):
        try:
            found[name] = finder()
        except WineNotFound:
            found[name] = None
    return found


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def install_state() -> InstallState | None:
    try:
        status_, pid, step, total, label = state_file().read_text(encoding="utf-8").strip().split("|", 4)
        state = InstallState(status_, int(step), int(total), label)
        alive = _alive(int(pid))
    except (OSError, ValueError):
        return None
    if state.status == "running" and not alive:
        state.status = "interrupted"  # Terminal fermé ou script tué avant la fin
    return state


def write_script() -> Path:
    f = paths.home() / "installer-prerequis.command"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(SCRIPT.replace("@ETAT@", shlex.quote(str(state_file()))), encoding="utf-8")
    f.chmod(0o755)
    return f
