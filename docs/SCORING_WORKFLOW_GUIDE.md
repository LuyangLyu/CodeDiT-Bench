# CodeDiT-Bench v3.3 完整评分流程与实操指南（组内速查版）

> 一句话定位：**同一套零泄漏题库 + 同一把盲评尺子，同时回答四个问题——「按要求画准了没有（Track-1 + `precision`）？局部放大真不真（`G`/`R` + `1:1 ROI`）？最弱短板卡在哪（对称 AND 门控 + `rsi_feedback`）？两条路线放到一起盲测谁赢（AB/BA 三轴 `BT-Elo`）？」**
>
> 完整协议与数学定义见 [`EVALUATION_PLAN_FINAL.md`](EVALUATION_PLAN_FINAL.md) 与 [`04_evaluation_protocol.md`](04_evaluation_protocol.md)。

---

## 1. 全流程一图看懂

```mermaid
flowchart LR
    A["1. 零泄漏清单<br/>tasks/seed (8) / v1 (60) / v1_full (120)<br/>manifest_public.jsonl"] --> B["2. 参评系统生成视频<br/>Pure-Code / Pure-DiT / Hybrid / RSI"]
    B --> C["3. 标准提交物<br/>submission.json + .mp4"]
    C --> D["4a. Track-1 确定性硬算<br/>OCR+时序 / 5类RK4物理 / Mask外PSNR&amp;UCR"]
    C --> E["4b. 视频指标 video_metrics.py<br/>光流 / 清晰度 / 黑冻跳 + 默认 auto 尝试 CLIP&amp;DINOv2"]
    C --> F["4c. 盲评 Track-2A (gpt-6.3-astra)<br/>总览 + 1:1 ROI + BEFORE/AFTER<br/>(支持 codex_cli 本地零费用)"]
    D & E & F --> G["5. 对称短板 AND 门控<br/>J_soft = min(axes) * weighted_sum<br/>输出 rsi_feedback &amp; lexicographic_rank_key"]
    B --> H["4d. Track-2B 双序盲测 Arena<br/>AB/BA 消偏 + Ctrl/Real/Overall 三轴 BT-Elo"]
    D -.客观证据卡.-> H
    G & H --> I["6. compare_systems.py &amp; eval_workbench.html<br/>Paired Bootstrap + Contrast Flip + 跨裁判审计"]
```

---

## 2. API 配置与省钱说明（必读）

1. **替换你自己的接口链接与密钥**：
   - 将仓库根目录 [`.env.example`](../.env.example) 复制为 `.env`；
   - **手动替换 `VLM_API_BASE`（你的 OpenAI 兼容网关链接）与 `VLM_API_KEY`（你的 API Key）**，默认 `VLM_MODEL=gpt-6.3-astra`；
   - `.env` 已被 `.gitignore` 忽略，**严禁提交真实 Key**。
2. **本地零费用替代方案**：若本机已安装并登录 Codex CLI，可直接传 `--vlm-backend codex_cli --judge-model gpt-6.3-astra`，脚本会在仓库外隔离只读临时目录中调用，`$0` 费用且严格盲评。
3. **防重复扣费**：所有单评与 Pairwise 投票自动写入 `cache/vlm_judge/` 与 `cache/pairwise_elo/`（SHA-256 哈希缓存）；配合 `--usd-budget` 与样例脚本 `--only` 先测 3–4 题再扩跑。

---

### v3.3 复核顺序

1. 先看 `summary.md` 的跳过提示。Python 调用也默认 `auto`。正式评测确认 CLIP 和 DINOv2 均成功，再用下表的 `--send-video` 命令检查闪烁、微抖、漂浮贴片、光照和身份变化。核对 `arena_summary.md` 中原生双视频配对数。Gemini 或 OpenAI 兼容后端要求两个文件各不超过 18 MiB，否则使用 `static_plate`。
2. OCR 均匀采样 16–24 帧，短片不足 16 帧则全取。子串 CER 忽略外围标签。对照 `local_mean_cer` 和 `vlm_cross_verified_targets`，仅低置信度（<0.85）或严重误读（CER >0.45）能通过盲评转录复核。高置信度近似拼写错误和顺序失败仍保留。
3. `seam_0_10` 从 0 分明显贴片到 10 分完全融合。锁机位指针和蒸汽要同时查看相邻帧和约半秒跨度的 `strided_frozen_ratio`，两种时间尺度均静止才判冻结。
4. 任一违约都阻止通过。空白或损坏、冻结、疑似注入使总分归零。其他违约每项乘 0.75，结果最高 0.60。RSI 先看通过和致命违约状态，再比较折后分。无违约仍需短板 ≥ 0.70、总分 ≥ 0.64。

### v3.3 视觉运行与读表

- 默认 `--video-metrics auto`，首次使用可能下载模型。仅需基础指标时指定 `fast`。正式对比建议所有系统统一用 `full`，任一模型失败即停止。可先安装 `pip install torch torchvision "transformers>=4.38,<6"`。
- `--clip-model`、`--dino-model`、`--vision-device` 优先于 `.env` 中的 `BOUNDARY_CLIP_MODEL`、`BOUNDARY_DINO_MODEL`、`BOUNDARY_VISION_DEVICE`。默认模型为 `openai/clip-vit-base-patch32` 和 `facebook/dinov2-base`，自动优先 CUDA，CPU 可显式指定。缓存目录为 `cache/vision_v1/`。
- 先看每条记录的 `video_metrics.clip.status` 和 `dino.status`。核对 `vision.sample_indices`、`temporal_vision_score` 和 `vision_abrupt_subject_drop`。编辑轮再看 `dino_preservation_min`、最差帧 UCR 和 `noop_suspected`。亮度豁免保留原始失败项。
- 系统比较表中的 **Vision Mean** 是 CLIPScore、CLIP-Frame 和 DINO-Subj 三项均值的算术平均，缺项显示空值。**Joint Score** 和 **Joint Pass** 使用融合后的五轴及硬门控结果。没有 VLM 时两项均待评。

## 3. 组内一键实操命令速查

| 你想做什么 | 直接运行命令（在 `CodeDiT-Bench/` 根目录） |
|---|---|
| **生成零泄漏公开清单 & 8 题 `seed`** | `python scripts/build_public_manifests.py` |
| **静态验题 + 零泄漏校验 + 单元测试** | `python validate.py --split all`<br/>`python test_eval.py` |
| **单系统零费用评估（Track-1 + 光流 + `rsi_feedback`）** | `python -m eval.run_eval --tasks tasks/seed --submissions submissions/sysA --out reports/sysA --video-metrics fast` |
| **挂接 `gpt-6.3-astra` 产出完整 `Joint Pass`（需 `.env`）** | `python -m eval.run_eval --tasks tasks/seed --submissions submissions/sysA --out reports/sysA --video-metrics full --vlm-backend openai_compat --judge-model gpt-6.3-astra --usd-budget 5.0` |
| **本地隔离只读 `codex_cli` 零费用盲评** | `python -m eval.run_eval --tasks tasks/seed --submissions submissions/sysA --out reports/sysA --vlm-backend codex_cli --judge-model gpt-6.3-astra` |
| **只跑 4 个真实 H3 样例小闭环** | `python scripts/run_real_samples_eval.py --only R1_01,R1_05,R2_01,R3a_01 --vlm-backend openai_compat --arena-backend openai_compat --video-metrics full --send-video --usd-budget 5.0` |
| **跑多系统盲测 Pairwise Arena + 三轴 BT-Elo** | `python -m eval.pairwise_elo --tasks tasks/v1 --systems PureCode=submissions/C PureDiT=submissions/D Hybrid=submissions/H --reports PureCode=reports/C PureDiT=reports/D Hybrid=reports/H --out reports/arena --send-video --backend openai_compat --model gpt-6.3-astra` |
| **跨系统能力边界矩阵（含 Bootstrap CI & Flip 表）** | `python -m eval.compare_systems --reports reports/C reports/D reports/H --tasks tasks/v1 --arena reports/arena/arena_results.json --out reports/boundary_matrix.md` |
| **跨裁判一致性审计（如 Astra vs Opus）** | `python -m eval.compare_systems --cross-judge reports/sysA_astra reports/sysA_opus --out reports/cross_judge.md` |
| **重建交互式工作台 `eval_workbench.html`** | `python audit/build_eval_workbench.py` |
