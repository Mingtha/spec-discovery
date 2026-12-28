# spec-discovery

面向复杂或历史代码库的重构前**功能、架构与 UI/UX 规格逆向梳理** Agent Skill。不限编程语言与 UI 框架（ArkTS、React、Vue、Flutter、SwiftUI、Jetpack Compose 等），核心目标只有一件事：**结合项目源码与人工补充的截图，把规格梳理得足够清晰、无歧义，作为重构的唯一依据。**

## 为什么需要它

面对耦合深、文档缺失的老项目，直接让 AI 总结代码往往会踩四个坑：把历史 Bug 当成正式需求、用“约/临界区/各自范围”糊弄关键数值、靠看截图硬猜像素和色值、跨多轮对话后前后口径打架。

`spec-discovery` 通过一套结构化流程与配套脚本解决这些问题：

- **证据优先、拒绝脑补**：每条规则与样式数值必须附带代码定位（`file:line` 或资源 Token）和置信度标签（`[CONFIRMED]` / `[INFERRED]` / `[UNKNOWN]`），并与重构决策（`[KEEP]` / `[FIX]` / `[DROP]` / `[TBD]`）分离。
- **反模糊常量规则**：禁止“约 N 个”“临界区域”等模糊表述，强制提取精确常量、单位（`vp`/`dp`/`px`/`%`/`ms`）与开闭区间（`<` / `<=`），拿不到的显式标 `[UNKNOWN]`。
- **代码取真值 + 截图做视觉锚点**：从代码和资源表抽取精确宽高、间距、圆角与浅深色 Token，用脚本在截图上叠加清晰编号（`1`、`2`、`3`）与规格表一一对应；动态计算尺寸交由 Layout Inspector 补测，绝不目测像素。
- **跨文件端到端因果链**：核心交互强制走通 `触发 -> 状态变更 -> 副作用（事件总线/引擎/存储/网络） -> 下游 UI 回流`，防止遗漏隐式联动。
- **双视图交付**：梳理阶段以磁盘 `specs/` 目录作为跨轮次唯一事实来源，全部锁定后导出干净可读的 `specs/FINAL-SPEC.md` 正式重构规格书。

## 仓库结构

```text
spec-discovery/
├── SKILL.md                         # 核心工作流与强约束规则（精简版）
├── references/
│   ├── spec-template.md             # 总览、全局规则、模块审查稿与正式稿模板
│   └── ux-ui-checklist.md           # 视觉抽取、六态覆盖、并发中断与烂代码排查清单
└── scripts/
    ├── annotate_screenshot.py       # 给 UI 截图自动叠加编号气泡与选区框
    └── lint_spec.py                 # 规格文档自动质检（模糊词 / 缺失标签 / 未决 TBD）
```

## 安装与使用

### 方式一：通过 Agent Skills CLI 安装

```bash
npx skills add Mingtha/spec-discovery
```

### 方式二：通过 GitHub CLI 克隆到技能目录

将本仓库克隆到你的 AI 编程助手对应的 skills 目录中（例如 `.claude/skills/spec-discovery/` 或 `.cursor/skills/spec-discovery/`）：

```bash
gh repo clone Mingtha/spec-discovery
```

### 触发示例

- **梳理全局骨架**：
  > 请使用 `spec-discovery` 技能，先梳理这个项目的目录结构、入口、全局状态、资源 Token 和模块清单，给我一个分模块审计顺序。
- **按模块结合截图梳理规格**：
  > 请使用 `spec-discovery` 技能，结合这部分页面代码、资源文件和这几张真机截图，梳理该模块的完整功能规格、UX 尺寸颜色表和待人工确认清单。

## 四阶段工作流

1. **Phase 1：全局骨架与 Token 索引** — 建立 `specs/00-project-overview.md`、`01-global-rules.md`、`02-design-tokens.md`，明确模块审计顺序。
2. **Phase 2：单模块功能与 UX 提取** — 梳理外部契约与冲突优先级、端到端因果链、带编号截图的尺寸颜色表、六态与并发中断矩阵、持久化 Schema，并运行 `lint_spec.py` 自检。
3. **Phase 3：盲区核对（人机闭环）** — 仅抛出 3–5 个高影响人工核对题（以及必要的动态尺寸/交互录屏确认），逐项拍板 `[KEEP]` / `[FIX]` / `[DROP]`。
4. **Phase 4：锁定基线与导出正式稿** — 严格模式下复检零 `[TBD]` 后锁定模块；全部锁定后生成去除审查噪声的 `specs/FINAL-SPEC.md`。

## 配套脚本说明

### 1. 截图自动编号标注（`scripts/annotate_screenshot.py`）

依赖：`Pillow`（`pip install pillow`）

```bash
python3 scripts/annotate_screenshot.py input.png callouts.json specs/assets/page-annotated.png
```

`callouts.json` 示例（支持像素整数或 `[0.0, 1.0]` 归一化坐标）：

```json
[
  {"id": 1, "box": [20, 40, 320, 100], "label": "Header Bar"},
  {"id": 2, "point": [0.5, 0.85], "label": "Primary CTA"}
]
```

### 2. 规格文档质检（`scripts/lint_spec.py`）

无第三方依赖，仅需 Python 3：

```bash
# 草稿阶段检查模糊词与缺失置信度标签
python3 scripts/lint_spec.py specs/modules/toolbar-spec.md

# 锁定前严格模式（额外校验零残留 [TBD]）
python3 scripts/lint_spec.py specs/modules/toolbar-spec.md --strict
```
