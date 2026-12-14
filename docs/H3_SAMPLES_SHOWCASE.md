# MiniMax-H3 代表性实测样例展示（`server39` GPU 1）

> 本页汇总了 `MiniMax-H3` 在 `server39`（RTX 3090 24GB GPU 1）上跑出的 11 条代表性生成片段与 6 帧关键帧接触表，覆盖 `v1 Core` Pure-DiT 能力边界对比、Phase 1 `Ref2VA` 多参考、以及 Phase 2 `ControlNet-Union 2.0` 与局部视频 `Inpainting`。

---

## 1. Pure-DiT `v1 Core` 代表样例（6 条）

> 统一规格：`864×480 / 56 帧 / 24 fps / 20 steps`（`minimax_h3_fl2va_pruned-Q4_K.gguf`）

### 1.1 `R1_01` Turn 1（STEM 公式推导：`R1a_stem_derivation`）
- **能力边界观察**：Pure-Code 优势题；Pure-DiT 画面具有粉笔/白板质感，但精确文本 OCR 字符错误率 `Mean CER = 0.1637`、`目标命中率 = 0.0%`（Track-1 未通过）。
- 视频文件：[下载/查看 R1_01_t1.mp4](h3_samples/R1_01_t1.mp4)

![R1_01_t1](h3_samples/R1_01_t1_sheet.png)

### 1.2 `R1_05` Turn 1（精密齿轮运动学：`R1d_cad_kinematics`）
- **能力边界观察**：几何结构清晰、Track-1（`100.0%`，`Mean CER = 0`）通过；其输出也被用作下方 Phase 2 Canny ControlNet 2A 的边缘结构引导源。
- 视频文件：[下载/查看 R1_05_t1.mp4](h3_samples/R1_05_t1.mp4)

![R1_05_t1](h3_samples/R1_05_t1_sheet.png)

### 1.3 `R2_01` Turn 1（写实人物厨房翻炒：`R2a_human_acting`）
- **能力边界观察**：Pure-DiT 强项场景（火焰、热气、人物动态写实自然，无需硬性 OCR/RK4 数值约束；Track-2 VLM Judge 待评）。
- 视频文件：[下载/查看 R2_01_t1.mp4](h3_samples/R2_01_t1.mp4)

![R2_01_t1](h3_samples/R2_01_t1_sheet.png)

### 1.4 `R3a_01` Turn 1（意式浓缩 + HUD 弱耦合：`R3a_weak_layer`）
- **能力边界观察**：流体写实度高，但直接让 Pure-DiT 兼顾清晰文字 HUD 导致 OCR 目标命中率不足（Track-1 `0.0%`），适合拆分为 W3 时空分层合成。
- 视频文件：[下载/查看 R3a_01_t1.mp4](h3_samples/R3a_01_t1.mp4)

![R3a_01_t1](h3_samples/R3a_01_t1_sheet.png)

### 1.5 `R3c_01` Turn 1 & Turn 2（多轮局部编辑：纯 DiT 全局漂移对照）
- **能力边界观察**：Turn 2 要求仅局部增改蒸汽状态并保持表盘不变，但 Pure-DiT（`FL2VA` 重新推理）全屏重算发生全局漂移，实测 Turn 1→2 **相邻 `PSNR = 23.12 dB`、`UCR = 0.3015`**，Track-1 未通过；直接对比下方 3.2 的 Phase 2 局部遮罩 `Inpainting`。
- 视频文件：[R3c_01_t1.mp4](h3_samples/R3c_01_t1.mp4) ｜ [R3c_01_t2.mp4](h3_samples/R3c_01_t2.mp4)

![R3c_01_t1](h3_samples/R3c_01_t1_sheet.png)
![R3c_01_t2](h3_samples/R3c_01_t2_sheet.png)

---

## 2. Phase 1 `Ref2VA` 多主体 / 视频参考样例（2 条）

> 引擎：`minimax_h3_ref2va_pruned-Q4_K.gguf`（`sd-cli` `<Picture i>` / `<Video 1>` 标签语法）

### 2.1 `Ref2VA 1A`（双参考图融合：`864×480 / 56f / 20 steps`）
- **实测耗时**：`576.77 s`
- 视频文件：[下载/查看 Ref2VA_1A_multi_img.mp4](h3_samples/Ref2VA_1A_multi_img.mp4)

![Ref2VA_1A_multi_img](h3_samples/Ref2VA_1A_multi_img_sheet.png)

### 2.2 `Ref2VA 1B`（参考视频 + 参考图融合：`640×384 / 39f / 16 steps`）
- **实测耗时**：`245.54 s`（峰值温度 `73°C`）
- 视频文件：[下载/查看 Ref2VA_1B_vid_img.mp4](h3_samples/Ref2VA_1B_vid_img.mp4)

![Ref2VA_1B_vid_img](h3_samples/Ref2VA_1B_vid_img_sheet.png)

---

## 3. Phase 2 `ControlNet-Union 2.0` & 局部 `Inpainting` 样例（3 条）

> 引擎：ComfyUI `MiniMaxH3FunControlNetApply`（`minimax_h3_fl2va_pruned-Q4_K.gguf` + `minimax_h3_fun_controlnet_union_2.0_pruned_bf16.safetensors`，`640×384 / 39f / 16 steps`）

### 3.1 `ControlNet 2A`（Canny 边缘条件渲染，服务 W6）
- **输入边缘视频**（从 `R1_05_t1.mp4` 提取）：[ControlNet_2A_canny_input.mp4](h3_samples/ControlNet_2A_canny_input.mp4)
- **输出渲染视频**：[ControlNet_2A_gears_canny.mp4](h3_samples/ControlNet_2A_gears_canny.mp4)（实测耗时 **`86.14 s`**）

![ControlNet_2A_canny_input](h3_samples/ControlNet_2A_canny_input_sheet.png)
![ControlNet_2A_gears_canny](h3_samples/ControlNet_2A_gears_canny_sheet.png)

### 3.2 `Inpaint 2B`（右半局部遮罩重绘，服务 W5）
- **配置与指标**：基于 `R3c_01_t1.mp4` 遮罩右半区 `x >= 0.52 * W` 仅重绘青蓝色冷雾；实测耗时 **`88.05 s`**，**非遮罩左半区实测 `PSNR = 24.024 dB`、`MAE = 0.03881`**（另见统一 HTTP `/v1/video/inpaint` 冒烟测试：`61.81 s`、`PSNR = 24.105 dB`、`MAE = 0.04194`）。
- 视频文件：[下载/查看 Inpaint_2B_steam_cyan.mp4](h3_samples/Inpaint_2B_steam_cyan.mp4)

![Inpaint_2B_steam_cyan](h3_samples/Inpaint_2B_steam_cyan_sheet.png)
