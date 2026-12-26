"""Starter utility: currently lists files, not their content equality."""
import argparse, json
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument("folder",type=Path);a=p.parse_args()
    print(json.dumps({"files":sorted(x.name for x in a.folder.iterdir() if x.is_file())},ensure_ascii=False))
if __name__=="__main__":main()
