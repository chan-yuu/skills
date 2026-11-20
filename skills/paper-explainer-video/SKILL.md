---
name: paper-explainer-video
description: 制作中文讲解视频（不限时长，讲透为止）：可以是一篇论文的组会讲解，也可以是硬核科技知识（算法、控制、机器人、芯片、物理原理等）的科普讲解。视频用 Manim 动画，配音用 CosyVoice3 零样本克隆（默认本人声音，可换成用户自己的录音），语速默认 1.2 倍且可调，带字幕、程序化配乐与音效，−16 LUFS，1080p60。论文讲解按“文献基本信息（需查证）→研究背景与意义→研究现状→研究目标与内容（主体）→研究成果与效果→总结与启发”展开。用户说“做论文讲解视频”“组会视频”“把这篇论文做成视频”“做一个讲 XX 原理的视频”“科技知识讲解视频”，或者提到 w4/<N> 的视频、配音、换声音、语速、多音字抽查时使用。
---

# 讲解视频（Manim + 克隆配音）

产出：`<工程目录>/video/build/<短名>_讲解.mp4` 和 `.srt`（若设了成片变速，另有 `_<x>x.mp4`）。论文 11、12、13 用旧版章节（v4）做完了；v5 起改成下面的章节格式。

## 第一步：开工前先问清楚（必须）

用户说“开始做”之后，**不要直接动手**。先用 AskUserQuestion 一次问完下面几项，用户没给的才用默认值。问完、确认后再一路做到成片，中途不再停下来等审核。

| 项 | 要问什么 | 默认 |
|---|---|---|
| 类型 | 论文讲解（paper）还是科技知识讲解（topic） | 按用户描述判断 |
| 素材（paper） | **MinerU 解析结果**在哪：`.md` 全文 + `images/` 目录。没有的话，请用户给 PDF / arXiv 链接，用 `paper-mineru-extract-en` skill 先解析 | 在 `w4/<N>/` 下自动查找 |
| 素材（topic） | 主题、讲到多深、观众基础、有没有指定的参考资料（教材、论文、官方文档、MinerU 解析的 PDF） | 观众 = 理工科研究生 |
| 声音 | 用默认音色（本人声音）还是用户自己的录音。自己的录音要 10–15 s 干净人声 + **逐字文本** | 本人声音 |
| 语速 | 配音语速（画面自动跟随）；是否另外导出整体变速版 | 配音 1.2，成片不额外变速 |
| 观众 | 给谁看（组会 / 导师 / 科普） | 组会 |
| 官方视频 | 论文有没有项目主页 / 演示视频，用户是否已下载 | 自动找，下不了就给链接 |

## 配音环境在哪（用户常问）

环境不在工程目录里，而在本机 home 下，三样东西：

| 东西 | 位置 |
|---|---|
| CosyVoice 源码 + 模型权重 | `~/CosyVoice/`，模型在 `~/CosyVoice/pretrained_models/Fun-CosyVoice3-0.5B/`（约 9.4 GB） |
| 合成用 Python 环境 | `~/.venvs/cosyvoice/`（uv 建的 venv，不是 conda；运行时必须加 `PYTHONNOUSERSITE=1`） |
| 动画 / 混音环境 | `~/.venvs/manim/` |
| 默认音色（本人声音） | 原始录音 `references/voice-env/我的声音.m4a`，转好的 `reference.wav` + 逐字文本 `reference.txt`；每个工程复制一份到 `video/voice/` |
| 搭环境 / 换机器的说明 | `references/voice-env/配音环境配置.md`（含源码快照和锁定依赖） |

## 语速与音色（每个工程的 `video/video.yaml`）

- `speed: 1.2`：配音语速，CosyVoice 原生变速（音高不变）。动画时长由配音决定，所以**画面节奏自动跟着变**，不需要单独调画面。改完重跑 `./voice/run_voice.sh` 和后续步骤；缓存键里含语速，旧音频不会混进来。临时覆盖：`VOICE_SPEED=1.0 ./voice/run_voice.sh`。
- `final_speed: 1.0`：成片整体再变速（ffmpeg，画面 + 声音一起，音高不变），≠ 1 时另外导出 `<短名>_讲解_<x>x.mp4` 和对应 `.srt`。也可以 `tools/compose.py --final-speed 1.5`。
- 换声音：`./voice/set_voice.sh <录音文件> "<逐字文本>"`（自动转 24 kHz 单声道）；恢复默认：`./voice/set_voice.sh --default`。缓存键含音色哈希，换了会自动全部重合成。

## 必读

1. `references/方案模板.md`（v5）：完整规范。每个工程复制成 `video/方案.md`，填好「每篇改」小节。论文讲解的章节结构、文献信息查证要求都在这里。
2. `references/制作流程.md`：逐步命令、讲稿格式、场景 API、检查方法、最终汇报格式、踩坑记录。
3. `references/examples/13-ACMPC/`：旧版（v4 章节）的完整成品，场景代码写法照着改，章节结构以 v5 为准。

## 硬性规则（用户明确要求过）

- **开工前先问**（见上表），不要一说开始就闷头做完。
- **不限时长**：不设目标时长、不按分钟分配章节、不为凑时长删减或注水，内容讲透为止。
- **画面上不放说明性小字**：不加出处角标，不加“我们的观点”标签，不写“示意仿真（非论文数据）”“原文摘要·SI·表”“原文 § II 第 3–5 段”这类文字。出处只记在 `storyboard.md` 里（镜头标题行），供核对用；`self.src()` / `self.opinion()` 只记事件、不画东西。
- **文献基本信息必须查证**：引用次数、作者、单位、QS 排名等都要上网核实，并在 `方案.md` 记下来源和查询日期；查不到就说查不到，不编。
- **不用 ASR 回读验证配音。** 每句固定种子合成一次；只对时长异常的句子换种子重合成。
- **官方视频下载不了时，把链接给用户，让用户自己下载。** 写进 `assets/videos/DOWNLOAD.md`，开工回复和最终汇报都列出来。不用浏览器 cookie，不找第三方镜像站。等视频期间先用原图 + 动画把全片做完。
- 论文讲解的素材只来自 MinerU 解析结果和官方视频（文献基本信息除外，那部分要查网）；topic 讲解的事实要有可靠出处（教材、原始论文、官方文档）。

## 流程速览

```bash
S=/home/cyun/Project/claude_project/w4/.claude/skills/paper-explainer-video
$S/scripts/new_project.sh <工程目录> <短名> "<标题>" paper|topic   # 搭骨架；章节写进 video/video.yaml
cd <工程目录>/video
# 0 问清素材 / 声音 / 语速 → 按需改 video.yaml、运行 voice/set_voice.sh
# 1 读原文（或资料）→ 查证文献信息 → 整理 assets/figures → 找官方视频
# 2 写 方案.md、storyboard.md；追加 lexicon.yaml、polyphones.yaml
./voice/run_voice.sh                                   # 配音（自带时长异常检测）
~/.venvs/manim/bin/python voice/make_polycheck.py      # 多音字抽查音频
# 3 写 scenes/<module>.py（类名、文件名与 video.yaml 一致）→ build/render.sh ql → build/qa_sheets.py → build/render.sh qh
~/.venvs/manim/bin/python audio/mix.py --fps 60 && ~/.venvs/manim/bin/python tools/subtitles.py --fps 60 \
  && ~/.venvs/manim/bin/python tools/compose.py --fps 60 --q qh
```

`assets/template/` 是通用流水线：`video.yaml`（章节、语速、音色）、`common/`（基类、样式、小部件、`project.py` 配置读取）、`voice/`（规范化、合成、后处理、检测、换音色）、`audio/`、`tools/`、`build/`。章节预设在 `assets/presets/{paper,topic}.yaml`。改进了通用代码要同步回模板。
