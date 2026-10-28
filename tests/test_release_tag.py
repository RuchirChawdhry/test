"""Tag-to-version release gates tested before implementing publishing."""

import pytest

from scripts.check_release_tag import validate_release_tag


@pytest.mark.parametrize("tag,version", [
    ("v0.1.0", "0.1.0"),
    ("v1.2.3", "1.2.3"),
    ("v1.2.3rc1", "1.2.3rc1"),
])
def test_matches_project_version(tag, version):
    assert validate_release_tag(tag, version) == version


@pytest.mark.parametrize("tag,version", [
    ("v0.2.0", "0.1.0"),
    ("0.1.0", "0.1.0"),
    ("vlatest", "0.1.0"),
    ("v0.1", "0.1.0"),
    ("v0.1.0junk", "0.1.0"),
])
def test_rejects_wrong_or_malformed_tag(tag, version):
    with pytest.raises(ValueError, match="release tag"):
        validate_release_tag(tag, version)
