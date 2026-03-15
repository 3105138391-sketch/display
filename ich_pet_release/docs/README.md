# GitHub Pages Version

本目录是纯静态版本，可直接部署到 GitHub Pages。

核心思路：

- 将 SQLite 中的数据预导出为 `docs/data/*.json`
- 页面只使用 `HTML + CSS + JavaScript + Plotly CDN`
- 不依赖 Python 服务端，因此可以在 GitHub Pages 在线展示

更新数据时：

```bash
cd /Users/yunyun/Desktop/ich_pet_release
python3 export_github_pages_data.py
```

部署到 GitHub Pages：

1. 把 `ich_pet_release` 推送到 GitHub 仓库
2. 打开仓库 `Settings -> Pages`
3. `Source` 选择 `Deploy from a branch`
4. 分支选择 `main`
5. 文件夹选择 `/docs`
6. 保存后等待 GitHub Pages 生成链接

生成后的首页文件：

- `docs/index.html`
