# FREE-BBS 前端仓库问题诊断（优化前基线）

> 分享用示例，不是真的要优化上游仓库。基线：`Free-BBS/freebbs-web` main @ `ecbbf19`（2026-12-05 只读调研）。
> 演示分支：`demo/frontend-cleanup`（本地，不推送）。

## 0. 一句话

前端是原生 HTML/CSS/JS，没有构建步骤。几乎所有"共用的东西"都是每个页面手抄一份，"统一"做过好几次，每次都是再叠一层覆盖，旧的从没删过。

## 1. 实际加载（`/course?course=signals`）

- 94 个请求；CSS 28 个（约 806 KB），JS 35 个（约 1 MB）；控制台无报错
- 加载的 4683 条 CSS 规则中约 82% 在当前页面匹配不到元素（粗估，含弹窗/移动端等后出现状态）

## 2. public/ 目录：平铺 + 堆杂物

- 根目录平铺 314 个文件：47 HTML、104 CSS、160 JS，只靠文件名前缀分类（`circuit-*` 28、`learning-*` 22、`max-*` 16 …）
- 总体积 152 MB，大头不是网页代码：
  - `assets/staff/` 成员原图 71 MB（最大单张 17 MB），页面只用 webp 缩略图，原图无引用但可公开访问
  - `assets/*.png` 约 38 MB，均有同名 webp 在用，png 本身无引用
  - 字体 23 MB（有用：知识页和后端讲义生成都在用）
- 疑似废弃：`course.js`（无页面加载）、`course-data.js`（仅测试引用）、`learning-policy-lab.html`（无路由）、两个 `.d.ts`、`.vscode/`、若干无引用图标

## 3. 共用部分到处手抄

1. **顶部导航**：38 个页面各抄一份，约 3300 行，已分化出 17 种写法
   - 当前页高亮两种写法（`is-active` / `active`+`aria-current`），多数页面不标
   - `search.html` 把「问问 Max」标成当前页——从 `aichat.html` 整段复制留下的痕迹
2. **公共 CSS/JS 三处拼装**，要看全一个页面加载什么得看三个地方：
   - 每个 HTML 手写（`styles.css`、`ui-polish.css`、`app.js` 等，重复 38–47 次）
   - `page-shell.js` 在服务端用正则补页脚、隐私、徽章、脚本顺序
   - `server.js` 在 `</head>`/`</body>` 前再硬插 6 CSS + 4 JS
   - 页脚还有第四份：`development/apps/web` 里的 `sync-site-footer.mjs`
   - 代价实例：提交 `e84f110` 给全站加一个 `ui-system.css`，改了 107 个文件
3. **手写缓存版本号 `?v=`**：107 处、39 种标签，已对不齐（`auth.js` 在 register 页和 login 页版本不同）；而服务器本身发的是 `no-cache`+ETag，这些版本号基本无效
4. **路由表两份**：`server.js` 的 `pageRoutes` 与 `htmlRedirects` 手工维护同一份映射

## 4. JS：小工具各写各的，大文件什么都装

- `escapeHtml` 6 份；API 地址 13 个文件各自计算；令牌 key `free_bbs_auth_token` 12 处直接读 localStorage；请求封装至少 12 个版本（已有公共 `request-runtime.js` 却没统一用）
- `auth.js` 又复制了一套 `callApi`、`STORAGE_KEY`、主题函数（登录类页面不加载 app.js）
- 160 个 JS 全是全局脚本，无模块；文件间靠 `window.*` 全局（52 个）和裸全局变量互相调用，依赖关系不可见（只有少数文件写了 `/* global */` 声明）
- `app.js`：12,202 行 / 433 KB / 396 个顶层函数，38 个页面都加载；内含讨论区、评论、管理、商店、AI 对话、运势等，课程页也要整包下载解析
- README 仍写"逻辑集中在 app.js，样式集中在 styles.css"，与现状不符

## 5. CSS："统一"一次加一层

- 68,089 行，`!important` 2,985 个（`styles.css` 754、`ui-polish.css` 335、`mobile-shell.css` 276）
- 三个文件注释都自称"最后一层"：`ui-polish.css`、`ui-system.css`、`discussion.css`
- 叠层时间线：

| 日期 | 新增文件 | 提交说明 |
|---|---|---|
| 04-22 | `styles.css` | 初始样式 |
| 07-26 | `ui-polish.css` | polish |
| 09-08 | `layout-fixes.css` | |
| 09-21 | `desktop-elegant.css` | "Unify desktop UI" |
| 09-27 | `personal-polish.css` | "unify UI" |
| 11-19 | `ui-system.css` | "unify site interface system" |

- 颜色变量在 3 个文件各定义一遍；1,286 种不同颜色值；41 种响应式断点
- `styles.css` 1.56 万行混着各页面专属样式（aichat 195 个选择器、首页 147、讨论区 132），所有页面都加载

> 可对应分享提纲 2.1「防御性思维 / 越堆越重」：每次"统一"都选择加覆盖层而不是改源头。

## 6. 动文件的约束

- 329 个测试/脚本文件中有 967 处写死 `public/...` 路径；44 个测试直接读 HTML 断言内容或顺序
- 后端直接 `require('../public/...')` 约 20 个模块（`circuit-engine` 12 处、`shop-items.json`、`learning-content` 等）——前后端共用代码放在 public 里
- 挪一个文件 = 同时改网址、测试、后端引用

## 7. 前后对比指标（基线）

| 指标 | 优化前 |
|---|---|
| public 根目录文件数 | 314 |
| public 体积 | 152 MB |
| 顶部导航副本 | 38 份 / 17 种写法 |
| 全站加一个 CSS 要改的文件数 | 107 |
| 课程页请求 / 体积 | 94 个；CSS 806 KB + JS 1 MB |
| `!important` / 断点种数 | 2,985 / 41 |
| `escapeHtml` / API 地址重复份数 | 6 / 13 |
| app.js | 12,202 行，38 页加载 |
