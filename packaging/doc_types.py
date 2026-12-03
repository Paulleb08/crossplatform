"""Déclare .exe/.msi/.iso dans l'Info.plist de Cellier.app : glisser-déposer sur l'icône et « Ouvrir avec »."""

import plistlib
import sys
from pathlib import Path

DOC_TYPES = [{
    "CFBundleTypeName": "Programme Windows",
    "CFBundleTypeRole": "Viewer",
    "LSHandlerRank": "Alternate",  # proposé dans « Ouvrir avec », jamais app par défaut
    "CFBundleTypeExtensions": ["exe", "msi", "iso"],
}]


def patch(plist: Path) -> None:
    data = plistlib.loads(plist.read_bytes())
    data["CFBundleDocumentTypes"] = DOC_TYPES
    plist.write_bytes(plistlib.dumps(data))


if __name__ == "__main__":
    patch(Path(sys.argv[1]))
