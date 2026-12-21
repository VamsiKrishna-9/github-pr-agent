from app.github.git_ops import CONFLICT_RE, validate_resolutions

SAMPLE = (
    "def divide(a, b):\n"
    "    if b == 0:\n"
    "<<<<<<< HEAD\n"
    '        return "Error: division by zero"\n'
    "=======\n"
    '        raise ValueError("Cannot divide by zero")\n'
    ">>>>>>> origin/main\n"
    "    return a / b\n"
)
HUNKS = [{"id": 0, "file": "calc.py", "proposed": ""}]
GOOD = '        raise ValueError("Cannot divide by zero")\n'


def _workdir(tmp_path):
    (tmp_path / "calc.py").write_text(SAMPLE, encoding="utf-8")
    return str(tmp_path)


def test_parser_finds_one_block():
    blocks = CONFLICT_RE.findall(SAMPLE)
    assert len(blocks) == 1
    ours, theirs = blocks[0]
    assert "return" in ours
    assert "raise" in theirs


def test_parser_finds_two_blocks():
    assert len(CONFLICT_RE.findall(SAMPLE + SAMPLE)) == 2


def test_parser_ignores_clean_files():
    assert CONFLICT_RE.findall("print('hello')\n") == []


def test_good_resolution_passes(tmp_path):
    assert validate_resolutions(_workdir(tmp_path), HUNKS, {"0": GOOD}) == []


def test_missing_indentation_is_blocked(tmp_path):
    bad = 'raise ValueError("Cannot divide by zero")\n'
    problems = validate_resolutions(_workdir(tmp_path), HUNKS, {"0": bad})
    assert problems
    assert problems[0].startswith("calc.py")


def test_leftover_markers_are_blocked(tmp_path):
    problems = validate_resolutions(_workdir(tmp_path), HUNKS, {"0": "<<<<<<< HEAD\n"})
    assert any("markers" in p for p in problems)