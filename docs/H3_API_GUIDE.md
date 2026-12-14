# MiniMax-H3 统一推理服务与 HTTP API 接口文档（`server39` GPU 1）

> 对应源码：[h3_sdcpp_runner.py](../infra/h3_sdcpp_runner.py) ｜ Phase 2 Worker：[h3_phase2_worker.py](../infra/h3_phase2_worker.py)
> 运行节点：`server39`（`192.168.162.39`，RTX 3090 24GB，**仅使用 GPU 1**）｜ 隔离目录：`/home/badcode/coded_it_bench/`

---

## 1. 部署架构与硬件安全说明

1. **节点迁移**：原 `kemove` 节点已停止承载推理负载，当前所有 MiniMax-H3 推理服务已迁移至 **`server39`（`192.168.162.39`）**；`kemove`（`10.81.129.61`）仅作 SSH 跳板机使用。
2. **仅使用 GPU 1（严禁使用 GPU 0）**：`server39` 的 GPU 0（`0000:01:00.0`）存在硬件散热与 PCIe AER 掉卡故障；服务及所有任务强制绑定 **`--gpu-id 1` / `CUDA_VISIBLE_DEVICES=1`**，GPU 0 保持 0% 空闲。
3. **只读隔离设计**：
   - Phase 1（`T2V / I2V / FL2V / Ref2VA`）由原生 CUDA 12.1（`sm_86`）编译的 `/home/badcode/coded_it_bench/bin/sd-cli` 驱动；
   - Phase 2（`ControlNet / proxy_render` 与局部视频 `Inpainting`）通过隔离沙盒 `/home/badcode/coded_it_bench/comfy_h3/ComfyUI` + 只读复用 `/home/badcode/minimax-h3/.venv/bin/python` 驱动，不修改 `/home/badcode/minimax-h3/` 任何文件；
   - 统一 HTTP 网关通过单卡互斥锁（`gpu_lock`）串行调度 Phase 1 与 Phase 2 请求，避免并发 OOM。

---

## 2. 模型权重与量化配置总览

| 组件 | 文件路径（相对 `/home/badcode/coded_it_bench/models/`） | 量化 / 精度 | 体积 | 适用阶段与说明 |
|---|---|---|---|---|
| **FL2VA DiT 主干** | `MiniMax-H3-GGUF/minimax_h3_fl2va_pruned-Q4_K.gguf` | **`Q4_K`（4-bit GGUF）** | `11.42 GB` | T2V / I2V / FL2V 及 Phase 2 ControlNet/Inpaint 底座（`adaln_basis` 剪枝架构） |
| **Ref2VA DiT 主干** | `MiniMax-H3-GGUF/minimax_h3_ref2va_pruned-Q4_K.gguf` | **`Q4_K`（4-bit GGUF）** | `11.38 GB` | 多图 / 视频 / 音频主体参考生成 |
| **文本编码器（Phase 1）** | `MiniMax-H3-GGUF/qwen3vl_32b_minimax_h3-Q4_K_M.gguf` | **`Q4_K_M`（4-bit GGUF）** | `18.22 GB` | Qwen3-VL 32B，`sd-cli` 下通过 `--backend te=cpu` 驻留主机内存 |
| **文本编码器（Phase 2）** | `comfy_h3/.../qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | **`NVFP4-AWQ`（4-bit）** | `15.69 GB` | 只读软链至 `/home/badcode/minimax-h3/...`，供 ComfyUI `CLIPLoader(type="minimax")` 使用 |
| **ControlNet-Union 2.0** | `MiniMax-H3-ControlNet/minimax_h3_fun_controlnet_union_2.0_pruned_bf16.safetensors` | **`BF16`** | `8.38 GB` | Comfy-Org `adaln_basis` 适配版，与原版 13.55 GB full-AdaLN 权重不兼容 |
| **Video VAE** | `MiniMax-H3-GGUF/vae/minimax_h3_video_vae_fp16.safetensors` | **`FP16`** | `4.9 GB` | 3D 因果时空视频 VAE（只读软链） |
| **Audio VAE** | `MiniMax-H3-GGUF/vae/minimax_h3_audio_vae_fp32.safetensors` | **`FP32`** | `578 MB` | 伴随音轨 VAE（Phase 1 默认开启，Phase 2 为纯视频输出） |

---

## 3. 网络接入与 SSH 端口转发（免鉴权直连）

> **说明**：内网/SSH 隧道直连，**无需 API Key / 鉴权**，直接按 `Content-Type: application/json` 发送请求即可。SSH 跳板请使用各自账号密钥，切勿在文档中填写明文密码或私钥。

| 访问方式 | 命令 / 地址 | 说明 |
|---|---|---|
| **校外 / ZeroTier (`ustcssh`) 通过 `kemove` 跳板转发（推荐）** | `ssh -J <jumpUser>@10.81.129.61 -L 18090:127.0.0.1:18090 badcode@192.168.162.39 -N` | 建好隧道后本地直接请求 `http://127.0.0.1:18090`；若本机开启 Clash TUN，建议绕过 `10.81.0.0/16` |
| **本地 `~/.ssh/config` 已配 `server39` 别名** | `ssh -L 18090:127.0.0.1:18090 server39 -N` | 本地端点同为 `http://127.0.0.1:18090` |
| **实验室同内网直连** | `http://192.168.162.39:18090` | 仅限实验室 `192.168.162.0/24` 内网直连 |

---

## 4. 统一 HTTP 接口一览（对齐 `W2 / W4 / W5 / W6`）

| 方法 | 路径 | 对应 Workflow / 引擎 | 用途与输入说明 |
|---|---|---|---|
| `GET` | `/health` | 网关健康监控 | 返回 GPU 1 显存/温度、`busy` 状态、`sd_cli_exists`、`phase2_ready` 与可用路由 |
| `POST` | `/v1/video/t2v` | **W2** · Phase 1 (`sd-cli`) | 文生音视频（`prompt`，默认输出带伴随音轨 H.264 MP4） |
| `POST` | `/v1/video/i2v` | **W4** · Phase 1 (`sd-cli`) | 首帧图生音视频（`init_img` 或 `init_img_b64`） |
| `POST` | `/v1/video/fl2v` | **W4** · Phase 1 (`sd-cli`) | 首尾帧插值音视频（同时传 `init_img(_b64)` 与 `end_img(_b64)`） |
| `POST` | `/v1/video/ref2va` | **Ref2VA** · Phase 1 (`sd-cli`) | 多图/视频/音频主体一致性生成；Prompt 需显式使用 `<Picture 1>` / `<Video 1>` / `<Audio 1>` 标签，**禁止与 `init_img`/`end_img` 混用** |
| `POST` | `/v1/video/proxy_render`（别名 `/v1/video/controlnet`） | **W6** · Phase 2 (ComfyUI ControlNet 2.0) | 3D 代理结构条件渲染；接收 `control_video` / `canny_video` / `depth_video` / `gray_video`（及对应 `*_b64`），支持 `control_preprocess`（`"canny"` 或 `"none"`）、`strength`、`start_percent`、`end_percent`（纯视频无音轨） |
| `POST` | `/v1/video/inpaint` | **W5** · Phase 2 (ComfyUI ControlNet 2.0 Post-Norm) | 局部遮罩视频重绘；接收 `source_video`（别名 `crop_video` / `*_b64`）+ `mask_video` / `mask_image`（或 `*_b64`）或归一化矩形 `mask_box: [x0, y0, x1, y1]`（`0`=保留、`1`=重绘），返回未遮罩区 `unmasked_psnr_db` / `unmasked_mae`（纯视频无音轨） |
| `GET` | `/v1/artifacts/<run_id>/<filename>` | 产物下载 | 下载生成的 `.mp4`、`_sheet.png`、日志或 `submission.json` |

---

## 5. 参数规范、约束与返回体结构

### 5.1 关键生成约束（MiniMax-H3 实测规律）
1. **帧数对齐规律（24 fps）**：H3 视频 VAE 遵循 **`17k + 5`** 网格（常用：`5`, `22`, `39`, `56`, `73`, `124` 帧）。
2. **分辨率对齐**：`width` 与 `height` 需为 **`32` 的倍数**（Phase 1 默认 `864×480 / 56f / 20 steps`；Phase 2 默认 `640×384 / 39f / 16 steps`）。
3. **Guidance Scale**：H3 为 guidance-distilled 模型，强制锁定 **`cfg = 1.0`**。
4. **`Ref2VA` 提示词标签**：参考图 `ref_images[0..n]` 依次对应 `<Picture 1>`、`<Picture 2>`，参考视频对应 `<Video 1>`，参考音频对应 `<Audio 1>`。
5. **长耗时超时设置**：Phase 1 标准 56 帧约 `120 s`；多图 Ref2VA 可达 `~580 s`，客户端建议设置 HTTP `timeout >= 300s`（Ref2VA 建议 `>= 720s`）。

### 5.2 核心请求字段一览

| 字段 | 类型 | 默认值（Phase 1 / Phase 2） | 适用接口 | 说明 |
|---|---|---|---|---|
| `prompt` | string | **必填** | 全部 `POST` | 生成提示词 |
| `task_id` | string | `"R3d_02"` / `"R3c_01"` | 全部 `POST` | 匹配 `^R(1\|2\|3[a-d])_[0-9]{2}$` |
| `workflow` | string | 自动填充 (`D`/`H1`..`H6`) | 全部 `POST` | 可显式覆盖为 `C\|D\|H1..H6` |
| `turn_id` | int | `1` | 全部 `POST` | 多轮编辑轮次号 |
| `width` / `height` | int | `864×480` / `640×384` | 全部 `POST` | 建议 `32` 的倍数 |
| `frames` / `steps` / `seed` | int | `56 / 20 / 42` · `39 / 16 / 42` | 全部 `POST` | 遵循 `17k + 5` 帧网格 |
| `init_img(_b64)` / `end_img(_b64)` | string | `null` | `i2v` / `fl2v` | 首尾帧路径或 base64 |
| `ref_images(_b64)` / `ref_video` / `ref_audio` | list / string | `[]` / `null` | `ref2va` | 与 `init_img`/`end_img` 互斥 |
| `control_video(_b64)` / `depth_video` / `canny_video` | string | `null` | `proxy_render` / `controlnet`（`inpaint` 可选） | 引导控制视频，支持本地路径或 base64 MP4 |
| `control_preprocess` | string | `"none"` | `proxy_render` / `controlnet` | 设为 `"canny"` 时由服务端自动提取 Canny 边缘 |
| `strength` / `start_percent` / `end_percent` | float | `1.0 / 0.0 / 1.0` | `proxy_render` / `controlnet` / `inpaint` | ControlNet 条件注入强度与生效时间窗 |
| `source_video(_b64)` / `crop_video(_b64)` | string | `null` | `inpaint` 必填 | 待局部重绘的原视频 |
| `mask_video(_b64)` / `mask_image(_b64)` / `mask_box` | string / list | `null` | `inpaint` 三选一 | `mask_box` 为归一化 `[x0, y0, x1, y1]`（`0`=保留、`1`=重绘） |
| `with_audio` / `contact_sheet` / `dry_run` | bool | `true / true / false` | `with_audio` 仅 Phase 1 | `dry_run=true` 仅校验参数，不占用 GPU |

### 5.3 统一返回体结构

```json
{
  "status": "ok",
  "run_id": "R3c_01_1797259080543",
  "output_path_or_url": "/v1/artifacts/R3c_01_1797259080543/R3c_01_turn1_seed42.mp4",
  "gpu_seconds": 56.05,
  "wall_seconds": 61.81,
  "width": 640,
  "height": 384,
  "frames": 22,
  "model": "minimax_h3_fl2va_pruned-Q4_K+controlnet_union_2.0_pruned_bf16",
  "metrics": {
    "unmasked_psnr_db": 24.105,
    "unmasked_mae": 0.04194
  },
  "artifact_urls": {
    "mp4": "/v1/artifacts/R3c_01_1797259080543/R3c_01_turn1_seed42.mp4",
    "contact_sheet": "/v1/artifacts/R3c_01_1797259080543/R3c_01_turn1_seed42_sheet.png",
    "submission": "/v1/artifacts/R3c_01_1797259080543/submission.json"
  }
}
```

错误码：`400` 缺必填字段或参数冲突；`404` 路由/产物不存在；`500` GPU 护栏触发或底层异常退出。

---

## 6. 客户端最简调用示例（`curl` 与 Python）

> 假设已通过 SSH 隧道将远端 `18090` 端口映射到本地 `http://127.0.0.1:18090`，**无需任何认证头**。

### 6.1 `curl` 健康检查、T2V 与产物拉取

```bash
# 1) 健康检查
curl http://127.0.0.1:18090/health

# 2) 提交 T2V 生成（约 2 分钟）
curl -X POST http://127.0.0.1:18090/v1/video/t2v \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": "R2_01",
    "prompt": "Medium close-up in a bustling restaurant kitchen: chef tossing vegetables over wok flames.",
    "width": 864, "height": 480, "frames": 56, "steps": 20, "seed": 42
  }'

# 3) 拉取 MP4 产物
curl "http://127.0.0.1:18090/v1/artifacts/<run_id>/R2_01_turn1_seed42.mp4" -o R2_01.mp4
```

### 6.2 Python：`Ref2VA` 多图主体一致性生成

```python
import base64, json, urllib.request

BASE = "http://127.0.0.1:18090"

def b64_file(path: str) -> str:
    return base64.b64encode(open(path, "rb").read()).decode("ascii")

payload = {
    "task_id": "R3b_01",
    "prompt": "Using <Picture 1> calibrated brass dial and <Picture 2> steel gear mount on an oak workbench, a hand slowly turns the dial under soft studio daylight.",
    "ref_images_b64": [b64_file("dial.png"), b64_file("mount.png")],
    "width": 864, "height": 480, "frames": 56, "steps": 20, "seed": 42,
}
req = urllib.request.Request(
    f"{BASE}/v1/video/ref2va",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=720) as resp:
    out = json.loads(resp.read().decode("utf-8"))
print(out["output_path_or_url"], "wall=", out["wall_seconds"])
```

### 6.3 Python：Phase 2 `ControlNet / proxy_render` 与局部 `Inpainting`

```python
import base64, json, urllib.request

BASE = "http://127.0.0.1:18090"

def post_json(path: str, payload: dict) -> dict:
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=480) as resp:
        return json.loads(resp.read().decode("utf-8"))

# W6 结构条件渲染（服务端自动提取 Canny 边缘）
proxy_b64 = base64.b64encode(open("proxy_gears.mp4", "rb").read()).decode("ascii")
res_cn = post_json("/v1/video/proxy_render", {
    "task_id": "R1_05",
    "prompt": "Photorealistic brushed brass and oiled steel planetary gear mechanism turning inside a vintage Swiss watchmakers studio.",
    "control_video_b64": proxy_b64,
    "control_preprocess": "canny",
    "width": 640, "height": 384, "frames": 39, "steps": 16, "seed": 42,
})

# W5 局部视频重绘（锁定左半区域 x < 0.52，仅重绘右半区域）
res_inp = post_json("/v1/video/inpaint", {
    "task_id": "R3c_01",
    "prompt": "The brass pressure gauge on the left remains unchanged while bright glowing cyan-blue cold mist rises smoothly on the right.",
    "source_video": "/home/badcode/coded_it_bench/CodeDiT-Bench/runs/h3_full_v1/submissions/R3c_01_t1.mp4",
    "mask_box": [0.52, 0.0, 1.0, 1.0],
    "width": 640, "height": 384, "frames": 39, "steps": 16, "seed": 42,
})
print("Inpaint PSNR:", res_inp.get("metrics"), "url:", res_inp["output_path_or_url"])
```

---

## 7. `server39` GPU 1 实测性能与质量基线

| 测试任务 | 接口 / 模式 | 分辨率 / 帧数 / 步数 | 实测耗时 | 峰值 VRAM / 温度 | 核心质量指标 |
|---|---|---|---:|---:|---|
| `v1` Core 全量 60 题（76 轮） | Phase 1 FL2VA（`sd-cli`） | `864×480 / 56f / 20 steps` | 均值 `133.60 s/条`（总 `2.82 h`） | `13,350 MiB` / `80°C` | `76/76` 完整产物 + contact sheets |
| `Ref2VA` 1A（双图参考） | Phase 1 Ref2VA（`sd-cli`） | `864×480 / 56f / 20 steps` | `576.77 s` | `—` | 双图主体特征保留 |
| `Ref2VA` 1B（视频+图像参考） | Phase 1 Ref2VA（`sd-cli`） | `640×384 / 39f / 16 steps` | `245.54 s` | `73°C` | 动作与参考主体融合 |
| `ControlNet` 2A（Canny） | Phase 2 ComfyUI Worker | `640×384 / 39f / 16 steps` | `86.14 s` | `—` | 精确对齐 `R1_05` 齿轮结构 |
| `Inpaint` 2B（右半遮罩） | Phase 2 ComfyUI Worker | `640×384 / 39f / 16 steps` | `88.05 s` | `—` | 非遮罩左半区 **`PSNR = 24.024 dB`**, `MAE = 0.03881` |
| HTTP `/v1/video/inpaint` 在线冒烟 | 统一 HTTP 网关（GPU 1） | `640×384 / 22f / 8 steps` | `61.81 s`（推理 `56.05 s`） | `24,235 MiB` / `66°C` | 非遮罩区 **`PSNR = 24.105 dB`**, `MAE = 0.04194` |

---

## 8. 运维与重启命令（仅限 GPU 1，免鉴权）

```bash
# 查看健康状态与显卡占用
nvidia-smi --query-gpu=index,utilization.gpu,memory.used,temperature.gpu --format=csv
tail -n 50 /home/badcode/coded_it_bench/logs/h3_api_gpu1.log

# 统一 HTTP 服务启动命令（强制绑定 --gpu-id 1，严禁切到 GPU 0）
setsid nohup /home/badcode/coded_it_bench/.venv_eval/bin/python \
  /home/badcode/coded_it_bench/CodeDiT-Bench/infra/h3_sdcpp_runner.py serve \
  --host 0.0.0.0 --port 18090 --gpu-id 1 \
  --sd-cli-bin /home/badcode/coded_it_bench/bin/sd-cli \
  --diffusion-model /home/badcode/coded_it_bench/models/MiniMax-H3-GGUF/minimax_h3_fl2va_pruned-Q4_K.gguf \
  --ref2va-diffusion-model /home/badcode/coded_it_bench/models/MiniMax-H3-GGUF/minimax_h3_ref2va_pruned-Q4_K.gguf \
  --text-encoder /home/badcode/coded_it_bench/models/MiniMax-H3-GGUF/qwen3vl_32b_minimax_h3-Q4_K_M.gguf \
  --vae-model /home/badcode/coded_it_bench/models/MiniMax-H3-GGUF/vae/minimax_h3_video_vae_fp16.safetensors \
  --audio-vae-model /home/badcode/coded_it_bench/models/MiniMax-H3-GGUF/vae/minimax_h3_audio_vae_fp32.safetensors \
  --cuda-lib-dir /usr/local/cuda-12.1/lib64 \
  --max-vram-gb 18 --max-ram-gb 40 --max-gpu-temp 82 \
  --out-dir /home/badcode/coded_it_bench/runs/api_server \
  > /home/badcode/coded_it_bench/logs/h3_api_gpu1.log 2>&1 < /dev/null &
```
