"""Make a new, isolated synthetic study and stop after measuring the outcome."""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLI = HERE.parent / "skills" / "persistent-research" / "scripts" / "checkpoint.py"
QUESTION = """# 教学演示 · 全部数字为虚构
## 最终问题
延时开放后，全日到访人次净增，还是同一天的到访时间改变了？
## 需要交付什么
比较三对分馆的日间、晚间、全日变化，逐对剔除后再判断。当前任务到完成一次解释取舍为止。
## 证据与边界
六家虚构分馆。只读项目内的 visits.csv。单位是到访人次；材料没有读者身份与同期活动的完整信息。
"""
PLAN = """# R001 延时开放 · 预设的教学练习
## 结果出来以前
每对一家延时、一家照常。A 假设晚间增长同时带来全日净增。B 假设日间减少，抵消晚间增长。
所有数值为本课设计，事先知道答案。
## 比较与停止条件
每对算延时馆的前后差，再减照常馆的前后差。各对等权。零人次保留，缺报则停下核对。
教学阈值为晚间平均增量至少 10，全日增量至少 10 支持 A。
若晚间增量至少 10、日间下降、全日增量绝对值小于 5，则结果与 B 相容。
每次去掉一对仍满足原判才保留，其他情况记为待判。按人次解释，独立访客数另需资料。
## 实际证据
【填写】等计算。
## 判断和下一问
【填写】待裁定。
"""
BEFORE = """# 当前断点
## 目前知道什么
R001 已写定比较，输入见 visits.csv 和 compare.py。全部虚构。
## 当前进度和边界
暂无在途作业。只在演示目录内核对。
## 下一步
如 result.csv 已存在先核实；否则执行 compare.py，检查逐对差及删组结果。
"""
AFTER = """# 当前断点
## 目前知道什么
R001 有结果，尚未裁定。见 result.csv、rounds/R001.md。全部数据为虚构。
## 当前进度和边界
计算已退出，无在途任务。输入和结果已留存。用人次回答，独立访客数未知。
## 下一步
先读 result.csv 的 mean 和 omit_ 各行，按原阈值判 A、B 或待判。保留其他解释，说明下一问。
如校验异常，先核查原始版本。无需重跑已完成的计算。
"""


def run(*args):
    subprocess.run([sys.executable, "-B", str(CLI), *map(str, args)], check=True)


def main(dest):
    dest = Path(dest).resolve()
    if dest.exists():
        raise SystemExit("演示只使用新目录，请另取目录名。")
    run("init", dest)
    for file in ("visits.csv", "compare.py"):
        shutil.copyfile(HERE / file, dest / file)
    for name, text in [("QUESTION.md", QUESTION), ("NOW.md", BEFORE), ("rounds/R001.md", PLAN)]:
        (dest / name).write_text(text, encoding="utf-8")
    run("save", dest, "R001", "plan", "--evidence", "compare.py", "visits.csv")
    result = subprocess.check_output([sys.executable, "-B", str(dest / "compare.py")])
    (dest / "result.csv").write_text(result.decode("ascii").replace("\r\n", "\n"), encoding="utf-8")
    (dest / "NOW.md").write_text(AFTER, encoding="utf-8")
    run("save", dest, "R001", "pause", "--evidence", "result.csv")
    print("模拟中断。接下来可在新会话中用 resume 查验这个演示目录。")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python examples/demo.py NEW_DIRECTORY")
    main(sys.argv[1])
