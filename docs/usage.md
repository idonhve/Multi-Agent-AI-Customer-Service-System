# Usage Guide | 使用指南

## English Introduction

### Prerequisites | 前置要求

- Python 3.9 or higher
- Git (for cloning the repository)
- Basic understanding of design patterns

### Installation | 安装步骤

#### 1. Clone the Repository
`ash
git clone https://github.com/idonhve/multi-agent-ai-system.git
cd multi-agent-ai-system
`

#### 2. Create Virtual Environment
`ash
# On macOS/Linux
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
`

#### 3. Install Dependencies
`ash
pip install -r requirements.txt
`

### Quick Start | 快速开始

#### Running the Demo
`ash
python multi_agent_routing_system.py
`

This will run a comprehensive demo showing:
- System initialization
- Multiple user requests processing
- Agent routing and dispatching
- Memory management
- Data archival

#### Expected Output
`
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
开始处理用户请求...
============================================================

============================================================
【请求 1/5】用户输入: 帮我推荐一些手机
============================================================

[ROUTING] 处理消息: 帮我推荐一些手机
  [LLM] 调用大模型 (第1次): 根据以下对话，识别用户意图...
  [ROUTING] 识别意图: recommendation
  [ROUTING] 路由到: recommendation

[RECOMMENDATION] 处理消息: 帮我推荐一些手机
  [ES] 向量检索: '帮我推荐一些手机' (top_k=5)
  
【响应】根据您的需求，为您推荐以下商品：
- 相关商品1 (相关度: 0.95)
- 相关商品2 (相关度: 0.87)
【处理智能体】routing
`

### Advanced Usage | 高级使用

#### Custom Agent Implementation

Create your own agent by extending AbstractAgent:

`python
class CustomAgent(AbstractAgent):
    def __init__(self, 
                 redis_service: RedisService,
                 mysql_service: MySQLService,
                 custom_dependency: Any):
        super().__init__(AgentType.CUSTOM, redis_service, mysql_service)
        self.custom_dependency = custom_dependency
    
    def _process_business_logic(self, message: Message) -> str:
        # Implement your custom business logic
        result = self.custom_dependency.process(message.content)
        return f"Custom processing result: {result}"
`

#### Adding Custom Services

Implement custom service interfaces:

`python
class CustomLLMService:
    def __init__(self, api_key: str, model: str = "gpt-4"):
        self.api_key = api_key
        self.model = model
    
    def chat(self, prompt: str, context: Optional[Dict] = None) -> str:
        # Call your custom LLM API
        response = requests.post(
            "https://your-llm-api.com/chat",
            json={"prompt": prompt, "model": self.model},
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return response.json()["response"]
`

#### Configuration Management

Create a configuration file:

`python
# config.py
class Config:
    # Redis Configuration
    REDIS_HOST = "localhost"
    REDIS_PORT = 6379
    REDIS_DB = 0
    
    # MySQL Configuration
    MYSQL_HOST = "localhost"
    MYSQL_PORT = 3306
    MYSQL_DATABASE = "ai_system"
    MYSQL_USER = "root"
    MYSQL_PASSWORD = "password"
    
    # LLM Configuration
    LLM_API_KEY = "your-api-key"
    LLM_MODEL = "gpt-4"
    
    # Elasticsearch Configuration
    ES_HOST = "localhost"
    ES_PORT = 9200
    ES_INDEX = "products"
    
    # RabbitMQ Configuration
    RABBITMQ_HOST = "localhost"
    RABBITMQ_PORT = 5672
    RABBITMQ_USER = "guest"
    RABBITMQ_PASSWORD = "guest"
`

### Testing | 测试

#### Unit Tests
`ash
# Create test file: test_agents.py
import pytest
from multi_agent_routing_system import RecommendationAgent, Message

def test_recommendation_agent():
    # Mock dependencies
    mock_vector_search = MockVectorSearchService()
    mock_redis = MockRedisService()
    mock_mysql = MockMySQLService()
    
    # Create agent
    agent = RecommendationAgent(mock_vector_search, mock_redis, mock_mysql)
    
    # Test message processing
    message = Message(role="user", content="推荐手机")
    response = agent.handle_message(message, "test_session")
    
    assert "推荐" in response.content
    assert response.agent_type == AgentType.RECOMMENDATION

# Run tests
pytest test_agents.py -v
`

#### Integration Tests
`ash
# Test the complete system
python -m pytest tests/integration/test_system.py -v
`

### Deployment | 部署

#### Docker Deployment
Create Dockerfile:

`dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY multi_agent_routing_system.py .
COPY config.py .

CMD ["python", "multi_agent_routing_system.py"]
`

Build and run:
`ash
docker build -t multi-agent-system .
docker run -p 8080:8080 multi-agent-system
`

#### Kubernetes Deployment
Create deployment.yaml:

`yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: multi-agent-system
spec:
  replicas: 3
  selector:
    matchLabels:
      app: multi-agent-system
  template:
    metadata:
      labels:
        app: multi-agent-system
    spec:
      containers:
      - name: multi-agent-system
        image: multi-agent-system:latest
        ports:
        - containerPort: 8080
        env:
        - name: REDIS_HOST
          value: "redis-service"
        - name: MYSQL_HOST
          value: "mysql-service"
`

### Troubleshooting | 故障排除

#### Common Issues

**Issue**: Redis connection failed
`ash
# Solution: Check Redis service
redis-cli ping
# Should return: PONG
`

**Issue**: MySQL connection timeout
`ash
# Solution: Check MySQL service
mysql -u root -p
# Check database exists
SHOW DATABASES;
`

**Issue**: LLM API rate limit
`python
# Solution: Implement rate limiting
import time
from functools import wraps

def rate_limit(max_calls: int, time_frame: int):
    def decorator(func):
        calls = []
        @wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            calls[:] = [c for c in calls if c > now - time_frame]
            if len(calls) >= max_calls:
                time.sleep(time_frame - (now - calls[0]))
            calls.append(now)
            return func(*args, **kwargs)
        return wrapper
    return decorator
`

---

## 中文介绍

### 前置要求

- Python 3.9 或更高版本
- Git（用于克隆仓库）
- 对设计模式的基本了解

### 安装步骤

#### 1. 克隆仓库
`ash
git clone https://github.com/idonhve/multi-agent-ai-system.git
cd multi-agent-ai-system
`

#### 2. 创建虚拟环境
`ash
# 在 macOS/Linux 上
python3 -m venv venv
source venv/bin/activate

# 在 Windows 上
python -m venv venv
venv\Scripts\activate
`

#### 3. 安装依赖
`ash
pip install -r requirements.txt
`

### 快速开始

#### 运行演示
`ash
python multi_agent_routing_system.py
`

这将运行一个全面的演示，展示：
- 系统初始化
- 多个用户请求处理
- 智能体路由和分发
- 记忆管理
- 数据归档

#### 预期输出
`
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
开始处理用户请求...
============================================================

============================================================
【请求 1/5】用户输入: 帮我推荐一些手机
============================================================

[ROUTING] 处理消息: 帮我推荐一些手机
  [LLM] 调用大模型 (第1次): 根据以下对话，识别用户意图...
  [ROUTING] 识别意图: recommendation
  [ROUTING] 路由到: recommendation

[RECOMMENDATION] 处理消息: 帮我推荐一些手机
  [ES] 向量检索: '帮我推荐一些手机' (top_k=5)
  
【响应】根据您的需求，为您推荐以下商品：
- 相关商品1 (相关度: 0.95)
- 相关商品2 (相关度: 0.87)
【处理智能体】routing
`

### 高级使用

#### 自定义智能体实现

通过扩展 AbstractAgent 创建您自己的智能体：

`python
class CustomAgent(AbstractAgent):
    def __init__(self, 
                 redis_service: RedisService,
                 mysql_service: MySQLService,
                 custom_dependency: Any):
        super().__init__(AgentType.CUSTOM, redis_service, mysql_service)
        self.custom_dependency = custom_dependency
    
    def _process_business_logic(self, message: Message) -> str:
        # 实现您的自定义业务逻辑
        result = self.custom_dependency.process(message.content)
        return f"自定义处理结果: {result}"
`

#### 添加自定义服务

实现自定义服务接口：

`python
class CustomLLMService:
    def __init__(self, api_key: str, model: str = "gpt-4"):
        self.api_key = api_key
        self.model = model
    
    def chat(self, prompt: str, context: Optional[Dict] = None) -> str:
        # 调用您的自定义LLM API
        response = requests.post(
            "https://your-llm-api.com/chat",
            json={"prompt": prompt, "model": self.model},
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return response.json()["response"]
`

#### 配置管理

创建配置文件：

`python
# config.py
class Config:
    # Redis配置
    REDIS_HOST = "localhost"
    REDIS_PORT = 6379
    REDIS_DB = 0
    
    # MySQL配置
    MYSQL_HOST = "localhost"
    MYSQL_PORT = 3306
    MYSQL_DATABASE = "ai_system"
    MYSQL_USER = "root"
    MYSQL_PASSWORD = "password"
    
    # LLM配置
    LLM_API_KEY = "your-api-key"
    LLM_MODEL = "gpt-4"
    
    # Elasticsearch配置
    ES_HOST = "localhost"
    ES_PORT = 9200
    ES_INDEX = "products"
    
    # RabbitMQ配置
    RABBITMQ_HOST = "localhost"
    RABBITMQ_PORT = 5672
    RABBITMQ_USER = "guest"
    RABBITMQ_PASSWORD = "guest"
`

### 测试

#### 单元测试
`ash
# 创建测试文件: test_agents.py
import pytest
from multi_agent_routing_system import RecommendationAgent, Message

def test_recommendation_agent():
    # 模拟依赖
    mock_vector_search = MockVectorSearchService()
    mock_redis = MockRedisService()
    mock_mysql = MockMySQLService()
    
    # 创建智能体
    agent = RecommendationAgent(mock_vector_search, mock_redis, mock_mysql)
    
    # 测试消息处理
    message = Message(role="user", content="推荐手机")
    response = agent.handle_message(message, "test_session")
    
    assert "推荐" in response.content
    assert response.agent_type == AgentType.RECOMMENDATION

# 运行测试
pytest test_agents.py -v
`

#### 集成测试
`ash
# 测试完整系统
python -m pytest tests/integration/test_system.py -v
`

### 部署

#### Docker部署
创建 Dockerfile：

`dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY multi_agent_routing_system.py .
COPY config.py .

CMD ["python", "multi_agent_routing_system.py"]
`

构建和运行：
`ash
docker build -t multi-agent-system .
docker run -p 8080:8080 multi-agent-system
`

#### Kubernetes部署
创建 deployment.yaml：

`yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: multi-agent-system
spec:
  replicas: 3
  selector:
    matchLabels:
      app: multi-agent-system
  template:
    metadata:
      labels:
        app: multi-agent-system
    spec:
      containers:
      - name: multi-agent-system
        image: multi-agent-system:latest
        ports:
        - containerPort: 8080
        env:
        - name: REDIS_HOST
          value: "redis-service"
        - name: MYSQL_HOST
          value: "mysql-service"
`

### 故障排除

#### 常见问题

**问题**: Redis连接失败
`ash
# 解决方案: 检查Redis服务
redis-cli ping
# 应该返回: PONG
`

**问题**: MySQL连接超时
`ash
# 解决方案: 检查MySQL服务
mysql -u root -p
# 检查数据库是否存在
SHOW DATABASES;
`

**问题**: LLM API速率限制
`python
# 解决方案: 实现速率限制
import time
from functools import wraps

def rate_limit(max_calls: int, time_frame: int):
    def decorator(func):
        calls = []
        @wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            calls[:] = [c for c in calls if c > now - time_frame]
            if len(calls) >= max_calls:
                time.sleep(time_frame - (now - calls[0]))
            calls.append(now)
            return func(*args, **kwargs)
        return wrapper
    return decorator
`

---

## Performance Tuning | 性能优化

### Caching Strategy | 缓存策略

`python
# Implement multi-level caching
class MultiLevelCache:
    def __init__(self):
        self.l1_cache = {}  # Memory cache
        self.l2_cache = RedisService()  # Redis cache
        self.l3_cache = MySQLService()  # Database cache
    
    def get(self, key: str):
        # L1: Memory cache (fastest)
        if key in self.l1_cache:
            return self.l1_cache[key]
        
        # L2: Redis cache (fast)
        value = self.l2_cache.get(key)
        if value:
            self.l1_cache[key] = value  # Promote to L1
            return value
        
        # L3: Database (slowest)
        value = self.l3_cache.query(key)
        if value:
            self.l2_cache.set(key, value)
            self.l1_cache[key] = value
            return value
        
        return None
`

### Load Balancing | 负载均衡

`python
# Implement round-robin load balancing
class LoadBalancer:
    def __init__(self, agents: List[AbstractAgent]):
        self.agents = agents
        self.current_index = 0
    
    def get_next_agent(self) -> AbstractAgent:
        agent = self.agents[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.agents)
        return agent
`

### Monitoring | 监控

`python
# Add monitoring and metrics
import time
from collections import defaultdict

class PerformanceMonitor:
    def __init__(self):
        self.metrics = defaultdict(list)
    
    def record_latency(self, operation: str, latency: float):
        self.metrics[operation].append(latency)
    
    def get_average_latency(self, operation: str) -> float:
        latencies = self.metrics.get(operation, [])
        return sum(latencies) / len(latencies) if latencies else 0
    
    def get_stats(self) -> Dict:
        return {
            operation: {
                "avg_latency": self.get_average_latency(operation),
                "total_calls": len(calls),
                "max_latency": max(calls) if calls else 0,
                "min_latency": min(calls) if calls else 0
            }
            for operation, calls in self.metrics.items()
        }
`

---

**Need help? Join our community! / 需要帮助？加入我们的社区！**
