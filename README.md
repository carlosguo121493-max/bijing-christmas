<div align="center">

# 必经的圣诞 · Noël

**一棵可以“捏”出形态的 3D 粒子圣诞树**

全屏粒子圣诞树 · 签名贺卡 · 树下开礼盒 · 今日小确幸觉察卡 · 本地手势识别

[✦ 在线体验](https://a703a6ef9cc2a00e5.app.workbuddy.host/?sharecode=KZNAAECDNS)

<img src="docs/preview-desktop.jpg" alt="桌面端预览" width="860">

<img src="docs/preview-mobile.jpg" alt="手机端预览" width="260">

</div>

---

## 这是什么

这是一个单页互动圣诞站点：夜空下，三千多颗粒子聚成圣诞树（密度可在 900–5000 之间调节），点击、拖拽、或者直接对着摄像头比个手势，树就会变成星云、爱心和祝福字。

你可以在树旁写下一张签名贺卡、点开树下的金色礼盒，或者点亮夜空里的小金星，抽一条「今日小确幸」觉察练习。音乐、雪、烟花和所有动画都在浏览器里实时生成，没有框架、没有构建步骤，前后端加起来只有一个 HTML 和一个 Python 文件。

## 亮点

- **全屏 3D 粒子圣诞树**：Canvas 2D + 伪 3D 投影，粒子在「圣诞树 / 念头（星云）/ 爱心 / 祝福字」四种形态间平滑聚合；爱心形态由「必经之路」点阵粒子拼成。
- **手势控制**：本地运行 MediaPipe Gesture Recognizer，摄像头画面不出浏览器；连续 3 帧稳定识别才触发，避免抬手误触。
- **签名贺卡**：写下留言、选笔迹与贴纸、点赞；留言保存在服务端，可导出为 PNG 贺卡（窄屏自动缩放排版，不裁切）。
- **树下礼盒**：每只盒子独立开箱，每次都有不同的话术；同学的新留言会自动装入礼盒，没有留言时从《觉察之道》金句池补齐。
- **夜空金星 · 今日小确幸**：点击夜空中小金星会弹出一条觉察练习（橘子觉察、静坐三分钟、一杯水的觉察等 12 条），点亮进度保存在本地。
- **圣诞配乐**：Web Audio 实时合成 Jingle Bells（默认曲目）、We Wish You a Merry Christmas、静谧雪夜·钟琴，也支持上传本地音频。
- **细节**：飘雪、月晕、烟花、蜡封、烫金标题；桌面和手机两套版式；键盘快捷键。

## 手势玩法

打开「开启手势」后，对着镜头：

| 手势 | 效果 |
| --- | --- |
| ✊ 握拳 | 聚成圣诞树 |
| 🖐 张开手掌 | 散作星云（念头） |
| ✌️ 剪刀手 | 绽放祝福字 + 烟花 |
| 👍 竖拇指 | 切换圣诞色调 |
| ☝️ 食指 | 旋转圣诞树 |
| 🤙 只伸小指 | 跳出「今日小确幸」觉察卡 |
| 🙌 双手同时 | 换色 + 双烟花 |

> 小指没有收录在 MediaPipe 的预置手势类里，这里是用 21 个手部关键点做几何判定：食指、中指、无名指卷起，小指伸直即触发；弹窗打开后不会重复触发，放下手再比才会换下一颗星。

键盘也能玩：`1–4` 切换形态，`C` 换配色，`M` 开关音乐，`W` 放烟花，`空格` 暂停飘雪，`H` 隐藏界面，`F` 全屏，`Esc` 关闭弹窗。

## 快速开始

需要 Python 3.9+ 和支持 ES Modules 的现代浏览器。

```bash
git clone https://github.com/carlosguo121493-max/bijing-christmas.git
cd bijing-christmas

python3 -m pip install flask
python3 server.py
# 打开 http://localhost:8000
```

- 换端口：`PORT=8080 python3 server.py`
- **手势识别需要通过 `localhost` 或 HTTPS 访问**（浏览器只在安全上下文里开放摄像头）。
- 手势模型（约 16MB）已经放在 `vendor/mediapipe/`，首次开启摄像头直接从本地加载，不依赖外网。
- 无摄像头 / 无 WebGL 时会自动退回鼠标模式或 CPU 推理。

## 目录结构

```text
.
├── index.html                  # 全部前端：样式 + 粒子系统 + 交互 + 手势
├── server.py                   # Flask 单文件服务：静态资源 + 留言 / 礼盒 API
├── vendor/mediapipe/           # 本地化的 MediaPipe Tasks Vision 与手势模型
│   ├── vision_bundle.mjs
│   ├── wasm/
│   ├── gesture_recognizer.task
│   └── NOTICE.md · LICENSE-APACHE-2.0.txt
├── docs/                       # README 预览图
├── data/                       # 运行时生成，已被 .gitignore 忽略
│   ├── messages.json           # 贺卡留言
│   └── gifts.json              # 礼盒抽取状态
├── LICENSE                     # MIT（代码）
└── README.md
```

## 数据与隐私

- 摄像头画面只在浏览器本地推理，不会上传；页面没有接入统计或第三方追踪脚本，唯一的外部请求是 Google Fonts。
- 留言与礼盒状态保存在服务端 `data/*.json`，首次运行会自动创建；删掉整个 `data/` 就能重置现场。
- 仓库里不包含任何真实留言或领取记录。

## 想改成自己的

| 想改什么 | 改哪里 |
| --- | --- |
| 配色方案（经典红金 / 松林鎏金 / 冰蓝银白 / 烛光暖玫瑰） | `index.html` 的 `PALETTES` |
| 形态名称与参数 | `index.html` 的 `SHAPES`、`assignTargets()` |
| 音乐旋律与速度 | `index.html` 的 `TRACKS`（`[MIDI 音高, 拍数]`） |
| 今日小确幸 12 条练习 | `index.html` 的 `BLISS` |
| 礼盒金句池 | `server.py` 的 `QUOTES` |
| 开场种子留言 | `server.py` 的 `DEFAULT` |
| 粒子数量 | 底部密度滑块，或 `index.html` 中 `state.density` |

## 第三方与许可

- 代码以 [MIT License](LICENSE) 开源，欢迎学习、修改、二次创作。
- 手势识别使用 [Google MediaPipe](https://github.com/google-ai-edge/mediapipe) 的 Tasks Vision（Apache-2.0），相关文件见 `vendor/mediapipe/`，许可见 [NOTICE.md](vendor/mediapipe/NOTICE.md) 与 [LICENSE-APACHE-2.0.txt](vendor/mediapipe/LICENSE-APACHE-2.0.txt)。
- 字体通过 Google Fonts 在线加载（Cormorant Garamond、Caveat、Ma Shan Zheng、Noto Serif SC），遵循其各自许可。
- **内容声明**：「今日小确幸」中引用/化用了蓝狮子《觉察之道》的公开书摘与读者划线，相关文字版权归原作者及出版方所有，仅作非商业展示；MIT 许可不覆盖这些文案。如果你要公开部署或商用自己的版本，请替换 `BLISS` 与 `QUOTES` 里的内容，或先取得授权。

---

愿你被这一夜的星光温柔照亮。✦
