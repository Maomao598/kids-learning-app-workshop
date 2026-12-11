# 03 · 打包、分发与环境踩坑

Electron 打包是这类项目最容易卡死的环节。以下每一条都是踩坑后的正确解法。

## 一、native 模块（better-sqlite3）—— 核心大坑

### 现象

- `npmRebuild: true` 时强制重编译 better-sqlite3 → node-gyp 找不到 Visual Studio → 失败
- 不打 native 则运行时报 `bindings` 找不到 `.node` → 软件打不开

### 判断

Electron 的 ABI 与 Node ABI 不同。先确认现有 `.node` 的 ABI 是否匹配 Electron 版本：

```bash
# Electron 44.x 的 ABI = 149，用 node-abi 验证现有 .node
node -e "console.log(require('node-abi').getAbi('44.9.0','electron'))"
```

若已有匹配 ABI 的 `better_sqlite3.node`，**根本不需要重编译**。

### 三步解法

1. `electron-builder.yml` 设 `npmRebuild: false`
2. 把 `.node` 放到 `build/native/better_sqlite3.node`，用 extraResources 外挂到 `resources/native`
3. 给 `node_modules/better-sqlite3/lib/database.js` 打补丁：bindings 失败时回退加载外挂的模块

```js
// database.js 补丁逻辑（示意）
let native;
try {
  native = bindings({...});
} catch (e) {
  native = require(path.join(process.resourcesPath, 'native', 'better_sqlite3.node'));
}
```

### electron-builder.yml 参考

```yaml
npmRebuild: false
asarUnpack:
  - "**/node_modules/better-sqlite3/**"
  - "**/node_modules/sherpa-onnx-node/**"
  - "**/node_modules/sherpa-onnx-win-x64/**"
extraResources:
  - from: build/bank.db      # 题库主库
    to: bank.db
  - from: build/native       # native 模块
    to: native
  - from: build/asr          # 语音模型
    to: asr
  - from: build/audio        # 音频素材
    to: audio
win:
  target:
    - nsis
nsis:
  oneClick: false
  allowToChangeInstallationDirectory: true
  shortcutName: 应用名
```

## 二、环境变量污染（关键教训）

WorkBuddy 等 Electron 主机会给子进程注入 `ELECTRON_RUN_AS_NODE=1` 和 `NODE_OPTIONS`，导致：

- 启动任何 Electron 程序直接退出
- ELECTRON_RUN_AS_NODE 模式下 fs 访问 asar 返回 false，验证结果全是假象
- audio:build 之类脚本静默 exit=1

**正确做法**：启动 / 验证 / 打包 Electron 程序一律清除：

```bash
env -u NODE_OPTIONS -u ELECTRON_RUN_AS_NODE <cmd>
```

若 `node_modules/electron/dist` 被清空（报 "Electron uninstall"），从上一版 `win-unpacked` 恢复运行时文件，并补 `dist/path.txt`（内容为 `electron.exe`）。

## 三、打包输出目录

- electron-builder 会清理/移动 `dist` 和源码里的 `.node`
- 重复打包前把旧 `dist` 用 `mv` 改名移走（不要 `rm`，避免触发批量删除保护）
- 音频构建若静默失败但素材已齐全，可单独跑 `electron-vite build` 后直接调 electron-builder 跳过 audio:build

## 四、安装与覆盖

### NSIS 安装路径

- NSIS 默认可能把程序装到 `应用名/子目录`；用 `nsis.include` + `preInit` 写自定义路径容易弹框卡死，不建议
- 直接用 win-unpacked 的内容复制到目标目录即可

### 覆盖已安装程序

程序运行时 exe/dll/asar 被占用，robocopy 会报 error 32/1224。

```powershell
# 先按路径关闭所有相关进程
Get-Process | Where-Object { $_.Path -like 'D:\path\to\app\*' } | Stop-Process -Force
Start-Sleep -Seconds 3
# 再用 robocopy 或 cp -af 覆盖
```

注意：用 `cp -af src/. dst/`（带 `/.`），不要用 `src/*`（会漏掉部分文件导致启动异常）。

## 五、分发给家长（非技术用户）

### 压缩包内容（小而全）

用**安装包 exe**（约 194MB，自包含题库+native+语音）而不是整个安装目录（600MB+）：

```
家长安装包.zip
├── 应用名 Setup x.y.z.exe
└── 安装说明.txt
```

安装包已通过 extraResources 内置题库、native、语音，纯净机双击即装，无需额外配置。

### 使用说明要点

- 先解压再双击安装
- 系统要求（Win10/11 64 位）
- 快速上手（建账号→选年级学科→出题→错题本→线下组卷打印→闯关）
- 常见问题：**"未知发布者"提示** → 点"更多信息 → 仍要运行"（个人开发无数字签名，不影响使用）
- 数据存本机不上传，隐私有保障

### 完整性校验

```python
import zipfile
with zipfile.ZipFile(p) as z:
    assert z.testzip() is None  # None 表示完整
```

## 六、纯净环境启动验证

打包后必须在干净环境启动，确认无模块/数据库错误（观察进程稳定、无报错弹窗）。用户数据与程序目录分离时，更新程序不会丢数据。
