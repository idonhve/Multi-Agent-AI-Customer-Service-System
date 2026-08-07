# API Reference | API参考

## English Introduction

### Core Classes | 核心类

#### AbstractAgent

Base class for all agents using the Template Method pattern.

**Constructor:**
`python
def __init__(self, 
             agent_type: AgentType,
             redis_service: RedisService,
             mysql_service: MySQLService)
`

**Methods:**

| Method | Return Type | Description |
|--------|-------------|-------------|
| handle_message(message, session_id) | AgentResponse | Main entry point for processing messages |
| _check_cache(message, session_id) | Optional[AgentResponse] | Check for cached responses |
| _manage_memory(session_id) | None | Manage session memory with hot/cold data separation |
| _update_memory(message, response) | None | Update session memory |
| _archive_session(session_id) | None | Archive session to cold storage |
| _process_business_logic(message) | str | *Abstract method* - Implement business logic |

**Usage Example:**
`python
class MyAgent(AbstractAgent):
    def _process_business_logic(self, message: Message) -> str:
        return f"Processed: {message.content}"
`

#### RoutingAgent

Handles intent recognition and request dispatching.

**Constructor:**
`python
def __init__(self, 
             llm_service: LLMService,
             redis_service: RedisService,
             mysql_service: MySQLService,
             sub_agents: Dict[AgentType, AbstractAgent])
`

**Additional Methods:**

| Method | Return Type | Description |
|--------|-------------|-------------|
| _identify_intent(message) | str | Identify user intent using LLM |
| _route_to_agent(intent) | Optional[AbstractAgent] | Route to appropriate sub-agent |

**Usage Example:**
`python
# Create routing agent
routing_agent = RoutingAgent(
    llm_service=llm_service,
    redis_service=redis_service,
    mysql_service=mysql_service,
    sub_agents={
        AgentType.RECOMMENDATION: recommendation_agent,
        AgentType.CONSULTATION: consultation_agent,
        AgentType.PURCHASE: purchase_agent,
        AgentType.ASYNC_GENERATION: async_generation_agent
    }
)

# Process message
message = Message(role="user", content="推荐一些手机")
response = routing_agent.handle_message(message, "session_1")
`

#### RecommendationAgent

Provides product recommendations using vector search.

**Constructor:**
`python
def __init__(self,
             vector_search: VectorSearchService,
             redis_service: RedisService,
             mysql_service: MySQLService)
`

**Business Logic:**
`python
def _process_business_logic(self, message: Message) -> str:
    # 1. Vector search
    results = self.vector_search.search(message.content, top_k=5)
    
    # 2. Build recommendations
    recommendations = []
    for item in results:
        recommendations.append(f"• {item['content']} (相关度: {item['score']:.2f})")
    
    # 3. Generate response
    return f"根据您的需求，为您推荐以下商品：\n" + "\n".join(recommendations)
`

#### ConsultationAgent

Handles Q&A using LLM generation.

**Constructor:**
`python
def __init__(self,
             llm_service: LLMService,
             redis_service: RedisService,
             mysql_service: MySQLService)
`

**Business Logic:**
`python
def _process_business_logic(self, message: Message) -> str:
    # Build context from conversation history
    context_messages = [
        {"role": msg.role, "content": msg.content}
        for msg in self.session_memory
    ]
    context_messages.append({"role": "user", "content": message.content})
    
    # Generate response using LLM
    prompt = f"根据以下对话历史，回答用户的问题：\n{json.dumps(context_messages, ensure_ascii=False)}"
    answer = self.llm.generate(prompt)
    
    return f"咨询回复：{answer}"
`

#### PurchaseAgent

Manages order creation and processing.

**Constructor:**
`python
def __init__(self,
             redis_service: RedisService,
             mysql_service: MySQLService)
`

**Business Logic:**
`python
def _process_business_logic(self, message: Message) -> str:
    # Create order
    order_id = str(uuid.uuid4())[:8]
    
    response = f"已为您创建订单：\n" \
              f"• 订单号: {order_id}\n" \
              f"• 商品: {message.content}\n" \
              f"• 状态: 待支付\n" \
              f"请完成支付以确认订单。"
    
    return response
`

#### AsyncGenerationAgent

Handles async task processing with message queues.

**Constructor:**
`python
def __init__(self,
             message_queue: MessageQueueService,
             redis_service: RedisService,
             mysql_service: MySQLService)
`

**Business Logic:**
`python
def _process_business_logic(self, message: Message) -> str:
    # Check cache first
    cache_key = f"generation:task:{hash(message.content)}"
    cached_result = self.redis.get(cache_key)
    if cached_result:
        return f"您之前已生成过相同内容，结果如下：\n{cached_result}"
    
    # Create async task
    task_payload = {
        "user_message": message.content,
        "session_id": "demo_session",
        "created_at": time.time()
    }
    
    task_id = self.message_queue.send_task("image_generation", task_payload)
    
    return f"✅ 您的生成任务已提交：\n" \
          f"• 任务ID: {task_id}\n" \
          f"• 任务类型: 图像生成\n" \
          f"• 预计完成时间: 2-3分钟\n" \
          f"您可以稍后查询任务状态和结果。"
`

### Data Models | 数据模型

#### Message

Represents a chat message.

**Attributes:**
`python
@dataclass
class Message:
    role: str              # "user", "assistant", "system"
    content: str           # Message content
    timestamp: float       # Unix timestamp (auto-generated)
`

**Usage:**
`python
message = Message(role="user", content="帮我推荐一些手机")
print(message.timestamp)  # Auto-generated timestamp
`

#### AgentResponse

Represents an agent's response.

**Attributes:**
`python
@dataclass
class AgentResponse:
    content: str           # Response content
    agent_type: AgentType  # Type of agent that generated response
    metadata: Dict         # Additional metadata (session_id, etc.)
`

**Usage:**
`python
response = AgentResponse(
    content="为您推荐以下商品...",
    agent_type=AgentType.RECOMMENDATION,
    metadata={"session_id": "session_1", "processing_time": 0.5}
)
`

#### AgentType

Enumeration of agent types.

**Values:**
`python
class AgentType(Enum):
    ROUTING = "routing"
    RECOMMENDATION = "recommendation"
    CONSULTATION = "consultation"
    PURCHASE = "purchase"
    ASYNC_GENERATION = "async_generation"
`

### Service Interfaces | 服务接口

#### LLMService

Interface for LLM services.

**Methods:**
`python
def chat(self, prompt: str, context: Optional[Dict] = None) -> str:
    """Chat with LLM, return response"""
    
def generate(self, prompt: str) -> str:
    """Generate content using LLM"""
`

#### VectorSearchService

Interface for vector search services.

**Methods:**
`python
def search(self, query: str, top_k: int = 5) -> List[Dict]:
    """Search for similar items, return top_k results"""
`

**Return Format:**
`python
[
    {"id": 1, "score": 0.95, "content": "相关商品1"},
    {"id": 2, "score": 0.87, "content": "相关商品2"}
]
`

#### RedisService

Interface for Redis cache services.

**Methods:**
`python
def get(self, key: str) -> Optional[Any]:
    """Get value from Redis"""
    
def set(self, key: str, value: Any, ttl: int = 3600):
    """Set value in Redis with TTL"""
    
def exists(self, key: str) -> bool:
    """Check if key exists in Redis"""
`

#### MySQLService

Interface for MySQL database services.

**Methods:**
`python
def archive_session(self, session_id: str, messages: List[Dict]):
    """Archive session to MySQL"""
    
def query_history(self, session_id: str) -> List[Dict]:
    """Query archived session history"""
`

#### MessageQueueService

Interface for message queue services.

**Methods:**
`python
def send_task(self, task_type: str, payload: Dict) -> str:
    """Send task to message queue, return task_id"""
`

---

## 中文介绍

### 核心类

#### AbstractAgent

所有智能体的基类，使用模板方法模式。

**构造函数:**
`python
def __init__(self, 
             agent_type: AgentType,
             redis_service: RedisService,
             mysql_service: MySQLService)
`

**方法:**

| 方法 | 返回类型 | 描述 |
|------|----------|------|
| handle_message(message, session_id) | AgentResponse | 处理消息的主要入口点 |
| _check_cache(message, session_id) | Optional[AgentResponse] | 检查缓存响应 |
| _manage_memory(session_id) | None | 管理会话记忆，实现热冷数据分离 |
| _update_memory(message, response) | None | 更新会话记忆 |
| _archive_session(session_id) | None | 归档会话到冷存储 |
| _process_business_logic(message) | str | *抽象方法* - 实现业务逻辑 |

**使用示例:**
`python
class MyAgent(AbstractAgent):
    def _process_business_logic(self, message: Message) -> str:
        return f"已处理: {message.content}"
`

#### RoutingAgent

处理意图识别和请求分发。

**构造函数:**
`python
def __init__(self, 
             llm_service: LLMService,
             redis_service: RedisService,
             mysql_service: MySQLService,
             sub_agents: Dict[AgentType, AbstractAgent])
`

**附加方法:**

| 方法 | 返回类型 | 描述 |
|------|----------|------|
| _identify_intent(message) | str | 使用LLM识别用户意图 |
| _route_to_agent(intent) | Optional[AbstractAgent] | 路由到适当的子智能体 |

**使用示例:**
`python
# 创建路由智能体
routing_agent = RoutingAgent(
    llm_service=llm_service,
    redis_service=redis_service,
    mysql_service=mysql_service,
    sub_agents={
        AgentType.RECOMMENDATION: recommendation_agent,
        AgentType.CONSULTATION: consultation_agent,
        AgentType.PURCHASE: purchase_agent,
        AgentType.ASYNC_GENERATION: async_generation_agent
    }
)

# 处理消息
message = Message(role="user", content="推荐一些手机")
response = routing_agent.handle_message(message, "session_1")
`

#### RecommendationAgent

使用向量检索提供商品推荐。

**构造函数:**
`python
def __init__(self,
             vector_search: VectorSearchService,
             redis_service: RedisService,
             mysql_service: MySQLService)
`

**业务逻辑:**
`python
def _process_business_logic(self, message: Message) -> str:
    # 1. 向量检索
    results = self.vector_search.search(message.content, top_k=5)
    
    # 2. 构建推荐结果
    recommendations = []
    for item in results:
        recommendations.append(f"• {item['content']} (相关度: {item['score']:.2f})")
    
    # 3. 生成响应
    return f"根据您的需求，为您推荐以下商品：\n" + "\n".join(recommendations)
`

#### ConsultationAgent

使用LLM生成处理问答。

**构造函数:**
`python
def __init__(self,
             llm_service: LLMService,
             redis_service: RedisService,
             mysql_service: MySQLService)
`

**业务逻辑:**
`python
def _process_business_logic(self, message: Message) -> str:
    # 从对话历史构建上下文
    context_messages = [
        {"role": msg.role, "content": msg.content}
        for msg in self.session_memory
    ]
    context_messages.append({"role": "user", "content": message.content})
    
    # 使用LLM生成响应
    prompt = f"根据以下对话历史，回答用户的问题：\n{json.dumps(context_messages, ensure_ascii=False)}"
    answer = self.llm.generate(prompt)
    
    return f"咨询回复：{answer}"
`

#### PurchaseAgent

管理订单创建和处理。

**构造函数:**
`python
def __init__(self,
             redis_service: RedisService,
             mysql_service: MySQLService)
`

**业务逻辑:**
`python
def _process_business_logic(self, message: Message) -> str:
    # 创建订单
    order_id = str(uuid.uuid4())[:8]
    
    response = f"已为您创建订单：\n" \
              f"• 订单号: {order_id}\n" \
              f"• 商品: {message.content}\n" \
              f"• 状态: 待支付\n" \
              f"请完成支付以确认订单。"
    
    return response
`

#### AsyncGenerationAgent

使用消息队列处理异步任务。

**构造函数:**
`python
def __init__(self,
             message_queue: MessageQueueService,
             redis_service: RedisService,
             mysql_service: MySQLService)
`

**业务逻辑:**
`python
def _process_business_logic(self, message: Message) -> str:
    # 首先检查缓存
    cache_key = f"generation:task:{hash(message.content)}"
    cached_result = self.redis.get(cache_key)
    if cached_result:
        return f"您之前已生成过相同内容，结果如下：\n{cached_result}"
    
    # 创建异步任务
    task_payload = {
        "user_message": message.content,
        "session_id": "demo_session",
        "created_at": time.time()
    }
    
    task_id = self.message_queue.send_task("image_generation", task_payload)
    
    return f"✅ 您的生成任务已提交：\n" \
          f"• 任务ID: {task_id}\n" \
          f"• 任务类型: 图像生成\n" \
          f"• 预计完成时间: 2-3分钟\n" \
          f"您可以稍后查询任务状态和结果。"
`

### 数据模型

#### Message

表示聊天消息。

**属性:**
`python
@dataclass
class Message:
    role: str              # "user", "assistant", "system"
    content: str           # 消息内容
    timestamp: float       # Unix时间戳（自动生成）
`

**使用:**
`python
message = Message(role="user", content="帮我推荐一些手机")
print(message.timestamp)  # 自动生成的时间戳
`

#### AgentResponse

表示智能体的响应。

**属性:**
`python
@dataclass
class AgentResponse:
    content: str           # 响应内容
    agent_type: AgentType  # 生成响应的智能体类型
    metadata: Dict         # 附加元数据（session_id等）
`

**使用:**
`python
response = AgentResponse(
    content="为您推荐以下商品...",
    agent_type=AgentType.RECOMMENDATION,
    metadata={"session_id": "session_1", "processing_time": 0.5}
)
`

#### AgentType

智能体类型枚举。

**值:**
`python
class AgentType(Enum):
    ROUTING = "routing"
    RECOMMENDATION = "recommendation"
    CONSULTATION = "consultation"
    PURCHASE = "purchase"
    ASYNC_GENERATION = "async_generation"
`

### 服务接口

#### LLMService

LLM服务接口。

**方法:**
`python
def chat(self, prompt: str, context: Optional[Dict] = None) -> str:
    """与LLM对话，返回响应"""
    
def generate(self, prompt: str) -> str:
    """使用LLM生成内容"""
`

#### VectorSearchService

向量检索服务接口。

**方法:**
`python
def search(self, query: str, top_k: int = 5) -> List[Dict]:
    """搜索相似项，返回top_k结果"""
`

**返回格式:**
`python
[
    {"id": 1, "score": 0.95, "content": "相关商品1"},
    {"id": 2, "score": 0.87, "content": "相关商品2"}
]
`

#### RedisService

Redis缓存服务接口。

**方法:**
`python
def get(self, key: str) -> Optional[Any]:
    """从Redis获取值"""
    
def set(self, key: str, value: Any, ttl: int = 3600):
    """在Redis中设置值，带TTL"""
    
def exists(self, key: str) -> bool:
    """检查Redis中是否存在key"""
`

#### MySQLService

MySQL数据库服务接口。

**方法:**
`python
def archive_session(self, session_id: str, messages: List[Dict]):
    """将会话归档到MySQL"""
    
def query_history(self, session_id: str) -> List[Dict]:
    """查询归档的会话历史"""
`

#### MessageQueueService

消息队列服务接口。

**方法:**
`python
def send_task(self, task_type: str, payload: Dict) -> str:
    """发送任务到消息队列，返回task_id"""
`

---

## Error Handling | 错误处理

### Custom Exceptions | 自定义异常

`python
class AgentException(Exception):
    """Base exception for agent errors"""
    pass

class RoutingException(AgentException):
    """Exception for routing errors"""
    pass

class CacheException(AgentException):
    """Exception for cache errors"""
    pass

class MemoryException(AgentException):
    """Exception for memory management errors"""
    pass

# Usage
try:
    response = routing_agent.handle_message(message, session_id)
except RoutingException as e:
    print(f"Routing error: {e}")
except CacheException as e:
    print(f"Cache error: {e}")
except AgentException as e:
    print(f"Agent error: {e}")
`

### Logging Configuration | 日志配置

`python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('agent_system.log'),
        logging.StreamHandler()
    ]
)

# Use logging in agents
class RecommendationAgent(AbstractAgent):
    def _process_business_logic(self, message: Message) -> str:
        logging.info(f"Processing recommendation request: {message.content}")
        try:
            results = self.vector_search.search(message.content)
            logging.info(f"Found {len(results)} results")
            return self._build_recommendations(results)
        except Exception as e:
            logging.error(f"Error in recommendation: {e}")
            raise AgentException(f"Recommendation failed: {e}")
`

---

## Performance Considerations | 性能考虑

### Async Operations | 异步操作

`python
import asyncio

class AsyncAbstractAgent(AbstractAgent):
    async def handle_message_async(self, message: Message, session_id: str) -> AgentResponse:
        # Async version of handle_message
        cached_response = await self._check_cache_async(message, session_id)
        if cached_response:
            return cached_response
        
        await self._manage_memory_async(session_id)
        response_content = await self._process_business_logic_async(message)
        await self._update_memory_async(message, response_content)
        
        return AgentResponse(content=response_content, agent_type=self.agent_type)
`

### Batch Processing | 批量处理

`python
class BatchProcessor:
    def __init__(self, agent: AbstractAgent, batch_size: int = 10):
        self.agent = agent
        self.batch_size = batch_size
        self.message_queue = []
    
    def add_message(self, message: Message, session_id: str):
        self.message_queue.append((message, session_id))
        
        if len(self.message_queue) >= self.batch_size:
            return self.process_batch()
        return None
    
    def process_batch(self) -> List[AgentResponse]:
        responses = []
        for message, session_id in self.message_queue:
            response = self.agent.handle_message(message, session_id)
            responses.append(response)
        
        self.message_queue.clear()
        return responses
`

---

**API Reference Complete! / API参考完成！**
