# Step 4：评测方法设计（v3 定稿：统一盲评 × 对称短板 AND 门控 × 双序 Pairwise BT-Elo）

> 完整落地接口与 RSI 接入约定见 [`EVALUATION_PLAN_FINAL.md`](EVALUATION_PLAN_FINAL.md)。本协议已整合飞书 `261216-初版同步` 的 **严格 AND 联合门控**、`zihan` 仓库的 **零泄漏清单 / 盲评脱敏 / 防注入 / 对称短板门控 / `rsi_feedback` / `codex_cli` / 跨裁判一致性**，以及组内要求的 **`CLIP / DINOv2 / 光流 / 清晰度`** 与 **1:1 ROI + 双序盲测 BT-Elo**。

---

## 1. 为什么传统评测会误判 Code vs. DiT？

1. **RigidBench（`arXiv:2608.15555`）**：纯 DiT 的像素平滑度与 3D 物理误差强正相关——只看画面流畅会把“好看但做错”的 DiT 排到前面。
2. **CodingVBench（`arXiv:2611.36927`）**：传统写实向指标会误杀纯矢量 Code 渲染视频，同时放过未完成逻辑动作的扩散视频。
3. **组内实测教训**：
   - **混合题严禁平均分蒙混**：高真实感 + 错文字/错物理，必须走严格 AND / 短板门控；
   - **单评绝对分易同分**：必须搭配 **AB/BA 双序盲测 Pairwise + Bradley-Terry Elo**；
   - **缩略图稀释质感**：必须附带 **`1:1` 原生分辨率 ROI 裁剪特写**。

---

## 2. 统一盲评五层架构

| 层级 | 核心模块 | 关键设计 |
|---|---|---|
| **生成侧零泄漏契约** | `tasks/{seed,v1,v1_full}/manifest_public.jsonl` | 剥离 `regime / subtask / axes / metrics / constraints / rubrics / physics_ref / frontier_failure_analysis / hypothesis`，仅暴露自然语言指令、保留说明与验证资产 |
| **Track-1 确定性硬指标** | `eval/ocr_eval.py`、`eval/physics_gt.py`、`eval/trackers.py`、`eval/preservation.py` | OCR 精确匹配 + `eval_text_order` 时序校验；5 类 RK4 物理真值（斜坡/抛体/单摆/碰撞/弹跳）；编辑 Mask 外 `PSNR / SSIM / UCR` + `Turn 1→3` 累积漂移（跨分辨率自动对齐） |
| **标准视频基础 & 语义指标** | `eval/video_metrics.py` | `fast`（零下载必跑）：黑/冻结/跳变检测、Farneback 稠密光流动态度与平滑度、Laplacian 清晰度；`full / auto`：可选 `CLIP` 图文/时序相似度 + `DINOv2` 主体/首帧/跨轮一致性（缺依赖如实报 `skipped_missing_dependency`） |
| **Track-2A 校准盲评 VLM Judge** | `eval/vlm_judge.py`、`eval/roi_crops.py` | 提示词与图片标题脱敏；`injection_suspected` 防视觉注入；`0/1/2` 锚定评分；独立打 `graphic_clarity_raw (G)` 与 `photorealism_raw (R)`（`2d_vector_graphic` 在混合/写实题强制封顶 `R <= 0.20`）；附总览图 + `1:1 ROI` + 多轮 `BEFORE/AFTER` 对比板；支持 **`openai_compat`（主推荐 `gpt-6.3-astra`）/ `codex_cli`（本地隔离只读 `$0`）/ `fal` / `gemini` (`gemini-4-carbon`, 可选原生 MP4) / `anthropic` (`claude-opus-5.5`) / `file_import`** + `cache/` 哈希缓存 |
| **对称短板 AND 门控 & Track-2B/3** | `eval/scoring.py`、`eval/pairwise_elo.py`、`eval/compare_systems.py` | 正交五轴（`precision / presentation / temporal / seam / preservation`），混合题 `presentation = min(G, R)`，Turn-1 `preservation` Rubric 归入 `temporal`，纯表演题无精度约束时 `precision = 1.0`；$m = \min_{k \in A} s_k$、$J_{\text{soft}} = m \cdot Q$（`joint_pass`: 无硬违约且 $m \ge 0.70$ 且 $J_{\text{soft}} \ge 0.64$）；输出 `rsi_feedback` + `lexicographic_rank_key`；AB/BA 三轴 (`ctrl / real / overall`) BT-Elo ± 1000× Bootstrap 95% CI；`--cross-judge` 计算跨裁判 $r / \rho / \kappa$ |

---

## 3. 公平性与可复现约束

- **网络无关效率代理（不混入能力分）**：仅记录确定性重算代价 `dit_calls`、`dit_pixel_fraction`、`frames_reused_from_prev_turn`，仅在 `lexicographic_rank_key` 同分决胜时使用。
- **人类校准与工作台**：[`audit/eval_workbench.html`](../audit/eval_workbench.html) 与 [`audit/human_calibration.py`](../audit/human_calibration.py) 提供 24 题分层盲标与人工 Pairwise BT-Elo 回收，目标 Krippendorff's $\alpha \ge 0.80$。
