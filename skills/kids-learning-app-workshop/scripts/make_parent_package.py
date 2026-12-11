# -*- coding: utf-8 -*-
"""
家长安装包打包器：把安装包 exe + 使用说明 打成一个可分发的 zip。

用法：
  python make_parent_package.py <安装包exe> <输出zip> [--note 说明文件]

默认会在没有说明文件时，用内置模板生成一份《安装说明.txt》一起打进包。
打包后自动做 testzip 完整性校验。
"""
import os, sys, argparse, zipfile

DEFAULT_NOTE = """{app} — 安装与使用说明
================================

一、安装步骤
1. 先把压缩包解压到电脑任意文件夹（不要直接在压缩包里双击）。
2. 找到并双击《{setup}》。
3. 按提示点下一步，可自己选择安装位置，建议默认即可。
4. 安装完成，桌面会出现《{app}》图标，双击打开。

二、系统要求
- Windows 10 / Windows 11，64 位系统。
- 全程离线可用，不需要联网，也不需要注册账号。

三、快速上手
1. 首次打开先建一个孩子专属账号，选好年级和学科。
2. 按知识点 / 题型 / 难度出题，想练几道自己定。
3. 做错的题自动进错题本，点开能看解析，懂了标记「已掌握」。
4. 想打印练习：用「线下组卷」，挑题调版式，可单独生成答案页，
   预览后直接打印或导出 PDF。

四、常见问题
- 打开时如果 Windows 提示「未知发布者」，点「更多信息」→「仍要运行」即可。
  这是个人开发的软件，没有购买数字签名，不影响使用。
- 数据都存在本机，不会上传，隐私有保障。
- 如需卸载：控制面板 → 程序和功能 → 找到《{app}》卸载。
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("setup", help="安装包 exe 路径")
    ap.add_argument("output", help="输出 zip 路径")
    ap.add_argument("--note", help="自定义说明文件路径（可选）")
    ap.add_argument("--app", default="我的软件", help="应用名（用于内置说明模板）")
    args = ap.parse_args()

    setup = args.setup; out = args.output
    if not os.path.isfile(setup):
        print("安装包不存在:", setup); sys.exit(1)

    note = args.note
    tmp_note = None
    if note and os.path.isfile(note):
        note_content = open(note, "r", encoding="utf-8").read()
    else:
        note_content = DEFAULT_NOTE.format(
            app=args.app, setup=os.path.basename(setup))
        tmp_note = os.path.join(os.path.dirname(out) or ".", "_安装说明.txt")
        open(tmp_note, "w", encoding="utf-8").write(note_content)
        note = tmp_note

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.write(setup, os.path.basename(setup))
        z.write(note, "安装说明.txt")

    with zipfile.ZipFile(out) as z:
        bad = z.testzip()
        assert bad is None, f"zip 损坏: {bad}"

    print("OK:", out, round(os.path.getsize(out) / 1024 / 1024, 1), "MB")
    if tmp_note and os.path.exists(tmp_note):
        os.remove(tmp_note)

if __name__ == "__main__":
    main()
