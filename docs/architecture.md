# Architecture Design | 架构设计

## English Introduction

### System Architecture Overview

```mermaid
graph TB
    subgraph Presentation["Presentation Layer 表现层"]
        UI["User Interface / API Gateway"]
    end
    subgraph Routing["Routing Layer 路由层"]
        RA["RoutingAgent 路由智能体"]
        I1["Intent Recognition 意图识别"]
        I2["Request Dispatcher 请求分发"]
        I3["Load Balancer 负载均衡"]
    end
    subgraph Business["Business Agent Layer 业务智能体层"]
        REC["RecommendationAgent 推荐"]
        CON["ConsultationAgent 咨询"]
        PUR["PurchaseAgent 购买"]
        ASYNC["AsyncGenerationAgent 生成"]
    end
    subgraph Infrastructure["Infrastructure Layer 基础设施层"]
        LLM["LLMService 大模型"]
        ES["VectorSearchService ES检索"]
        REDIS["RedisService 热缓存"]
        MYSQL["MySQLService 冷归档"]
        MQ["MessageQueueService 消息队列"]
    end
    UI --> RA
    RA --> I1 & I2 & I3
    I2 --> REC & CON & PUR & ASYNC
    REC --> ES & REDIS
    CON --> LLM
    PUR --> REDIS & MYSQL
    ASYNC --> MQ & REDIS
    REDIS <--> MYSQL
    style Presentation fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style Routing fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style Business fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    style Infrastructure fill:#fce4ec,stroke:#880e4f,stroke-width:2px
```


### Design Patterns

#### 1. Template Method Pattern

The AbstractAgent base class implements the Template Method pattern:

`python
class AbstractAgent(abc.ABC):
    def handle_message(self, message: Message, session_id: str) -> AgentResponse:
        # Template method - defines algorithm skeleton
        cached_response = self._check_cache(message, session_id)
        if cached_response:
            return cached_response
        
        self._manage_memory(session_id)
        response_content = self._process_business_logic(message)  # Abstract method
        self._update_memory(message, response_content)
        
        return AgentResponse(content=response_content, ...)
    
    @abc.abstractmethod
    def _process_business_logic(self, message: Message) -> str:
        # Subclasses implement specific business logic
        pass
`

**Benefits:**
- Code reuse across different agents
- Consistent message processing flow
- Easy to add new agent types

#### 2. Dependency Injection Pattern

All dependencies are injected through constructors:

`python
class RecommendationAgent(AbstractAgent):
    def __init__(self,
                 vector_search: VectorSearchService,  # Injected dependency
                 redis_service: RedisService,          # Injected dependency
                 mysql_service: MySQLService):         # Injected dependency
        super().__init__(AgentType.RECOMMENDATION, redis_service, mysql_service)
        self.vector_search = vector_search
`

**Benefits:**
- Loose coupling between components
- Easy to test with mock implementations
- Flexible to swap implementations

#### 3. Strategy Pattern

Different routing strategies can be implemented:

`python
class RoutingAgent(AbstractAgent):
    def _route_to_agent(self, intent: str) -> Optional[AbstractAgent]:
        # Strategy: Intent-based routing
        intent_mapping = {
            "recommendation": AgentType.RECOMMENDATION,
            "consultation": AgentType.CONSULTATION,
            # ...
        }
        return self.sub_agents.get(intent_mapping.get(intent))
`

### Data Flow Architecture

```mermaid
sequenceDiagram
    actor User as User 用户
    participant RA as RoutingAgent
    participant LLM as LLMService
    participant SA as SubAgent 子智能体
    participant Cache as RedisService
    participant DB as MySQLService
    participant ES as VectorSearchService
    participant MQ as MessageQueueService
    User->>RA: "帮我推荐一些手机"
    RA->>RA: handle_message(message, session_id)
    RA->>Cache: _check_cache(message, session_id)
    Cache-->>RA: cache miss
    RA->>Cache: _manage_memory(session_id)
    Cache-->>RA: hot memory miss
    RA->>DB: query_history(session_id)
    DB-->>RA: archived data (if any)
    RA->>LLM: chat(prompt, context)
    LLM-->>RA: intent = "recommendation"
    RA->>SA: route_to → RecommendationAgent
    SA->>Cache: _check_cache + _manage_memory
    SA->>ES: search(query, top_k)
    ES-->>SA: [{id:1, score:0.95}, ...]
    SA->>SA: _process_business_logic(message)
    SA->>Cache: _update_memory(message, response)
    SA-->>RA: AgentResponse
    RA-->>User: "为您推荐以下商品..."
```


### Hot/Cold Data Separation Strategy

```mermaid
stateDiagram-v2
    [*] --> NewSession: User Joins 用户接入
    state Redis_Hot {
        NewSession --> HotMemory: Load to Redis
        HotMemory --> Active: Active Session
        Active --> Active: Message Flow
        Active --> ArchiveTrigger: Messages > 20
    }
    state MySQL_Cold {
        ArchiveTrigger --> Archived: Archive to MySQL
        Archived --> ColdStorage: Long-term Storage
    }
    state Recovery {
        ColdStorage --> Restore: Cache Miss Trigger
        Restore --> HotMemory: Restore to Redis
    }
    HotMemory --> SessionEnd: Session Timeout
    ColdStorage --> [*]: Data Expired
    SessionEnd --> [*]: Cleanup
    note right of Active: TTL: 3600s, Fast Access
    note right of ColdStorage: Persistent, Queryable
```


### Component Responsibilities

#### RoutingAgent
- **Primary Responsibility**: Intent recognition and request dispatching
- **Key Methods**: _identify_intent(), _route_to_agent()
- **Dependencies**: LLM Service, Sub-agents

#### RecommendationAgent
- **Primary Responsibility**: Product recommendations using vector search
- **Key Methods**: _process_business_logic() with ES queries
- **Dependencies**: Vector Search Service, Redis, MySQL

#### ConsultationAgent
- **Primary Responsibility**: Q&A responses using LLM
- **Key Methods**: _process_business_logic() with LLM generation
- **Dependencies**: LLM Service, Redis, MySQL

#### PurchaseAgent
- **Primary Responsibility**: Order creation and management
- **Key Methods**: _process_business_logic() with order logic
- **Dependencies**: Redis, MySQL

#### AsyncGenerationAgent
- **Primary Responsibility**: Async task processing
- **Key Methods**: _process_business_logic() with message queue
- **Dependencies**: Message Queue Service, Redis, MySQL

### Scalability Considerations

1. **Horizontal Scaling**: Add more agent instances
2. **Load Balancing**: Distribute requests across agents
3. **Caching Strategy**: Redis cluster for distributed cache
4. **Database Sharding**: MySQL read replicas for archival
5. **Message Queue**: RabbitMQ cluster for async processing

---

## 中文介绍

### 系统架构概览

多智能体AI客服系统遵循**分层架构模式**，职责清晰分离：

`
┌─────────────────────────────────────────────────────────┐
│                   表现层                                 │
│                  (用户界面)                              │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                   路由层                                 │
│              (RoutingAgent)                             │
│         • 意图识别                                       │
│         • 请求分发                                       │
│         • 负载均衡                                       │
└─────┬───────────┬────────────┬──────────────┬───────────┘
      │           │            │              │
┌─────▼─────┐ ┌──▼─────┐  ┌───▼──────┐  ┌───▼──────────┐
│推荐智能体 │ │咨询智能体│  │购买智能体│  │异步生成智能体 │
└─────┬─────┘ └──┬─────┘  └───┬──────┘  └───┬──────────┘
      │          │            │              │
└─────┬──────────┴────────────┴──────────────┘
      │
┌─────▼──────────────────────────────────────────────────┐
│               基础设施层                                │
│  ┌────────┬────────┬────────┬────────┬────────────┐   │
│  │  LLM   │   ES   │ Redis  │ MySQL  │ RabbitMQ   │   │
│  │ 服务   │ 向量检索│ 缓存   │ 归档   │ 消息队列   │   │
│  └────────┴────────┴────────┴────────┴────────────┘   │
└────────────────────────────────────────────────────────┘
`

### 设计模式

#### 1. 模板方法模式

AbstractAgent 基类实现了模板方法模式：

`python
class AbstractAgent(abc.ABC):
    def handle_message(self, message: Message, session_id: str) -> AgentResponse:
        # 模板方法 - 定义算法骨架
        cached_response = self._check_cache(message, session_id)
        if cached_response:
            return cached_response
        
        self._manage_memory(session_id)
        response_content = self._process_business_logic(message)  # 抽象方法
        self._update_memory(message, response_content)
        
        return AgentResponse(content=response_content, ...)
    
    @abc.abstractmethod
    def _process_business_logic(self, message: Message) -> str:
        # 子类实现具体业务逻辑
        pass
`

**优势：**
- 不同智能体间代码复用
- 一致的消息处理流程
- 易于添加新的智能体类型

#### 2. 依赖注入模式

所有依赖通过构造函数注入：

`python
class RecommendationAgent(AbstractAgent):
    def __init__(self,
                 vector_search: VectorSearchService,  # 注入的依赖
                 redis_service: RedisService,          # 注入的依赖
                 mysql_service: MySQLService):         # 注入的依赖
        super().__init__(AgentType.RECOMMENDATION, redis_service, mysql_service)
        self.vector_search = vector_search
`

**优势：**
- 组件间松耦合
- 易于使用模拟实现进行测试
- 灵活替换实现

#### 3. 策略模式

可以实现不同的路由策略：

`python
class RoutingAgent(AbstractAgent):
    def _route_to_agent(self, intent: str) -> Optional[AbstractAgent]:
        # 策略：基于意图的路由
        intent_mapping = {
            "recommendation": AgentType.RECOMMENDATION,
            "consultation": AgentType.CONSULTATION,
            # ...
        }
        return self.sub_agents.get(intent_mapping.get(intent))
`

### 数据流架构

`
用户请求 → 路由智能体 → 意图识别 → 子智能体选择
                                    ↓
                         业务逻辑处理
                                    ↓
                         响应生成
                                    ↓
                         记忆管理
                                    ↓
                         热冷数据存储
                                    ↓
                         响应用户
`

### 热冷数据分离策略

`
┌────────────────────────────────────────────────────────┐
│                    数据生命周期                          │
├────────────────────────────────────────────────────────┤
│                                                        │
│  1. 新会话 → Redis热数据                                │
│     • 快速访问                                         │
│     • 低延迟                                           │
│     • TTL: 3600秒                                      │
│                                                        │
│  2. 会话 > 20条消息 → MySQL冷数据归档                 │
│     • 长期存储                                         │
│     • 成本效益高                                       │
│     • 可查询历史                                       │
│                                                        │
│  3. 缓存未命中 → MySQL → Redis恢复                    │
│     • 无缝用户体验                                     │
│     • 自动数据恢复                                     │
│                                                        │
└────────────────────────────────────────────────────────┘
`

### 组件职责

#### RoutingAgent
- **主要职责**：意图识别和请求分发
- **关键方法**：_identify_intent(), _route_to_agent()
- **依赖**：LLM服务、子智能体

#### RecommendationAgent
- **主要职责**：使用向量检索进行商品推荐
- **关键方法**：_process_business_logic() 包含ES查询
- **依赖**：向量检索服务、Redis、MySQL

#### ConsultationAgent
- **主要职责**：使用LLM进行问答响应
- **关键方法**：_process_business_logic() 包含LLM生成
- **依赖**：LLM服务、Redis、MySQL

#### PurchaseAgent
- **主要职责**：订单创建和管理
- **关键方法**：_process_business_logic() 包含订单逻辑
- **依赖**：Redis、MySQL

#### AsyncGenerationAgent
- **主要职责**：异步任务处理
- **关键方法**：_process_business_logic() 包含消息队列
- **依赖**：消息队列服务、Redis、MySQL

### 可扩展性考虑

1. **水平扩展**：添加更多智能体实例
2. **负载均衡**：在智能体间分发请求
3. **缓存策略**：Redis集群实现分布式缓存
4. **数据库分片**：MySQL读副本用于归档
5. **消息队列**：RabbitMQ集群用于异步处理

---

## Technical Decisions | 技术决策

### 为什么选择Python？
- 丰富的AI/ML生态系统
- 简洁的语法，易于维护
- 强大的类型系统支持

### 为什么使用模板方法模式？
- 代码复用和一致性
- 清晰的算法骨架
- 易于扩展和维护

### 为什么实现热冷数据分离？
- 性能优化：热数据快速访问
- 成本控制：冷数据长期存储
- 用户体验：无缝数据恢复
