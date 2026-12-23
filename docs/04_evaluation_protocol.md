# Step 4：评测方法设计（v3.3 定稿：统一盲评 × 对称短板 AND 门控 × 双序 Pairwise BT-Elo）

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
| **标准视频基础与语义指标** | `eval/video_metrics.py` | 全帧异常、Farneback 光流和 Laplacian 清晰度始终计算。默认 `auto` 对缺依赖和加载失败分别记录 `skipped_missing_dependency`、`skipped_load_error`。`fast` 跳过神经指标，`full` 要求两种编码器均成功。 |
| **Track-2A 校准盲评 VLM Judge** | `eval/vlm_judge.py`、`eval/roi_crops.py` | 提示词与图片标题脱敏；`injection_suspected` 防视觉注入；`0/1/2` 锚定评分；独立打 `graphic_clarity_raw (G)` 与 `photorealism_raw (R)`（`2d_vector_graphic` 在混合/写实题强制封顶 `R <= 0.20`）；附总览图 + `1:1 ROI` + 多轮 `BEFORE/AFTER` 对比板；支持 **`openai_compat`（主推荐 `gpt-6.3-astra`）/ `codex_cli`（本地隔离只读 `$0`）/ `fal` / `gemini` (`gemini-4-carbon`, 可选原生 MP4) / `anthropic` (`claude-opus-5.5`) / `file_import`** + `cache/` 哈希缓存 |
| **对称短板 AND 门控 & Track-2B/3** | `eval/scoring.py`、`eval/pairwise_elo.py`、`eval/compare_systems.py` | 正交五轴（`precision / presentation / temporal / seam / preservation`），混合题 `presentation = min(G, R)`，Turn-1 `preservation` Rubric 归入 `temporal`，纯表演题无精度约束时 `precision = 1.0`；$m = \min_{k \in A} s_k$、$J_{\text{soft}} = m \cdot Q$（`joint_pass`: 无硬违约且 $m \ge 0.70$ 且 $J_{\text{soft}} \ge 0.64$）；输出 `rsi_feedback` + `lexicographic_rank_key`；AB/BA 三轴 (`ctrl / real / overall`) BT-Elo ± 1000× Bootstrap 95% CI；`--cross-judge` 计算跨裁判 $r / \rho / \kappa$ |

---

## 3. v3.3 视觉指标与融合规则

### 盲评、违约与排序

`seam_0_10` 越高，融合越自然。0–2 分表示明显抠图、悬浮贴片或光照错位，3–4 分有边缘光晕，5–6 分有轻微瑕疵，7–8 分边缘和光照自然，9–10 分要求反射和阴影也随场景联动。v3.3 重新生成盲评缓存。

以 `base = m × Q` 为基础分，按不同违约项计数 n。出现 `is_blank_or_corrupt`、`is_frozen_static` 或 `injection_suspected` 时得零分。其余违约按 `min(0.60, base × 0.75^n)` 计分，无违约保留基础分，均保留四位小数。只有无违约、m ≥ 0.70 且最终分 ≥ 0.64 才通过。RSI 依次优先通过、无致命违约、最终分高、违约少、短板分高、DiT 像素占比低、调用少。因果联动检查仍按任务启用。

### OCR 与冻结检测

OCR 和顺序检查按每秒约 3 帧均匀采样，含首尾，取 16–24 帧且不超过总帧数。对归一化文本计算目标与任意连续子串的最小 CER。仅对失败的 `text` 项复核，局部置信度低于 0.85 或 CER 大于 0.45 时，盲评转录达到原容差才可修正。` | ` 分隔的多段可分别匹配，各段均须达标。保留本地结果后重算 Track-1，通过复核不能修正顺序。

需要运动的镜头须同时满足两项才判冻结。相邻帧通道差超过 6 的像素占比低于 0.005% 时记静止，静止比例达到 95% 或最长连续段达到 90% 即命中。跨约半秒（最多四分之一片长）分别用 8、0.008%、88%、85%。这样可区分缓慢蒸汽和仅首尾闪动的静帧。

### 正式评测

Python 接口与命令行默认 `auto`。若 `summary.md` 提示跳过 CLIP/DINOv2，用 `--video-metrics auto` 或 `full` 补测。随后用 `python -m eval.pairwise_elo --send-video` 配合任务、系统、输出目录和裁判参数，结合 Track-1、原尺寸 ROI 和双视频检查贴片漂浮、闪烁、微抖、光照与身份漂移。`send_video_requested` 记录请求，`media_mode` 记录实际模式。仅所有配对都使用双视频时汇总为 `native_dual_video`，否则汇总为 `static_plate`，逐对结果见 `arena_results.json`。

### CLIP 与 DINOv2 输入与采样

在 N 帧上均匀采样 `min(N, max(16, min(32, round(N / max(fps, 1e-6) * 4))))` 帧，包含首尾帧。CLIP 按 45 词窗口、30 词步长分块。Transformers 对超出上下文长度的部分继续分块，相邻 token 块重叠四分之一上下文长度。各块向量先 L2 归一化，平均后再次归一化。

- `clip_text_cosine` 与 `clip_text_video_sim` 均为帧与文本的原始余弦均值。CLIPScore 为 `clip(2.5 × max(cosine, 0), 0, 1)`。分数低于 0.30 触发 `clip_semantic_mismatch`。编辑轮的 `clip_edit_shift` 为本轮指令与编辑后、编辑前视频的原始余弦均值之差。
- 分别对 CLIP 图像和 DINOv2 CLS 向量计算一致性。从第二个样本起，每帧与前帧、首帧的余弦各截断到 [0,1]，两者等权平均后再跨帧平均，得到 CLIP-Frame 和 DINO-Subj。相邻帧均值及最小值单列。`dino_drift_end` 为 1 减首尾帧原始余弦，`dino_first_frame_consistency` 保留所有采样帧对首帧的平均余弦。
- 对任务引用且通过 SHA-256 校验的公开 image 资产，按 ID 中的 start 或 end 分别取首帧或末帧 CLS 余弦，其余取采样帧最大值。报告逐图值和资产均值，无图时均值为空。

### 时序与保护区

时序基线 L 优先取 [0,1] 内的 `temporal_coherence_raw`，否则取运动平滑度。首轮有保持 rubric 时，将其均分与 L 等权平均。两种编码器都成功时，V 为两种相邻一致性均值的 70% 加两种首帧锚定一致性均值的 30%，时序分为 L × V。缺少 V 时沿用 L。若 DINO 和 CLIP 相邻最小值分别低于 0.65 和 0.75，再乘 0.75。像素跳变再乘 0.5。空白、损坏或冻结标记使时序分归零并触发硬违约。

每次跨轮比较最多取 16 对同进度帧。DINOv2 将整幅图缩放到正方形，关闭中心裁切，移除 CLS 和寄存器 token 后逐位置比较。优先用管理方提供的 `edit_mask`，否则仅排除面积不超过 35% 的局部变化。用 BOX 缩放保护掩码，保护比例至少一半的 patch 参与平均，无合格 patch 时比较全部。先求每帧平均余弦，再报告帧均值和最低值。第 3 轮起另比较首轮与当前轮。

- 全帧 UCR < 0.002 且 PSNR > 50 dB 判为疑似未编辑，Track-1 失败并触发 `noop_edit`。
- 像素保持率取 1 减掩码外 UCR，有累计检查时用较差值。与非负 DINO-Pres 取几何平均。有 VLM 保持评分时取两者较小值。缺少 DINO 时沿用原有像素和 rubric 评分。
- 仅当失败原因只有掩码外 PSNR 轻微下降，且 PSNR ≥ 24 dB、最差帧 UCR 未超限、无疑似未编辑或累计漂移、DINO-Pres ≥ 0.92、VLM 保持分 ≥ 0.75，才免除该项硬违约。原始检查与通过率保持不变。
- 上一轮或首轮到当前轮的保护区平均相似度低于 0.80，分别触发 `dino_preservation_drift` 或 `cumulative_drift`。参考图相似度单列诊断。

### 因果联动忠实度（Coupled Causality，`eval/causality.py`）

针对深层 Code × DiT 融合任务（含 `coupled_response` 约束或 `causality` Rubric 的轮次），动态激活第 6 个正交解耦轴 `causality`（默认权重 `0.15`，其余活跃轴按比例归一化；不含该约束的既有任务权重保持 `0.0`，向后兼容）：

- **Track-1 确定性因果校验（`$0`）**：对比编辑前后帧在 `response_region`（物理/光影/流体等次生响应区）与 `invariant_region`（无关保真区）的耦合响应，支持 `brightness_shift`、`luminance_gradient_flip`（如光源移动后阴影质心反向偏移）、`motion_energy_increase`（如速度翻倍后水花/尾流动态能量放大）、`color_shift`、`regional_change` 五类校验。
  - 若仅浅层贴图/改代码层而高熵区纹丝不动，触发硬违约 **`decoupled_static_response`**；
  - 若次生响应方向与物理规律相反，触发 **`causal_direction_mismatch`**；
  - 若靠全屏 DiT 重绘导致无关区漂移或选择性不足，触发 **`causal_locality_drift`**。
- **Track-2A 盲评 VLM 互补**：`build_rubric_prompt` 自动追加盲评因果联动核查并解析 `causality_0_10` 与 `causality` 维度 Rubric，取 Track-1 连续分与 VLM 评分的较小值进入对称短板 AND 门控及 `rsi_feedback`。

## 4. 公平性与可复现约束

- **网络无关效率代理（不混入能力分）**：仅记录确定性重算代价 `dit_calls`、`dit_pixel_fraction`、`frames_reused_from_prev_turn`，仅在 `lexicographic_rank_key` 同分决胜时使用。
- **人类校准与工作台**：[`audit/eval_workbench.html`](../audit/eval_workbench.html) 与 [`audit/human_calibration.py`](../audit/human_calibration.py) 提供 24 题分层盲标与人工 Pairwise BT-Elo 回收，目标 Krippendorff's $\alpha \ge 0.80$。
