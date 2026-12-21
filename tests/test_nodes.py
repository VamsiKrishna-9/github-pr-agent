from app.agent.nodes.propose_resolution import _fix_indent, _parse


def test_fix_indent_adds_missing_spaces():
    out = _fix_indent('raise ValueError("x")\n', "        return 1\n")
    assert out == '        raise ValueError("x")\n'


def test_fix_indent_keeps_correct_spaces():
    text = '        raise ValueError("x")\n'
    assert _fix_indent(text, "        return 1\n") == text


def test_fix_indent_leaves_blank_lines_alone():
    out = _fix_indent("a = 1\n\nb = 2\n", "    x\n")
    assert out == "    a = 1\n\n    b = 2\n"


def test_parse_reads_both_tags():
    text = "<explanation>keep both</explanation>\n<resolved>\nx = 1\n</resolved>"
    explanation, resolved = _parse(text)
    assert explanation == "keep both"
    assert resolved == "x = 1\n"


def test_parse_returns_none_without_tags():
    assert _parse("no tags here")[1] is None