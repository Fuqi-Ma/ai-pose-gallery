# AI 角色写真图库 · ai-pose-gallery

一个 **WorkBuddy 插件 + 技能**：把 [ai-pose-gallery](https://ai-pose-gallery.anhao.app/) 的 7,162+ 条 **角色卡 / 姿势 / 服装 / 人像** 参考接入 WorkBuddy，说一句「随机抽一套生成一张写真」，它会自动抽取三张参考图、组装生图提示词、调用图像生成并检查交付。

A WorkBuddy plugin + skill that turns a one-line request into a finished photoshoot: it draws a random (or keyword-picked) set of pose, outfit and portrait references from the [ai-pose-gallery](https://ai-pose-gallery.anhao.app/) MCP, assembles the multi-image prompt and generates the photo.

## 特性

- **随机 / 指定两种玩法**：随机抽一套（人像 + 服装 + 姿势），或按「旗袍」「坐姿」「狼尾短发」这类关键词检索后指定组合。
- **连接器 + 技能双交付**：`ai-pose-gallery` 远程 MCP（只读、免 API Key、免授权）+ `ai-pose-studio` 技能（完整流程与质检清单）。
- **自带兜底脚本**：连接器未启用时，技能可用 `pose_mcp.py` 直连同一公开端点，仅依赖 Python 标准库。
- **默认 SFW**，不主动开启成人向内容。
- 也支持「角色设定卡 / 三视图」模式（`build_character_sheet_prompt`）。

## 仓库结构

```text
ai-pose-gallery/
├── .codebuddy-plugin/plugin.json        插件清单（展示名、连接器声明）
├── mcp.json                             连接器运行配置（streamable-http）
├── ai.workbuddy/assets/icon.svg         插件图标
├── skills/ai-pose-studio/
│   ├── SKILL.md                         技能：完整工作流与质检清单
│   └── scripts/pose_mcp.py              直连端点的兜底脚本（stdlib）
├── examples/                            实测配方与提示词样例
├── LICENSE
└── README.md
```

## 安装

### 方式一：作为本地插件（推荐）

把仓库放进 WorkBuddy 的本地插件目录，然后在「插件 / 连接器」里启用：

```bash
git clone https://github.com/Fuqi-Ma/ai-pose-gallery.git

# macOS / Linux
mkdir -p ~/.workbuddy/plugins/marketplaces/workbuddy-plugins-local
cp -r ai-pose-gallery ~/.workbuddy/plugins/marketplaces/workbuddy-plugins-local/ai-pose-gallery

# Windows (PowerShell)
# New-Item -ItemType Directory -Force "$HOME\.workbuddy\plugins\marketplaces\workbuddy-plugins-local" | Out-Null
# Copy-Item -Recurse ai-pose-gallery "$HOME\.workbuddy\plugins\marketplaces\workbuddy-plugins-local\ai-pose-gallery"
```

启用后 `ai-pose-gallery` 连接器**无需授权**，直接可用。技能说明：`skills/ai-pose-studio/SKILL.md`。

### 方式二：只安装技能

不装连接器也能跑（脚本会直连公开端点）：

```bash
mkdir -p ~/.workbuddy/skills
cp -r ai-pose-gallery/skills/ai-pose-studio ~/.workbuddy/skills/ai-pose-studio
```

### 方式三：只在别处接入 MCP

```json
{
  "mcpServers": {
    "ai-pose-gallery": {
      "type": "streamableHttp",
      "url": "https://ai-pose-gallery.anhao.app/mcp"
    }
  }
}
```

WorkBuddy 写入 `~/.workbuddy/mcp.json`；Claude Code / Codex 等客户端的写法见图库文档。

## 用法

直接用自然语言对助手说：

| 说法 | 效果 |
|---|---|
| 「帮我随机抽一套，生成一张写真」 | 随机 `mix` 配方（人像 + 服装 + 姿势），生成一张 3:4 写真 |
| 「用旗袍 + 坐姿 + 长卷发来一张」 | 按关键词检索后组合生成 |
| 「重新抽一套」 | 再随机一次，尽量避开上次的 ID |
| 「做一张这个角色的三视图设定卡」 | 走 `build_character_sheet_prompt`（角色卡模式） |
| 「图库里有马克笔风格的动漫服装吗，找几张看看」 | 只检索并展示缩略图，不出图 |

每次交付都会附上配方表（角色 → 编号 → 内容）、风格预设、画幅、成片路径，以及核对过的还原情况。

## 工作流

1. 判断意图：随机 / 指定元素 / 角色卡 / 设定卡 / 只检索。
2. 调 `compose_character_recipe`（或 `search_*` 取 ID 再组装）拿到三张参考图与提示词。
3. 下载并核对参考图（SFW、内容完整）。
4. 用图像生成工具按 `image 1/2/3` 顺序传入参考图，套用配方提示词与画幅。
5. 打开成片检查（五官、发型、每件单品、手势、文字水印），有硬伤才重试一次，然后交付。

## 连接器工具（ai-pose-gallery MCP）

| 工具 | 作用 |
|---|---|
| `get_gallery_stats` | 资产统计与全部分类 / 风格 / 发型筛选项 |
| `search_characters` | 检索 1,000 张原创角色设定卡 |
| `search_poses` | 检索 1,439 条多角度姿势（白模 + 深度图） |
| `search_costumes` | 检索 3,224 套写实 / 动漫服装 |
| `search_portraits` | 检索 1,499 条 CC0 人像发型参考 |
| `get_item_detail` | 查看单条资产的完整信息与多视角 |
| `compose_character_recipe` | 组装参考图 URL 顺序 + 多图生图提示词（支持随机） |
| `build_character_sheet_prompt` | 生成 2K 多视角角色设定卡提示词 |

端点：`https://ai-pose-gallery.anhao.app/mcp` · Streamable HTTP · 只读 · 免 Key · 无状态

## 边界与免责声明

- 图库参考仅供个人学习、人体动态研究与合法艺术创作，**禁止打包倒卖**或用于未经授权的真人换脸。
- 默认 SFW；成人向内容默认隐藏，未满 18 周岁禁止访问。
- 图库图片与原始数据的著作权归原作者 **ギｱ(@giaaibusi)**、**たき AI(@taki_auto · CharaDB)** 所有，中文版与原创角色卡由 **Anhao** 维护；本仓库只包含插件与技能代码，不包含任何图库图片。
- 生图由图像模型完成，结果存在随机性，不保证每次完全还原参考。
- 本仓库插件与技能代码采用 MIT 许可证。

## English

A WorkBuddy plugin + skill for the public `ai-pose-gallery` MCP (`https://ai-pose-gallery.anhao.app/mcp`). Ask for a random photoshoot set and it picks a portrait, an outfit and a pose reference, builds the multi-image prompt, generates a photo and verifies it before delivery. Install as a local plugin (`.codebuddy-plugin/plugin.json` + `mcp.json`) or copy `skills/ai-pose-studio` into `~/.workbuddy/skills/`; the bundled `scripts/pose_mcp.py` talks to the endpoint directly with the Python standard library. SFW by default; no API key or authorization required.

## License

[MIT](./LICENSE) · 仅覆盖本仓库的插件与技能代码，不覆盖图库图片与数据。
