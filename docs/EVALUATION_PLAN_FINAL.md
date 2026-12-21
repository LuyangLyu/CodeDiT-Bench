# CodeDiT-Bench 统一评测方案定稿（v3.2：融合 `zihan` 盲评校准 + CLIP/DINOv2/光流 + RSI 反馈 + 双视频 BT-Elo）

> **对齐说明**：本方案已完整整合：
> 1. 飞书 [`261216-初版同步`](https://pa7gp3vgnod.feishu.cn/wiki/MtsZwmJ3niTCIIkelChcIdnXnGv) 的 **“混合题严禁平均蒙混、必须 AND 联合门控”** 要求；
> 2. **`zihan` 仓库 (`bigstyeeeek/Code_DiT_benchmark`)** 的 **系统盲评脱敏、防视觉注入、`0/1/2` 锚定评分、双原始视觉轴 (`graphic_clarity_raw` / `photorealism_raw`)、对称短板门控、结构化 `rsi_feedback`、跨裁判一致性审计与 Paired Bootstrap**；
> 3. **师姐要求补充的标准视频指标**：**`CLIP` 图文匹配与时序一致性、`DINOv2` 主体/首帧/跨轮一致性、稠密光流动态度与平滑度、拉普拉斯清晰度与异常帧防作弊检测**；
> 4. **组内 `Astra` 实测教训**：**1:1 ROI 局部放大板** + **AB/BA 双序盲测三轴 Pairwise BT-Elo（支持直传双原生 `.mp4`）**。

---

## 一、统一盲评架构（Pure-Code / Pure-DiT / Hybrid / RSI 共用同一把尺子）

| 层级 | 代码模块 | 评测内容与防投机机制 |
|---|---|---|
| **Track-1 确定性硬指标** | `eval/ocr_eval.py`、`eval/physics_gt.py`、`eval/trackers.py`、`eval/preservation.py` | OCR 精确匹配（兼容 `=`/`|` 空格省略与 `" \| "` 子句）+ 时间轴单调递增校验 `eval_text_order`；RK4 物理（斜坡/抛体/单摆/碰撞/弹跳）；编辑 Mask 外 `PSNR`/`SSIM`/`UCR` + `Turn 1→3` 累积漂移（支持跨分辨率对齐） |
| **标准视频基础与语义指标** | `eval/video_metrics.py` | 三种模式均计算全帧异常、Farneback 光流和 Laplacian 清晰度。默认 `auto` 尝试启用 CLIP 和 DINOv2，`full` 要求两者成功，`fast` 跳过神经指标。 |
| **Track-2A 校准盲评 VLM Judge** | `eval/vlm_judge.py`、`eval/roi_crops.py` | 提示词与图片标题自动脱敏（剥离文件名/工具名/范式标签）；防视觉 prompt 注入 (`injection_suspected`)；`0/1/2` 原子 Rubric + 独立 `graphic_clarity_raw` / `photorealism_raw`（`2d_vector_graphic` 在混合/写实题强制封顶 `photorealism_raw <= 0.20`）；同时附总览图 + `1:1 ROI` 放大图 + 多轮 `BEFORE/AFTER` 对比板；支持 **`openai_compat`（主推荐 `gpt-6.3-astra`）/ `fal` (`openai/gpt-6.3-astra`) / `gemini` (`gemini-4-carbon`，可选原生 MP4) / `anthropic` (`claude-opus-5.5`) / `file_import`** + SHA-256 缓存 + 美元预算护栏 |
| **对称短板 AND 门控 & RSI 反馈** | `eval/scoring.py` | 正交五轴 (`precision`, `presentation`, `temporal`, `seam`, `preservation`)；混合题 `presentation = min(G, R)`；$m=\min_{k\in A} s_k$、$Q=\sum w_k s_k$、$J_{\text{soft}}=m\cdot Q$；任一硬违约 / 冻结 / 注入直接 `joint_score = 0`；输出 **`rsi_feedback`**（`bottleneck_axis`、`axis_gaps`、`score_sensitivity`、`failed_rubrics`、`failed_track1_checks`、`actionable_diagnosis`）及字典序 `lexicographic_rank_key` |
| **Track-2B 双序盲测 Pairwise BT-Elo** | `eval/pairwise_elo.py` | 隐藏模型名，支持 **`--send-video` 直传双路原生 `.mp4` + `1:1 ROI` 放大板 + Track-1 证据卡**；AB/BA 交换消位置偏置；三轴独立投票 (`ctrl` / `real` / `overall`)；Bradley-Terry MLE Elo ± 1000 次 Bootstrap **95% CI** |
| **Track-3 跨裁判 & 人类校准** | `eval/compare_systems.py`、`audit/human_calibration.py`、`audit/eval_workbench.html` | `cross_judge_agreement`（Pearson $r$、Spearman $\rho$、MAE、Cohen's $\kappa$、exact/within-1）；Paired Bootstrap 95% CI + Contrast-Pair Flip 表；24 题分层人类盲标工作台 |

---

### v3.2 的 Law 1–3 融合

1. **盲评输入**。编码器只接收 RGB 帧和本轮指令。评测端用公开参考图和保护区掩码计算相似度。缓存按模型、视频与帧、提示词、掩码、参考图的内容摘要及采样位置区分，原子写入 `cache/vision_v1/`。工作流、系统名和费用不参与计算。
2. **五轴评分**。时序基线乘以 CLIP 与 DINOv2 的联合一致性。编辑轮将像素保持率与保护区 DINO 相似度取几何平均，再受 VLM 保持评分约束。首轮保持题只参与时序基线。详细定义见[评测协议](04_evaluation_protocol.md)。
3. **硬门控与反馈**。无变化编辑、语义偏题、跨轮漂移都会阻断通过。轻微亮度变化满足全部豁免条件时，原始 Track-1 失败仍可从 `failed_track1_checks` 查到。检查 `actionable_diagnosis` 时应同时查看异常帧和掩码外变化率。

`results.json` 保持 schema 1.0。全局、regime 和 subtask 的均值跳过缺失项。比较表按 Regime × System 并列展示三项独立视觉分数、其均值、融合联合得分及通过率。没有 VLM 结果时，联合得分和通过率为空。

## 二、`epsilon` 直接接入 RSI 的接口约定

1. **单轮评估并拿到结构化 `rsi_feedback`**：
   > **重要提醒**：运行任何在线 VLM 裁判前，请先复制 [`.env.example`](../.env.example) 为 `.env`，并**替换为你自己的 API 接口链接 (`VLM_API_BASE`) 与密钥 (`VLM_API_KEY`)**（`.env` 已被 `.gitignore` 忽略，严禁提交到 Git）。
   > **省钱建议**：已内置 SHA-256 磁盘缓存（`cache/vlm_judge/`、`cache/pairwise_elo/`）和预算上限 `--usd-budget`；调试阶段建议先用样例脚本的 `--only` 参数只跑 3–4 题验证（如 `python scripts/run_real_samples_eval.py --only R1_01,R1_05,R2_01,R3a_01 --vlm-backend openai_compat --arena-backend openai_compat --usd-budget 5.0`），确认无误后再扩跑全集。
   ```bash
   python -m eval.run_eval \
     --tasks tasks/v1 \
     --submissions submissions/<candidate> \
     --out reports/<candidate> \
     --video-metrics full \
     --vlm-backend openai_compat --judge-model gpt-6.3-astra --usd-budget 5.0
   ```
   *(若暂无 API Key / `torch`，显式指定 `--vlm-backend none --video-metrics fast` 仍可零费用产出 Track-1 + 光流/清晰度/异常帧 + `rsi_feedback` + `BEFORE/AFTER` & `ROI` 拼图；切原生视频裁判用 `--vlm-backend gemini --judge-model gemini-4-carbon` 并设 `VLM_SEND_VIDEO=1`；跨裁判审计用 `--vlm-backend anthropic --judge-model claude-opus-5.5`。)*
2. **候选排序（防 RSI 刷分作弊）**：直接调用 `eval.scoring.lexicographic_rank_key(result_item)`——优先 `joint_pass` 与零硬违约，再用最低短板轴 `m`、`joint_score` 与更低 `dit_pixel_fraction` / `dit_calls` 决胜。
3. **跨系统与跨裁判对比**：
   ```bash
   # 多系统能力边界表（含 Video Metrics + Paired Bootstrap 95% CI + Contrast-Pair Flip + BT-Elo）
   python -m eval.compare_systems \
     --reports reports/PureCode reports/PureDiT reports/Hybrid \
     --tasks tasks/v1 \
     --arena reports/arena/arena_results.json \
     --out reports/boundary_matrix.md

   # 盲测 1:1 ROI Pairwise Arena（主裁判 gpt-6.3-astra；也可切 --backend gemini --model gemini-4-carbon --send-video）
   python -m eval.pairwise_elo \
     --tasks tasks/v1 \
     --systems PureCode=submissions/C PureDiT=submissions/D Hybrid=submissions/H \
     --reports PureCode=reports/C PureDiT=reports/D Hybrid=reports/H \
     --out reports/arena --backend openai_compat --model gpt-6.3-astra
   ```

---

## 三、依赖说明（可选升级）

* **基础依赖（已全部通过）**：`pip install -r requirements.txt`（含 `numpy/scipy/Pillow/cv2/rapidocr_onnxruntime/jsonschema/imageio/httpx`）。
* **视觉依赖**。安装与设备匹配的 PyTorch，再运行 `pip install torch torchvision "transformers>=4.38,<6"`。无 Transformers 时可用 `open-clip-torch` 和 `timm>=1.0`。首次运行可能下载权重。
* **启用主裁判 (`gpt-6.3-astra`)**：复制 `.env.example` 为 `.env`，**手动替换为你自己的 `VLM_API_BASE`（接口链接）与 `VLM_API_KEY`（API Key）**，默认 `VLM_MODEL=gpt-6.3-astra`（支持任意 OpenAI 兼容网关，`.env` 已被 `.gitignore` 忽略）。
* **成本控制**：所有 VLM 单评与 Pairwise 投票均自动落盘缓存于 `cache/`（重跑同题零费用），并通过 `--usd-budget` / `VLM_USD_BUDGET` 限制上限；切勿在未测通小样本前直接盲跑 120 题全集。
* **可选 `fal` / `gemini` / `anthropic`**：设置对应 `FAL_KEY` / `GEMINI_API_KEY` / `ANTHROPIC_API_KEY`（`fal` 需 `pip install fal-client python-dotenv`）。
