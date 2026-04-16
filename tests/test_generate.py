from aicommit.generate import heuristic, _guess_type, _guess_scope


def test_type_from_tests():
    assert _guess_type(["tests/test_x.py", "tests/test_y.py"]) == "test"


def test_type_from_docs():
    assert _guess_type(["README.md", "docs/guide.md"]) == "docs"


def test_scope_is_common_dir():
    assert _guess_scope(["api/users.py", "api/auth.py", "web/app.tsx"]) == "api"


def test_heuristic_single_file():
    msg = heuristic(["api/users.py"])
    assert msg.startswith("feat(api):")
    assert "users.py" in msg


def test_heuristic_no_files():
    assert heuristic([]).startswith("chore")
