# Multi-Agent AI Customer Service System | 多智能体分层路由AI客服系统

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Design Pattern](https://img.shields.io/badge/design%20pattern-Template%20Method-orange.svg)](https://en.wikipedia.org/wiki/Template_method_pattern)

**English** | [中文](#中文)

---

## English Introduction

### 🌟 Project Overview

A sophisticated multi-agent AI customer service system demonstrating advanced software architecture principles including:

- **Template Method Pattern**: Abstract base class with customizable business logic
- **Layered Architecture**: Clean separation between infrastructure, routing, and business layers
- **Dependency Injection**: Loose coupling through interface-based design
- **Hot/Cold Data Separation**: Redis for hot data, MySQL for cold data archival

### 🏗️ Architecture

![Architecture Diagram](screenshots/architecture_diagram.png)

> 📐 **[Edit this diagram →](screenshots/architecture.drawio)** Open in [app.diagrams.net](https://app.diagrams.net) to customize.


```mermaid
graph TB
    subgraph Presentation["Presentation Layer 表现层"]
        UI["User Interface / API Gateway"]
    end
    subgraph Routing["Routing Layer 路由层"]
        RA["RoutingAgent 路由智能体"]
        I1["Intent Recognition 意图识别"]
        I2["Request Dispatcher 请求分发"]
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
    RA --> I1 & I2
    I2 --> REC & CON & PUR & ASYNC
    REC --> ES & REDIS
    CON --> LLM
    PUR --> REDIS & MYSQL
    ASYNC --> MQ & REDIS
    REDIS <--> MYSQL
    style Presentation fill:#e1f5fe,stroke:#01579b
    style Routing fill:#fff3e0,stroke:#e65100
    style Business fill:#e8f5e9,stroke:#1b5e20
    style Infrastructure fill:#fce4ec,stroke:#880e4f
```

### 🤖 Agents

- **RoutingAgent**: Intent recognition and request dispatching
- **RecommendationAgent**: Vector search-based product recommendations
- **ConsultationAgent**: LLM-powered Q&A responses
- **PurchaseAgent**: Order creation and management
- **AsyncGenerationAgent**: Async task processing with message queue

### 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/idonhve/multi-agent-ai-system.git
cd multi-agent-ai-system

# Run the system
python multi_agent_routing_system.py
```

### 📦 Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 🔧 Configuration

The system uses mock services by default. To use real services:

```python
# Configure real services in AIServiceFactory.create_system()
llm_service = RealLLMService(api_key="your-api-key")
vector_search = RealVectorSearchService(host="your-es-host")
redis_service = RedisService(host="localhost", port=6379)
mysql_service = MySQLService(database="ai_system")
message_queue = RabbitMQService(host="localhost")
```

### 📝 Usage Example

```python
from multi_agent_routing_system import AIServiceFactory, Message

# Create system
routing_agent = AIServiceFactory.create_system()

# Process user message
message = Message(role="user", content="帮我推荐一些手机")
response = routing_agent.handle_message(message, session_id="session_1")

print(response.content)
```

### 🧪 Testing

```bash
# Run demo
python multi_agent_routing_system.py

# Expected output:
# - System initialization
# - Intent recognition
# - Agent dispatching
# - Response generation
# - Memory management
# - Data archival
```

### 📚 Documentation

- [Architecture Design](docs/architecture.md)
- [Usage Guide](docs/usage.md)
- [API Reference](docs/api.md)

### 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 中文介绍

### 🌟 项目概述

一个展示高级软件架构原则的复杂多智能体AI客服系统，包括：

- **模板方法模式**：抽象基类封装通用逻辑，子类定制业务逻辑
- **分层架构**：基础设施层、路由层、业务层清晰分离
- **依赖注入**：基于接口的设计实现松耦合
- **热冷数据分离**：Redis热数据 + MySQL冷数据归档

### 🏗️ 系统架构

![系统架构图](screenshots/architecture_diagram.png)

> 📐 **[编辑此图 →](screenshots/architecture.drawio)** 在 [app.diagrams.net](https://app.diagrams.net) 中打开即可自定义编辑。


```mermaid
graph TB
    subgraph Presentation["表现层 Presentation Layer"]
        UI["用户界面 / API网关"]
    end
    subgraph Routing["路由层 Routing Layer"]
        RA["RoutingAgent 路由智能体"]
        I1["意图识别"]
        I2["请求分发"]
    end
    subgraph Business["业务智能体层 Business Layer"]
        REC["推荐智能体 RecommendationAgent"]
        CON["咨询智能体 ConsultationAgent"]
        PUR["购买智能体 PurchaseAgent"]
        ASYNC["异步生成智能体 AsyncGenerationAgent"]
    end
    subgraph Infrastructure["基础设施层 Infrastructure Layer"]
        LLM["大模型服务 LLMService"]
        ES["ES向量检索 VectorSearch"]
        REDIS["热数据缓存 Redis"]
        MYSQL["冷数据归档 MySQL"]
        MQ["消息队列 RabbitMQ"]
    end
    UI --> RA
    RA --> I1 & I2
    I2 --> REC & CON & PUR & ASYNC
    REC --> ES & REDIS
    CON --> LLM
    PUR --> REDIS & MYSQL
    ASYNC --> MQ & REDIS
    REDIS <--> MYSQL
    style Presentation fill:#e1f5fe,stroke:#01579b
    style Routing fill:#fff3e0,stroke:#e65100
    style Business fill:#e8f5e9,stroke:#1b5e20
    style Infrastructure fill:#fce4ec,stroke:#880e4f
```

### 🤖 智能体系统

- **RoutingAgent**：意图识别和请求分发
- **RecommendationAgent**：基于向量检索的商品推荐
- **ConsultationAgent**：LLM驱动的问答响应
- **PurchaseAgent**：订单创建和管理
- **AsyncGenerationAgent**：异步任务处理和消息队列

### 🚀 快速开始

```bash
# 克隆仓库
git clone https://github.com/idonhve/multi-agent-ai-system.git
cd multi-agent-ai-system

# 运行系统
python multi_agent_routing_system.py
```

### 📦 安装说明

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 🔧 配置说明

系统默认使用模拟服务。要使用真实服务：

```python
# 在AIServiceFactory.create_system()中配置真实服务
llm_service = RealLLMService(api_key="your-api-key")
vector_search = RealVectorSearchService(host="your-es-host")
redis_service = RedisService(host="localhost", port=6379)
mysql_service = MySQLService(database="ai_system")
message_queue = RabbitMQService(host="localhost")
```

### 📝 使用示例

```python
from multi_agent_routing_system import AIServiceFactory, Message

# 创建系统
routing_agent = AIServiceFactory.create_system()

# 处理用户消息
message = Message(role="user", content="帮我推荐一些手机")
response = routing_agent.handle_message(message, session_id="session_1")

print(response.content)
```

### 🧪 测试运行

```bash
# 运行演示
python multi_agent_routing_system.py

# 预期输出：
# - 系统初始化
# - 意图识别
# - 智能体分发
# - 响应生成
# - 记忆管理
# - 数据归档
```

### 📚 文档说明

- [架构设计](docs/architecture.md)
- [使用指南](docs/usage.md)
- [API参考](docs/api.md)

### 🤝 贡献指南

欢迎贡献！请随时提交Pull Request。

### 📄 许可证

本项目采用MIT许可证 - 详见 [LICENSE](LICENSE) 文件。

---

## 🌐 Links

- **GitHub Repository**: https://github.com/idonhve/multi-agent-ai-system
- **Issues**: https://github.com/idonhve/multi-agent-ai-system/issues
- **Documentation**: [docs/](docs/)

## 👨‍💻 Author

**idonhve** - [GitHub Profile](https://github.com/idonhve)

## 🙏 Acknowledgments

- Python Software Foundation
- OpenAI Community
- Design Patterns Community

---

**⭐ If you find this project helpful, please give it a star! / 如果这个项目对您有帮助，请给个星标！**
