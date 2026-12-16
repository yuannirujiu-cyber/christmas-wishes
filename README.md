# 星愿圣诞 · Merry Christmas

**作者：愿你如旧(黄躍华)**

[打开圣诞小镇](https://yuannirujiu-cyber.github.io/christmas-wishes/) · [手机预览](preview/mobile.jpg) · [手机扫码](preview/visit.png)

[![雪夜里的金色圣诞树、暖灯木屋和圣诞倒计时](docs/assets/cover.jpg)](https://yuannirujiu-cyber.github.io/christmas-wishes/)

这是一张可以送给朋友的互动圣诞贺卡。打开页面，伴着八音盒的旋律看雪。左右切换「鎏金星夜」「冰雪晴蓝」「玫瑰暮雪」，选好喜欢的颜色再写贺卡。

- **许个心愿**：点击树或按钮，写下心愿，树上会亮起一颗星。再次打开可以查看和删除本机的心愿。
- **写张贺卡**：填写收件人、祝福语和署名，生成一张 1080 × 1620 的 PNG。可以下载图片，或复制链接让朋友直接打开贺卡。
- **拆礼物**：点击礼盒，抽一份冬日祝福。喜欢的话，点「做成贺卡」就能送给别人。
- **圣诞倒计时**：按访问者的当地时间计算。12 月 25 日全天显示节日祝福，26 日自动开始下一轮倒计时。
- **飘雪和音乐**：音乐默认循环播放。如果手机浏览器限制有声自动播放，页面会提示「轻触页面，听圣诞音乐」。点按提示或页面其他区域即可尝试播放。点击右上角的音符可暂停或继续。系统设置为减少动态效果时，默认不飘雪、不闪烁。手机可在树上左右滑动切换主题，电脑支持全屏。

## 本地运行

网站是原生 HTML、CSS、JavaScript 和 Canvas，所有素材都在本地。无需打包、数据库、密钥或第三方 CDN。

```sh
git clone https://github.com/yuannirujiu-cyber/christmas-wishes.git
cd christmas-wishes
python -m http.server 4187 --bind 127.0.0.1 --directory docs
```

打开 `http://127.0.0.1:4187/`。请通过 HTTP 或 HTTPS 访问，不要直接双击 HTML，以免浏览器限制图片导出。复制链接需要安全上下文，浏览器不允许时会显示可手动复制的地址。

## 部署

本仓库从 `main` 的 `/docs` 目录发布 GitHub Pages。Fork 后在 **Settings → Pages → Deploy from a branch** 选择相同分支和目录，也可以将 `docs/` 的内容直接放到静态服务器根目录。部署到其他域名时，请更新 `index.html` 的 `og:image` 和 `app.js` 的离线兜底网址。

## 数据与隐私

没有注册或心愿上传接口。心愿、主题和飘雪设置保存在当前站点的浏览器本地存储中，不在设备间同步。清除网站数据会移除它们。

贺卡的称呼、祝福、署名和主题编码在链接的 `#card=` 片段中。片段不会随普通 HTTP 请求发送给服务器，**但编码并非加密**，拿到完整链接的人都能阅读。不要在贺卡中填写隐私信息。

## 素材与测试

直接运行网站不需要 Python 依赖。要重新绘制场景或合成音乐，可选用 Python 3.12，按以下顺序执行：

```sh
python -m pip install -r art/requirements.txt
python art/tree.py
python art/valley.py
python art/mobile.py
python art/music.py
```

保持本地服务器运行，另开终端执行浏览器测试：

```sh
python -m pip install playwright
python -m playwright install chromium webkit
python tests/smoke.py --browser chromium
python tests/smoke.py --browser webkit
# 如本机已安装 Google Chrome，可额外测试移动端自动播放策略
python tests/mobile_music.py
```

测试包含多种屏幕布局、节日日期边界、主题切换、音乐、飘雪、心愿增删、礼物、贺卡导出和独立会话打开分享链接。

## 许可

- 代码、原创场景美术、图标与音频编排使用 [MIT 许可证](LICENSE)。八音盒旋律取自传统圣诞歌曲 *We Wish You a Merry Christmas*，使用 `art/music.py` 合成，没有使用第三方录音。
- 字体为 [Great Vibes](docs/assets/GreatVibes-OFL.txt) 和 [Noto Serif SC](docs/assets/NotoSerifSC-OFL.txt) 的 WOFF2 子集，分别按 SIL Open Font License 1.1 分发，版权和许可见对应文件。
