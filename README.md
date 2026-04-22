# 电商客服 Agent

一个面向电商客服场景的可运行 Agent 项目，覆盖售前咨询、售后政策问答、订单查询、物流查询、退款申请、优惠券发放、转人工、SLA 提醒和管理后台。

## 功能特性

- 多轮对话：支持商品上下文、用户 ID、会话 ID、历史会话切换与删除
- RAG 知识库：基于 Chroma + BGE 检索售后政策、发货规则、退款规则
- 工具调用：订单查询、物流查询、优惠券发放、退款申请
- 业务闭环：退款风控、情绪检测、连续未解决/连续要求人工自动转工单
- 管理后台：管理员登录、商品 CRUD、退款/工单/SLA 处理、审计日志
- 体验优化：SSE 流式输出、打字机效果、超时自动降级

## 项目结构

```text
.
├── data/                  # 商品 CSV 与 RAG 原始知识库
├── mysql/init/            # MySQL 初始化表结构与演示数据
├── scripts/               # Web 入口、知识库构建、运维脚本
├── src/                   # Agent 图、工具、数据访问与配置
├── docker-compose.yml     # 本地 MySQL 服务
├── requirements.txt       # Python 依赖
├── .env.example           # 环境变量模板
└── README.md
```

`model/` 与 `rag_db/` 是本地运行生成或下载的资源，默认不提交 GitHub。

## 快速开始

1. 创建环境并安装依赖

```bash
pip install -r requirements.txt
```

2. 配置环境变量

```bash
copy .env.example .env
```

编辑 `.env`，填入 `DEEPSEEK_API_KEY`。如果本地 embedding 模型路径不同，也修改 `EMBEDDING_MODEL_PATH`。

3. 启动 MySQL

```bash
docker compose up -d mysql
```

4. 准备 RAG 知识库

如果没有本地 BGE 模型，先下载：

```bash
python scripts/download_embedding_model.py
```

构建 Chroma 知识库：

```bash
python scripts/ingest_kb_bge_chroma.py
```

5. 启动普通用户对话界面

```bash
python scripts/user_web_chat.py --host 127.0.0.1 --port 5080
```

浏览器打开 `http://127.0.0.1:5080`。

6. 启动管理员后台

```bash
python scripts/admin_web.py --host 127.0.0.1 --port 5090
```

浏览器打开 `http://127.0.0.1:5090`，默认账号为 `admin / admin123`。

7. 启动运维看板

```bash
python scripts/p3_dashboard.py --host 127.0.0.1 --port 5055
```

浏览器打开 `http://127.0.0.1:5055`。

## 常用脚本

- `scripts/user_web_chat.py`：普通用户聊天页面
- `scripts/admin_web.py`：管理员系统
- `scripts/p3_dashboard.py`：运营看板
- `scripts/ingest_kb_bge_chroma.py`：构建 RAG 向量库
- `scripts/generate_product_sql.py`：从 `data/商品数据.csv` 生成商品初始化 SQL
- `scripts/download_embedding_model.py`：下载 BGE embedding 模型

## GitHub 上传建议

提交前确认以下目录不会被加入 Git：

- `model/`
- `rag_db/`
- `__pycache__/`
- `.env`
- `.idea/`

首次提交示例：

```bash
git init
git add .
git commit -m "init ecommerce customer service agent"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```
