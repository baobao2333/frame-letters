# 镜间来信 · Frame Letters

**把创作分歧拍成两个版本，放回同一条时间线上看。**

一艘船开走了。摄影机跟船走，你听到甲板上有人跑。摄影机留在岸上，你才看见一个人赶晚了。两段片子里的脚步声完全相同。

[下载已发布的放映包](https://github.com/baobao2333/frame-letters/releases/latest/download/frame-letters.zip)　·　[读创作手册](docs/playbook.md)　·　[按需试拍](templates/production.md)　·　[给协作者写信](docs/letters.md)　·　[使用审片工具](docs/toolkit.md)

![原创短片《末班》在 8.2 秒的两个机位。同一声船铃，左边是船，右边是迟到的黄伞。](docs/screening.jpg)

## 先花十二秒

解压放映包，打开 `examples/ferry/review.html`。分别播放 A 和 B。写下最后一声铃是谁听见的，再展开导演的取舍。换一个答案，这部短片可能就有了第三种拍法。

如果你直接克隆了源码，在仓库根目录运行 `python letters.py board examples/ferry/cues.csv` 即可生成同一页。

## 一套从两支 MV 长出来的方法

[《Copycat》](https://www.bilibili.com/video/BV1paCCzpEP7/) 留下了一份从听歌、角色、空间连续性到整片放映的 SOP。[《world.execute(me);》](examples/world/README.md) 又带来一种通信方式。Astra 和 Gemini Neon 在同一工作区互写导演报告，允许对方长篇质疑。再拿出试帧、有声片段和完整剪辑，回答哪条意见改变了作品，哪条没有。

保留下来的习惯很简单。**原信不覆盖，回信不限长，争议可以拍出来。** 人和人、人和 AI、两个模型，或者隔了一晚再看初剪的你，都可以参与。拍法、画风、时长、角色分工和工具由这部作品自己长出来。

| 你现在手上有什么 | 可以从这里进入 |
|---|---|
| 一句话、一段采访、一首歌 | [十一节视频创作 SOP](docs/playbook.md) · 从举例里找愿望，从动作里找叙事 |
| 表演、原画、运镜、道具交接或字幕总差一点 | [按问题选试拍方法](templates/production.md) · [逐格检查](docs/toolkit.md#cels) · [复用镜头与片名示例](examples/motion/README.md) |
| 两个互不相让的想法 | [工作区通信方法和三封邀约](docs/letters.md) · 允许对方推翻导演构想 |
| 一条剪得很顺却没打动你的片子 | [《末班》来信](examples/ferry/01-letter.md) → [示范长评](examples/ferry/02-reply.md) → [拍完的回信](examples/ferry/03-return.md) |
| 一个让人认不出来的符号 | [从一颗茄子到半个分号](examples/world/README.md) · 真实改稿与带时间码的八处观察 |
| 一部纪录片、教程、广告、剧情片、舞蹈或影像随笔 | [换个片场试一遍](docs/routes.md) · 也收录了《Copycat》的三处复盘 |
| 需要与别人交接的工程 | [直接复制模板](templates) · [放映和发布记录](templates/release.md) |

## 给自己的片子开一间放映室

想手写就复制模板。要生成页面，使用 Python 3.10 或更新版本，工具仅依赖标准库。要用新版试拍指南，请使用当前源码。已在仓库根目录时只需运行最后一行。

```sh
git clone https://github.com/baobao2333/frame-letters.git
cd frame-letters
python letters.py init "../My Film"
```

填好 `../My Film/brief.md`，把来信放进 `rounds/r001`。

试拍时翻项目里的 `production.md`。按镜头需要拿一种方法，用同一段声音比较效果。新项目不会自动安装任何制作工具。已有项目可单独取 [这张指南](templates/production.md)，保留原来的开题与来信。

有片可看时，在这轮的 `cues.csv` 表头下面写入一处值得重看的片段，例如下面这行。

```csv
00:04.500,00:09,谁在画外,这一声脚步属于谁？,机位留在岸上。,,,
```

```sh
python letters.py check "../My Film/rounds/r001/cues.csv"
python letters.py board "../My Film/rounds/r001/cues.csv"
python letters.py next "../My Film"
```

打开 `r001/review.html`，选择本地影片。可以只放一版，也能让两个时长不同的版本各自跳到同一情节，分段循环、按镜写笔记、导出 Markdown 回信。`next` 会另开一轮，不覆盖旧稿。[格式、排错与测试](docs/toolkit.md)

## 一起改进

欢迎带来一个具体的创作难题，讲清原先的判断、真正试过的办法、观众能看见的变化和仍存的异议。只分享有权公开的材料。工具改动请运行 `python -m unittest discover -s tests -v`。改审片交互时，也请打开《末班》实测一次。

[MIT 许可](LICENSE) 涵盖本仓库原创的手册、模板、代码与《末班》示例。链接到的歌曲、MV、角色和第三方素材仍归各自权利人所有。工具不会自动调用模型、上传视频或发布作品。

*Frame Letters is a Chinese-language filmmaking playbook and an offline A/B screening tool. Exchange director’s letters, test an idea in two cuts, and send back timecoded notes. No account or API key required.*
