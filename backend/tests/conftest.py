import pytest
import tempfile
import os


@pytest.fixture
def tmp_dir():
    with tempfile.TemporaryDirectory() as d:
        yield d


@pytest.fixture
def tmp_db_path(tmp_dir):
    return os.path.join(tmp_dir, "test.db")


@pytest.fixture
def tmp_vector_path(tmp_dir):
    return os.path.join(tmp_dir, "vectors")
