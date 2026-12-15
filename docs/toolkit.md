# 离线审片页与命令行

**只看片**　下载 [发布包](https://github.com/baobao2333/frame-letters/releases/latest)，解压后打开 `examples/ferry/review.html`。在浏览器中选择 A 段、B 段分别播放，另一个会暂停。先记第一眼，再展开导演的取舍。离开前点“导出回信”，把下载的 `reply.md` 放进本轮目录，换成独立署名。浏览器不会替你把文件写回工程。

**想手写**　复制 [模板目录](../templates)。只用信也行，不必填时间表。报告正文、图像、音频或长评都可以另存，表只负责带你回到想讨论的瞬间。

**准备生成自己的页面**　从仓库根目录运行，需要 Python 3.10+，只用标准库。若系统使用 `python3` 或 `py`，相应替换命令。网页使用本地媒体，无需服务、账号、模型或密钥。用支持所选视频编码的现代浏览器打开。

## 从一封信开始

```sh
python letters.py init "../My Film"
```

新建项目和 `rounds/r001`，包括开题、[试拍指南](../templates/production.md)、发布记录、三封信与空表。目标目录必须尚不存在。已有项目可以单独复制 `templates/production.md` 到项目根目录，若有同名笔记则另存。`next` 只开新一轮，不刷新项目根目录里的文件。

在 `rounds/r001/cues.csv` 表头下面写入自己的片段。也可以直接替换为下表。

```csv
start,end,focus,question,experiment,decision,b_start,b_end
00:00,00:12,整片,第一次看记住谁？,换一个视点。,,,
00:08.200,00:12,最后一声,谁听见了铃声？,人留在岸上。,,00:10,00:14.500
```

```sh
python letters.py check "../My Film/rounds/r001/cues.csv"
python letters.py board "../My Film/rounds/r001/cues.csv"
python letters.py next "../My Film"
```

`board` 在表格旁创建 `review.html`。打开后点两栏的选片按钮或文件名。只选一版也行。如果生成时输出目录里已有 `A.mp4` 或 `B.mp4`，页面会用相对路径加载对应文件。自动加载只识别这两个名字。可以把 HTML 和同名影片一起交给有权查看的同伴，或只发页面，让对方各自选片。

`next` 在最大轮次后新建空白一轮，保留原信和老片。需要沿用的段落请主动复制、核对版本。命令不会覆盖已有页面，改表后另存一份。

```sh
python letters.py board "../My Film/rounds/r001/cues.csv" -o "../My Film/rounds/r001/review-02.html"
```

## 时间表约定

用 UTF-8 CSV，可带 BOM。可用六列表头，或像上面那样加上 B 的两列。同一张表每行列数相同。文本含英文逗号或换行时用双引号包住，字段里的双引号写成两个。表格软件中把时间列设为文本。

| 列 | 填法 |
|---|---|
| `start,end` | A 的开始、结束。`MM:SS` 或 `HH:MM:SS`，可加 1 到 3 位小数。时分秒用冒号，结束晚于开始。 |
| `focus` | 必填。给这次回看取一个容易找到的名字。 |
| `question` | 可空。给看客的第一个问题。 |
| `experiment,decision` | 可空。试验与决定默认折叠，读者可随时展开。 |
| `b_start,b_end` | 同时填或同时空。空时沿用 A 时间。若 B 重剪过，分别给同一情节定位。 |

表按书写顺序放映。整片可以排在局部之前，允许交叠、留白、回到更早的时刻。播放键从本段起点重新开始，循环只作用于分段播放。播放器自己的控制条可用于自由回看。两版独立播放，便于对照不同长度和两条声音。浏览器受解码和刷新时机影响，精确到帧的判断请回剪辑软件确认。

<a id="cels"></a>
## 选用逐格原画检查

只在需要检查等分网格时运行 [check_cels.py](../tools/check_cels.py)。在制作环境里用 `python -m pip install Pillow` 安装图像库即可。工具不写回画稿。举例用透明底的 3 列 3 行半身画稿和绿底的 4 列 4 行全身画稿。

```sh
python tools/check_cels.py portraits.png --columns 3 --rows 3 --allow-edge bottom -o portraits.json
python tools/check_cels.py jump.png --columns 4 --rows 4 --gutter 1 --green-gap 176 -o jump.json
```

- 默认取透明度大于零的像素。全不透明的画稿需要先提供带透明通道的抠图，绿幕可指定 `--green-gap` 排除 `G - max(R, B)` 大于等于该值的像素。176 只适用于这个例子。先检查绿色服饰和半透明边缘，对复杂底色用实际合成遮罩。
- 列、行从 1 起，先横后纵。按原图尺寸等分并对共用边界取整。`--gutter 1` 表示每格四边各向内收 1 像素。`box` 是原图取样框，`bbox` 是格内有效像素框，坐标从零起，右、下边界不含在内。空格的 `bbox` 为 `null`。
- `review` 列出空格、面积小于非空格中位数 0.35 倍或大于 2.75 倍的格子，以及最外侧一行或一列有有效像素的边。`--allow-edge` 可重复使用，允许的边仍在 `edges` 里计数。用 `row`、`column` 回原画复查，也要在去底、缩放和合成后看一次。不同景别、杂点或故意出框都会触发提示。
- 不写 `-o` 就把 JSON 打到标准输出。指定文件时只新建。运行成功代表读图和统计完成，`review_count` 是建议复看的格数。脚本不判断表演、身份或连续性。

道具路径、空间机位和动态排字另见 [《末班》试拍代码](../examples/motion/README.md)。它们可以单独用，建项目和审片都不调用这些工具。

## 复现仓库示例

从源码克隆后手动生成，发布包已带页面。第二张表只带镜头笔记，不包含外部作品。

```sh
python letters.py board examples/ferry/cues.csv
python letters.py board examples/world/cues.csv
python -m unittest discover -s tests -v
```

如果播放器无法定位，先通过按钮选择本地文件。普通 HTTP 服务器若不支持按字节范围读取，可能无法跳转。若提示起点超出片长，检查是否选错剪辑版、片头是否多了黑场、B 的时间是否需要另填。页面只在打开视频后得知片长。`check` 不读取媒体。

## 交接与隐私

网页包含整张表，包括折叠起来的取舍。真正盲审时，请生成一份删去解释的副本。页面不自动保存笔记，导出后确认下载完成再关闭。生成器不会联网或读取视频内容。可公开的是工具和这里的原创示例。自己的报告、带人声与肖像的样片、下载的回信、时间表是否能共享，需要逐项判断。默认忽略规则只减少误加文件的机会。

## 维护入口

- [letters.py](../letters.py) 负责命令、建目录、时间解析和页面生成。[模板](../templates) 控制新项目的初始文件。
- [review.html.in](../tools/review.html.in) 只读嵌入的 JSON，在本地选片、定位、写信与导出。生成后的 HTML 是快照。改表请重新生成。
- [试拍指南](../templates/production.md) 随 `init` 复制。独立的 [原画测试](../tests/test_cels.py) 在没有 Pillow 时跳过。[镜头测试](../examples/motion/test.cjs) 在 Node.js 中验证参数，构图与成片另行放映。
- [tests](../tests) 验证建轮、时间、表格和页面边界。[《末班》重绘脚本](../examples/ferry/render.py) 独立于工具运行，使用方法见 [拍完回信](../examples/ferry/03-return.md)。
