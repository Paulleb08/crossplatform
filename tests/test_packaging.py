import importlib.util
import plistlib
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("doc_types", Path(__file__).parents[1] / "packaging" / "doc_types.py")
assert spec and spec.loader
doc_types = importlib.util.module_from_spec(spec)
spec.loader.exec_module(doc_types)


class DocTypesTest(unittest.TestCase):
    def test_patch_keeps_keys_and_declares_exe(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "Info.plist"
            p.write_bytes(plistlib.dumps({"CFBundleName": "Cellier"}))
            doc_types.patch(p)
            data = plistlib.loads(p.read_bytes())
        self.assertEqual(data["CFBundleName"], "Cellier")
        self.assertEqual(data["CFBundleDocumentTypes"][0]["CFBundleTypeExtensions"], ["exe", "msi", "iso"])
