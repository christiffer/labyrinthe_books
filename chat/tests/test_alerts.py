"""The contribute mode's alerts (chat/deploy/prometheusrule-contribute.yaml),
unit-tested with promtool (chat/tests/alerts/contribute.test.yaml). promtool
comes with the chat Devbox project; outside it the test is skipped."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest
from ruamel.yaml import YAML

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / "deploy" / "prometheusrule-contribute.yaml"


@pytest.mark.skipif(shutil.which("promtool") is None, reason="promtool isn't installed (devbox run --config chat test has it)")
def test_contribute_alerts(tmp_path):
    yaml = YAML(typ="safe")
    spec = yaml.load(RULES.read_text(encoding="utf-8"))["spec"]
    with open(tmp_path / "contribute.rules.yaml", "w", encoding="utf-8") as f:
        yaml.dump(spec, f)
    shutil.copy(HERE / "alerts" / "contribute.test.yaml", tmp_path)
    done = subprocess.run(["promtool", "test", "rules", "contribute.test.yaml"], cwd=tmp_path, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
