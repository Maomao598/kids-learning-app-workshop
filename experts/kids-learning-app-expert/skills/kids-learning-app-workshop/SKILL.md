---
name: kids-learning-app-workshop
description: 从零构建、精修、打包并推广一款面向小学生的本地离线学习桌面软件（题库/练习/错题本/组卷/闯关/统计）的完整工作流与踩坑经验。当用户要做学习类桌面软件、Electron+Vue+SQLite 项目、UI 按钮居中/选中高亮优化、native 模块打包、生成软件推广视频（配音+字幕+镜头运动）、或把软件打包分发给家长时使用。
agent_created: true
---

# 儿童学习软件工坊 (Kids Learning App Workshop)

## Overview

本技能沉淀了一套经过实战验证的完整流程：如何从零搭建一款面向小学生家长的**本地离线学习桌面软件**（涵盖题库、自动出题、错题本、线下组卷打印、闯关游戏、学习统计），如何把 UI 精修到"按钮居中、选中高亮、无隐藏字符"的成品级质感，如何用 ffmpeg 做出有连续感、带跳动字幕的软件推广视频，以及如何绕开 Electron native 模块的重重深坑把软件打包分发给非技术用户。

这套流程的核心价值观来自真实项目复盘：**以已验证的成品为唯一基准、生成树/数据结构骨架优先、不要让用户自己找问题、改完必须真机验证**。

## When to Use

在以下任一场景触发本技能：

- 开发或重构学习类桌面软件（题库、练习、考试、错题本、组卷、闯关、统计、账号隔离）
- Electron + Vue3 + TypeScript + Pinia + SQLite + PrimeVue 项目的技术选型与踩坑排查
- UI 精修：按钮水平垂直居中、选中态高亮、悬停提示、去掉多余图标字符、下拉框居中
- Electron 打包：native 模块（better-sqlite3 等）ABI 不匹配、ASAR unpack、extraResources
- 制作软件推广视频：TTS 配音、逐句字幕对齐、镜头推近/平移、交叉溶解、模拟鼠标点击录屏感
- 把软件打包成家长可直接安装的压缩包并附使用说明

## 核心工作流决策树

根据用户意图选择对应模块，模块之间可串联（通常是 1 → 2 → 3 → 4）：

| 用户想做的事 | 阅读 |
|---|---|
| 从零搭建学习软件 / 设计题库与生成器架构 | `references/01-project-architecture.md` |
| UI 不居中、选中没高亮、有隐藏图标字符 | `references/02-ui-polish.md` |
| Electron 打包失败、native 模块报错、发版给家长 | `references/03-packaging.md` |
| 做推广视频、配音字幕、要"连续感不要 PPT" | `references/04-promo-video.md` |
| 任何环节涉及验证 | `references/05-verification.md` |

> 详细内容全部放在 references/ 按需加载，SKILL.md 只做路由。开始具体工作前先读对应 reference。

## 五条铁律（贯穿所有环节）

1. **以成品为唯一基准**：拿到参考软件/视频/截图后，逐页逐帧对照，不要凭想象发挥。所有 UI 细节以用户截图为准。
2. **骨架优先**：数据结构与生成树（题库分类、题型、难度、知识点层级）先设计清楚再写界面。骨架错了后面全要返工。
3. **改动要肉眼可见**：用户说"没变化"时，先确认是否真的没更新（查哈希/旧副本）；若确已更新，说明改动幅度不够，要做明显变化而非微调字号字重。
4. **不把问题丢给用户**：做完自己先跑通、先自检、先截图验证，别让用户当测试员去发现问题。
5. **改完必验证**：每个 UI/打包改动都要真机验证——CDP 查计算样式、抽帧看视频、纯净环境启动软件，不能只凭代码推断。

## 可复用脚本

- `scripts/build_promo_video.py`：推广视频合成器（镜头运动 + 交叉溶解 + 逐句字幕 + 配音 + 可选模拟鼠标）。参数化配置，见文件头部说明与 `references/04-promo-video.md`。
- `scripts/make_parent_package.py`：把安装包 + 使用说明打成可分发的家长压缩包。

## 关键踩坑速查（详见 references）

- **Python 逐帧 rawvideo 通过 stdin 管道喂 ffmpeg 会死锁** → 改用 ffmpeg 原生滤镜，PIL 只预渲染静态层。
- **xfade 交叉溶解会消耗时长** → 每段 clip 长度 = 配音时长 + 溶解时长（最后一段不加），否则字幕提前/结尾被截。
- **better-sqlite3 不要重编译** → 已有匹配 ABI 的 `.node` 时设 `npmRebuild: false`，用 extraResources 外挂 native 模块。
- **PrimeVue 选中态文字消失** → 内部 `.p-togglebutton-content` 常有白底盖住渐变，需 `background: transparent !important`。
- **按钮文字不居中** → 若带图标，根因是图标占位；用 `:has(.p-button-label)` 隐藏带文字按钮的图标，或删原生 `<i>` 标签。
- **环境变量污染** → WorkBuddy 等 Electron 主机会注入 `ELECTRON_RUN_AS_NODE`/`NODE_OPTIONS`，启动/打包 Electron 程序前用 `env -u` 清除。
- **覆盖已安装的 Electron 程序前必须关进程** → 否则 exe/asar 被占用复制失败。

## Resources

### scripts/
可直接执行的合成/打包脚本，参数化后适配不同项目。

### references/
五份详细工作流文档，按上表路由按需加载；包含完整命令、配置片段、DOM class 实查结果和像素级验证方法。
