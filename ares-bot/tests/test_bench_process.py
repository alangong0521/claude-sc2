"""bench SC2/run.py process-lifecycle regression tests."""

import subprocess

from bench import _runner_finishes_after_sc2_exit


class _FinishedRunner:
    def wait(self, timeout):
        self.timeout = timeout
        return 0


class _StuckRunner:
    def wait(self, timeout):
        raise subprocess.TimeoutExpired("run.py", timeout)


def test_runner_gets_grace_to_finish_game_end_callback():
    runner = _FinishedRunner()

    assert _runner_finishes_after_sc2_exit(runner, grace_seconds=7.0)
    assert runner.timeout == 7.0


def test_runner_still_alive_after_grace_is_abnormal():
    assert not _runner_finishes_after_sc2_exit(
        _StuckRunner(), grace_seconds=0.01
    )
