# spec-discovery

面向复杂或历史代码库的重构前**业务、功能与 UI/UX 规格逆向梳理** Agent Skill。不限编程语言与 UI 框架（ArkTS、React、Vue、Flutter、SwiftUI、Jetpack Compose 等），核心目标只有一件事：**结合项目源码与人工补充的截图，把规格梳理得足够清晰、无歧义，作为重构的唯一依据。**

## 为什么需要它

面对耦合深、文档缺失的老项目，直接让 AI 总结代码往往会踩四个坑：把历史 Bug 当成正式需求、用“约/临界区/各自范围”糊弄关键数值、靠看截图硬猜像素和色值、跨多轮对话后前后口径打架。

`spec-discovery` 通过一套结构化流程与配套脚本解决这些问题：

- **业务优先、旧实现分离**：按**业务能力 / 功能域**（而非源码文件名）组织规格，正文使用产品与 UX 语言描述“系统做什么、长什么样”；将旧架构内部细节（全局状态键、框架装饰器、事件总线、定时器、平台桥接、埋点与废弃代码）隔离到 `specs/99-legacy-migration-notes.md`，主规格仅在证据列保留 `file:line`。
- **二级界面强制展开**：每个弹窗、浮层、下拉菜单、子面板或子工具都必须单独展开业务规则、控件选项、精确参数范围与 UX 规格，严禁一句话折叠进父模块后直接标记 `LOCKED`。
- **100% 范围覆盖与自动推进**：Phase 1 扫描目标范围内的全部目录与文件，建立 `specs/00-feature-map.md` 覆盖映射表；每次人工确认并锁定一个业务域后自动推进下一个 `PENDING` 域，严禁在仍有未完成域或缺少 `FINAL-SPEC.md` 时提前宣称梳理完成。
- **证据优先、拒绝脑补**：每条规则与样式数值必须附带代码定位（`file:line` 或资源 Token）和置信度标签（`[CONFIRMED]` / `[INFERRED]` / `[UNKNOWN]`），并与重构决策（`[KEEP]` / `[FIX]` / `[DROP]` / `[TBD]`）分离。
- **反模糊常量规则**：禁止“约 N 个”“临界区域”等模糊表述，强制提取精确常量、单位（`vp`/`dp`/`px`/`%`/`ms`）与开闭区间（`<` / `<=`），拿不到的显式标 `[UNKNOWN]`。
- **强制视觉截图门禁**：从代码和资源表抽取精确宽高、间距、圆角与浅深色 Token，用脚本在截图上叠加清晰编号（`1`、`2`、`3`）与规格表一一对应；所有含可见 UI 的业务域在锁定前必须完成标注配图，未提供截图时标记 `[NEEDS_SCREENSHOT]` 并向用户补图，仅在用户明确豁免时记录 `[VISUAL_SKIPPED]`。动态计算尺寸交由 Layout Inspector 补测，绝不目测像素。
- **跨文件端到端因果链**：核心交互强制走通 `触发 -> 状态变更 -> 副作用（事件总线/引擎/存储/网络） -> 下游 UI 回流`，再翻译为用户可见的业务规则，防止遗漏隐式联动。
- **双视图交付**：梳理阶段以磁盘 `specs/` 目录作为跨轮次唯一事实来源，100% 业务域锁定后导出干净可读的 `specs/FINAL-SPEC.md` 正式重构规格书。

## 仓库结构

```text
spec-discovery/
├── SKILL.md                         # 核心工作流与强约束规则（精简版）
├── references/
│   ├── spec-template.md             # 功能域索引、全局规则、迁移附录、域审查稿与正式稿模板
│   └── ux-ui-checklist.md           # 业务分离、二级界面展开、视觉门禁、六态与并发排查清单
└── scripts/
    ├── annotate_screenshot.py       # 给 UI 截图自动叠加编号气泡与选区框
    └── lint_spec.py                 # 规格文档自动质检（模糊词 / 标签 / TBD / 配图门禁 / 覆盖门禁）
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

1. **Phase 1：全量功能域映射与 Token 索引** — 扫描全部目录与文件，建立 `specs/00-feature-map.md`、`01-global-rules.md`、`02-design-tokens.md` 及隔离旧实现细节的 `99-legacy-migration-notes.md`。
2. **Phase 2：按业务域深度审计（含二级界面与视觉门禁）** — 编写 `specs/domains/<domain>-spec.md`，完整展开外部契约与优先级、业务流程、所有二级弹窗/菜单、带编号标注截图（或 `[NEEDS_SCREENSHOT]`）的尺寸颜色表、六态与并发中断矩阵，并运行 `lint_spec.py` 自检。
3. **Phase 3：盲区核对与补图请求（人机闭环）** — 抛出 3–5 个高影响业务/意图核对题，并明确列出待补充截图清单（或请用户确认 `[VISUAL_SKIPPED]`），逐项拍板 `[KEEP]` / `[FIX]` / `[DROP]`。
4. **Phase 4：锁定、自动推进与正式稿交付** — 运行 `lint_spec.py --strict` 通过后锁定当前域并更新 `00-feature-map.md`，若有 `PENDING` 域则自动继续审计；全部 100% 锁定并通过 `00-feature-map.md --strict` 校验后，导出干净可读的 `specs/FINAL-SPEC.md`。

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
python3 scripts/lint_spec.py specs/domains/toolbar-spec.md

# 锁定前严格模式：额外校验零残留 [TBD]、视觉截图门禁（无 [NEEDS_SCREENSHOT] 且存在嵌入配图或 [VISUAL_SKIPPED]）
python3 scripts/lint_spec.py specs/domains/toolbar-spec.md --strict

# 全部收口前严格校验功能域索引：确保无 PENDING / DRAFT 遗漏域（100% 覆盖）
python3 scripts/lint_spec.py specs/00-feature-map.md --strict
```
