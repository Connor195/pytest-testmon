import pytest

pytest_plugins = ("pytester",)


def test_non_database_cache(pytester, monkeypatch):
    pytester.makepyfile("def test_ok(): pass")
    path = pytester.path / "existing file.bin"
    original = b"not an sqlite database" * 16
    path.write_bytes(original)
    monkeypatch.setenv("TESTMON_DATAFILE", str(path))

    result = pytester.runpytest_subprocess("--testmon")
    assert result.ret == pytest.ExitCode.INTERRUPTED
    message = result.stdout.str() + result.stderr.str()
    assert "INTERNALERROR" not in message
    assert "Not a SQLite database" in message
    assert path.name in message
    assert "TESTMON_DATAFILE" in message
    assert path.read_bytes() == original

    monkeypatch.setenv("TESTMON_DATAFILE", str(pytester.path / "fresh.db"))
    pytester.runpytest_subprocess("--testmon").assert_outcomes(passed=1)
