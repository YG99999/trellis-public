import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("question-title")


def run(payload: dict | str, title: str | None = "Fix the planner", thread: str | None = "t-1"):
    with tempfile.TemporaryDirectory() as bin_dir:
        fake = Path(bin_dir, "t3")
        body = json.dumps({"thread": {"title": title}}) if title is not None else ""
        fake.write_text(f"#!/bin/sh\n[ \"$3\" = t-1 ] && cat <<'J'\n{body}\nJ\n")
        fake.chmod(0o755)
        env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
        env.pop("T3CODE_THREAD_ID", None)
        if thread:
            env["T3CODE_THREAD_ID"] = thread
        return subprocess.run([str(HOOK)], input=payload if isinstance(payload, str) else json.dumps(payload), capture_output=True, text=True, env=env)


def ask(message: str) -> dict:
    return {"hook_event_name": "PostToolUse", "tool_name": "mcp__t3-code__send_to_user", "tool_input": {"message": message}}


def stop(message: str, **extra) -> dict:
    return {"hook_event_name": "Stop", "last_assistant_message": message, **extra}


class QuestionTitle(unittest.TestCase):
    def test_an_ask_names_the_title_to_set(self):
        for message, title, want in [
            ("❓1. Deposit 25%?", "Fix the planner", "❓1 Fix the planner"),
            ("Two things.\n\n- ❓1. Deposit?\n- **❓2.** Saturdays?", "❓1 Fix the planner", "❓2 Fix the planner"),
        ]:
            with self.subTest(message):
                out = run(ask(message), title)
                self.assertEqual(out.returncode, 0)
                self.assertIn(f'"{want}"', json.loads(out.stdout)["hookSpecificOutput"]["additionalContext"])

    def test_the_last_message_of_a_turn_blocks_until_the_title_matches(self):
        for message, title, want in [
            ("Done.\n\nOpen questions\n❓2. Saturdays?", "Fix the planner", "❓1 Fix the planner"),
            ("Done. Nothing needs you.", "❓1 Fix the planner", "Fix the planner"),
        ]:
            with self.subTest(message):
                out = run(stop(message), title)
                self.assertEqual(out.returncode, 2)
                self.assertIn(f'"{want}"', out.stderr)

    def test_reads_the_last_message_from_the_transcript_when_not_given(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            for kind, content in [("assistant", [{"type": "text", "text": "❓1. Old?"}]), ("user", "go"),
                                  ("assistant", [{"type": "text", "text": "❓1. Deposit?\n❓2. Saturdays?"}]),
                                  ("assistant", [{"type": "tool_use", "name": "Bash"}]),
                                  ("user", [{"type": "tool_result", "content": "ok"}])]:
                f.write(json.dumps({"type": kind, "message": {"role": kind, "content": content}}) + "\n")
        try:
            out = run({"hook_event_name": "Stop", "transcript_path": f.name})
            self.assertEqual(out.returncode, 2)
            self.assertIn('"❓2 Fix the planner"', out.stderr)
            with open(f.name, "a") as again:
                again.write(json.dumps({"type": "user", "message": {"role": "user", "content": "thanks"}}) + "\n")
                again.write(json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [
                    {"type": "tool_use", "name": "Bash"}]}}) + "\n")
            self.assertEqual(run({"hook_event_name": "Stop", "transcript_path": f.name}).returncode, 0)
        finally:
            os.unlink(f.name)

    def test_stays_quiet_when_nothing_is_wrong_or_it_cannot_tell(self):
        for payload, title, thread in [
            (ask("❓1. Deposit?"), "❓1 Fix the planner", "t-1"),
            (stop("Merged. Nothing needs you."), "Fix the planner", "t-1"),
            (ask("Progress: tests pass."), "❓1 Fix the planner", "t-1"),
            (stop("❓1. Deposit?", stop_hook_active=True), "Fix the planner", "t-1"),
            (ask("❓1. Deposit?"), "Fix the planner", None),
            (ask("❓1. Deposit?"), None, "t-1"),
            (stop("Got your answer to ❓1, so it's done.\n❓2. Saturdays?"), "❓1 Fix the planner", "t-1"),
            ({"hook_event_name": "Stop", "transcript_path": "/nonexistent"}, "❓1 Fix the planner", "t-1"),
        ]:
            with self.subTest(payload=payload, title=title, thread=thread):
                out = run(payload, title, thread)
                self.assertEqual((out.returncode, out.stdout, out.stderr), (0, "", ""))

    def test_bad_input_never_breaks_the_session(self):
        for payload in ["", "null", "[]", '{"tool_input": "x"}', '{"hook_event_name": "Stop", "transcript_path": null}',
                        '{"hook_event_name": "Stop", "last_assistant_message": 5}', '{"tool_input": {"message": "❓0"}}']:
            with self.subTest(payload):
                out = run(payload)
                self.assertEqual((out.returncode, out.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
