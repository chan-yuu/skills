# company-tech-doc 使用指南

## 简介

company-tech-doc 用于撰写面向公司介绍的技术项目文档，采用「先讲解原理与架构、后部署与使用」的八章节结构。

## 目录结构

```
company-tech-doc/
├── SKILL.md                      # 主技能文档
├── README.md                     # 本文件
└── references/                   # 参考文件
    ├── section-template.md       # 八大章节逐章模板
    └── example-fast-ws.md        # fast_ws 完整范例
```

## 使用方法

1. 通读 `references/example-fast-ws.md`，把握整体风格
2. 阅读 `SKILL.md` 了解工作流程
3. 按 `references/section-template.md` 逐章撰写

## 快速检查

- [ ] 章节为固定八大章节，顺序正确
- [ ] 应用场景并入项目概述，未单独成章
- [ ] 原理章节使用分层编号
- [ ] 数据流覆盖全部数据源
- [ ] 仓库结构面向功能包，接口契约面向驱动/算法
- [ ] 部署使用放最后
- [ ] 无口语化表达与模糊词汇
