from quix.context import build_context, refresh_context


def _project(tmp_path):
    (tmp_path / "README.md").write_text("# Demo\nreal facts here\n")
    (tmp_path / "data.json").write_text('{"name": "demo"}')
    skip = tmp_path / "node_modules" / "pkg"
    skip.mkdir(parents=True)
    (skip / "index.js").write_text("ignored")
    (tmp_path / "blob.bin").write_bytes(b"\x00\x01\x02")
    return tmp_path


def test_build_context_inventories_and_skips(tmp_path):
    root = _project(tmp_path)
    ctx = build_context(root)
    paths = {f.path for f in ctx.files}
    assert "README.md" in paths
    assert "data.json" in paths
    assert not any(p.startswith("node_modules") for p in paths)
    readme = next(f for f in ctx.files if f.path == "README.md")
    assert "real facts" in readme.excerpt
    assert readme.sha256
    assert ctx.fingerprint


def test_refresh_context_caches(tmp_path):
    root = _project(tmp_path)
    first, cached1, target = refresh_context(root)
    assert not cached1 and target.exists()
    second, cached2, _ = refresh_context(root)
    assert cached2
    assert second.fingerprint == first.fingerprint
    third, cached3, _ = refresh_context(root, force=True)
    assert not cached3


def test_refresh_context_detects_change(tmp_path):
    root = _project(tmp_path)
    refresh_context(root)
    (root / "README.md").write_text("# Demo\nchanged\n")
    _, cached, _ = refresh_context(root)
    assert not cached
