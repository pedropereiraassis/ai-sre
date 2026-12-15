from importlib.metadata import entry_points

import pytest

from ai_sre import __version__
from ai_sre.cli import main


def test_version_flag_prints_version_and_exits_successfully(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # argparse's "version" action prints and raises SystemExit(0).
    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])

    assert exc_info.value.code == 0
    assert capsys.readouterr().out.strip() == f"ai-sre {__version__}"


def test_no_arguments_prints_help_and_returns_zero(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main([]) == 0
    assert "usage: ai-sre" in capsys.readouterr().out


def test_unknown_argument_exits_with_usage_error() -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["--no-such-flag"])

    assert exc_info.value.code == 2


def test_console_script_points_to_cli_main() -> None:
    (script,) = entry_points(group="console_scripts", name="ai-sre")
    assert script.value == "ai_sre.cli:main"
