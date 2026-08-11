# Multi-Agent AI Customer Service System

## 多智能体分层路由 AI 客服系统

[![Python](https://img.shields.io/badge/python-3.9+-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Design Pattern](https://img.shields.io/badge/design-Template%20Method%20%7C%20Strategy%20%7C%20DI-orange)](https://en.wikipedia.org/wiki/Software_design_pattern)
[![Architecture](https://img.shields.io/badge/arch-Layered%20%7C%20Multi--Agent-red)](https://github.com/idonhve/Multi-Agent-AI-Customer-Service-System)

---

> **A production-ready reference architecture demonstrating how to build scalable multi-agent AI systems using the Template Method pattern, layered architecture, and dependency injection — all in a single, runnable Python file.**

> **一个可直接运行的生产级参考架构，展示如何使用模板方法模式、分层架构和依赖注入构建可扩展的多智能体 AI 系统。**

---

<p align="center">
  <img src="screenshots/architecture_diagram.png" alt="System Architecture" width="900"/>
</p>

<p align="center">
  <b>Open in draw.io:</b> <a href="screenshots/architecture.drawio">architecture.drawio</a> → <a href="https://app.diagrams.net">app.diagrams.net</a>
</p>

---

## Table of Contents | 目录

- [Features | 核心特性](#features--核心特性)
- [Architecture | 系统架构](#architecture--系统架构)
- [Design Patterns | 设计模式](#design-patterns--设计模式)
- [Agent System | 智能体系统](#agent-system--智能体系统)
- [Quick Start | 快速开始](#quick-start--快速开始)
- [Demo Output | 演示输出](#demo-output--演示输出)
- [Project Structure | 项目结构](#project-structure--项目结构)
- [Documentation | 文档](#documentation--文档)
- [Contributing | 贡献指南](#contributing--贡献指南)
- [License | 许可证](#license--许可证)

---

## Features | 核心特性

<table>
<tr>
<td width="50%">

### English

- **Template Method Pattern** — Abstract base class encapsulates common logic; subclasses customize business behavior
- **Layered Architecture** — Clean separation: Infrastructure → Routing → Business Agent → Presentation
- **Dependency Injection** — Interface-based design for loose coupling and easy testing
- **Hot/Cold Data Separation** — Redis for hot cache, MySQL for cold archival
- **Multi-Agent Routing** — LLM-powered intent recognition with strategy-based dispatch
- **Async Task Processing** — RabbitMQ message queue integration for long-running tasks
- **Cron Scheduling** — XXL-Job integration for periodic data archival and maintenance
- **Single-File Runnable** — Zero external dependencies required; all services are mock implementations

</td>
<td width="50%">

### 中文

- **模板方法模式** — 抽象基类封装通用逻辑，子类定制业务行为
- **分层架构** — 基础设施 → 路由 → 业务智能体 → 表示层，职责清晰
- **依赖注入** — 基于接口设计，实现松耦合与便捷测试
- **热冷数据分离** — Redis 存储热数据，MySQL 归档冷数据
- **多智能体路由** — LLM 驱动的意图识别与策略分发
- **异步任务处理** — RabbitMQ 消息队列集成，支持长时间任务
- **定时任务调度** — XXL-Job 集成，周期性数据归档与维护
- **单文件可运行** — 零外部依赖，所有服务均为模拟实现

</td>
</tr>
</table>

---

## Architecture | 系统架构

```mermaid
graph TB
    subgraph Presentation["Presentation Layer"]
        UI["User Interface / API Gateway"]
    end

    subgraph Routing["Routing Layer"]
        RA["RoutingAgent"]
        IR["Intent Recognition LLM"]
        RD["Request Dispatcher"]
    end

    subgraph Business["Business Agent Layer"]
        REC["RecommendationAgent"]
        CON["ConsultationAgent"]
        PUR["PurchaseAgent"]
        ASYNC["AsyncGenerationAgent"]
    end

    subgraph Infrastructure["Infrastructure Layer"]
        LLM["LLMService"]
        ES["VectorSearch ES"]
        REDIS["RedisService Hot"]
        MYSQL["MySQLService Cold"]
        MQ["MessageQueue RabbitMQ"]
    end

    subgraph Orchestration["Orchestration"]
        XXL["XXLJobAdmin"]
    end

    UI --> RA
    RA --> IR --> RD
    RD --> REC & CON & PUR & ASYNC
    REC --> ES & REDIS
    CON --> LLM
    PUR --> REDIS & MYSQL
    ASYNC --> MQ & REDIS
    REDIS <--> MYSQL
    XXL --> REDIS & MYSQL

    style Presentation fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style Routing fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style Business fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    style Infrastructure fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    style Orchestration fill:#e0f7fa,stroke:#006064,stroke-width:2px
```

### Data Flow | 数据流

```mermaid
sequenceDiagram
    actor User
    participant RA as RoutingAgent
    participant LLM as LLMService
    participant Agent as SubAgent
    participant Cache as RedisService
    participant DB as MySQLService
    participant ES as VectorSearch
    participant MQ as MessageQueue

    User->>RA: "Help me find some phones"
    RA->>Cache: check_cache()
    Cache-->>RA: cache miss
    RA->>Cache: manage_memory()
    Cache-->>RA: hot memory miss
    RA->>DB: query_history()
    DB-->>RA: cold data restored
    RA->>LLM: identify_intent()
    LLM-->>RA: intent = "recommendation"
    RA->>Agent: route_to → RecommendationAgent
    Agent->>Cache: check_cache / manage_memory
    Agent->>ES: vector_search(query)
    ES-->>Agent: [{id:1, score:0.95}, ...]
    Agent->>Agent: process_business_logic()
    Agent->>Cache: update_memory()
    Agent-->>RA: AgentResponse
    RA-->>User: "Here are your recommendations..."
```

---

## Design Patterns | 设计模式

### 1. Template Method Pattern | 模板方法模式

The `AbstractAgent` class defines the algorithm skeleton in `handle_message()`, while subclasses implement `_process_business_logic()`.

`AbstractAgent` 在 `handle_message()` 中定义算法骨架，子类实现 `_process_business_logic()`。

```python
class AbstractAgent(abc.ABC):
    def handle_message(self, message, session_id):
        # 1. Check cache
        # 2. Manage memory (hot/cold)
        # 3. Process business logic ← subclass implements
        # 4. Update memory
        pass

    @abc.abstractmethod
    def _process_business_logic(self, message) -> str:
        """Each subclass implements its own logic"""
        pass
```

### 2. Strategy Pattern | 策略模式

`RoutingAgent` uses intent-based routing to dispatch requests to the appropriate sub-agent.

`RoutingAgent` 根据意图将请求分发给对应的子智能体。

```python
class RoutingAgent(AbstractAgent):
    def _route_to_agent(self, intent: str):
        mapping = {
            "recommendation": AgentType.RECOMMENDATION,
            "consultation": AgentType.CONSULTATION,
            "purchase": AgentType.PURCHASE,
            "generation": AgentType.ASYNC_GENERATION,
        }
        return self.sub_agents.get(mapping.get(intent))
```

### 3. Dependency Injection | 依赖注入

All dependencies are injected through constructors, enabling easy mocking and testing.

所有依赖通过构造函数注入，方便模拟和测试。

```python
class RecommendationAgent(AbstractAgent):
    def __init__(self, vector_search, redis_service, mysql_service):
        super().__init__(AgentType.RECOMMENDATION, redis_service, mysql_service)
        self.vector_search = vector_search  # Injected
```

---

## Agent System | 智能体系统

| Agent | Responsibility | Key Dependencies | Pattern |
|-------|---------------|------------------|---------|
| **RoutingAgent** | Intent recognition & request dispatch | LLMService, SubAgents | Strategy |
| **RecommendationAgent** | Vector search-based product recommendations | VectorSearchService, Redis | Template Method |
| **ConsultationAgent** | LLM-powered Q&A responses | LLMService, Redis | Template Method |
| **PurchaseAgent** | Order creation & management | Redis, MySQL | Template Method |
| **AsyncGenerationAgent** | Async task processing via message queue | MessageQueueService, Redis | Template Method |

---

## Quick Start | 快速开始

### Prerequisites

- Python 3.9+
- No external dependencies required (all services are mock stubs)

### Run

```bash
# Clone the repository
git clone https://github.com/idonhve/Multi-Agent-AI-Customer-Service-System.git
cd Multi-Agent-AI-Customer-Service-System

# Run the demo
python multi_agent_routing_system.py
```

### Expected Output

The demo simulates 5 user requests across different intent categories, demonstrating:
1. Intent recognition via LLM
2. Agent dispatch and routing
3. Hot/cold memory management with Redis/MySQL
4. Cache hit/miss behavior
5. Session archival and cold data recovery

---

## Demo Output | 演示输出

```
============================================================
正在初始化多智能体分层路由系统...
============================================================

[1/3] 初始化基础设施层服务...
  [XXL-Job] 注册定时任务: session_archive (cron=0 0 2 * * ?)
[2/3] 初始化业务智能体...
[3/3] 初始化路由智能体...

[OK] 系统初始化完成！
============================================================

============================================================
【请求 1/5】用户输入: 帮我推荐一些手机
============================================================
  [LLM] 调用大模型 (第1次): 根据以下对话，识别用户意图...
  [ROUTING] 识别意图: recommendation
  [ROUTING] 路由到: recommendation
  [ES] 向量检索: '帮我推荐一些手机' (top_k=5)
  [Redis] 写入缓存: session:... (TTL=3600s)

【响应】根据您的需求，为您推荐以下商品：
- 相关商品1 (相关度: 0.95)
- 相关商品2 (相关度: 0.87)

... (3 more requests, cache hit demo, and cold data recovery)
```

Full output: [examples/output_terminal.txt](examples/output_terminal.txt)

---

## Project Structure | 项目结构

```
multi-agent-ai-system/
├── multi_agent_routing_system.py   # Main application (single file)
├── requirements.txt                 # Python dependencies
├── README.md                        # Project documentation
├── LICENSE                          # MIT License
├── docs/
│   ├── architecture.md              # Detailed architecture design
│   ├── api.md                       # API reference
│   └── usage.md                     # Usage guide
├── examples/
│   ├── demonstration.md             # Demo walkthrough
│   └── output_terminal.txt          # Full demo output
├── screenshots/
│   ├── architecture_diagram.png     # Architecture diagram (PNG)
│   ├── architecture.drawio          # Editable diagram source
│   └── system_architecture.drawio   # Alternative layout
└── .gitignore
```

---

## Documentation | 文档

| Document | Description |
|----------|-------------|
| [Architecture Design](docs/architecture.md) | In-depth architecture with design rationale |
| [API Reference](docs/api.md) | Full API documentation for all classes |
| [Usage Guide](docs/usage.md) | Step-by-step usage instructions |
| [Demo Walkthrough](examples/demonstration.md) | Detailed demo explanation |

---

## Real Service Integration | 真实服务集成

The system uses mock stubs by default. To integrate real services:

```python
from multi_agent_routing_system import AIServiceFactory

# Replace mock services with real implementations
llm_service = RealLLMService(api_key="sk-...")
vector_search = RealVectorSearchService(host="es-cluster:9200")
redis_service = RedisService(host="redis-cluster", port=6379)
mysql_service = MySQLService(
    host="mysql-cluster",
    database="ai_customer_service"
)
message_queue = RabbitMQService(
    host="rabbitmq-cluster",
    queue="ai_tasks"
)

# Build the system with real services
routing_agent = AIServiceFactory.create_system_with(
    llm=llm_service,
    vector_search=vector_search,
    redis=redis_service,
    mysql=mysql_service,
    message_queue=message_queue
)
```

---

## Scalability | 可扩展性

- **Horizontal Scaling**: Add more agent instances behind a load balancer
- **Distributed Cache**: Redis Cluster for session state
- **Database Sharding**: MySQL read replicas for archival queries
- **Message Queue Cluster**: RabbitMQ clustering for async task distribution
- **Service Mesh**: Istio/Linkerd for intelligent traffic routing between agents

---

## Contributing | 贡献指南

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## License | 许可证

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## Author | 作者

**idonhve** — [GitHub](https://github.com/idonhve)

---

## Star History | 星标历史

If you find this project helpful, please give it a ⭐️!

如果这个项目对您有帮助，欢迎点亮 ⭐️！

---

*Built with Python, Design Patterns, and ❤️ for clean architecture.*