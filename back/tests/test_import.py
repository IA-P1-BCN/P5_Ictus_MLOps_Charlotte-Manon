def test_package_imports():
    import ictus

    assert "Stroke-risk" in ictus.__doc__
