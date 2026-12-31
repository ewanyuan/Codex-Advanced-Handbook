"""核对终稿 v4 约定的文件、跨章教学数据和附录链接。标准库、只读、离线。"""
import csv
import json
from pathlib import Path
import re
from urllib.parse import unquote

LAB = Path(__file__).resolve().parents[1]
REPO = LAB.parent
errors = []


def check(ok, problem):
    if not ok:
        errors.append(problem)


def read(path):
    return path.read_text(encoding="utf-8-sig")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def files():
    required = [
        "my-project/README.md", "ch01/checkpoint/路线.md", "ch02/materials/顾客留言.csv",
        "ch03/materials/fixtures.json", "ch03/materials/policy.md", "ch03/checkpoint/context_answers.md",
        "ch04/独立案例/安装板.scad", "ch04/独立实验/02_净销售额API/net_sales.py",
        "ch04/独立实验/04_视频处理MCP/video_server.py", "ch04/独立实验/08_知识库只读检索/api_docs.md",
        "ch04/checkpoint/mcp_server.py", "ch04/checkpoint/.agents/skills/after-sales-review/SKILL.md",
        "ch07/checkpoint/docs/原型试用记录.md", "ch07/checkpoint/docs/design.md",
        "ch07/checkpoint/docs/mockups/customer.html", "ch07/checkpoint/docs/mockups/staff.html",
        "ch08/checkpoint/test_replan.py", "ch09/materials/S01.md", "ch09/checkpoint/scan_once.py",
        "ch10/checkpoint/docs/K04.md", "ch10/checkpoint/query_knowledge.py",
        "ch10/checkpoint/extract_assets.py", "ch10/checkpoint/rehearse.py",
        "ch10/checkpoint/.agents/skills/part-compatibility/SKILL.md",
        "verification/verify_ch09_ch10.py", "verification/verify_live.py",
        "configure_api.py", "requirements-api.txt", "start.py", "lab04.py",
    ]
    required += [f"ch08/specs/{name}.md" for name in ("architecture","business","acceptance","interfaces","policy")]
    required += [f"ch{i:02}/checkpoint/start.py" for i in range(5,11)]
    for i in range(1,11):
        required.extend([f"ch{i:02}/README.md", f"ch{i:02}/PROMPT.md"])
        check((LAB/f"ch{i:02}/checkpoint").is_dir(), f"第 {i} 章缺少 checkpoint")
    for name in required:
        path = LAB / name
        check(path.is_file() and path.stat().st_size > 0, f"缺少文件或内容为空 {name}")
    skill = LAB / "ch10/checkpoint/.agents/skills/part-compatibility/SKILL.md"
    if skill.exists():
        check(not re.search(r"\bK0[1-4]\b", read(skill)), "第十章技能中出现了固定兼容性编号")
    print(f"已检查 10 章入口和 {len(required)} 份关键文件")


def data():
    source = rows(LAB / "ch02/materials/顾客留言.csv")
    check([r["编号"] for r in source] == [f"{n:03}" for n in range(1,21)], "原始留言编号应为 001–020")
    orders = {r["编号"]: r["模拟订单号"] for r in source}
    check([orders.get(n) for n in ("001","003","004","006")] == ["A001","B001","","C001"], "表 3-8 订单映射错误")
    original = json.loads(read(LAB / "ch03/materials/fixtures.json"))
    by_id = {x["id"]:x for x in original["orders"]}
    b = by_id["B001"]
    check((b["store"], b["store_stock"], b["requested_by"], b["shipment_eta"]) ==
          ("城西门店 A", 2, "周六", "周日"), "B001 门店、库存或时限错误")
    check(any((x["message_id"],x["product"],x["batch"],x["part"]) == ("004","C500","B","G2")
              for x in original["inquiries"]), "004 应有独立商品咨询登记")
    for i in range(2,11):
        snap = LAB/f"ch{i:02}/checkpoint"
        check(rows(snap / "顾客留言.csv") == source, f"第 {i} 章遗漏或改动原始留言")
        for name in ("顾客留言整理表.csv","顾客咨询处理建议.csv"):
            result = rows(snap / name)
            check([x["编号"] for x in result] == list(orders), f"第 {i} 章 {name} 编号有误")
        if i == 2:
            continue
        d = json.loads(read(snap / "fixtures.json"))
        mapping = {o["id"]:o for o in d["orders"]}
        check(all(mapping.get(key)==v for key,v in by_id.items()), f"第 {i} 章三笔订单改变")
        check(d["inquiries"]==original["inquiries"], f"第 {i} 章咨询背景有误")
        if i >= 8:
            check("L001" in mapping, f"第 {i} 章缺故障实验订单")
        if i < 10:
            check(not d["knowledge"], f"第 {i} 章过早填入正式知识")
    print("已核对 20 条留言、004 咨询、三笔订单和 L001 故障样本")


def links():
    maps = REPO/"resources/appendix-a"
    for n in range(1,21):
        items = list(maps.glob(f"A{n:02}-*.md"))
        check(len(items)==1 and "https://github.com/" in read(items[0]), f"资源地图 A.{n} 缺失")
    for folder in [REPO, REPO/"resources", LAB, LAB/"verification"]:
        for page in folder.glob("*.md"):
            for url in re.findall(r"\]\(([^)\n]+)\)", read(page)):
                name = unquote(url.split("#",1)[0])
                if name and not re.match(r"\w+:", name):
                    check((page.parent/name).exists(), f"{page.name} 链接缺失 {name}")
    print("已核对 20 个资源方向及主要入口的本地链接")


if __name__ == "__main__":
    files()
    data()
    links()
    if errors:
        raise SystemExit("\n".join(errors))
    print("终稿 v4 配套资料检查通过")
