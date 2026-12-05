# freebbs 前端整理演示 · 交接文档

更新：2026-12-05（主站整理和自动验收完成）

本文件夹有三份文档，新对话按顺序读：

1. **README.md**（本文件）：背景、当前状态、已定决策、约束、怎么接着做
2. **[剩余阶段要求.md](剩余阶段要求.md)**：阶段 A、C、D-JS、D-CSS、E 的详细要求和完成标准
3. **[工具与踩坑.md](工具与踩坑.md)**：验证工具的用法、基线数据在哪、已经踩过的坑

最初的诊断在 [../freebbs仓库问题诊断.md](../freebbs仓库问题诊断.md)。原计划文件在本机 `C:\Users\Lenovo\.claude\plans\optimized-crunching-summit-of-7bb0d5f1-6da8-4ec3-ad63-48546ec7a169.md`，内容以本文件夹为准。

---

## 这是什么

水木科协分享需要一个"AI 写大的项目越堆越乱 → 整理之后"的真实前后对比。用的仓库是 `D:\work\freebbs`（Free-BBS/freebbs-web 的本地 clone）。

**只是演示，不是真的去优化这个仓库。**

- 分支 `demo/frontend-cleanup`，从 main `ecbbf19` 原地切出。
- main 是"之前"，这个分支是"之后"。
- 每个阶段一个本地提交，分享时可以逐步展示 diff。

## 当前状态

| 阶段 | 内容 | 状态 | 提交 |
|---|---|---|---|
| 0 | 安全网和基线（截图对比、指标、测试对比工具） | 完成 | `d3a8ddd` |
| B | 公共外壳只定义一次（page-shell.js） | 完成 | `491513c` |
| A | 清理 public 里不该有的东西 | 完成 | `684cc2b` |
| C | 按"外壳 / 共享 / 功能"分目录 | 完成 | `7cb2d95` |
| D-JS | 提取复用 + 拆 app.js（三步） | 完成 | `8f029c5` |
| D-CSS | 变量收拢、删死代码、折回小覆盖层 | 完成 | `3f79e96` |
| E | 把规则固化下来（README + 结构检查） | 完成 | `4677cd0` |

阶段 A 删除 58 个受控文件（115.0 MB）；C 核对了 47 个旧页面地址。D-JS 将原控制器按页拆分，D-CSS 删除 591 条同时满足静态与运行时条件的规则。结构检查已通过。

**统一修复已提交到 `f9c64c8`。** 分支 `demo/frontend-cleanup` 工作区干净，所有改动均为本地提交，main 保持在 `ecbbf19`。

- `node scripts/demo/run-tests.js final --baseline before` 对比全部 354 个测试文件。347 个通过，7 个既有失败，逐文件结果与基线一致。
- `npm run check:frontend-structure` 通过。按需加载、公共引用、导航、转义实现和缓存版本号均已检查。
- 桌面与手机共 20 页、40 张截图。与 main 比较，39 张像素一致；world 手机版有 0.08365% 差异，与 main 自身复拍一致。没有新增控制台或静态资源错误，与阶段 B 比较，40 组的计算样式和元素尺寸全部一致。
- 验收时移除了讨论区桌面 180px 的旧第二列，并补充浏览器回归断言。隔离的讨论区演示夹具在亮/暗主题和桌面/手机上检查了 92 组帖子和回复样式，全部通过。
- 本次未登录真实账号。请在本机用自己的账号分别检查 course、discussion、aichat、settings、world、adminusers 的登录前后状态。发展端依赖尚未安装，`npm run check --prefix development` 待用户批准 `npm ci --prefix development` 后运行。
- 3100 验证服务已停止；3000、3001 的用户进程保留。

[截图对比](../../freebbs/output/ui-snapshot/compare__before__final/report.md) · [完整指标表](../../freebbs/output/frontend-metrics/final.md) · [测试结果](../../freebbs/output/demo-tests/final.json)

### 分享用前后对比

| 指标 | main | 演示分支 |
| --- | ---: | ---: |
| public 根目录文件数 | 314 | 1（README） |
| public 总体积 | 150.0 MiB | 40.2 MiB |
| 全站手抄导航副本 | 38 | 0 |
| HTML 转义实现 / API 地址计算文件 / 令牌键字面量 | 14 / 13 / 56 | 1 / 1 / 1 |
| CSS 行数 / !important 数 | 68,193 / 2,985 | 64,010 / 2,887 |
| 课程页 JavaScript（解码大小） | 1,040 KiB | 720 KiB |
| 课程页 CSS（解码大小） | 806 KiB | 679 KiB |
| 课程页请求数 | 95 | 96 |

课程页按需加载后少读约 320 KiB JavaScript，独立脚本数从 35 增至 41。公开 URL 和页面数均保留。

**用户要做的（如果还没做）**：3000 端口的前端进程内存里还是旧的 `server.js`/`page-shell.js`，读的却是新 HTML，页面会显示不正常。重启一次即可：

```powershell
D:\work\freebbs\scripts\stop-local.ps1
```

```powershell
D:\work\freebbs\scripts\start-local.ps1
```

## 硬性约束

- **不 push 到 Free-BBS 的 origin，不开 PR**，只做本地提交。
- **main 保持可运行**，它就是"之前"。
- **用户做决定**：Claude 给事实、推断和选项，不替用户拍板，不做没要求的文件。
- 仓库 `AGENTS.md`：**不要显示或提交 `backend/.env`**。
- **不用 Docker**；本地服务用 `scripts/start-local.ps1` / `scripts/stop-local.ps1`。
- **3000（前端）/3001（后端）是用户的服务。** 之前 Claude 停 3000 进程被权限拒绝过，不要绕过。验证时自己另起一个端口，见 [工具与踩坑.md](工具与踩坑.md)。
- **`npm ci --prefix development` 会联网下载，做之前先问用户。** 阶段 C 之后要跑 development 的 `npm run check`，需要它。
- 需要登录的手动检查由用户自己登录。
- **额度**：Pro 计划，5 小时额度很紧。大任务前用 `get_usage` 看一眼；快用完时先提交、写进度，再停。

## 已定的决策

1. 外壳在服务端拼装，**不加构建步骤**。
2. app.js 做**完整三步**：机械拆分 → 外壳不再直接调用页面功能 → 按页加载。
3. CSS 做**变量收拢 + 删死代码 + 折回小覆盖层**；`ui-polish.css`/`ui-system.css` 这种大层只示范一个组件。
4. 没用到的大图**从演示分支删掉**。
5. 导航里的「签到」「管理」链接跟新版走，**全站去掉**（阶段 B 已完成）。
6. 截图验证**只拍受影响的页面**（用户原话："只拍受影响页面"）。
7. **剩余阶段的工作方式**。用户原话："bug不能留到最后修吗？先大刀阔斧地把整体改掉，然后再做bug修改不行吗？"。据此：
   - A → C → D-JS → D-CSS（→ E）**一口气做完**，中间不做截图对比，也不跑全量测试。
   - **每个阶段仍然单独提交**。这几乎没有成本，最后出问题时可以沿着提交逐个回退，找到是哪一步引起的。
   - 中间只做几秒钟的检查：`node --check` 新文件、服务能启动、页面能打开。
   - 全部改完后统一验证：全量测试 + 截图（只拍受影响页面和分享要展示的页面）+ 控制台错误。然后统一修，修复单独提交。

## 复核本地演示

在 `demo/frontend-cleanup` 分支运行 `npm run check:frontend-structure`。阶段提交见上表；阶段 B 的历史背景和原始指标保留在下方。

## 阶段 B 做了什么（后续阶段需要知道的背景）

`page-shell.js` 是公共外壳的唯一定义。页面只声明用哪种外壳、外壳放在哪：

```html
<html lang="zh-CN" data-shell="app">          <!-- app | auth | plain | bare | none -->
<head>
  <!-- shell:head base="/course.css" -->      <!-- base 可选，见下 -->
  <title>…</title> …页面自己的 CSS…
  <!-- shell:head-end -->                      <!-- 这里输出 ui-system.css -->
</head>
<body>
  <template data-shell-slot="topbar-start">…</template>   <!-- 可选插槽 -->
  <!-- shell:header class="…" brand="off" mobile-nav="off" -->
  …
  <!-- shell:scripts -->                       <!-- 公共运行时，然后是 app.js、notifications.js -->
  <!-- shell:app -->                           <!-- 可选：页面脚本要夹在运行时和 app.js 之间时用 -->
</body>
```

- **`PROFILES`**（app / auth / plain / bare）：每类页面共享的 head 标签、CSS、JS。`SITE_STYLES`/`SITE_SCRIPTS` 是原来 `server.js` 硬插的全站层，现在也在这里。
- **`base="…"`**：页面原来夹在 `styles.css` 和 `ui-polish.css` 之间加载的样式，比如 6 个页面的 `course.css`，以及 KaTeX/highlight.js。它们保持在这个位置，好让上面的 polish 层继续覆盖它们。
- **`data-shell-without="notifications"`**：不需要的公共脚本可以去掉。
- **导航链接不写在外壳里**，由 `app.js` 的 `navItems` 填进空骨架。
- **`preparePageShell`** 里还留着旧的后处理：页脚、字体 `media=print`、隐私相关、身份徽章、排版脚本前移等。
- **`server.js`**：一张 `pages` 路由表，`.html` 跳转由它推导。
- **测试**：通过 `scripts/helpers/served-page.js` 读"服务端拼装后的页面"，不再读原始 HTML。

有意保留的差异：

- 字体、图标统一成一种写法。
- 工作台页多加载了身份徽章。
- guide 页多加载了 `username-guard.css`。
- 新增 3 个 `.html` 跳转：`/search.html`、`/surveys.html`、`/system-settings-surveys.html`。
- 隐藏的旧搜索框和静态导航链接删掉了。
- 全部 `?v=` 删掉了。
- `adminusers.css` 接管了原来写在 `layout-fixes.css` 里的一条管理页窄屏规则。

**没覆盖到**：截图只拍了未登录状态，需要登录才看得到的界面（管理页、发帖页等）没验证。

## 指标（main → 阶段 B 之后）

| 指标 | main | 阶段 B 后 |
|---|---|---|
| public 根目录文件数 | 314 | 314 |
| public 体积 | 150 MB | 149.9 MB |
| 手抄导航副本 / 变体 | 38 / 17 | 0 / 0 |
| HTML 里手写的 CSS/JS 引用数 | 967 | 399 |
| 手写缓存版本号 `?v=` | 109 | 0 |
| CSS 文件 / 行数 | 104 / 68193 | 104 / 68197 |
| `!important` 数 | 2985 | 2985 |
| 媒体查询断点种数 | 41 | 41 |
| JS 文件 / 行数 | 160 / 81873 | 160 / 81872 |
| app.js 行数 | 12203 | 12202 |
| HTML 转义函数实现份数 | 14 | 14 |
| 自行计算 API 地址的文件数 | 13 | 13 |
| 直接写令牌键的位置数 | 56 | 56 |
| course 页请求数 | 95 | 93 |
| course 页 CSS 文件 / KB | 28 / 806 | 28 / 806 |
| course 页 JS 文件 / KB | 35 / 1040 | 35 / 1040 |
| 有控制台错误的页面数 | 7 | 7 |

A 至 E 的最终指标见本文上方的前后对比表。
