# 免费部署与统计接入指南

## 费用说明

- Cloudflare Pages 托管：免费（使用 `*.pages.dev` 子域名）
- Cloudflare Web Analytics：免费
- Google Analytics 4：免费
- AdSense：接入免费（是否有收益取决于流量）
- 自定义域名：可选，通常按年付费

## 1. 生成网页

在项目目录执行：

```bash
python3 /Users/hanhao/Documents/AllNovels/OrdinaryPeopleNovel/history_minor_figures_web/build_site.py
```

首次运行会自动生成：

- `site_config.json`
- `index.html`
- `历史拐点小人物_分层整理.md`

## 2. 填写统计和广告配置

编辑 `site_config.json`：

```json
{
  "ga4_measurement_id": "",
  "cloudflare_beacon_token": "",
  "adsense_client": "",
  "adsense_slot_top": ""
}
```

配置说明：

- `ga4_measurement_id`：GA4 测量 ID（形如 `G-XXXXXXX`）
- `cloudflare_beacon_token`：Cloudflare Web Analytics token
- `adsense_client`：AdSense 客户端 ID（形如 `ca-pub-xxxxxxxx`）
- `adsense_slot_top`：广告位 slot id

改完后再次运行 `build_site.py`，页面会自动注入脚本和广告位。

## 3. 发布到 Cloudflare Pages（免费）

1. 把 `history_minor_figures_web` 目录推送到 GitHub 仓库  
2. 登录 Cloudflare -> `Workers & Pages` -> `Create` -> `Pages`  
3. 选择你的仓库  
4. 构建设置：
- Framework preset: `None`
- Build command: 留空（或 `echo "static"`）
- Build output directory: `history_minor_figures_web`
5. 点击部署

部署成功后会得到一个 `https://xxx.pages.dev` 链接。

## 4. 访问量统计怎么查看

### Cloudflare Web Analytics

1. Cloudflare 仪表盘添加你的站点（或 Pages 项目）
2. 打开 `Web Analytics`
3. 获取 token，写入 `site_config.json` 的 `cloudflare_beacon_token`
4. 重新生成并部署

可查看：PV、UV、来源、国家地区等。

### GA4（可选）

1. 在 Google Analytics 创建媒体资源
2. 拿到 Measurement ID（`G-...`）
3. 写入 `ga4_measurement_id`
4. 重新生成并部署

可查看：用户留存、页面路径、事件等更细数据。

## 5. 性能与卡顿建议

- 图片尽量压缩到 `100-250KB`/张
- 保持 `loading="lazy"`（当前已启用）
- 用 Pages 默认 CDN 缓存
- 后续如条目变更多，可做分页或详情页
