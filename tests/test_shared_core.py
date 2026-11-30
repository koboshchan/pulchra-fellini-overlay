import ast
import importlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SharedCoreTests(unittest.TestCase):
    def test_assets_are_valid(self):
        from PIL import Image
        for path in (ROOT / "assets").iterdir():
            if path.suffix == ".json":
                json.loads(path.read_text(encoding="utf-8"))
            elif path.suffix in (".png", ".ico"):
                with Image.open(path) as image:
                    image.verify()

    def test_adapter_interface(self):
        # Inspect syntax without importing another OS's native bindings.
        required = {"config_directory", "configure_transparency", "open_folder",
                    "shape_window", "set_click_through", "idle_seconds", "setup_tray"}
        for name in ("windows", "mac", "linux"):
            tree = ast.parse((ROOT / name / "__init__.py").read_text())
            actual = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
            self.assertTrue(required <= actual, name)

    def test_no_windows_native_calls_in_shared_core(self):
        source = (ROOT / "core" / "companion.py").read_text()
        for text in ("ctypes.windll", "os.startfile", '"-transparentcolor"'):
            self.assertNotIn(text, source)
        self.assertIn("gugoxiii ultimatedanx", source)

    def test_visibility_watchdog_present_and_platform_neutral(self):
        source = (ROOT / "core" / "companion.py").read_text()
        self.assertIn("def start_visibility_watchdog", source)
        self.assertIn("platform_support.keep_visible", source)
        self.assertIn("_zorder_watchdog_id", source)
        for name in ("windows", "mac", "linux"):
            tree = ast.parse((ROOT / name / "__init__.py").read_text())
            self.assertIn("keep_visible", {n.name for n in tree.body if isinstance(n, ast.FunctionDef)})
        self.assertIn("SetWindowPos", (ROOT / "windows" / "__init__.py").read_text())

    def test_school_uniform_costume_wired_everywhere(self):
        source = (ROOT / "core" / "companion.py").read_text()
        name = "pulchra_overlay_uniform.png"
        self.assertTrue((ROOT / "assets" / name).stat().st_size > 0)
        self.assertGreaterEqual(source.count(name), 8)
        self.assertIn('label="School Uniform"', source)
        self.assertIn("School Uniform", (ROOT / "windows" / "__init__.py").read_text())

    def test_windows_watchdog_stays_below_shell(self):
        source = (ROOT / "windows" / "__init__.py").read_text()
        for cls in ("Shell_TrayWnd", "#32768", "NotifyIconOverflowWindow"):
            self.assertIn(cls, source)
        core = (ROOT / "core" / "companion.py").read_text()
        self.assertIn("self.root.after(1000, self.start_visibility_watchdog)", core)
        self.assertNotIn('self.root.wm_attributes("-topmost", True)\n                platform_support.keep_visible', core)

    def test_asset_lookup_ignores_current_working_directory(self):
        from core.companion import get_asset_path
        self.assertEqual(Path(get_asset_path("pulchra_overlay_standing.png")),
                         ROOT / "assets" / "pulchra_overlay_standing.png")


if __name__ == "__main__":
    unittest.main()
