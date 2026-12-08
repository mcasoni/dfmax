import subprocess, sys, tempfile, pathlib, unittest

SCRIPT = pathlib.Path("skills/dfmax/scripts/update_dashboard.py")

def run(root, *args):
    return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *args],
                          capture_output=True, text=True)

class TestDashboard(unittest.TestCase):
    def test_creates_missing_dirs_and_default_status(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(d, "--state", "step0-config")
            self.assertEqual(r.returncode, 0)
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("step0-config", status)
    def test_runlog_appends(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "step4-coding", "--detail", "coder dispatched")
            run(d, "--state", "step5-testing")
            log = pathlib.Path(d, "dfmax/dashboard/runlog.md").read_text()
            self.assertIn("step4-coding", log); self.assertIn("step5-testing", log)
    def test_failed_state_recorded(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "step4-coding")
            run(d, "--state", "failed:step5-testing")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("failed:step5-testing", status)
    def test_bad_root_exits_2(self):
        r = run("Z:/definitely/not/real", "--state", "done")
        self.assertEqual(r.returncode, 2)
    def test_skipped_state_recorded(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "skipped:step1-brainstorm", "--detail", "not needed")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("| 1 — Brainstorm | skipped |", status)
            self.assertIn("| 0 — Config | done |", status)
            self.assertIn("Current state:** skipped:step1-brainstorm", status)
            run(d, "--state", "step2-requirements")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("| 1 — Brainstorm | skipped |", status)
            self.assertIn("| 0 — Config | done |", status)
            self.assertIn("| 2 — Requirements | current |", status)
    def test_retried_failed_step_clears_marker(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "failed:step5-testing", "--detail", "x")
            self.assertIn("| 5 — Testing | failed |",
                          pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8"))
            run(d, "--state", "step5-testing", "--detail", "retry")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("| 5 — Testing | current |", status)
            self.assertNotIn("| 5 — Testing | failed |", status)
    def test_retried_skipped_step_clears_marker(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "skipped:step3-branch", "--detail", "x")
            self.assertIn("| 3 — Branch | skipped |",
                          pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8"))
            run(d, "--state", "step3-branch", "--detail", "retry")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("| 3 — Branch | current |", status)
            self.assertNotIn("| 3 — Branch | skipped |", status)
    def test_skipped_done_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(d, "--state", "skipped:done")
            self.assertEqual(r.returncode, 2)
    def test_html_survives_pipe_in_detail(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "step4-coding", "--detail", "a | b")
            page = pathlib.Path(d, "dfmax/dashboard/dashboard.html").read_text(encoding="utf-8")
            self.assertEqual(page.count("<td>a | b</td>"), 1)
            self.assertIn("<td>step4-coding</td>", page)
    def test_plan_flag_default_and_custom(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "step0-config")
            page = pathlib.Path(d, "dfmax/dashboard/dashboard.html").read_text(encoding="utf-8")
            self.assertIn("(none)", page)
            self.assertNotIn("2026-12-05-dfmax-framework.md", page)
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "step0-config", "--plan", "docs/my-plan.md")
            page = pathlib.Path(d, "dfmax/dashboard/dashboard.html").read_text(encoding="utf-8")
            self.assertIn("docs/my-plan.md", page)
    def test_html_escapes_user_text(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "step2-requirements", "--detail", "<script>alert(1)</script>")
            page = pathlib.Path(d, "dfmax/dashboard/dashboard.html").read_text(encoding="utf-8")
            self.assertIn("&lt;script&gt;", page)
            self.assertNotIn("<script>", page)
    def test_html_self_contained(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "step1-brainstorm")
            page = pathlib.Path(d, "dfmax/dashboard/dashboard.html").read_text(encoding="utf-8")
            self.assertTrue(page.startswith("<!DOCTYPE html>"))
            self.assertIn('<meta http-equiv="refresh"', page)
            self.assertIn("<style>", page)
            self.assertNotIn("<link rel", page)
            self.assertNotIn("<script src=", page)
    def test_corrupt_status_regenerated(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d, "dfmax/dashboard"); p.mkdir(parents=True)
            (p / "status.md").write_text("garbage ### !!")
            r = run(d, "--state", "step2-requirements")
            self.assertEqual(r.returncode, 0)
            self.assertIn("step2-requirements", (p / "status.md").read_text(encoding="utf-8"))
    def test_non_utf8_status_and_runlog_regenerated(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d, "dfmax/dashboard"); p.mkdir(parents=True)
            (p / "status.md").write_bytes(b"\xff\xfe invalid utf-8 \x80")
            (p / "runlog.md").write_bytes(b"\xff\xfe invalid utf-8 \x80")
            r = run(d, "--state", "step2-requirements", "--detail", "ok")
            self.assertEqual(r.returncode, 0)
            status = (p / "status.md").read_text(encoding="utf-8")
            self.assertIn("step2-requirements", status)
            page = (p / "dashboard.html").read_text(encoding="utf-8")
            self.assertIn("step2-requirements", page)
    def test_runlog_detail_normalized(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "step4-coding")
            log = pathlib.Path(d, "dfmax/dashboard/runlog.md").read_text(encoding="utf-8")
            self.assertIn(" | step4-coding | (none)\n", log)
            self.assertNotIn(" | step4-coding | \n", log)

    def test_publish_copies_dashboard_files(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as www:
            target = pathlib.Path(www, "config/www/dfmax")  # nested parents get created
            r = run(d, "--state", "step6-iterating", "--detail", "it 1/3", "--publish", str(target))
            self.assertEqual(r.returncode, 0)
            self.assertIn("published:", r.stdout)
            for name in ("dashboard.html", "status.md", "runlog.md"):
                self.assertTrue((target / name).is_file(), name)
            page = (target / "dashboard.html").read_text(encoding="utf-8")
            self.assertIn("step6-iterating", page)
            self.assertIn("it 1/3", page)

    def test_publish_failure_exits_2_and_warns(self):
        with tempfile.TemporaryDirectory() as d:
            blocker = pathlib.Path(d, "blocker.txt")
            blocker.write_text("a file, not a folder")
            r = run(d, "--state", "step0-config", "--publish", str(blocker / "sub"))
            self.assertEqual(r.returncode, 2)
            self.assertIn("could not publish", r.stderr)

    def test_disabled_steps_visible_on_first_update(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d, "dfmax"); p.mkdir(parents=True)
            (p / "config.md").write_text(
                "- [x] Step 0 — Bootstrap/config\n- [disabled] Step 3 — Branch (not versioned)\n"
                "- [disabled] Step 8 — Commit/push (not versioned)\n", encoding="utf-8")
            run(d, "--state", "step0-config")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("| 3 — Branch | disabled |", status)
            self.assertIn("| 8 — Commit | disabled |", status)
            self.assertIn("| 0 — Config | current |", status)

    def test_disabled_steps_not_done_at_done_state(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d, "dfmax"); p.mkdir(parents=True)
            (p / "config.md").write_text(
                "- [disabled] Step 3 — Branch\n- [disabled] Step 8 — Commit/push\n", encoding="utf-8")
            run(d, "--state", "step4-coding")
            run(d, "--state", "done")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("| 3 — Branch | disabled |", status)
            self.assertIn("| 8 — Commit | disabled |", status)
            self.assertIn("| 4 — Coding | done |", status)

    def test_explicit_state_overrides_disabled(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d, "dfmax"); p.mkdir(parents=True)
            (p / "config.md").write_text("- [disabled] Step 3 — Branch\n", encoding="utf-8")
            run(d, "--state", "step3-branch")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("| 3 — Branch | current |", status)

    def test_disabled_and_skipped_coexist(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d, "dfmax"); p.mkdir(parents=True)
            (p / "config.md").write_text("- [disabled] Step 8 — Commit/push\n", encoding="utf-8")
            run(d, "--state", "skipped:step7-documenting")
            run(d, "--state", "done")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("| 7 — Documenting | skipped |", status)
            self.assertIn("| 8 — Commit | disabled |", status)

    def test_no_config_backward_compat(self):
        with tempfile.TemporaryDirectory() as d:
            run(d, "--state", "done")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("| 3 — Branch | done |", status)
            self.assertIn("| 8 — Commit | done |", status)

    def test_un_disable_step_in_config_recovers(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d, "dfmax"); p.mkdir(parents=True)
            cfg = p / "config.md"
            cfg.write_text("- [disabled] Step 3 — Branch\n", encoding="utf-8")
            run(d, "--state", "step4-coding")
            self.assertIn("| 3 — Branch | disabled |",
                          pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8"))
            cfg.write_text("- [ ] Step 3 — Branch\n", encoding="utf-8")
            run(d, "--state", "step5-testing")
            status = pathlib.Path(d, "dfmax/dashboard/status.md").read_text(encoding="utf-8")
            self.assertIn("| 3 — Branch | done |", status)

if __name__ == "__main__":
    unittest.main()
