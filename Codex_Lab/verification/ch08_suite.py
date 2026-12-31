"""从 Codex_Lab 根目录执行书中第 8 章命令，加载同一套参考程序测试。"""
from contextlib import contextmanager
import importlib.util
import os
from pathlib import Path
import sys
import unittest

CHECKPOINT = Path(__file__).resolve().parents[1] / "ch08" / "checkpoint"


@contextmanager
def chapter_directory():
    previous = Path.cwd()
    sys.path.insert(0, str(CHECKPOINT))
    try:
        os.chdir(CHECKPOINT)
        yield
    finally:
        os.chdir(previous)
        sys.path.remove(str(CHECKPOINT))


class ChapterTests(unittest.TestSuite):
    def run(self, result, debug=False):
        with chapter_directory():
            return super().run(result, debug)


def load_chapter_tests(loader, filename):
    path = CHECKPOINT / Path(filename).name
    spec = importlib.util.spec_from_file_location("ch08_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    with chapter_directory():
        spec.loader.exec_module(module)
        return ChapterTests(loader.loadTestsFromModule(module))
