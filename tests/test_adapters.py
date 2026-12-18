import json
from pathlib import Path
import unittest

from scripts.adapters import ADAPTERS
from scripts.update import build_catalog

FIXTURES = Path(__file__).resolve().parent / "fixtures"
INTEL_VARIATIONS = ["sequoia", "sonoma"]


class AdapterTests(unittest.TestCase):
    def test_homebrew_app(self) -> None:
        source = (FIXTURES / "universal-app.rb").read_text(encoding="utf-8")
        metadata = ADAPTERS["homebrew-app"](
            source,
            {
                "token": "example-app",
                "download_hosts": ["downloads.example.com"],
            },
        )

        self.assertEqual(metadata["version"], "2.4.1")
        self.assertEqual(
            metadata["url"],
            "https://downloads.example.com/Example-2.4.1.zip",
        )
        self.assertEqual(metadata["artifacts"], [{"app": ["Example.app"]}])

    def test_homebrew_arch_app(self) -> None:
        source = (FIXTURES / "arch-app.rb").read_text(encoding="utf-8")
        metadata = ADAPTERS["homebrew-arch-app"](
            source,
            {
                "token": "example-arch-app",
                "download_hosts": ["github.com"],
                "intel_variations": INTEL_VARIATIONS,
            },
        )

        self.assertIn("Example-arm64.zip", metadata["url"])
        self.assertNotIn("depends_on", metadata)
        self.assertEqual(
            sorted(metadata["variations"]),
            sorted(INTEL_VARIATIONS),
        )
        self.assertTrue(
            all(
                "Example-x86_64.zip" in variation["url"]
                for variation in metadata["variations"].values()
            )
        )

    def test_kiri_monterey_release_preserves_both_architectures(self) -> None:
        source = (FIXTURES / "kiri-arch-app.rb").read_text(encoding="utf-8")
        spec = json.loads(
            (FIXTURES.parent.parent / "registry" / "kiri.json").read_text(encoding="utf-8")
        )
        metadata, = build_catalog([spec], fetch=lambda _: source)
        self.assertEqual(metadata["depends_on"], {"macos": {">=": ["12"]}})
        self.assertEqual(metadata["artifacts"], [{"app": ["Kiri.app"]}])
        base = "https://github.com/libracoder/kiri/releases/download/v0.3.3/Kiri-0.3.3-"
        self.assertEqual(metadata["url"], base + "arm64.dmg")
        self.assertEqual(
            metadata["sha256"],
            "9fa1a79908d6f719a1070e471db1b5320834841bd7a025b0222cbe627d0ed85b",
        )
        for name in ("monterey", "ventura", "sonoma", "sequoia", "tahoe", "golden_gate"):
            with self.subTest(name=name):
                self.assertEqual(metadata["variations"][name], {
                    "url": base + "x86_64.dmg",
                    "sha256": "441ebc9aa15e74fb92dfa91061f0a6a755704d2769bdb193f15b7db502154f68",
                })

        with self.assertRaisesRegex(RuntimeError, r"kiri .*macOS"):
            build_catalog([spec], fetch=lambda _: source.replace(">= :monterey", "< :monterey"))

    def test_rejects_unexpected_download_host(self) -> None:
        source = (FIXTURES / "universal-app.rb").read_text(encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "unexpected release URL"):
            ADAPTERS["homebrew-app"](
                source,
                {
                    "token": "example-app",
                    "download_hosts": ["example.invalid"],
                },
            )


if __name__ == "__main__":
    unittest.main()
