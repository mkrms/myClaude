from photosort import cli


def test_main_exists():
    assert callable(cli.main)
