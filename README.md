# Skills Collection

个人日常与工作中常用的 AI Agent Skills 集合，支持 Antigravity、Claude Code、Cursor、Codex 等智能体助手。

---

## 包含的 Skill 列表

| Skill 名称 | 路径 | 功能简介 |
| :--- | :--- | :--- |
| `la-resident-dialogues` | `skills/la-resident-dialogues` | 面向洛杉矶居住场景的日常规章、账单核对与多轮生活对话脚本生成，涵盖医疗账单、公用事业电费（LADWP/SCE）、路边停车牌识别、租房维修与押金防护等。 |

---

## 快速使用方式

### 1. 作为项目 Workspace 技能使用
直接将特定 Skill 目录软链接或复制到目标项目的 `.agents/skills/` 或 `skills/` 下：

```bash
mkdir -p /path/to/your/project/.agents/skills
cp -r skills/la-resident-dialogues /path/to/your/project/.agents/skills/
```

### 2. 作为全局全局配置技能使用（Antigravity）
软链接至 Antigravity 全局技能目录：

```bash
mkdir -p ~/.gemini/config/skills
ln -s "$(pwd)/skills/la-resident-dialogues" ~/.gemini/config/skills/la-resident-dialogues
```

---

## 目录结构说明

```text
skills/
├── README.md
├── .gitignore
└── skills/
    └── la-resident-dialogues/
        ├── SKILL.md             # Skill 主定义文件与指令规范
        └── references/          # 参考资料与历史追踪
            ├── history.md       # 历史对话与多轮归档记录
            └── themes.md        # 主题库与适用规则索引
```

---

## License

MIT License
