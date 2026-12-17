"""Reproducible status-output measurements for M0/M3/M5 (not token counts)."""

import json
from pathlib import Path

from test_asterbraid import ModsCase


class TestTokenEfficiencyBaseline(ModsCase):
    def measure_status(self, label, expected_counts, active_ids=()):
        common = Path(self.repo.git("rev-parse", "--path-format=absolute", "--git-common-dir"))
        state_dir = common / "claude-auto"
        paths = [state_dir / "state.json", state_dir / "dashboard.json"]
        before = [path.read_bytes() for path in paths]
        head = self.head()
        result = {}
        outputs = {}
        for mode, args in (("status", ()), ("brief", ("--brief",))):
            proc = self.script("sched.py", "status", *args)
            self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8"))
            output = proc.stdout.decode("utf-8")
            outputs[mode] = output
            for task_id in active_ids:
                self.assertIn(task_id, output)
            result[mode] = {
                "raw_bytes": len(proc.stdout),
                "lf_bytes": len(output.replace("\r\n", "\n").encode("utf-8")),
                "lines": len(output.splitlines()),
            }
        self.assertEqual(self.ok("status", "--json")["counts"], expected_counts)
        self.assertEqual(self.ok("status", "--json", "--brief"), self.ok("status", "--json"))
        if label == "100_terminal_2_active":
            detailed_rows = {line.split()[0] for line in outputs["status"].splitlines() if line.startswith("  ")}
            brief_rows = {line.split()[0] for line in outputs["brief"].splitlines() if line.startswith("  ")}
            self.assertEqual(detailed_rows, {f"OLD{i:03d}" for i in range(100)} | set(active_ids))
            self.assertEqual(brief_rows, set(active_ids))
            self.assertEqual(result["status"]["lf_bytes"], 8002)
            self.assertEqual(result["status"]["lines"], 104)
            self.assertLess(result["brief"]["lf_bytes"], result["status"]["lf_bytes"] // 10)
            self.assertIn("COMPLETED=80", outputs["brief"])
            self.assertIn("CANCELLED=20", outputs["brief"])
        elif label == "empty_initialized":
            self.assertEqual(result["status"]["lf_bytes"], 138)
            self.assertIn("COMPLETED=0", outputs["brief"])
            self.assertIn("CANCELLED=0", outputs["brief"])
        self.assertEqual([path.read_bytes() for path in paths], before)
        self.assertEqual(self.head(), head)
        print("TOKEN_EFFICIENCY_STATUS " + json.dumps({"fixture": label, **result}, sort_keys=True), flush=True)

    def test_status_output_measurement(self):
        self.measure_status("empty_initialized", {})
        specs = [
            {"id": f"OLD{i:03d}", "title": f"Archived task {i:03d}", "criteria": "Tests pass",
             "paths": [f"archive/task{i:03d}.py"], "risk": "low"}
            for i in range(100)
        ]
        plan = self.tmp / "token-efficiency-plan.json"
        plan.write_text(json.dumps(specs), encoding="utf-8")
        self.ok("load", str(plan))
        common = Path(self.repo.git("rev-parse", "--path-format=absolute", "--git-common-dir"))
        state_path = common / "claude-auto" / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        # Synthetic historical data in RepoTestCase's temporary repository only.
        # No production state, evidence, or integration gate is modified.
        for i, spec in enumerate(specs):
            task = state["tasks"][spec["id"]]
            self.assertEqual(task["state"], "READY")
            states = ("IMPLEMENTING", "VERIFYING", "READY_TO_MERGE", "MERGING", "COMPLETED") if i < 80 else ("CANCELLED",)
            for target in states:
                task["history"].append({"at": task["created"], "from": task["state"], "to": target, "reason": "fixture"})
                task["state"] = target
            task["updated"] = task["created"]
            task["reason"] = "fixture"
            if task["state"] == "COMPLETED":
                task["completed"] = task["created"]
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        self.add("LIVE-RUN", paths="live/run.py")
        self.add("LIVE-READY", paths="live/ready.py")
        self.ok("start", "LIVE-RUN", "--pool", "implement", "--agent", "baseline-agent")
        self.assertEqual(self.state("LIVE-RUN")["state"], "IMPLEMENTING")
        self.measure_status("100_terminal_2_active", {"COMPLETED": 80, "CANCELLED": 20,
                            "IMPLEMENTING": 1, "READY": 1}, ("LIVE-RUN", "LIVE-READY"))
