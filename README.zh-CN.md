# flat360

[English](README.md) · [规格](SPEC.md) · [架构](docs/architecture.md) · [路线图](docs/roadmap.md)

用 Python 或命令行检查本地素材，并在渲染前校验全景镜头的取景参数和原片区间。
当前开发版能读取媒体流、检查外部工具版本、校验固定机位的请求。拼接、观察、跟踪和镜头渲染仍在规划中。

## 在仓库内试用

需要 uv 和 Python 3.12 或更高版本。读取素材需要 ffprobe，测试还会用到 FFmpeg。
运行示例无需原片，也无需安装 Remotion。

```sh
uv sync --locked
uv run flat360 doctor
uv run flat360 validate-shot examples/shot.json
uv run flat360 probe "/path/to/clip.mov"
```

[示例](examples/shot.json)取正前方偏右 30° 的视角，水平视场角为 90°。
原片范围 `[0, 30)` 包含第 0 至 29 帧。返回的长度为 30 帧。校验不会读取原片，
因此无法确认片长、投影或实际画面。传入 `-` 可从标准输入读取请求。

请求限 1 MiB 的 UTF-8 JSON。可用 `probe --summary FILE` 省略标签。成功时向标准输出写 JSON，
帮助和版本输出文本。用法或预期错误返回 2，内部错误返回 1，均向标准错误写一条 JSON。

**开发版 v1 变更**：yaw 和 roll 限制在 [-180, 180)。错误改用 errorVersion 和 origin，
请同步更新[契约快照](schemas/v1)。tick 从容器编辑生效后的第一帧可见画面起算，允许首尾画面只显示部分时长。
详见 [ADR 0002](docs/adr/0002-source-time-and-cli.md)。

[开发与测试](CONTRIBUTING.md) · [分发设计](packaging/README.md)。
采用 [LGPL-3.0-only](LICENSE) 许可（含 [GPL-3.0](LICENSES/GPL-3.0-only.txt) 与 [NOTICE](NOTICE)），第三方工具保留各自许可。
