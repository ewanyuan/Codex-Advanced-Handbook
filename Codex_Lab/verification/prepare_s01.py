"""供自动化测试使用。只在传入的空测试目录创建教学库，不接触读者的项目。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def prepare(target):
    base = target / "source9.db"
    business = target / "business.db"
    catalog = target / "catalog.db"
    if any(path.exists() for path in (base, business, catalog)):
        raise FileExistsError("请另选临时目录，已有教学库不会被覆盖。")
    # Import the chapter 9 implementation before entering the chapter 10 extractor.
    import subprocess
    setup = """
from service import Service
from pathlib import Path
import sys
s = Service(Path(sys.argv[1]), 9)
s.prepare_knowledge("S01")
s.review_knowledge("S01")
s.publish("S01")
"""
    subprocess.run([sys.executable, "-c", setup, str(base)], cwd=ROOT/"ch09/checkpoint", check=True)
    subprocess.run([sys.executable, "extract_assets.py", "--source", str(base),
                    "--business-db", str(business), "--knowledge-db", str(catalog)],
                   cwd=ROOT/"ch10/checkpoint", check=True)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve())
