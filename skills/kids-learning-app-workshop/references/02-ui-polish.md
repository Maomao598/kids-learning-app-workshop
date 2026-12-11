# 02 · UI 精修规范（居中 / 高亮 / 去杂）

用户对手感要求高：按钮要水平垂直居中、选中要高亮、悬停要提示、不要隐藏字符和图片。以下是实战验证过的规则。

## 一、按钮文字真居中

### 根因判断

按钮文字"偏右"或"不居中"，先查是不是**图标占位**：

- 带图标的按钮，flex 居中的是"图标 + 文字"整组，文字会被挤偏（实测偏右约 10px）
- 调 padding / 字号 / 字重都治标不治本

### 解法 A：PrimeVue 按钮（全局一处生效）

用 `:has()` 精确区分"带文字的按钮"与"纯图标按钮"（翻页箭头/返回/播放等）：

```css
/* 带 label 的按钮隐藏图标，纯图标按钮不动 */
.p-button:has(.p-button-label) .p-button-icon { display: none !important; }

/* label 强制真居中 */
.p-button,
.p-button-label {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  text-align: center !important;
}
```

`:has()` 在 Electron 44 / Chromium 内核可用。

### 解法 B：原生 `<button>`

全局规则覆盖不到原生 button，需单独删掉 `<i class="pi pi-xxx">` 标签，只留 `<span>`，button 本身设 `justify-content:center` + 左右对称 padding。

> 经验：去图标居中要区分两类——PrimeVue Button 用 `:has()`，原生 button 需单独删 `<i>`。

## 二、下拉框（Select / MultiSelect）居中 + 去箭头

PrimeVue 4.x DOM 结构：

- Select：`.p-select > .p-select-label`(文字) + `.p-select-dropdown > svg`(箭头)
- MultiSelect：`.p-multiselect > .p-multiselect-label-container > .p-multiselect-label` + `.p-multiselect-dropdown`

```css
.p-select, .p-multiselect { padding: 0 !important; }
.p-select-label, .p-multiselect-label {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  text-align: center !important;
  width: 100% !important;
}
.p-multiselect-label-container {
  height: 100%; min-height: 38px;
  display: flex !important; align-items: center !important;
}
/* 隐藏箭头/清除/loading 图标 */
.p-select-dropdown, .p-multiselect-dropdown,
.p-select-clear-icon, .p-multiselect-clear-icon { display: none !important; }
```

MultiSelect 的 label-container 若不设 flex，垂直方向会差约 11px。

## 三、选中态高亮（全应用统一）

### 先查真实 DOM class（比读源码准）

- PrimeVue SelectButton 选中态是 `.p-togglebutton.p-togglebutton-checked`（**不是** `.p-highlight`）
- 下拉选中项 `.p-select-option.p-select-option-selected`；多选 `.p-multiselect-option.p-multiselect-option-selected`
- Tabs 选中 `.p-tab.p-tab-active`
- 自定义：答题 `.option.selected`、识字 `.char-cell.active`、单词 `.word-chip.active`、目标预设 `.preset.active`

### 选中样式

```css
.p-togglebutton.p-togglebutton-checked,
.p-togglebutton.p-highlight,
.p-select-option.p-select-option-selected,
.p-multiselect-option.p-multiselect-option-selected,
.p-tab.p-tab-active,
.option.selected:not(.correct):not(.wrong),
.char-cell.active, .word-chip.active, .word-row.active, .preset.active {
  background: linear-gradient(180deg, #e0643f 0%, #c64b2b 100%) !important;
  color: #fff !important;
  font-weight: 800 !important;
  border-color: #b8441f !important;
  box-shadow: 0 3px 10px rgba(166,66,38,.3) !important;
  text-shadow: none !important;
}
```

### 关键坑：选中后文字消失

**根因不是对比度**，而是 PrimeVue SelectButton 内部 `.p-togglebutton-content` span 自带 `background: rgb(255,255,255)` 白底，盖住了按钮渐变，白字写在白底上=隐形。必须加：

```css
.p-togglebutton.p-togglebutton-checked .p-togglebutton-content,
.p-togglebutton.p-highlight .p-togglebutton-content {
  background: transparent !important;
}
```

### 避坑：不要误伤判题状态

答题选项选中后用 `.correct`(绿) / `.wrong`(红) 标记结果，全局 `!important` 会覆盖它们。用 `:not(.correct):not(.wrong)` 排除。

## 四、悬停提示

鼠标移到选项上给淡色高亮，覆盖 togglebutton / select-option / multiselect-option / tab / option 等：

```css
.p-togglebutton:hover, .p-select-option:hover,
.p-multiselect-option:hover, .p-tab:hover, .option:hover {
  background: color-mix(#ff8a6b 22%, transparent) !important;
  box-shadow: inset 0 0 0 1.5px #ff8a6b !important;
  color: #4a352c !important;
}
```

## 五、配色与按钮质感

暖奶油 + 珊瑚色主题示例：

- 实心按钮：珊瑚渐变 + 投影 + inset 高光，白字 16px/800 + 轻文字阴影
- 描边按钮：淡珊瑚底 `color-mix(--accent-soft)` + 珊瑚 1.5px 边框 + 深墨加粗字
- 禁用态：比正常态更深的底色 + 珊瑚边框 + 深墨字，避免"白底淡字看不清"
- 按钮尺寸：`min-height:46px; font-size:16px; padding:10px 24px; border-radius:22px`（14px 太小，用户看不出变化）

注意 `size="small"` 会被 PrimeVue 压小，需额外 `.p-button.p-button-sm` 覆盖。

## 六、验证方法（务必真机查，别猜）

用 CDP 连接打包后的程序，查计算样式确认：

- 文字 `offset=0`（完全居中）、`display=flex/align=center/justify=center`
- 图标 `display=none`、选中态 `background=gradient`、`color=rgb(255,255,255)`
- 截图前后对比确认肉眼可见

**截图缓存坑**：hash 切换后截图常返回旧帧；需 reload + 微调视口尺寸触发重绘，再用 `fromSurface:true` 截图。

> 流程建议：先在运行时用 CDP 注入测试 CSS，确认选择器命中 + 效果对了，再写进源码——避免打包后才发现没生效。
