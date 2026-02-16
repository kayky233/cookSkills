---
name: howtocook-recipes
description: 中文菜谱/做菜助手（基于 HowToCook 离线快照）。当用户想“做某道菜/查菜谱/按食材找菜/生成步骤清单/生成购物清单/问做法细节”时使用。支持按菜名或食材关键词搜索菜谱，读取指定菜谱的原料与步骤，并把结果整理成可执行的烹饪步骤。
---

# HowToCook 菜谱技能（离线快照）

## 资源结构

- `references/recipes_index.json`：菜谱索引（菜名、分类、路径、部分原料）
- `assets/howtocook-snapshot/dishes/`：HowToCook 仓库的 `dishes/` 离线快照（固定版本）
- `scripts/search_recipes.py`：搜索索引（按菜名/食材/关键词）
- `scripts/extract_recipe.py`：提取单个菜谱 Markdown，并解析原料/步骤

## 工作流（建议）

1. **澄清目标**：做什么菜？几个人？有没有忌口/过敏？设备条件（烤箱/空气炸锅/电饭煲等）？
2. **找菜**：
   - 需要“按名字找”：运行 `scripts/search_recipes.py --name <菜名片段>`
   - 需要“按食材找”：运行 `scripts/search_recipes.py --ingredient <食材>`
   - 需要“模糊搜索”：运行 `scripts/search_recipes.py --query <关键词>`
3. **让用户确认**：返回 Top 5 结果（菜名 + 分类 + path + 关键原料）。
4. **提取菜谱**：对用户选中的 `path` 运行 `scripts/extract_recipe.py`。
5. **输出整理**（中文）：
   - 原料清单（分“必备/可选”尽量依据原文结构）
   - 步骤清单（按顺序编号、每步尽量短）
   - 关键提示（火候/时间/安全 WARNING）
   - 可选：生成购物清单（把原料按“蔬菜/肉禽蛋/调味品”等简单分组）

## 运行示例

在技能目录下：

- 搜索：
  - `python scripts/search_recipes.py --index references/recipes_index.json --query "番茄" --limit 10`
  - `python scripts/search_recipes.py --index references/recipes_index.json --ingredient "鸡蛋" --limit 10`

- 提取：
  - `python scripts/extract_recipe.py --root assets/howtocook-snapshot/dishes --path aquatic/红烧鱼.md`

## 注意

- 本技能使用离线快照，**不自动更新**。如需升级版本：用新快照替换 `assets/howtocook-snapshot/` 并重新生成 `references/recipes_index.json`。
