# MiniMax-H3 推理服务与 HTTP API 接口文档（交付件 1）

> 对应脚本：[h3_sdcpp_runner.py](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/infra/h3_sdcpp_runner.py) ｜ 底层引擎：`kemove:~/tools/stable-diffusion.cpp/build/bin/sd-cli`（CUDA 12.9 编译）｜ 权重：`minimax_h3_fl2va_pruned-Q4_K.gguf` + `qwen3vl_32b_minimax_h3-Q4_K_M.gguf`

---

## 1. 服务能力与当前支持边界

| 接口 / 模式 | 支持状态 | 说明 |
|---|:---:|---|
| **T2V（文生音视频）** | ✓ | `/v1/video/t2v`，同时支持生成视频与音轨（`.avi` 自动转码 H.264 `.mp4` + 接触表 PNG） |
| **I2V（图生/关键帧续写）** | ✓ | `/v1/video/i2v`，支持传服务端本地路径 `init_img` 或远程 base64 图片 `init_img_b64` |
| **FL2V（首尾帧插值）** | ✓ | `/v1/video/fl2v`，同时传入 `init_img(_b64)` 与 `end_img(_b64)` |
| **结果拉取与 Benchmark 对接** | ✓ | `/v1/artifacts/<run_id>/<file>` 直接下载 `.mp4` / `.png` / `submission.json`；JSON 返回直接对齐 `schema/submission.schema.json`（含 `infra_meta` 与 `compute_proxy`） |
| **Ref2VA / ControlNet (深度·骨骼·边缘)** | ✗ | 当前 `fl2va_pruned-Q4_K` 权重**不含** `Ref2VA` 多图参考与 `H3-ControlNet` 控制分支 |

### 实测硬件与性能包络（`kemove` 单卡 RTX 3090 24GB）
* **默认 864×480 / 56 帧 / 24 fps / 20 步**：约 **`121 秒/条`**，峰值显存 **`13,186 MiB`**，峰值温度 **`75–77°C`**，主机 RAM 占用 **`~3 GiB`**。
* **轻量 640×384 / 33 帧 / 12 步**：约 **`45–55 秒/条`**（适合与其他同学共享显卡时运行）。
* **串行排队锁（默认单卡安全模式）**：单个 HTTP 实例内部对目标 GPU 加互斥锁（`gpu_lock`），防止并发请求打爆显存；**强烈建议默认仅在 `--gpu-id 1` 单卡运行**（`kemove` 实测双卡同时满载 H3 推理可能触发整机瞬时功耗过载掉线；若确需双卡并行，务必先执行 `sudo nvidia-smi -pl 260` 限制单卡功耗上限后再在 GPU 0 拉起第二个实例）。

---

## 2. 一键部署与对外开放方式

### 2.1 在 `kemove` 上启动常驻 API 服务

> **注意**：若本地正在全量跑 Benchmark 批次，请等跑完或只启动在空闲卡上；以下示例监听内网所有网卡并启用 `Bearer Token` 鉴权：

```bash
# GPU 1 启动示例（监听 18090 端口）
cd ~/projects/CodeDiT-Bench
setsid nohup ~/miniconda3/envs/probe/bin/python infra/h3_sdcpp_runner.py serve \
  --host 0.0.0.0 --port 18090 \
  --gpu-id 1 --max-vram-gb 18 --max-ram-gb 40 --max-gpu-temp 82 \
  --api-key "ustc-coded-it-2026" \
  --out-dir /tmp/h3_server_runs \
  > /tmp/h3_api_gpu1.log 2>&1 < /dev/null &
```

*(可选，需先限功耗) 双卡并行扩容*：先在终端确认已设置双卡功耗上限（`sudo nvidia-smi -pl 260`），确认实验室供电余量充足后，再在 GPU 0 用同样命令把 `--gpu-id 0 --port 18091` 拉起第二个 Worker。日常批量跑测请保持单卡 `--gpu-id 1`。

### 2.2 外部/组内同学如何访问

| 访问场景 | 推荐接入地址 | 注意事项 |
|---|---|---|
| **实验室同网段 / ZeroTier (`ustcssh`) 组员** | `http://10.81.129.61:18090` | 若本机开了 Clash Verge `Meta Tunnel`，请把 `10.81.0.0/16` 加入 TUN 绕过（Bypass） |
| **校外 / 无 ZeroTier 的外部调用方（安全隧道）** | 通过拥有公网 IP 的跳板机 `ssh -R` 转发或 `cloudflared tunnel --url http://127.0.0.1:18090` | **必须设置 `--api-key`**，且生成接口建议设 `timeout >= 240s` |

---

## 3. HTTP 接口规范一览

所有 `POST` 请求与 `/v1/artifacts/*` 下载接口在启用 `--api-key` 时均须携带请求头：
```text
Authorization: Bearer <your_api_key>
```

| 方法 | 路径 | 鉴权 | 用途 |
|---|---|---:|---|
| `GET` | `/health` | 否 | 查询 GPU 空闲显存、温度、当前是否忙碌 (`busy`) 及模型权重存在状态 |
| `POST` | `/v1/video/t2v` | 是 | 文生视频（返回 `submission` JSON + `telemetry` + `artifact_urls`） |
| `POST` | `/v1/video/i2v` | 是 | 首帧图生视频（传 `init_img` 或 `init_img_b64`） |
| `POST` | `/v1/video/fl2v` | 是 | 首尾帧插值视频（同时传 `init_img(_b64)` 与 `end_img(_b64)`） |
| `GET` | `/v1/artifacts/<run_id>/<filename>` | 是 | 直接下载生成的 `.mp4`、`_sheet.png`、`_sdcli.log` 或 `submission.json` |

---

## 4. 请求体与返回体规范

### 4.1 `POST /v1/video/t2v`（与 `i2v` / `fl2v` 共用参数规范）

**请求 JSON 字段说明**：

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---:|---|---|
| `prompt` | string | **是** | — | 生成提示词（建议英文完整场景描述） |
| `task_id` | string | 否 | `"R3d_02"` | 必须匹配 `^R(1\|2\|3[a-d])_[0-9]{2}$`（不匹配自动回落） |
| `workflow` | string | 否 | `"D"`/`"H1"`/`"H3"` | 按路径自动填充，可覆盖为 `C\|D\|H1..H6` |
| `turn_id` | int | 否 | `1` | 轮次编号（多轮编辑可传 `2`、`3`） |
| `width` / `height` | int | 否 | `864` / `480` | 建议 `16` 的倍数，安全轻量档可传 `640` / `384` |
| `frames` / `fps` | int | 否 | `56` / `24` | 输出帧数与帧率 |
| `steps` | int | 否 | `20` | 采样步数（Base 模型建议 `16–20` 步） |
| `seed` | int | 否 | `42` | 随机种子（保证跨系统对照可复现） |
| `init_img` / `init_img_b64` | string | I2V/FL2V 必填 | `null` | 服务端文件路径或 base64 PNG/JPG（支持 `data:image/...;base64,` 前缀） |
| `end_img` / `end_img_b64` | string | FL2V 必填 | `null` | 尾帧服务端路径或 base64 图片 |
| `with_audio` | bool | 否 | `true` | 是否解码 H3 伴随音频 VAE |
| `contact_sheet` | bool | 否 | `true` | 是否导出 6 帧接触表 PNG |
| `dry_run` | bool | 否 | `false` | 仅校验参数并返回完整 `sd-cli` 命令与 `submission`，不占用 GPU |

**成功返回示例（HTTP `200`）**：
```json
{
  "status": "ok",
  "run_id": "R3d_02_1765629000123",
  "wall_seconds": 121.99,
  "telemetry": {
    "samples": 61,
    "max_vram_used_mib": 13186,
    "min_vram_free_mib": 11067,
    "max_temp_c": 77
  },
  "video_stats": {
    "shape": [56, 480, 864, 3],
    "mean": 0.3974,
    "std": 0.2635
  },
  "artifact_urls": {
    "mp4": "/v1/artifacts/R3d_02_1765629000123/R3d_02_turn1_seed42.mp4",
    "contact_sheet": "/v1/artifacts/R3d_02_1765629000123/R3d_02_turn1_seed42_sheet.png",
    "submission": "/v1/artifacts/R3d_02_1765629000123/submission.json"
  },
  "submission": {
    "task_id": "R3d_02",
    "workflow": "D",
    "system": "MiniMax-H3-FL2VA-Q4_K",
    "seed": 42,
    "turn_id": 1,
    "video_path": "/tmp/h3_server_runs/R3d_02_1765629000123/R3d_02_turn1_seed42.mp4",
    "video_meta": {"width": 864, "height": 480, "frames": 56, "fps": 24.0},
    "compute_proxy": {"dit_calls": 1, "dit_frames_generated": 56, "dit_pixel_fraction": 1.0},
    "infra_meta": {"model": "minimax_h3_fl2va_pruned-Q4_K", "gpu_seconds": 121.99, "wall_seconds": 121.99}
  }
}
```

### 4.2 错误码定义
* `400`：缺少必填字段（如 `prompt`）或非法 JSON
* `401`：启用 `--api-key` 时缺少或错误的 `Bearer Token`
* `404`：路由不存在或下载的产物文件不存在
* `500`：GPU 保护触发（如空闲显存低于护栏或温度超过阈值）或底层 `sd-cli` 异常退出

---

## 5. 客户端调用示例（`curl` 与 Python）

### 5.1 `curl` 健康检查、文生视频并下载 MP4
```bash
# 1) 健康检查
curl http://10.81.129.61:18090/health

# 2) 提交 T2V 生成（耗时约 2 分钟）
curl -X POST http://10.81.129.61:18090/v1/video/t2v \
  -H "Authorization: Bearer ustc-coded-it-2026" \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": "R2_01",
    "prompt": "Medium close-up in a bustling restaurant kitchen: chef tossing vegetables over wok flames.",
    "width": 864,
    "height": 480,
    "frames": 56,
    "steps": 20,
    "seed": 42
  }'

# 3) 拉取生成的 MP4 视频
curl -H "Authorization: Bearer ustc-coded-it-2026" \
  "http://10.81.129.61:18090/v1/artifacts/R2_01_1765629000123/R2_01_turn1_seed42.mp4" \
  -o R2_01.mp4
```

### 5.2 Python 客户端（支持 I2V / FL2V 上传本地图片）
```python
import base64, json, urllib.request

BASE = "http://10.81.129.61:18090"
TOKEN = "ustc-coded-it-2026"

def b64_png(path: str) -> str:
    return base64.b64encode(open(path, "rb").read()).decode("ascii")

payload = {
    "task_id": "R3b_05",
    "prompt": "Smooth morph from blueprint wireframe to concrete pavilion ending on crest.",
    "init_img_b64": b64_png("assets/images/isometric_blueprint_start.png"),
    "end_img_b64": b64_png("assets/images/geometric_crest_end.png"),
    "width": 864, "height": 480, "frames": 56, "steps": 20, "seed": 42,
}
req = urllib.request.Request(
    f"{BASE}/v1/video/fl2v",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json", "Authorization": f"Bearer {TOKEN}"},
)
with urllib.request.urlopen(req, timeout=300) as resp:
    out = json.loads(resp.read().decode("utf-8"))

mp4_url = BASE + out["artifact_urls"]["mp4"]
dl = urllib.request.Request(mp4_url, headers={"Authorization": f"Bearer {TOKEN}"})
with urllib.request.urlopen(dl, timeout=60) as r:
    open("R3b_05_h3.mp4", "wb").write(r.read())
print("Saved R3b_05_h3.mp4; wall =", out["wall_seconds"], "s")
```

### 5.3 与底层原生 `sd-server` 的选择建议
* **`infra/h3_sdcpp_runner.py serve`（推荐给科研与 Harness）**：自动注入经过 `kemove` 验证的防 OOM/防错参数（`--cfg-scale 1.0 --backend te=cpu --offload-to-cpu --mmap`）、自动转换 `.avi → .mp4` 与接触表，直接输出 `submission.json`。
* **`sd-server`（Web UI 手动调试）**：`~/tools/stable-diffusion.cpp/build/bin/sd-server`（161 MB）提供通用 OpenAI/SD WebUI 路由，需自行配模型插槽，适合交互式看图调参。
