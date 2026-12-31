"""第 8 章测试入口。实际用例保存在 ch08/checkpoint。"""
from verification.ch08_suite import load_chapter_tests


def load_tests(loader, tests, pattern):
    return load_chapter_tests(loader, __file__)
