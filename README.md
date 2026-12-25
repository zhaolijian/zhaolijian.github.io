# AI 产品作品集（个人站源码）

线上地址：<https://zhaolijian.github.io>

站点展示两个从 0 到 1 的 AI 产品案例：

- **源引 GEO**：面向中小企业的生成式引擎优化产品，诊断 → 策略 → 执行 → 回测四段闭环，Web + App 双端模拟器实测。
- **Personal Agent**：本地优先的个人 Agent，覆盖「我的关注」、微信日程与提醒、iPhone 语音通话与记忆、播客共听。

## 目录结构

```
site/
├─ build.py                 构建脚本（仅用 Python 标准库，生成静态 HTML 到 _site/）
├─ src/
│  ├─ base.html             页面骨架（head / 页头 / 页脚，含 {{title}} 等占位符）
│  └─ pages/
│     ├─ index.html         首页：源引 GEO 与 Personal Agent 项目总览
│     └─ cases/
│        ├─ geo.html        源引 GEO 完整案例
│        └─ personal-agent.html  Personal Agent 完整案例
├─ assets/                  样式、脚本、图片
└─ .github/workflows/pages.yml  GitHub Actions：push 后自动构建并发布 Pages
```

旧案例地址 `/cases/yueji.html` 由 `build.py` 生成一个不进入 sitemap 的静态跳转页，指向 `/cases/geo.html`，避免历史链接 404。

## 本地预览 / 手动构建

```bash
python3 build.py                 # 生成 _site/
python3 build.py --serve         # 生成并本地预览 http://127.0.0.1:8777
```

构建产物 `_site/` 不提交。页面内容直接改 `src/pages/` 下的 HTML 片段；公共页头、页脚、导航改 `src/base.html`。

## 发布方式

- `main` 分支 = 源码；GitHub Pages 使用 **GitHub Actions** 部署（构建产物不进仓库）。
- push 到 `main` 后，`.github/workflows/pages.yml` 自动构建 `_site/` 并部署到 Pages。
- 手动触发：仓库 Actions 页面 → "Build and deploy site" → Run workflow。

## 内容约定

- 正文不写个人身份信息（姓名、学校、公司、联系方式、简历）。
- 数字必须带口径：区分「目标 / 上限」与「实测」；样本量小就只做趋势参考。
- 未完成项明确写「应做而未完成 / 未接入」，不包装成有意后置。
- 当前展示源引 GEO 与 Personal Agent 两个项目；新增案例或恢复旧内容前先确认。
- 站内外链只指向 GEO 项目仓库、公开评测档案与内测期产品站；不导向个人 GitHub 主页或其他项目。
- 公开档案为产品 / 工程复盘，不含生产源码；不公开密钥、客户数据、前公司内部信息；案例中的客户品牌一律匿名。
- 第三方数据只做结论级转述，标注「机构 + 时间 + 口径」；核不到写「待核对」。
