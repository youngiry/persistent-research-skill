"""Local Markdown checkpoints for one research owner. Python 3.10+, standard library."""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path, PureWindowsPath

ASSETS = Path(__file__).resolve().parents[1] / "assets"
ROUND = re.compile(r"R[0-9]{3,6}")
MARKER = "【填写】"
SPLIT = "\n## 实际证据\n"
PHASES = ("plan", "pause", "decide")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def local(root, name):
    # Inputs are relative to the project. Check symlinks and Windows junctions.
    windows = PureWindowsPath(name)
    require(name and not windows.drive and not windows.root and ":" not in name
            and ".." not in windows.parts, "需要项目内相对路径")
    p = root / name
    require(p.resolve().is_relative_to(root), "路径落在项目之外")
    return p


def write_new(path, text):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def digest(path):
    require(path.is_file(), f"缺少文件 {path.name}")
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def make(root, rid):
    text = (ASSETS / "ROUND.md").read_text(encoding="utf-8")
    write_new(local(root, f"rounds/{rid}.md"), text.replace("# ", f"# {rid} ", 1))
    print(f"已创建 rounds/{rid}.md")


def initialize(root):
    require(not root.exists(), "请用新目录。已有研究可手工沿用原结构。")
    root.mkdir(parents=False)
    for sub in ("rounds", "checkpoints"):
        (root / sub).mkdir()
    for name in ("QUESTION.md", "NOW.md"):
        write_new(root / name, (ASSETS / name).read_text(encoding="utf-8"))
    make(root, "R001")


def valid_card(text, required):
    headers = re.split(r"(?m)^## ", text)[1:]
    for head in required:
        values = [s.partition("\n")[2].strip() for s in headers
                  if s.partition("\n")[0].strip() == head]
        require(len(values) == 1 and values[0] and MARKER not in values[0],
                f"请补充并保留唯一的「{head}」段")


def read_notes(root, rid):
    return {n: local(root, n).read_text(encoding="utf-8")
            for n in ("QUESTION.md", "NOW.md", f"rounds/{rid}.md")}


def inspect(root):
    folder = local(root, "checkpoints")
    require(folder.is_dir(), "需要 checkpoints 目录")
    items = []
    last = {}
    pinned = {}
    for seq, file in enumerate(sorted(folder.glob("*.json")), 1):
        require(file.name == f"{seq:06d}.json", "断点序号有缺口或文件名不符，请核对历史")
        record = json.loads(local(root, f"checkpoints/{file.name}").read_text(encoding="utf-8"))
        rid, phase = record["round"], record["phase"]
        require(record["schema"] == 1 and ROUND.fullmatch(rid) and phase in PHASES,
                f"断点结构异常 {file.name}")
        require((rid not in last and phase == "plan")
                or (rid in last and last[rid]["phase"] != "decide" and phase != "plan"),
                f"断点顺序异常 {file.name}")
        require(set(record["notes"]) == {"QUESTION.md", "NOW.md", f"rounds/{rid}.md"},
                "断点缺少研究文本")
        for key, value in record["evidence"].items():
            require(key not in pinned or pinned[key] == value, "同一证据有多个版本，请核对")
            pinned[key] = value
        last[rid] = record
        items.append(record)
    for name, value in pinned.items():
        require(digest(local(root, name)) == value, f"证据已变化 {name}，请核对来源及版本")
    for rid, rec in last.items():
        name = f"rounds/{rid}.md"
        now = local(root, name).read_text(encoding="utf-8")
        before = rec["notes"][name]
        if rec["phase"] == "decide":
            require(now == before, f"{name} 已裁定，修改请另开记录并注明关联")
        else:
            require(now.partition(SPLIT)[0] == before.partition(SPLIT)[0] and SPLIT in now,
                    f"{name} 的计划段已变化，请保留原计划，在证据段说明偏离")
    return items, last, pinned


def save(root, rid, phase, evidence):
    records, last, pinned = inspect(root)
    previous = last.get(rid)
    if previous:
        require(previous["phase"] != "decide" and phase != "plan",
                "已保存计划或已裁定，请按当前阶段继续")
    else:
        require(phase == "plan", "先保存计划。接续既有结果时注明事后性质。")
    notes = read_notes(root, rid)
    valid_card(notes["QUESTION.md"], ["最终问题", "需要交付什么", "证据与边界"])
    valid_card(notes["NOW.md"], ["目前知道什么", "当前进度和边界", "下一步"])
    card = notes[f"rounds/{rid}.md"]
    valid_card(card, ["结果出来以前", "比较与停止条件"])
    require(SPLIT in card, "保留模板中的实际证据标题")
    if phase == "decide":
        valid_card(card, ["实际证据", "判断和下一问"])
    files = {}
    for name in evidence:
        path = local(root, name)
        key = path.relative_to(root).as_posix()
        require(not any(part.startswith(".") for part in path.relative_to(root).parts)
                and key.split("/")[0] not in ("rounds", "checkpoints", "NOW.md", "QUESTION.md"),
                "请只关联材料、结果或程序的独立文件")
        files[key] = digest(path)
    record = dict(schema=1, round=rid, phase=phase,
                  saved_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  notes=notes, evidence=files)
    path = local(root, f"checkpoints/{len(records) + 1:06d}.json")
    write_new(path, json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    print(f"已保存 {path.name} · {rid} · {phase} · 本次关联 {len(files)} 个文件")


def resume(root):
    records, last, pinned = inspect(root)
    require(records, "当前还没有断点，请先读 QUESTION.md 和 NOW.md")
    rec = records[-1]
    print(f"断点 {len(records):06d} · {rec['round']} · {rec['phase']} · {rec['saved_utc']}")
    print(f"已核对 {len(pinned)} 个证据文件的内容摘要")
    pending = [k for k, v in last.items() if v["phase"] != "decide"]
    print("尚待裁定", ", ".join(pending) or "无")
    for key, item in last.items():
        if item["phase"] != "decide":
            diff = (local(root, f"rounds/{key}.md").read_text(encoding="utf-8")
                    != item["notes"][f"rounds/{key}.md"])
            if diff:
                print(f"有未入断点的工作稿 rounds/{key}.md")
    for f in sorted(local(root, "rounds").glob("R*.md")):
        if f.stem not in last:
            print("新建未保存的记录", f.name)
    for name in ("QUESTION.md", "NOW.md"):
        if local(root, name).read_text(encoding="utf-8") != rec["notes"][name]:
            print(f"注意 {name} 有新改动，先对照原文和用户最新要求。")
    print("最近一个断点关联的文件", ", ".join(rec["evidence"]) or "见研究记录")
    print("\n最后保存的断点，执行前核对最新指令和任务状态\n")
    print(rec["notes"]["NOW.md"].rstrip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("init", "new", "save", "resume"):
        sub = commands.add_parser(action)
        sub.add_argument("folder", type=Path)
        if action in ("new", "save"):
            sub.add_argument("rid")
        if action == "save":
            sub.add_argument("phase", choices=PHASES)
            sub.add_argument("--evidence", nargs="+", default=[], metavar="PATH")
    args = parser.parse_args()
    folder = args.folder.resolve()
    if hasattr(args, "rid"):
        require(ROUND.fullmatch(args.rid), "轮次写作 R001 至 R999999")
    if args.action == "init":
        initialize(folder)
    elif args.action == "new":
        inspect(folder)
        make(folder, args.rid)
    elif args.action == "save":
        save(folder, args.rid, args.phase, args.evidence)
    else:
        resume(folder)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"请先核对项目文件。{error}", file=sys.stderr)
        sys.exit(2)
