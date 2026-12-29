"""Run from the repository root with python -m unittest discover -s tests."""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills" / "persistent-research" / "scripts" / "checkpoint.py"
DEMO = ROOT / "examples" / "demo.py"


def call(script, *args, ok=True):
    result = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(script), *map(str, args)],
        capture_output=True, encoding="utf-8"
    )
    if ok and result.returncode:
        raise AssertionError(result.stderr)
    if not ok and not result.returncode:
        raise AssertionError("Command unexpectedly succeeded")
    return result


class Workflow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "研究 项目"

    def prepare(self):
        call(DEMO, self.root)

    def test_resume_and_decide(self):
        self.prepare()
        result = self.root / "result.csv"
        with result.open(encoding="utf-8") as fh:
            rows = {r["pair"]: r for r in csv.DictReader(fh)}
        self.assertEqual([float(rows["mean"][k]) for k in ("day", "evening", "total")], [-20, 20, 0])
        self.assertEqual([float(rows[f"omit_{i}"]["total"]) for i in (1, 2, 3)], [0, -2.5, 2.5])
        before = [(p, p.stat().st_mtime_ns) for p in self.root.rglob("*") if p.is_file()]
        status = call(CLI, "resume", self.root)
        self.assertIn("R001", status.stdout)
        self.assertIn("pause", status.stdout)
        for p, stamp in before:
            self.assertEqual(stamp, p.stat().st_mtime_ns)
        call(CLI, "save", self.root, "R001", "decide", ok=False)
        r = self.root / "rounds" / "R001.md"
        body = r.read_text(encoding="utf-8").replace("【填写】等计算。", "全日差为0，三次删组绝对值至多2.5。")
        r.write_text(body.replace("【填写】待裁定。", "人次与B相容。去重人数待有新分母。"), encoding="utf-8")
        now = self.root / "NOW.md"
        now.write_text("## 目前知道什么\n全日差为0。\n## 当前进度和边界\n已结束，只有人次。\n## 下一步\n按演示约定交付。", encoding="utf-8")
        call(CLI, "save", self.root, "R001", "decide")
        checkpoint = json.loads((self.root / "checkpoints" / "000003.json").read_text(encoding="utf-8"))
        self.assertEqual(checkpoint["phase"], "decide")
        call(CLI, "new", self.root, "R002")
        self.assertTrue((self.root / "rounds" / "R002.md").is_file())
        call(CLI, "new", self.root, "R002", ok=False)
        call(CLI, "save", self.root, "R001", "pause", ok=False)
        r.write_text(body, encoding="utf-8")
        call(CLI, "resume", self.root, ok=False)

    def test_existing_folder_and_unfilled_plan(self):
        call(CLI, "init", self.root)
        mark = self.root / "work.txt"
        mark.write_text("original")
        call(CLI, "init", self.root, ok=False)
        call(DEMO, self.root, ok=False)
        self.assertEqual(mark.read_text(), "original")
        call(CLI, "save", self.root, "R001", "plan", ok=False)
        call(CLI, "new", self.root, "../other", ok=False)
        self.assertFalse(list((self.root / "checkpoints").iterdir()))

    def test_first_inputs_remain_checked(self):
        self.prepare()
        p = self.root / "visits.csv"
        p.write_bytes(p.read_bytes() + b"\n")
        self.assertIn("visits.csv", call(CLI, "resume", self.root, ok=False).stderr)
        call(CLI, "save", self.root, "R001", "pause", ok=False)

    def test_missing_result(self):
        self.prepare()
        (self.root / "result.csv").rename(self.root / "moved.csv")
        self.assertIn("result.csv", call(CLI, "resume", self.root, ok=False).stderr)

    def test_original_plan_preserved(self):
        self.prepare()
        plan = self.root / "rounds" / "R001.md"
        plan.write_text("changed " + plan.read_text(encoding="utf-8"), encoding="utf-8")
        call(CLI, "resume", self.root, ok=False)

    def test_external_file_is_rejected(self):
        self.prepare()
        external = self.root.parent / "external.csv"
        external.write_text("sensitive")
        for name in ("../external.csv", external):
            call(CLI, "save", self.root, "R001", "pause", "--evidence", name, ok=False)
        self.assertEqual(len(list((self.root / "checkpoints").glob("*.json"))), 2)

    def test_missing_differs_from_zero(self):
        path = self.root.parent / "small.csv"
        source = (ROOT / "examples" / "visits.csv").read_text().splitlines()
        path.write_text("\n".join(source[:-1]), encoding="utf-8")
        call(ROOT / "examples" / "compare.py", path, ok=False)
        source[-1] = "3,usual,after,88,0"
        path.write_text("\n".join(source), encoding="utf-8")
        call(ROOT / "examples" / "compare.py", path)

    def test_corrupt_checkpoint(self):
        self.prepare()
        (self.root / "checkpoints" / "000002.json").write_text("{", encoding="utf-8")
        call(CLI, "resume", self.root, ok=False)


if __name__ == "__main__":
    unittest.main()
