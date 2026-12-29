"""手机适配结构性验证"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
cmd = (ROOT / "start.cmd").read_text(encoding="utf-8")

PASS = 0
FAIL = 0

def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✓ {name}")
    else:
        FAIL += 1
        print(f"  ✗ {name} {detail}")

print("=== 手机适配结构性验证 ===\n")

print("[1] viewport meta")
check("含maximum-scale=1.0", "maximum-scale=1.0" in html)
check("含user-scalable=no", "user-scalable=no" in html)
check("含viewport-fit=cover", "viewport-fit=cover" in html)

print("\n[2] 防横向滚动")
check("html,body overflow-x:hidden", "overflow-x: hidden" in html)

print("\n[3] 拍照/相册上传")
check("有btnCamera按钮", 'id="btnCamera"' in html)
check("有btnAlbum按钮", 'id="btnAlbum"' in html)
check("有fileCamera隐藏input", 'id="fileCamera"' in html)
check("fileCamera有capture=environment", 'capture="environment"' in html)
check("有fileAlbum隐藏input", 'id="fileAlbum"' in html)
check("有uploadFile函数", "async function uploadFile" in html)
check("手机端mobile-upload显示", ".mobile-upload { display: flex" in html)
check("桌面端mobile-upload隐藏", ".mobile-upload { display: none" in html)
check("桌面端upload-row在手机端隐藏", ".upload-row { display: none" in html)

print("\n[4] 触摸友好")
check("button min-height:44px", "min-height: 44px" in html)
check("mobile-upload button min-height:48px", "min-height: 48px" in html)
check("textarea font-size:16px(防iOS缩放)", "font-size: 16px" in html)

print("\n[5] sticky输入栏")
check("input-row position:sticky", "position: sticky" in html)
check("input-row bottom:0", "bottom: 0" in html)
check("input-row有z-index", "z-index: 10" in html)

print("\n[6] 来源卡片手机端")
check("手机端flex-direction:column", "flex-direction: column" in html)
check("src-cards默认隐藏", ".sources-wrap .src-cards { display: none" in html)
check("expanded时显示", ".sources-wrap.expanded .src-cards { display: block" in html)
check("src-toggle手机端显示", ".src-toggle { display: inline" in html)
check("src-card有data-num属性", 'data-num="' in html)
check("有scrollToSource函数", "function scrollToSource" in html)
check("cite-ref有onclick", 'onclick="scrollToSource($1)"' in html)
check("scrollToSource自动展开折叠", 'classList.add(\'expanded\')' in html)

print("\n[7] 局域网访问说明")
check("有lan-guide details", 'class="card lan-guide"' in html)
check("含ipconfig提示", "ipconfig" in html)
check("含0.0.0.0:8765说明", "0.0.0.0:8765" in html)

print("\n[8] start.cmd 局域网绑定")
check("绑定0.0.0.0", "0.0.0.0" in cmd)
check("端口8765", "8765" in cmd)
check("含Phone access提示", "Phone access" in cmd)

print("\n[9] 业务逻辑保留")
check("有/api/session调用", "/api/session" in html)
check("有/api/chat调用", "/api/chat" in html)
check("有/api/export调用", "/api/export" in html)
check("有/api/feedback调用", "/api/feedback" in html)
check("有renderClassify", "function renderClassify" in html)
check("有renderSources", "function renderSources" in html)
check("有renderSourceCard", "function renderSourceCard" in html)
check("有md2html", "function md2html" in html)
check("有addMsg", "function addMsg" in html)

print("\n[10] 上传进度提示")
check("含上传中提示", "正在上传图片并识别" in html)

print(f"\n=== 结果：{PASS} 通过，{FAIL} 失败 ===")
import sys
sys.exit(0 if FAIL == 0 else 1)