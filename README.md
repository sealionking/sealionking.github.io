# dev.wangjueju.cn — wangjueju · Developer Profile

PhD-profile 式开发者档案站：五层能力架构（L1 芯片 → INFRA → L2 模型 → L3 Agent → L4 服务）为骨架，领域标签分组，中英双语，每个项目一个独立 landing page。

- **数据单一事实来源**：`data/projects.yaml`（公开安全子集；sponsor 参数、项目收录在此改）
- **构建**：`python3 build.py` → 生成根目录中文页 + `en/` 英文镜像 + `llms.txt` / `sitemap.xml`
- **设计**：白底衬线学术风，零 CDN 依赖，mobile-first（390px 验收通过）
- **部署**：push master → GitHub Pages → dev.wangjueju.cn

sponsor 字段说明：`sponsor: open` 的项目在首页卡片与项目页均挂〔寻求赞助〕徽章，项目页带 mailto 直达入口；默认 `closed` 不挂。
