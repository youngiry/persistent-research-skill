# 本地断点工具

研究项目已有稳定记录时，沿用原文件就好。这个工具适合想在新目录使用三个 Markdown 模板、留下版本快照并检查输入是否改变的人。Python 3.10及以上，仅用标准库。下列命令从仓库根目录运行，示例路径 `study` 代表新的私有工作目录。实际研究请放在公开仓库之外。

## 开始

```console
python skills/persistent-research/scripts/checkpoint.py init study
```

项目的上级目录须存在。工具仅新建指定目录。填 `QUESTION.md`、`NOW.md` 与 `rounds/R001.md` 前两段，替换示例中的整句提示。保留模板的二级标题。记录对照、分母与放弃规则。已经看过数据就注明事后比较的范围。

```console
python skills/persistent-research/scripts/checkpoint.py save study R001 plan
```

有独立输入或程序时，在保存命令末尾加 `--evidence inputs/pilot.csv code/estimate.py`。路径相对于 `study`，限已有、允许读取且准备保持原样的文件。大型或受限原料可以只登记获准的版本清单，写明此时核对只覆盖清单。每次保存只列新证据即可。

## 计算中断或结果待判

先更新 `NOW.md`，写清哪个步骤已完成、有没有在途作业、当前禁止事项、第一件要核对的事情。新结果完整后再关联。以下假定已有 `study/results/run1.csv`。

```console
python skills/persistent-research/scripts/checkpoint.py save study R001 pause --evidence results/run1.csv
python skills/persistent-research/scripts/checkpoint.py resume study
```

`pause` 可以保存多次。`resume` 只读核对历史断点顺序、计划、已裁定文本与已登记证据，显示最近保存的断点和待裁定轮次。看到提示有新修改，先读实际工作稿与用户最新指令。若没有新输出，查作业状态和已完成的最后一批；若结果已经齐备，直接判断。多人并行时由一位负责人串行写断点。

## 裁定和下一项

填完本轮后两段并更新 `NOW.md`。`decide` 表示这一项已作决定，整项研究是否结束由研究约定决定。只有下一问仍有价值且在授权范围内时才运行 `new`。

```console
python skills/persistent-research/scripts/checkpoint.py save study R001 decide
python skills/persistent-research/scripts/checkpoint.py new study R002
```

更正或复验使用新编号和新文件名，引用原决定。保留计划的原始措辞，将偏离原因写在实际证据段。

## 读懂一次校验

- 快照在 `checkpoints/000001.json` 等文件中按顺序独占创建，含三份研究文本、阶段、UTC时间与显式登记文件的SHA-256摘要。本地材料本身仍由研究者保管。断点可能包含私有研究内容，按原资料权限管理。
- 若历史证据变化或缺失，命令返回非零状态。先对照备份和来源，把修订版另存，再恢复能核对的原版。无法取回时保留失效记录与受影响范围，另开已有可靠依据的比较。遇到写入中断的残缺快照，按备份与人工核查处理。
- 校验仅帮助发现意外变化。研究判断、材料真实性、正式预注册、可信时间戳、访问授权和独立备份均需另行保障。工具只做本地读写，计算、任务调度、联网、重启和自动提交均由执行环境另行处理。
