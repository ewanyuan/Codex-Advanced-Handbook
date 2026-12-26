import argparse, json
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path,default=Path(__file__).with_name("items.json"));a=p.parse_args()
    print(json.dumps(json.loads(a.input.read_text(encoding="utf-8")),ensure_ascii=False))
if __name__=="__main__":main()
