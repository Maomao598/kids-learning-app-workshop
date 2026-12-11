# 05 · 验证方法论（不把问题丢给用户）

用户明确要求："做完自己先跑通、先自检，不要让我检索出来"。本技能所有环节交付前都要按此执行。

## 一、UI 验证（CDP 计算样式 + 截图）

启动打包后的程序并开调试端口：

```bash
env -u ELECTRON_RUN_AS_NODE -u NODE_OPTIONS \
  "路径/应用.exe" --remote-debugging-port=9222
```

通过 CDP（`Runtime.evaluate`）查关键计算样式：

- 居中：元素与文字中心 offset 是否 ≈ 0，`display/align-items/justify-content` 是否为 center
- 图标：`display` 是否为 none
- 高亮：选中态 `background` 是否为渐变、`color` 是否为白
- 下拉：`-dropdown` 箭头 `display` 是否为 none

登录态：应用若有 PIN 门，可通过设置本地存储恢复测试账号（如 `localStorage.setItem('study.currentUserId','1')`），**不要绕过或打探用户真实 PIN**。

### 截图缓存坑

hash 切换后 `Page.captureScreenshot` 常返回旧帧。解法：

1. reload 让登录态/路由生效
2. 用 `Emulation.setDeviceMetricsOverride` 微调尺寸触发重绘
3. `Page.captureScreenshot` 用 `fromSurface: true`
4. 像素采样坐标用截图的实际 scale，别直接用 DOM rect

## 二、"用户说没更新"的排查顺序

1. **先确认是否真的没更新**：查 app.asar 哈希、找旧副本/旧进程、确认覆盖是否成功
2. 若确已更新：说明改动幅度不够（用户看不出），要做**肉眼明显**的变化，而非微调字号字重
3. 钢琴：改动前后各截一张图做对比图，让用户直观看到变化

## 三、视频验证

- `ffmpeg -v error -i out.mp4 -f null -` 完整解码，无输出即无损坏
- 多时间点抽帧（开头/中段/结尾/过渡处）逐张看：字幕完整、画面完整、高亮/跳动/鼠标效果、过渡自然
- 时长对齐：视频总时长与配音总时长差值 < 0.1 秒
- 文案核对：念到什么功能，画面就是对应页面

## 四、打包验证

- zip `testzip()` 完整性校验
- 纯净环境启动：确认 4 个左右 Electron 进程稳定、无模块/数据库报错弹窗
- 关键文件核对：native `.node`、题库 `.db`、语音资源是否都在包内
- 安装包自包含确认：检查 electron-builder.yml 的 extraResources 是否含题库、native、asr、audio

## 五、交付前自检清单

- [ ] 所有改动都真机验证过（不是只凭代码推断）
- [ ] UI 改动有可见的变化证据（截图对比）
- [ ] 视频逐帧检查过字幕、画面、过渡、对齐
- [ ] 包完整性校验通过、纯净机可启动
- [ ] 个人化信息已清除（路径、账号、题库、PIN、真实姓名）
- [ ] 给用户的说明写清了常见坑（如"未知发布者"提示）

## 六、通用化脱敏（分享给别人前必做）

把项目经验沉淀成可分享的技能/专家时，必须：

- 去掉所有本机绝对路径（`D:\...`、`C:\Users\...`）→ 改用占位符或相对路径
- 去掉真实题库数据、孩子账号、孩子姓名、声音样本
- 保留方法论、配置片段、DOM class 实查结果、踩坑结论——这些才是可复用的价值
- 参数保留为示例值并注明"按实际替换"
