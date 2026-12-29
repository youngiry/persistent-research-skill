# Persistent Research · 持久化研究

**换一个会话，接着上次最重要的判断往下做。**

A reusable Codex skill for multi-session empirical research. Keep competing explanations, evidence, and the next decision in plain Markdown. An optional offline Python tool checks your saved work before you resume.

[开始使用](#开始使用) · [完整示例](examples/README.md) · [实验与转向](skills/persistent-research/references/decisions.md) · [分工和监督](skills/persistent-research/references/team.md) · [断点工具](skills/persistent-research/references/checkpoints.md)

## 为什么要把研究做成可续接的工作流

假设图书馆延时开放后，晚上平均多了20人次。项目中断了。下一位研究者最值得做的事是什么？

在本仓库的虚构示例里，日间平均少了20人次，全天净变化为零。上一轮已经算好了这张表。接手的人需要判断它支持哪一种解释，哪些结论还缺资料，然后决定下一项值得做的比较。反复统计夜间到访，回答不了全天新增了多少位读者。

这套工作流把**尚未作出的判断**和**已经得到的证据**一起保存。换会话、换研究者、额度中断，仍能从原来的问题继续。持续运行的时长依赖实际会话、资源和授权。工具只在手动调用时执行。

## 开始使用

### 只用 Markdown

复制三份模板到自己的私有研究目录。已有相同用途的记录，直接沿用。

| 模板 | 什么时候写 | 下一位研究者要看懂什么 |
|---|---|---|
| [QUESTION.md](skills/persistent-research/assets/QUESTION.md) | 开始研究、目标变化时 | 最终问题、完成条件、资料和权限边界 |
| [ROUND.md](skills/persistent-research/assets/ROUND.md) | 每个问题一份，依次命名为 `rounds/R001.md`、`R002.md` | 做之前写相反预言与停止条件，做之后补实测、局限与取舍 |
| [NOW.md](skills/persistent-research/assets/NOW.md) | 交卷、转向和中断前 | 到哪一步、谁在做、哪些路线已停、下次先做什么 |

### 作为 Codex Skill

把整个 [persistent-research](skills/persistent-research) 文件夹放进目标项目的 `.agents/skills/`，让入口位于 `.agents/skills/persistent-research/SKILL.md`。若已有同名版本，先核对再更新。重新开启项目会话后，输入 `$persistent-research` 并交代研究目标与权限。也可以直接请支持本地文件的助手阅读该目录下的 [SKILL.md](skills/persistent-research/SKILL.md)。

**开始一个问题**

> 用 $persistent-research 研究图书馆延时开放会增加全天到访，还是改变来访时段。只读现有数据，研究记录写进指定的私有目录。在给定预算内，先写两种解释各自最怕的结果，再用同一批材料检验。每项做完先作取舍，继续最能改变结论的下一问。遇到权限、资源或完成条件时保存断点。

**换会话继续**

> 用 $persistent-research 从项目里的 QUESTION.md、NOW.md 和最近一轮记录接续。先确认上次计算有没有结束，哪些结果能复用。若已经有表，先判断，按上轮约定从下一项继续。

**只做方向审查**

> 用 $persistent-research 只读检查最近几次实验。哪些结果改了核心解释？如果删掉最近几项，结论会损失什么？建议继续、只补一项证据，或结束该方向并提出替代检验。请区分事实、模型结果与待证猜想。

## 如何持续研究

1. **先明确终点。** 把“继续研究”写成可以检查的任务，例如能否用同一套规则解释原有对象的返回和新对象的加入。说明哪些结果算完成，哪些证据需要另外验证。
2. **先合并，再问损失。** 先让简单解释承担全部现象。只有遇到能改变判断的真实差异，才增加类别、条件或机制。
3. **让解释承担失败的风险。** 用同一批起点、同样的可用信息和可比对照，事前说明什么会推翻各自的预言。保留零结果和失败。修改后回查整段历史。
4. **按结果决定下一问。** 数据缺口只暂停依赖它的部分。若另有可做的关键检验，就转向它。用户要求的目标已达到时，交付证据、适用范围与未决问题。
5. **回看整条方向。** 单项工作看似合理，合起来也会偏题。定期检查最近几项是否只改善了代理指标、工具或展示。单人可以分步自审；多人有条件时让独立监督提出停线及替代实验。

有价值的进展可以用三句话交代。**我们多理解了什么？原来的解释改了哪里？哪份现实证据支持这一步？**

## 两条命令体验中断与恢复

以下在仓库根目录执行。用 Python 3.10 或更高版本，全部脚本仅使用标准库。命令中的 `python` 可换成系统对应的 `python3` 或 `py -3`。

```console
python examples/demo.py demo-work
python skills/persistent-research/scripts/checkpoint.py resume demo-work
```

第一条生成一个全新的虚构课题并停在结果待判的地方。第二条可在新终端执行，核对已登记的材料、程序和结果，然后显示下一步。打开 `demo-work/result.csv` 自己判断，再看[示例答案与完成方法](examples/README.md)。使用真实课题前请读[保存与恢复说明](skills/persistent-research/references/checkpoints.md)。

## 资料边界与验证

这里仅发布工作方法、通用模板、配套工具与虚构示例。把真实材料和研究断点放在公开仓库之外。断点会复制研究文字并保存所选文件的内容摘要。对外分享时单独选取已经确认可以公开的文件。

```console
python -m unittest discover -s tests -v
```

[测试](tests/test_workflow.py)覆盖中断后续接、结果裁定、计划改动、输入变化、缺失文件、目录保护和缺报处理。文件校验能发现部分操作错误。证据是否可靠、解释是否成立，仍由研究者判断。
