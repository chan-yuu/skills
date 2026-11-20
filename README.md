# Skills Collection

个人日常与工作中常用的 AI Agent Skills 集合，支持 Antigravity、Claude Code、Cursor、Codex 等主流智能体助手。

---

## 包含的 Skill 列表

| Skill 名称 | 路径 | 核心功能简介 |
| :--- | :--- | :--- |
| `la-resident-dialogues` | `skills/la-resident-dialogues` | 洛杉矶及美国共通生活规章、账单拆解、LADWP/SCE电费、LADOT路牌与租房维修的多轮对话脚本生成 |
| `company-tech-doc` | `skills/company-tech-doc` | 面向公司技术介绍的项目 README 与架构设计文档编写（先原理架构、后部署使用） |
| `paper-mineru-extract-en` | `skills/paper-mineru-extract-en` | 基于 MinerU API 的学术论文精准解析与公式/图表对齐校验，提取纯净英文原文 Markdown |
| `paper-prereading` | `skills/paper-prereading` | 学术论文（RL/ML为主）读前扫盲文档生成，讲透所有数学符号、公式含义、核心概念与图表 |
| `paper-talk-deck` | `skills/paper-talk-deck` | 论文汇报 PPT（v3版式 .pptx）与逐页对应讲稿（.docx）自动化生成及构建工具链 |
| `experiment-report-deck` | `skills/experiment-report-deck` | 实验记录、结果与录像重组为汇报 PPT（模板版 .pptx）与逐页讲稿（.docx），支持素材剪辑与构建脚本 |
| `progressive-dev-docs` | `skills/progressive-dev-docs` | 渐进式开发文档方法论：逐层展开设计树（系统→模块→接口→脚手架），数据流与接口契约驱动 |

---

## 快速使用方式

### 1. 作为项目 Workspace 技能使用
将需要的 Skill 目录复制或软链接至目标工程的 `.agents/skills/` 或 `skills/` 下：

```bash
# 示例：引入 experiment-report-deck 到当前项目
mkdir -p /path/to/your/project/.agents/skills
cp -r skills/experiment-report-deck /path/to/your/project/.agents/skills/
```

### 2. 作为全局技能使用（Antigravity）
软链接至 Antigravity 全局技能目录（`~/.gemini/config/skills/`）：

```bash
mkdir -p ~/.gemini/config/skills
# 示例：全局挂载 experiment-report-deck
ln -s "$(pwd)/skills/experiment-report-deck" ~/.gemini/config/skills/experiment-report-deck
```

---

## 目录结构说明

```text
skills/
├── README.md
├── .gitignore
└── skills/
    ├── company-tech-doc/         # 公司技术文档撰写规范与模板
    ├── experiment-report-deck/   # 实验结果汇报 PPT 与配套讲稿生成
    ├── la-resident-dialogues/    # 洛杉矶日常多轮对话生成
    ├── paper-mineru-extract-en/  # MinerU 论文全文精准提取与校验
    ├── paper-prereading/         # 论文读前符号扫盲与概念铺垫
    ├── paper-talk-deck/          # 论文组会汇报 PPT 与配套讲稿生成
    └── progressive-dev-docs/     # 渐进式开发文档与接口脚手架方法论
```

---

## License

MIT License
