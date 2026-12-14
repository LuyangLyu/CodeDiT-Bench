# `kemove` 服务器硬件现状与量化 MiniMax-H3 部署可行性记录

> 更新时间：2026-12-13（在 `kemove` / `10.81.129.61` 完成 `stable-diffusion.cpp` 编译、MiniMax-H3 GGUF 拉取与 GPU 1 实测冒烟验证后更新）

## 1. 实测硬件与当前占用

| 资源项 | 实测规格 / 当前状态 | 来源命令 |
|---|---|---|
| GPU 0 | NVIDIA GeForce RTX 3090 (24,576 MiB)：已用 **7,701 MiB**，剩余 **16,544 MiB**，温度 **77–79°C** | `nvidia-smi` |
| GPU 1 | NVIDIA GeForce RTX 3090 (24,576 MiB)：已用 **7,591 MiB**，剩余 **16,662 MiB**，温度 **77°C** | `nvidia-smi` |
| 占用进程 | 其他用户（`gaohongzhi`）各在 GPU 0/1 上运行两个进程，共占 ~7.6 GB/卡 | `nvidia-smi --query-compute-apps` |
| CPU | Intel Core i9-14900K (32 threads) | `sd-cli --list-devices` |
| 系统内存 | 总计 **62 GiB**（基线已用 ~29 GiB，可用 **32 GiB**） | `free -h` |
| 磁盘空间 | NVMe 总计 1.8 TB，下载 H3 GGUF（33.5 GB）前剩余 **286 GB** | `df -h ~` |

---

## 2. 结论更新：**已实测跑通**（基于 `stable-diffusion.cpp` + GGUF Q4_K + CPU offload）

此前基于通用 PyTorch/Diffusers 推理假设认为 16.6 GB 空闲显存会 OOM；**经实测验证**，采用 `stable-diffusion.cpp` 的图切分（auto-fit）、`--mmap`、`--offload-to-cpu` 与 `--backend te=cpu` 后，**量化 MiniMax-H3 可以在共享 RTX 3090（GPU 1，不动 `gaohongzhi` 进程）上稳定运行且无 OOM / 过热**：

1. **已验证的编译与路径配置**（`kemove:~/tools/stable-diffusion.cpp`）：
   - `/usr/bin/nvcc` 为系统旧版 CUDA 10.1，必须显式锁定 `/usr/local/cuda-12.9`（`nvcc 12.9.86` + `libcublas.so.12` + `libcublasLt.so.12` + `libcudart.so.12`）与 `-Wl,-rpath,/usr/local/cuda-12.9/lib64`。
   - Ubuntu 20.04 默认 `gcc 9.4.0` 在编译 `thirdparty/libwebp` AVX2 intrinsic 时会报错；CMake 需传 **`-DWEBP_ENABLE_SIMD=OFF`**（同时保留 WebP/WebM 支持），其余参数：`-DSD_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=86 -DGGML_CUDA_FA_ALL_QUANTS=ON`。
   - 编译产物 `build/bin/sd-cli` (159 MB) 与 `build/bin/sd-server` (161 MB) 已验证通过 `ldd` 全量链接至 CUDA 12.9。
2. **已落盘权重清单**（`kemove:~/models/MiniMax-H3-GGUF/`，走 `HF_ENDPOINT=https://hf-mirror.com` 下载，总计约 **33.5 GB**）：
   - DiT：`minimax_h3_fl2va_pruned-Q4_K.gguf`（`11 GB`）
   - 文本编码器：`qwen3vl_32b_minimax_h3-Q4_K_M.gguf`（`17 GB`）
   - 视频 VAE：`vae/minimax_h3_video_vae_fp16.safetensors`（`4.9 GB`）
   - 音频 VAE：`vae/minimax_h3_audio_vae_fp32.safetensors`（`578 MB`）

---

## 3. 实测冒烟测试数据（GPU 1 共享运行）

- **运行参数**（`CUDA_VISIBLE_DEVICES=1`）：
  `sd-cli -M vid_gen --cfg-scale 1.0 -W 640 -H 384 --fps 16 --video-frames 25 --steps 4 --seed 42 --rng cpu --backend te=cpu --offload-to-cpu --mmap --max-vram 12 --diffusion-fa --vae-tiling --temporal-tiling`
- **各阶段实测耗时**（总墙钟时间 **34.22 s**，退出码 `0`）：
  - `encode_prompt`（Qwen3-VL-32B Q4_K_M on CPU）：**3.62 s**（计算缓冲 4.69 MB RAM）
  - `sample`（DiT Q4_K，12 blocks 分段切图上卡，4 步 Euler）：**17.68 s**（计算缓冲 755.03 MB VRAM）
  - `vae_decode`（空间分块 4×2 = 8 tiles）：**10.78 s**（计算缓冲 591.52 MB VRAM）
  - `audio_vae_decode`：**1.24 s**（计算缓冲 33.03 MB VRAM）
- **显存、内存与温度峰值**（2s 连续采样 `/tmp/h3_smoke/gpu_mon.log`）：
  - GPU 1 总显存峰值：**19,686 MiB**（含已有用户进程 7,591 MiB，H3 净增约 **12,095 MiB**，仍保留 **4,567 MiB** 安全余量）
  - GPU 1 最高温度：**80°C**（可控，未触发 83°C 保护线）
  - 主机 RAM 峰值：**31,155 MiB / 64,054 MiB**（最低可用 **31,898 MiB**）
- **输出检验与视觉观察**：
  - 实际产出 `/tmp/h3_smoke/smoke.avi` 与转码 `/tmp/h3_smoke/smoke.mp4` 为 `(39, 384, 640, 3) @ 24.0 fps`（1.625s）——实测说明 MiniMax-H3 时序 VAE 会按固定对齐窗口（39 帧 / 24 fps）产出。
  - 像素统计：`min=0.0, max=1.0, mean=0.4410, std=0.2782`，相邻帧均值差分 `0.0196..0.0289`（非黑屏/非静止噪声）。
  - 视觉抽查 [smoke_sheet.png](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_smoke/smoke_sheet.png)：雪地松林与奔跑的红狐主体结构清晰可辨；4 步非蒸馏基础权重存在轻微运动重影，参考 `sd.cpp` 官方 `dgl-templates/minimax_h3/minimax-h3-text-to-av.dgl`，正式跑测应采用 **`-W 864 -H 480 --fps 24 --video-frames 56 --steps 20 --sampling-method euler --scheduler discrete`**。

---

## 4. 历史断电原因澄清与工作流边界

- **此前失联原因澄清**：2026-12-13 下午 `kemove` 失联经实验室确认**属于实验室物理断电**（非 MiniMax-H3 本身崩溃）；断电恢复后双卡 RTX 3090 完全空闲降温（`GPU 0: 24,110 MiB free, 26°C`；`GPU 1: 24,243 MiB free, 24°C`；可用内存 `60 GiB`），已有 `sd-cli` 与 4 份 H3 GGUF 权重均完好无损。
- **若本地开启 Clash Verge `Meta Tunnel`**：连接或传输请显式绑定 ZeroTier 源地址：`ssh -b 10.81.129.247 kemove` / `scp -o BindAddress=10.81.129.247`。
- **标准化调用与微服务**：
  - 本地已同步 [h3_sdcpp_runner.py](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/infra/h3_sdcpp_runner.py)，单卡安全默认护栏为 `--max-vram 12 --max-ram-gb 20 --max-gpu-temp 80`（机器独享空闲时可显式传入 `--max-vram-gb 18 --max-ram-gb 40 -W 864 -H 480 --frames 56 --steps 20`）：
    ```bash
    ~/miniconda3/envs/probe/bin/python infra/h3_sdcpp_runner.py generate \
      --task-json tasks/v1/R3d_02.json --turn-id 1 \
      --workflow D -W 864 -H 480 --frames 56 --fps 24 --steps 20 --seed 42 \
      --max-vram-gb 18 --max-ram-gb 40 --max-gpu-temp 82 --out-dir /tmp/h3_r3d02
    ```
  - HTTP 微服务（内建单卡互斥锁与 `/health`、`POST /v1/video/t2v`、`POST /v1/video/i2v`）：
    ```bash
    ~/miniconda3/envs/probe/bin/python infra/h3_sdcpp_runner.py serve --host 127.0.0.1 --port 18090
    ```
- **当前已覆盖 vs. 仍需补充的工作流矩阵**：
  - **已可在 `kemove` 直接运行**：`D`（Pure-DiT T2V）、`H1`（I2V 首帧/关键帧续写，`--init-img`）、`H3`（FL2V 首尾帧插值，`--init-img` + `--end-img`）。
  - **仍需补充权重或外部大模型卡机**：
    - `H4`（Ref2VA 多参考图文音控制）需额外拉取 `minimax_h3_ref2va_pruned` 权重；
    - `H5`/`H6`（3D 深度/边缘/骨架/姿态引导 Video-to-Video，即 `H3-ControlNet`）暂未集成进本次 `fl2va_pruned` GGUF，需通过 ComfyUI / VideoX-Fun 或大卡机部署；
    - 全量消融对比及非量化无损 DiT 视觉基线（避免 Q4 量化争议），仍建议与云端 API / 实验室大卡机对照采样。

---

## 5. 真实 4 题前沿能力边界实跑结果（`864×480` · 56 帧 · 24 fps · 20 步）

> 实跑时间：2026-12-13 19:55–20:03（`kemove` GPU 1 独享，`--max-vram-gb 18 --max-ram-gb 40 --seed 42`，结果存证于 `docs/h3_pilot/`）。

| 题目 | 阵营 / 子类 | 墙钟耗时 | 输出尺寸 | 峰值显存 | 最高温度 | 峰值主机 RAM | 客观评测 & 视觉实证结论 |
|---|---|---:|---|---:|---:|---:|---|
| **`R1_01`** | `R1_pure_code` (`R1a`) | **121.47 s** | `[56, 480, 864, 3]` | 13,186 MiB | 75°C | 2,934 MB | **失败（Pure Code 优势验证）**：公式错写为 `4/ii * sm`；仅画出 2 个静态圆（非 3 个联动本轮）；波形与下方频谱条均退化为高频锯齿/噪音带。[R1_01 接触表](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/R1_01_t1_D.png) |
| **`R2_01`** | `R2_pure_dit` (`R2a`) | **120.67 s** | `[56, 480, 864, 3]` | 13,186 MiB | 76°C | 2,946 MB | **成功（Pure DiT 优势验证）**：厨师颠勺动作自然、厨师服褶皱与表情逼真，灶台橘红火焰卷绕锅底、食材抛起与不锈钢烟罩反光高度写实。[R2_01 接触表](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/R2_01_t1_D.png) |
| **`R3a_02`** | `R3_hybrid` (`R3a`, W3) | **122.69 s** | `[56, 480, 864, 3]` | 13,186 MiB | 77°C | 2,974 MB | **部分失败（揭示 2026 边界细节）**：雪山航拍写实度高，32B 编码器成功拼出静态短词 `ALT 1,420 m` / `SPD 68 km/h`，但顶部动态罗盘序列出现 `085 085 130 130` 乱序重复且被强逆光吞没。[R3a_02 接触表](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/R3a_02_t1_D.png) |
| **`R3d_02`** | `R3_hybrid` (`R3d`, W6) | **121.99 s** | `[56, 480, 864, 3]` | 13,186 MiB | 77°C | 2,956 MB | **物理失败（Track-1 = `0.0%`）**：庭院石拱门画质流畅（`motion_smoothness=0.974`），但红球仅出现 `50%` 帧（`f=0/11/55` 消失）、高飞贴近屋顶未以地面与 1m 标杆定标、`gt_shape_rmse_norm = 0.129 > 0.08`，且地面无对应运动投影。[R3d_02 接触表](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/R3d_02_t1_D.png) |

**核心实跑 Insight**：真实量化 `MiniMax-H3` 在单卡 RTX 3090 上以约 **2 分钟/条**稳定产出（全程无 OOM、最高 `77°C`），且直接印证了课题假设——Pure DiT 在 `R2_01` 表现极强，在 `R1_01`（数学拓扑+公式）、`R3a_02`（动态 HUD 序列）与 `R3d_02`（`RigidBench` 高画质高平滑下的定量物理失真）全部暴露结构性断点。
