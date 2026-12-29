import importlib.metadata as metadata

from testmon.common import get_system_packages_raw


class Package(metadata.Distribution):
    reads = 0
    release = "1.0"

    def read_text(self, filename):
        raise AssertionError("Unexpected filesystem access")

    def locate_file(self, path):
        raise AssertionError("Unexpected filesystem access")

    @property
    def metadata(self):
        self.reads += 1
        return {"Name": "sample", "Version": self.release}


def test_metadata_is_read_once_per_scan(monkeypatch):
    package = Package()
    monkeypatch.setattr(metadata, "distributions", lambda: [package])
    assert list(get_system_packages_raw()) == [("sample", "1.0")]
    assert package.reads == 1
    package.release = "2.0"
    assert list(get_system_packages_raw()) == [("sample", "2.0")]
    assert package.reads == 2


def test_custom_version_provider(monkeypatch):
    class Custom(Package):
        @property
        def version(self):
            return "vendor"

    monkeypatch.setattr(metadata, "distributions", lambda: [Custom()])
    assert list(get_system_packages_raw()) == [("sample", "vendor")]
