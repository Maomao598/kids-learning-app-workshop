# 学习软件工坊 · Agent 专家 + Skill 技能包

一套从真实项目沉淀出来的 WorkBuddy 扩展：把「从零搭建小学生离线学习桌面软件，到 UI 精修、打包分发、推广视频制作」的完整流程与踩坑经验，做成可直接复用的 **Agent 专家包** 和 **Skill 技能包**。

> 全部内容已脱敏：不含任何本机路径、真实题库数据、孩子账号或声音样本，只保留可复用的方法论、配置模板与踩坑结论。

## 包含什么

| 产物 | 说明 |
|---|---|
| **Agent 专家包**（`kids-learning-app-expert`） | 一个名为「学习软件工坊」的对话专家，预加载下面的 Skill。用户找它就能专门做学习软件开发、UI 精修、打包、推广视频。分类：技术工程 |
| **Skill 技能包**（`kids-learning-app-workshop`） | 一套方法论手册 + 可复用脚本。按任务路由到 5 份详细文档，覆盖架构、UI、打包、视频、验证全流程 |

### Skill 的 5 份手册

1. `01-project-architecture.md` — 技术栈、六大功能域、题库生成树骨架、动态 require 的坑
2. `02-ui-polish.md` — 按钮真居中、下拉去箭头、选中高亮、白底遮罩导致白字隐形的根因、悬停提示
3. `03-packaging.md` — better-sqlite3 ABI 大坑、npmRebuild:false、extraResources、家长安装包制作
4. `04-promo-video.md` — ffmpeg 原生滤镜、xfade 时长对齐、ASS 跳动字幕、模拟鼠标、避免 PIL 管道死锁
5. `05-verification.md` — CDP 计算样式验证、抽帧检查、脱敏清单、交付前自检

### 可复用脚本

- `build_promo_video.py` — 推广视频合成器（镜头运动 + 交叉溶解 + 跳动字幕 + 配音 + 可选鼠标动画）
- `make_parent_package.py` — 把安装包 + 使用说明打成可分发的家长压缩包

## 安装使用

### 方式一：直接用发行包（推荐）

1. 到 [Releases](../../releases) 下载 `kids-learning-app-expert.zip` 和 `kids-learning-app-workshop.zip`。
2. **Skill**：解压 `kids-learning-app-workshop.zip`，把 `kids-learning-app-workshop/` 整个文件夹放到：
   - 用户级：`~/.workbuddy/skills/`（所有项目可用）
   - 或项目级：`<项目>/.workbuddy/skills/`（团队共享）
3. **Agent 专家**：解压 `kids-learning-app-expert.zip`，把 `kids-learning-app-expert/` 整个文件夹放到 `~/.workbuddy/plugins/marketplaces/my-experts/plugins/`，然后在 WorkBuddy 左侧「专家 → 我的专家」中启用。

> 两个包里的 Skill 内容相同：专家包内置了一份 Skill 副本以便预加载，单独装 Skill 则供其他专家/对话复用。二者可同时安装，互不冲突。

### 方式二：直接查看源码

`skills/` 和 `experts/` 目录下是解压后的可读源文件，可直接阅读或按需修改。

## 适用场景

- 做学习类桌面软件（题库 / 练习 / 考试 / 错题本 / 组卷 / 闯关 / 统计）
- Electron + Vue3 + TypeScript + Pinia + SQLite + PrimeVue 项目的踩坑排查
- UI 精修：按钮居中、选中高亮、悬停提示、去多余图标字符
- Electron 打包：native 模块 ABI、ASAR unpack、发版给非技术用户
- 制作软件推广视频：配音、逐句字幕、镜头运动、模拟鼠标的"连续感"

## 核心理念

1. **以成品为唯一基准** —— 逐页逐帧对照参考，不凭想象发挥
2. **骨架优先** —— 数据结构与生成树先设计对，再写界面
3. **改动要肉眼可见** —— 用户说"没变化"时先确认是否真没更新，再做明显变化
4. **不把问题丢给用户** —— 做完自己先跑通、先自检、先验证
5. **改完必验证** —— CDP 查样式、抽帧看视频、纯净机启动，不凭代码推断

## 许可

MIT License，详见 [LICENSE](LICENSE)。欢迎 Fork、改进、提 PR。
