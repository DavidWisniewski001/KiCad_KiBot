"""Tests for the helper scripts. KiBot and KiCad are replaced by small stand-ins."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "kibot_resources" / "scripts"
CHANGELOG = """# Changelog

## [Unreleased]

### Added

-   New thing

## [1.2.0] - 2026-01-02

### Fixed

-   Old thing
"""


class Changelog(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.file = self.dir / "CHANGELOG.md"
        self.file.write_text(CHANGELOG, encoding="utf-8")

    def run_script(self, name, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / name), "-f", str(self.file), *args],
                              capture_output=True, text=True).stdout.strip()

    def test_version(self):
        self.assertEqual(self.run_script("get_changelog_version.py"), "1.2.0+ (Unreleased)")

    def test_released(self):
        self.assertEqual(self.run_script("get_changelog.py", "-v", "1.2.0", "-t"), "Version 1.2.0 - 2026-01-02")
        body = self.run_script("get_changelog.py", "-v", "1.2.0")
        self.assertIn("Old thing", body)
        self.assertNotIn("New thing", body)

    def test_unreleased(self):
        self.assertEqual(self.run_script("get_changelog.py", "-v", "Unreleased", "-t"), "Unreleased")
        body = self.run_script("get_changelog.py", "-v", "Unreleased")
        self.assertIn("New thing", body)
        self.assertNotIn("Old thing", body)


class SheetTitle(unittest.TestCase):
    def test_titles(self):
        with tempfile.TemporaryDirectory() as tmp:
            xml = Path(tmp) / "a.xml"
            xml.write_text('<export><design><sheet number="2" name="/Power/"/></design></export>')

            def title(page):
                return subprocess.run([sys.executable, str(SCRIPTS / "get_sheet_title.py"), "-f", str(xml),
                                       "-d", "5", "-p", page], capture_output=True, text=True).stdout.strip()
            self.assertEqual(title("2"), "Power")
            self.assertEqual(title("9"), ".....")


class SheetUuid(unittest.TestCase):
    def fix(self, uuid):
        with tempfile.TemporaryDirectory() as tmp:
            root = "f9e05184-c88b-4a88-ae9c-ab2bdb32be7c"
            (Path(tmp) / "a.kicad_sch").write_text(f'(kicad_sch (version 1) (uuid "{root}") (symbol (uuid "{root[::-1]}")))')
            project = Path(tmp) / "a.kicad_pro"
            project.write_text(json.dumps({"schematic": {"top_level_sheets": [{"filename": "a.kicad_sch", "uuid": uuid}]}}))
            subprocess.run([sys.executable, str(SCRIPTS / "fix_sheet_uuid.py")], cwd=tmp, check=True, capture_output=True)
            return json.loads(project.read_text())["schematic"]["top_level_sheets"][0]["uuid"]

    def test_missing_id_is_filled_in(self):
        self.assertEqual(self.fix("00000000-0000-0000-0000-000000000000"), "f9e05184-c88b-4a88-ae9c-ab2bdb32be7c")

    def test_existing_id_is_kept(self):
        self.assertEqual(self.fix("11111111-2222-3333-4444-555555555555"), "11111111-2222-3333-4444-555555555555")


@unittest.skipIf(os.name == "nt", "needs bash")
class Launch(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.project = self.dir / "my project"
        shutil.copytree(SCRIPTS, self.project / "kibot_resources" / "scripts")
        (self.project / "kibot_yaml").mkdir()
        shutil.copy(ROOT / "kibot_launch.sh", self.project)
        (self.project / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
        self.log = self.dir / "log"
        fake = self.dir / "bin"
        fake.mkdir()
        self.fake(fake / "kibot", 'printf "%s|" "$@" >> "$LOG"; echo >> "$LOG"; exit ${FAIL:-0}')
        self.fake(fake / "kicad-cli", 'echo "${KICAD:-9.0.8}"')
        self.fake(fake / "docker", 'printf "%s\\n" "$@" > "$LOG"')
        self.env = dict(os.environ, PATH=f"{fake}:{os.environ['PATH']}", LOG=str(self.log))

    @staticmethod
    def fake(path, body):
        path.write_text(f"#!/bin/bash\n{body}\n")
        path.chmod(0o755)

    def launch(self, *args, **env):
        self.log.write_text("")
        done = subprocess.run(["bash", str(self.project / "kibot_launch.sh"), *args], cwd=self.dir,
                              env={**self.env, **env}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        return done.returncode, self.log.read_text().splitlines()

    def test_draft(self):
        code, calls = self.launch("-v", "DRAFT")
        self.assertEqual(code, 0)
        self.assertEqual([c.split("|")[-2] for c in calls], ["md_readme", "draft_group"])
        self.assertIn("|REVISION=1.2.0+ (Unreleased)|", calls[0])

    def test_groups(self):
        self.assertTrue(self.launch()[1][1].endswith("|all_group_k9|"))
        self.assertTrue(self.launch(KICAD="10.0.9")[1][1].endswith("|all_group_k9|"))
        self.assertTrue(self.launch(KICAD="8.0.9")[1][1].endswith("|all_group|"))

    def test_custom_variant_folder(self):
        self.assertIn("|-d|Variants|", self.launch("-v", "EU")[1][0])

    def test_arguments_are_not_executed(self):
        bad = self.dir / "bad"
        code, calls = self.launch("--version", f"1'; touch '{bad}'; '")
        self.assertEqual(code, 0)
        self.assertFalse(bad.exists())
        code, calls = self.launch("-v", f"X;touch {bad}")
        self.assertEqual((code, calls), (1, []))
        self.assertFalse(bad.exists())

    def test_failure_is_reported(self):
        self.assertEqual(self.launch(FAIL="7")[0], 7)

    def test_costs(self):
        self.assertEqual(self.launch("--costs"), (1, []))
        (self.project / "kibot_yaml" / "kicost_config_local.yaml").write_text("")
        code, calls = self.launch("--costs")
        self.assertEqual(code, 0)
        self.assertEqual(len(calls), 1)
        self.assertTrue(calls[0].endswith("|xlsx_bom|"))

    def test_stop_leaves_other_programs_alone(self):
        other = subprocess.Popen(["sleep", "30"])
        self.addCleanup(other.wait)
        self.addCleanup(other.kill)
        (self.project / ".kibot_server.pid").write_text(str(other.pid))
        self.assertEqual(self.launch("--stop-server")[0], 1)
        self.assertIsNone(other.poll())

    def test_docker_shares_only_the_project(self):
        script = self.project / "kibot_resources" / "scripts" / "docker_kibot_linux.sh"
        subprocess.run(["sh", str(script), "-v", "9"], env=self.env, check=True)
        args = self.log.read_text().splitlines()
        volumes = {a for a in args if a.startswith("--volume=")}
        self.assertEqual(volumes, {"--volume=/etc/group:/etc/group:ro", "--volume=/etc/passwd:/etc/passwd:ro",
                                   f"--volume={self.project.resolve()}:/project:rw"})
        self.assertIn("127.0.0.1:8000:8000", args)
        self.assertIn("ghcr.io/inti-cmnb/kicad9_auto_full:dev", args)
        subprocess.run(["sh", str(script)], env=self.env, check=True)
        self.assertIn("ghcr.io/inti-cmnb/kicad10_auto_full:dev", self.log.read_text().splitlines())
        self.assertNotEqual(subprocess.run(["sh", str(script), "-v", "7"], env=self.env,
                                           capture_output=True).returncode, 0)


class Workflows(unittest.TestCase):
    def test_actions_are_pinned(self):
        for file in (ROOT / ".github" / "workflows").glob("*.yaml"):
            for used in re.findall(r"uses:\s*(\S+)", file.read_text(encoding="utf-8")):
                self.assertRegex(used, r"@[0-9a-f]{40}$", file.name)


if __name__ == "__main__":
    unittest.main()
