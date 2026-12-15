# 《末班》再试三个镜头

从 [试拍指南](../../templates/production.md) 选问题。这里的船票交接和码头机位是两个独立的数值示例，交给现有绘制程序使用。[四秒片名](#type) 提供源码和本地渲染命令。三个练习都没有改动原来的 [A/B 放映](../ferry/01-letter.md)。

## 先把需要的例子拿出来

在已有工程中可以只取一个文件。若想单独试，先从《镜间来信》根目录复制到空目录，然后只运行选中小节的安装命令。示例在 Node.js 25.2.1 上验证。第三方库和字体不随包分发，安装依赖、准备浏览器或字体时可能需要网络。保留制作工程里的锁文件，交付前核对所用版本的许可和素材授权。

```sh
python -c "import shutil; shutil.copytree('examples/motion', '../ferry-lab/motion')"
cd "../ferry-lab"
npm init -y
```

<a id="transfer"></a>
## 递票，借 GSAP 取一条弧线

只需要 [transfer.cjs](transfer.cjs) 和 `npm install --ignore-scripts --save-exact gsap@3.15.1`。以下代码放在 `motion` 旁边的 `.cjs` 文件里。传入一条连续的 SVG 路径和全片离手、接住的秒数。路径起终点取两只手在交接时的画面坐标。

```js
const { createTransfer } = require("./motion/transfer.cjs");
const ticketAt = createTransfer("M220 200 C385 43 790 440 935 310", 1, 3);
console.log(ticketAt(2));
```

每个交接只建一次时间线，每帧以全片秒数调用。`owner` 在 1 秒前为 `sender`，从 1 秒起为 `in-flight`，从 3 秒起为 `receiver`。飞行中用 `x, y` 和切线角 `angle`（度），Canvas 旋转时乘 `Math.PI / 180`。握住时改用对应手的实时位置。背景和手里若已有票，先处理遮罩。跳帧取值不会补跑沿途的回调。

<a id="camera"></a>
## 从船切回岸，借 Three.js 求机位

只需要 [camera.cjs](camera.cjs) 和 `npm install --ignore-scripts --save-exact three@0.180.0`。把下面的代码放在与 `motion` 同级的另一个 `.cjs` 文件里。

```js
const { PerspectiveCamera } = require("three");
const { createCameraTrack } = require("./motion/camera.cjs");
const dock = { eye: [0, 2, 6], target: [0, 1, 0], fov: 40 };
const wake = { eye: [3, 2, 6], target: [2, 1, 0], fov: 34 };
const pose = createCameraTrack([
  { beat: 0, duration: 3, from: dock, to: wake },
  { beat: 4, duration: 2, from: dock, to: dock },
]);
const camera = new PerspectiveCamera(40, 16 / 9);
console.log(pose(camera, 4), camera.position);
```

`beat` 用同一份节拍表上的连续拍位，`duration` 是运动持续的拍数，`fov` 是垂直视角（度）。镜头按起拍递增。第 3 拍停住，到第 4 拍硬切回岸。下一镜提前到就中断上一镜。每帧先设 `camera.aspect = width / height`，调用 `pose(camera, beat)` 更新相机并取从零起的镜号，再用自己的场景和渲染器出图。

两项都装好可运行 `node --test motion/test.cjs`。只装一项时分别用 `node --test --test-name-pattern=ticket motion/test.cjs` 或 `node --test --test-name-pattern=camera motion/test.cjs`。[测试](test.cjs) 核对船票的正放、逆放、乱序和逐帧重建，以及两种画幅下机位的停留、切换和回跳。是否看得见黄伞仍要实际出图。

<a id="type"></a>
## 写片名，借 HyperFrames 出短段

取 [index.html](index.html)。准备 Chrome、FFmpeg 和 ffprobe。在 Windows PowerShell 中可以用 `$env:HYPERFRAMES_BROWSER_PATH = 'C:\Program Files\Google\Chrome\Application\chrome.exe'` 指定已安装的浏览器，路径按本机调整。在上面的试拍目录执行，检查通过后再渲染，下一次换输出文件名。

```sh
npm install --ignore-scripts --save-exact gsap@3.15.1 hyperframes@0.10.45
node -e "require('node:fs').copyFileSync('node_modules/gsap/dist/gsap.min.js','motion/gsap.min.js')"
node node_modules/hyperframes/bin/hyperframes.mjs lint motion
node node_modules/hyperframes/bin/hyperframes.mjs render motion --strict --fps 24 --workers 1 --output take-01.mp4
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration -of json take-01.mp4
```

样片是 960 × 540、24 fps、96 帧的无声片名。中文两字相隔 0.16 秒出现，译名等到 1.15 秒再进。先改 `h1` 和 `#caption`，再按自己的声音调整时间。`data-composition-id` 与 `window.__timelines` 的键要一致，`data-duration` 须覆盖时间线。换字体时检查渲染帧，尤其是缺字、行宽和船旗与标题之间的空隙。

重复制作歌词时按本片的混音零点给每句定位。先试最长的一句，合回母版，听一句前后的换气。只有需要动态字形或文字编排时才走这条路。回到 [试片与审片](../../docs/playbook.md#time)。
