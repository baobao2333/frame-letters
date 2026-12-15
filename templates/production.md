# 这几秒，借哪一种办法

先说出观众可能错过的那一下。沿用现有拍法做 A，挑下面一件事做 B，留下同一段声音、前因和余波。两版放回前后镜头里看。现有拍法已经说清楚了，就把时间留给别处。

| 片子卡在哪里 | 先试什么 | 放映时看什么 |
|---|---|---|
| 转身时人忽大忽小、发梢消失 | [成组原画](#cels) | 哪一格开始跳，原图还是合成出了问题 |
| 每样东西都踩拍，反而看不见表演 | [主次动作](#timing) | 观众先看谁，什么时候移开眼睛 |
| 票飞得很顺，切完两只手却各有一张 | [道具交接](#transfer) | 切前切后谁失去它，谁握住它 |
| 跟船走还是留在岸上，平面推拉试不出来 | [空间机位](#camera) | 遮挡解除时，观众能否找到迟到的人 |
| 片名、歌词、译文和手势争同一眼 | [动态排字](#type) | 能读完哪一句，又错过了哪一个动作 |

下文路径从《镜间来信》工具包根目录算起。`examples/motion/README.md` 有实测版本、命令和试样。建项目时只带来这张指南，选中一项再取相应文件。原有绘制、剪辑和输出工具都可以继续用。

<a id="cels"></a>
## 一组原画先连起来看

先定一张认得出角色的姿势，留住比例、衣褶和惯用手。按一个动作画一组，写清行列、读序、共同缩放、定位点和允许出框的边。半身对眼线，全身落地时对承重脚，跳起时保留离地高度。把起势、极点、回落并排，再按真实停留时间连播。

规则网格可以用 `tools/check_cels.py` 找空格、触边和面积突变。例如透明底半身像可用 `python tools/check_cels.py poses.png --columns 3 --rows 3 --allow-edge bottom`，需要 Pillow。绿幕和分格留边见 `docs/toolkit.md`。先看原图，再对照实际去底、缩放、遮罩后的那一帧。近景衣摆可以出底边，跑跳的头发可能只碰到一个像素。提示只用于定位，按镜头判断，保留原画。借鉴 [Game Studio 成组动作](https://github.com/openai/plugins/tree/main/plugins/game-studio/skills/sprite-pipeline) 和 [Hatch Pet 逐格检查](https://github.com/openai/skills/blob/main/skills/.curated/hatch-pet/scripts/inspect_frames.py)。

<a id="timing"></a>
## 先排一场表演

例子里，迟到的人把船票递给了别人。A 让眼睛、手和衣袖一起踩铃。B 在铃前先看对方，手腕略收，铃响时松指，衣袖晚一点才停。手还没完全收回，对方已经把票攥皱了。再试一遍，两人都不动，只剩票角在抖。

借用 [Motion Design 的动作编排](https://github.com/LottieFiles/motion-design-skill/blob/main/skills/motion-design/director/choreography.md) 处理预备、重叠和收势。跟混音里的气口、重音和尾音排先后。遮掉字幕放一次，问观众哪一刻看出他舍不得。手绘、实拍、代码都能试，无需装插件。

<a id="transfer"></a>
## 让道具在任意一帧都有去处

简单直线沿用现有插值。多个弧线、旋转和遮罩需要一起改时，取 `examples/motion/transfer.cjs`。在同一坐标系标出离手和接住的位置。[GSAP](https://gsap.com/docs/v3/GSAP/Timeline/seek%28%29/) 暂停时间线给出路径进度，画面按当前时刻决定画哪一张票。离手前在原手，飞行中单独画，接住起跟新手。原画里画死的票要另备空手或遮罩，后续镜头也要沿用。

固定帧率按 `(startFrame + localFrame) / fps` 取全片秒数，两种帧号都从零算。可变帧率读实际时间戳。切点属于新镜。不要靠上一帧执行过的回调传递状态。顺放、倒跳、直接从接住后起算，核对同一帧的位置、朝向和归属。

<a id="camera"></a>
## 用一次遮挡试机位

当远近关系会影响叙事，取 `examples/motion/camera.cjs`。先摆码头柱、黄伞、船三个占位物。保持表演不变，A 留在岸上，B 跟船走。对照铃响前后，哪一版让柱子刚好挡住黄伞？观众晚多久才发现它？

对照当前混音把秒数换成拍位，变速处沿用实测节拍表。给每镜单独写起拍、运动拍数、机位、注视点和垂直视角。切镜两侧各取一帧。横竖版分别更新 [Three.js 相机](https://threejs.org/docs/pages/PerspectiveCamera.html) 的宽高比，重看遮挡、视线和出框，必要时重排机位。

<a id="type"></a>
## 让字给表演留时间

普通字幕沿用原有字幕轨。字本身参与表演时，按 `examples/motion/README.md` 的步骤，用 [HyperFrames](https://github.com/heygen-com/hyperframes) 把同目录的 `index.html` 渲染成四秒片名。试一版同时出现，另一版等主标题停住才出译名。歌词按最终混音标起唱、可读区间和退场，换气时也可以留白。若要[跟声音改变字形](https://github.com/openai/plugins/blob/main/plugins/hyperframes/skills/hyperframes/references/audio-reactive.md)，先按同一零点算出音量序列，抽帧时按时间查值。

先导出最长一句，检查实际字体、缺字、断行和目标设备上的安全边距。静音读一遍，有声再看手势。保留干净画面和原混音，合回剪辑时核对入点、尾帧和是否叠了两遍声音。

## 放回本轮

`cues.csv` 只需留一个能回看的问题。两版长度不同，用 `b_start,b_end` 对准同一件事。把决定、代价、试片路径和没验证的地方写进 `03-return.md`。采用的做法再记源文件、版本和复现命令，下一轮就能从那几秒接着拍。
