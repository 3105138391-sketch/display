# Game Design DB Release

这是整理后的独立交付目录，包含：

- `app/`: Dash 前端代码
- `database/`: SQLite 数据库、建表 SQL、特征标注、表导出内容
- `requirements.txt`: Python 依赖
- `Procfile`: 通用 Python PaaS 启动配置
- `render.yaml`: Render 部署配置
- `export_database_contents.py`: 导出数据库 6 张表内容

## 本地运行

```bash
cd 小挑2/ich_pet_release
python3 -m pip install -r requirements.txt
python3 app/app.py
```

打开：

```text
http://127.0.0.1:8050
```

## Render 部署

1. 将 `小挑2/ich_pet_release` 目录推送到 GitHub 仓库
2. 在 Render 新建 Web Service
3. 选择该仓库
4. `Root Directory` 填 `小挑2/ich_pet_release`
5. Build Command:

```text
pip install -r requirements.txt
```

6. Start Command:

```text
gunicorn app:server --chdir app --bind 0.0.0.0:$PORT
```

## 数据库内容

数据库主文件：

- `database/game_design_db.sqlite`

表导出目录：

- `database/table_exports/`

摘要文件：

- `database/database_summary.json`
