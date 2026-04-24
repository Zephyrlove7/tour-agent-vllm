# 旅游智能体系统（vLLM 本地推理重构版）

基于 **FastAPI + LangChain/LangGraph** 的旅游智能体后端。  
当前版本重点展示：**将原有云端 LLM 调用链重构为本地 vLLM OpenAI-compatible 推理服务**，并完成接口联调、角色化 Prompt 兼容验证，以及基础 benchmark。

---

## 项目亮点

- 将原有云端模型调用链重构为 **本地 vLLM OpenAI-compatible serving**
- 保留原有 **FastAPI `/chat`** 接口与数字人角色化 Prompt 风格
- 已完成 **Serving 层** 与 **应用层** 两套 benchmark
- 已验证本地模型部署、接口返回与角色化语气兼容
- 当前版本适合作为 **AI 推理服务重构 / 本地部署 / 接口级性能分析** 的展示项目

---

## 当前状态

### 已完成
- 本地 vLLM 服务启动与联调成功
- FastAPI `/health`、`/chat` 接口可正常访问
- `/chat` 已切换为通过本地 vLLM 提供的 OpenAI-compatible 接口进行推理
- 角色化 Prompt 风格保持生效（如“京格格”人格）
- 已完成 TTFT / TPOT / token throughput 与接口级 benchmark

### 当前限制
- 当前 benchmark 主要在 `use_search=false` 条件下完成
- 当前 **RAG 模块为临时降级状态**
- 当前 **应用层并发稳定性仍有优化空间**，并发压测下可观察到 `Server disconnected`

---

## 整体架构

```text
用户请求
   ↓
FastAPI (/chat)
   ↓
LangGraph / Agent Workflow
   ↓
ChatOpenAI-compatible Client
   ↓
vLLM OpenAI-compatible Server (127.0.0.1:8000/v1)
   ↓
Qwen2.5-3B-Instruct-AWQ (本地模型)
````

项目核心目录结构示意：

```text
project/
├── app.py                    # FastAPI 后端入口
├── agent_core.py             # Agent workflow 与模型调用主链
├── benchmark_api.py          # 应用层压测脚本（/chat）
├── benchmark_vllm_tokens.py  # vLLM 层 TTFT/TPOT/Throughput 测试脚本
├── requirements_app_min.txt  # 当前可运行的最小应用依赖
├── config/
│   ├── agents.py
│   ├── prompts.py
│   ├── settings.py
│   └── ...
├── services/
│   ├── city_db_service.py
│   ├── rag_service.py
│   ├── search_service.py
│   ├── map_service.py
│   └── ...
└── web/
    └── ...
```

---

## 技术栈

* **后端框架**：FastAPI
* **Agent 编排**：LangChain + LangGraph
* **本地推理服务**：vLLM
* **本地模型**：Qwen2.5-3B-Instruct-AWQ
* **数据库**：MySQL + SQLAlchemy
* **其他服务**：高德地图、百度语音/搜索（可选）
* **测试工具**：aiohttp、curl、自定义 benchmark 脚本

---

## 本项目当前最有价值的部分

这个仓库当前不是“完整生产版旅游系统”，而是一个更偏**推理服务工程化**的阶段性成果，重点体现在：

1. **完成云端 API → 本地 vLLM serving 的替换**
2. **区分了 Serving 层性能与应用层性能**
3. **不仅跑通了接口，还做了 TTFT / TPOT / Throughput 与端到端延迟测试**
4. **定位到应用层并发场景下的稳定性问题**

---

## 快速开始

### 1. 环境说明

推荐拆成两个虚拟环境：

* `vllm_srv`：只负责跑 vLLM
* `tour_app`：只负责跑 FastAPI 应用

这样可以避免 vLLM 与应用依赖（如 Chroma / tokenizers / langchain 组件）相互冲突。

---

### 2. 启动 vLLM 服务

```bash
source ~/envs/vllm_srv/bin/activate

vllm serve /path/to/your/local/model \
  --dtype auto \
  --api-key EMPTY \
  --generation-config vllm
```

例如本地模型目录可以是：

```text
/path/to/your/local/model
```

启动后可验证：

```bash
curl http://127.0.0.1:8000/v1/models -H "Authorization: Bearer EMPTY"
```

---

### 3. 启动应用服务

进入应用环境并安装最小依赖：

```bash
source ~/envs/tour_app/bin/activate
cd project
pip install -r requirements_app_min.txt
```

然后启动后端：

```bash
python app.py
```

服务默认监听：

```text
http://127.0.0.1:8080
```

健康检查：

```bash
curl http://127.0.0.1:8080/health
```

---

## 配置说明

使用 `.env.example` 作为模板，复制为 `.env` 后再填写。

建议当前演示版使用类似配置：

```env
# 本地 vLLM OpenAI-compatible serving
DEEPSEEK_API_KEY=EMPTY
DEEPSEEK_API_BASE=http://127.0.0.1:8000/v1
DEEPSEEK_MODEL=/path/to/your/local/model

# 必需配置
AMAP_API_KEY=your_amap_key
SECRET_KEY=your_32_chars_secret_key

# 可选
API_KEY=your_api_key
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/tour?charset=utf8mb4
REDIS_HOST=localhost
REDIS_PORT=6379
```

> 注：当前字段名仍沿用历史命名（如 `DEEPSEEK_*`），但实际调用链已指向本地 vLLM 服务。

---

## API 示例

### 健康检查

```bash
curl http://127.0.0.1:8080/health
```

### 对话接口

```bash
curl -X POST http://127.0.0.1:8080/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "故宫门票多少钱？",
    "agent_id": "agent_beijing",
    "use_search": false,
    "session_id": "demo_1"
  }'
```

返回示例：

```json
{
  "success": true,
  "reply": "呦，您问这故宫门票啊，本格格给您说道说道……",
  "data": {
    "context": "",
    "search_results": "",
    "map_info": "",
    "avatar_info": {
      "name": "京格格",
      "model_id": "model_princess_v1",
      "city": "北京"
    },
    "voice_url": "/audio/xxxx.mp3"
  },
  "suggestions": [
    "北京今天天气",
    "北京有什么好玩的",
    "怎么去北京市中心"
  ]
}
```

---

## Benchmark

当前 benchmark 分成两层：

* **Serving 层**：直连 vLLM，测 TTFT / TPOT / token throughput
* **应用层**：打 `/chat` 接口，测端到端接口性能

### 1）Serving 层（直连 vLLM）

测试对象：`/v1/chat/completions`（流式）
模型：Qwen2.5-3B-Instruct-AWQ 本地部署

| 场景    | 配置            |  成功率 | 平均 TTFT | P50 TTFT | P95 TTFT | 平均总延迟 | 平均 TPOT |    平均吞吐(gen) | 备注              |
| ----- | ------------- | ---: | ------: | -------: | -------: | ----: | ------: | -----------: | --------------- |
| 单请求流式 | 重复 5 次        | 100% |   0.16s |    0.04s |    0.54s | 1.25s | 0.0060s | 166.91 tok/s | 直连 vLLM         |
| 并发吞吐  | 并发 4 / 总请求 20 | 100% |   0.04s |    0.02s |    0.09s | 1.07s |       - | 575.93 tok/s | 总输出 3318 tokens |

结论：

* Serving 层首 token 延迟较低
* 生成吞吐表现稳定
* 并发 4 时总吞吐达到 **575.93 tok/s**

### 2）应用层（FastAPI `/chat`）

测试对象：FastAPI `/chat`
说明：该层包含 Prompt 封装、业务逻辑与接口处理，反映的是端到端接口性能

| 场景    | 配置            |  成功率 |  QPS |   平均延迟 |    P50 |    P95 | 备注                       |
| ----- | ------------- | ---: | ---: | -----: | -----: | -----: | ------------------------ |
| 单请求基线 | 并发 1 / 总请求 5  | 100% | 0.21 |  4.70s |  4.70s |  5.06s | `use_search=false`       |
| 中等并发  | 并发 5 / 总请求 20 |  75% | 0.12 | 22.71s | 23.24s | 29.81s | 出现 `Server disconnected` |
| 更高负载  | 总请求 40        |  80% | 0.15 | 43.98s | 38.58s | 63.22s | 并发稳定性不足                  |

补充说明：

* 另一组 5 并发 / 20 请求测试中，成功率为 65%，平均响应时间 23.40s，同样出现多次 `Server disconnected`
* 因此当前结论是：**serving 层性能已验证，应用层并发稳定性仍需继续优化**

---

## 角色化智能体示例

当前系统内置多个城市数字人角色，例如：

* 北京：京格格（故宫讲解员）
* 西安：秦大叔（兵马俑将军）
* 杭州：龙井仙子（西湖文化推广大使）
* 成都：熊猫阿宝（文旅推荐官）
* 广州：阿广（老广美食家）
* 上海：申小姐（海派文化向导）

角色化说话风格由配置中的 `role / name / style` 与系统 Prompt 共同驱动。

---

## 当前版本不保证的部分

为保证本地推理重构主链可运行，当前公开版做了适度裁剪：

* RAG 模块当前为临时降级状态
* 部分外部服务（地图、搜索、语音）依赖额外 key
* 当前更适合作为 **推理服务重构与 benchmark 展示版**
* 若要恢复完整功能，可在后续继续补全 RAG 依赖与服务链路

---

## 后续优化方向

* 恢复并整理 RAG 模块
* 增加流式输出到应用层接口
* 优化应用层并发稳定性，定位 `Server disconnected` 根因
* 调整部署方式（如 worker 数、连接管理、异步链路）
* 加入更完整的多轮对话与 session 管理 benchmark

---

## 开源说明

## 仓库说明

当前公开仓库为精简展示版，主要保留本地 vLLM 接入逻辑、最小可运行依赖、必要服务与 benchmark 脚本。  
出于安全与体积考虑，仓库中不包含真实 `.env`、模型权重、缓存目录、日志文件或任何私密 API Key，请使用 `.env.example` 自行配置运行环境。

---

## License

本项目采用 MIT License。

