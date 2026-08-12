from hws.patterns.catalog import load_catalog


def test_catalog_loads() -> None:
    patterns = load_catalog("catalog/patterns.yaml")
    assert len(patterns) >= 8
    assert len({p.id for p in patterns}) == len(patterns)
