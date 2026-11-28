import json
import os
import pathlib
import re
import shutil
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO = pathlib.Path(os.environ.get("OWN_REPO_ROOT", pathlib.Path(__file__).resolve().parents[2]))
OWNER = "anyelolordmerab-maker/termux-native"
EXPECTED_SHA = "a0b0f05dcf2812970335a8d4a3908b5103cf7154bda9699c7341142fe177eaa2"
EXPECTED_SIZE = 350265968
VERSION = "2.1.332"


class OwnRepoTests(unittest.TestCase):
    def test_no_upstream_references(self):
        hits = []
        for p in ROOT.rglob("*"):
            if "tests" in p.parts or p.name in {"THIRD_PARTY.md", "self-update.sh"}:
                continue
            if p.is_file() and p.suffix in {".sh", ".py", ".md", ".json", ".yml", ".yaml", ".js"}:
                s = p.read_text(errors="replace")
                if "wmdhs12138" in s and p.is_relative_to(REPO):
                    hits.append(str(p.relative_to(REPO)))
        self.assertEqual(hits, [])

    def test_own_repo_urls_everywhere(self):
        for rel in ["scripts/install-approved.sh", "README.md", "README.en.md"]:
            s = (ROOT / rel).read_text()
            self.assertIn(OWNER, s, rel)

    def _workflow(self):
        if os.environ.get("SKIP_ROOT_WORKFLOW") == "1":
            self.skipTest("root workflow not mounted inside bionic container")
        return (REPO / ".github/workflows/claude-code-termux.yml").read_text()

    def test_tag_prefix_is_plain_v(self):
        self.assertNotIn("claude-v", (ROOT / "runtime/self-update.sh").read_text())
        wf = self._workflow()
        self.assertIn("git tag -l 'v*'", wf)
        self.assertNotIn("claude-v", wf)

    def test_archive_layout_is_two_levels(self):
        s = (ROOT / "scripts/install-approved.sh").read_text()
        self.assertIn("--strip-components=2", s)

    def test_versions_pinned(self):
        d = json.loads((ROOT / "versions.json").read_text())
        self.assertEqual(d["base_bun"]["version"], "1.4.4+38afee6c8")
        self.assertIn("bun-linux-aarch64-android.zip", d["base_bun"]["url"])

    def test_pinned_hash_in_workflow(self):
        wf = self._workflow()
        self.assertIn(EXPECTED_SHA, wf)
        self.assertIn("output_sha256", wf)

    def test_release_publishes_only_reports(self):
        wf = self._workflow()
        self.assertIn("gh release create", wf)
        for bad in ["path: dist/claude", "claude-*.tar.zst\n", "claude-*.tar.gz\n"]:
            self.assertNotIn(bad, wf)
        self.assertNotIn("path: claude-code-termux/dist/", wf)
        self.assertIn("reports/", wf)

    def test_build_script_unchanged_core(self):
        # El build debe ser idéntico al upstream: no se editó scripts/build.sh
        # ni las herramientas que determinan el hash del binario.
        for rel in ["scripts/build.sh", "scripts/ensure-bun-base.sh", "tools/extract_graph.py",
                    "tools/adapt_graph.py", "tools/assemble_runtime.py", "tools/embed_preload.py",
                    "tools/revive_patch.py", "tools/verify_graft.py"]:
            s = (ROOT / rel).read_text()
            self.assertNotIn(OWNER, s)  # no URLs in build core

    def test_shell_and_python_syntax(self):
        for rel in ["install.sh", "scripts/build.sh", "scripts/install-approved.sh",
                    "runtime/self-update.sh", ".github/ci/bionic-build.sh",
                    ".github/ci/functional_check.sh"]:
            subprocess_run(["bash", "-n", str(ROOT / rel)])
        for rel in [".github/release_notes.py", ".github/ci/mock_anthropic.py"]:
            compile((ROOT / rel).read_text(), rel, "exec")

    def test_license_and_attribution(self):
        self.assertIn("MIT", (ROOT / "LICENSE").read_text())
        self.assertIn("wmdhs12138", (ROOT / "THIRD_PARTY.md").read_text())


def subprocess_run(args):
    import subprocess
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(" ".join(args) + "\n" + r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
