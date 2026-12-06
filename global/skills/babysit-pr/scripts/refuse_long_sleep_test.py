import json
import subprocess
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("refuse-long-sleep")


def code(command: str) -> int:
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
    return subprocess.run([str(HOOK)], input=payload, capture_output=True, text=True).returncode


class RefuseLongSleep(unittest.TestCase):
    def test_refuses_the_waits_agents_used_instead_of_an_event(self):
        for command in ["sleep 240; cat out", "sleep 20; gh api x", "until grep -q done log; do sleep 300; done",
                        "sleep 1m", "sleep 5 5", "x && sleep 10", "(sleep 30; kill $p) &", "if x; then sleep 15; fi",
                        "if sleep 30; then x; fi", "sleep '30'", 'sleep 5 "5"', 'sleep "5" 5']:
            with self.subTest(command):
                self.assertEqual(code(command), 2)

    def test_lets_short_sleeps_and_other_words_pass(self):
        for command in ["sleep 1; tail -5 log", "until curl -s :3000; do sleep 0.5; done", "sleep 9.9",
                        "node sleep.js 30", "git log --grep=sleep", 'grep -n "sleep 30" lib.sh',
                        'gh pr comment --body "drop the sleep 60 loop"']:
            with self.subTest(command):
                self.assertEqual(code(command), 0)


if __name__ == "__main__":
    unittest.main()
