# 机器人工作台 robot-workbench

私有仓库 + GitHub Pages，信息及时更新。

## 定位

- 新闻：只盯**人形 / 具身**，每天自动更新
- 本地：**佛山 / 顺德单独一栏**，置顶
- 政策：只提示更新、标来源，**不自动改写**，核实后手动更新
- 其他综合：既不是人形/具身、也不是本地的条目，按自评分数取前 10。**注意：RoboHot RSS 不带评分字段**，所以分数是本工作台自己的公开规则（见下），不是 RoboHot 的评分

## 来源

- 新闻主源：RoboHot 精选 RSS（免费、匿名、无需 Key）
  - `https://robohot.news/feed.xml`（最新 50 条精选）
  - 全文版：`https://robohot.news/feed/full.xml`
  - 正式站：https://robohot.news
  - 自建 RoboHot 要服务器 + 模型费，这里**不自建，只拉 RSS**
- 本地：同一份 RSS 里含“佛山 / 顺德 / 开普勒 / 机器人100 / 芯星智城”等关键词的条目，单独分流；本地政策仍以顺德政府官网、佛山扶持通为准，人工核实

## 目录

```
index.html                  # 工作台页面，只读 data/*.json
data/news.json              # 今日人形/具身动态（自动生成）
data/local.json             # 佛山/顺德本地（自动生成）
data/policy.json            # 政策追踪（手动维护）
scripts/fetch.py            # 每日抓取脚本
.github/workflows/daily.yml # 每日 07:30 北京时间自动跑
```

## 部署（5 步）

1. GitHub 新建**私有**仓库，名 `robot-workbench`，不要勾选 README（用这份）
2. 把本目录全部文件推上去
3. Settings → Pages → Build and deployment → Source 选 **Deploy from a branch**，Branch 选 `main`，目录 `/ (root)`
4. Actions 权限：Settings → Actions → General → Workflow permissions 选 **Read and write permissions**，否则定时任务写不回 data
5. 等第二天 07:30 自动跑，或到 Actions → Daily update → Run workflow 手动跑一次验证

访问地址：`https://<你的用户名>.github.io/robot-workbench/`
私有仓库的 Pages 默认只有仓库协作者能看，正好符合“先私有”。

## 每日任务

- 时间：每天北京时间 07:30（cron `30 23 * * *`，UTC 前一天 23:30）
- 做什么：拉 RoboHot RSS → 按关键词过滤 → 去重 → 写 `data/news.json` / `data/local.json` → 有变化才提交
- 去重两层：原文链接/标题完全相同算同一条；同一事件多篇报道按 `scripts/fetch.py` 里 `_same_event` 的两条规则并（标题共享英文专名 + 交易类动词，或标题+摘要共享 ≥2 个英文专名 + 同一动词且相似度够），只留第一条。同一家公司的不同新闻不会被误并
- 关键词：
  - 人形/具身：人形、具身、Humanoid、VLA、世界模型、灵巧手、四足、GR00T 等
  - 本地：佛山、顺德、开普勒、机器人100、芯星智城、北滘、大良、杏坛
- 只存标题、摘要、来源、时间、原文链接，不存正文
- 其他综合评分规则（`scripts/fetch.py` 里的 SCORE_RULES）：量产/出货/融资/收购/合作/发布/推出/交付/上市 +3；开源/模型/芯片/关节/政策/补贴/标准 +2；产品/行业类 +1；纯论文类 -2。每天取分数最高的 10 条，分数显示在卡片上

## 政策怎么更新

`data/policy.json` 不进自动任务。发现官方页有变化时，先核实，再手动改这份文件，字段必须带：文号、来源链接、上次核实日期、可信度。
已划掉的：首台套（买白机贴牌不符合申请人要求，见粤工信装备函〔2026〕51 号口径）。

## 费用

- 直接拉 RSS：0 元
- GitHub Actions（私有仓库每月 2000 分钟免费额度，每日跑 1 次约 1 分钟，够用）
- GitHub Pages：0 元
- 自建 RoboHot：不做。代码免费，但要 2 核 4G 服务器 + 模型 API 费，且不能挂 Pages。
