"""
多智能体分层路由 AI 客服系统
架构特点：
1. 使用模板方法模式，定义AbstractAgent抽象基类封装通用逻辑
2. 分层设计：基础设施层 -> 路由层 -> 业务智能体层
3. 依赖注入：通过接口依赖外部服务，降低耦合
4. 热冷数据分离：Redis热数据 + MySQL冷数据归档
"""

import abc
import json
import uuid
from typing import Dict, Optional, Any, List
from enum import Enum
from dataclasses import dataclass
import time


class LLMService:
    """模拟大模型调用服务"""
    
    def __init__(self):
        self.call_count = 0
    
    def chat(self, prompt: str, context: Optional[Dict] = None) -> str:
        """模拟LLM对话"""
        self.call_count += 1
        print(f"  [LLM] 调用大模型 (第{self.call_count}次): {prompt[:50]}...")
        
        # 模拟意图识别
        if "推荐" in prompt or "recommend" in prompt:
            return "recommendation"
        elif "购买" in prompt or "buy" in prompt:
            return "purchase"
        elif "生成" in prompt or "generate" in prompt:
            return "generation"
        else:
            return "consultation"
    
    def generate(self, prompt: str) -> str:
        """模拟内容生成"""
        print(f"  [LLM] 生成内容: {prompt[:30]}...")
        return f"生成的{prompt}内容"


class VectorSearchService:
    """模拟ES向量检索服务"""
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """模拟向量检索"""
        print(f"  [ES] 向量检索: '{query}' (top_k={top_k})")
        return [
            {"id": 1, "score": 0.95, "content": "相关商品1"},
            {"id": 2, "score": 0.87, "content": "相关商品2"},
        ]


class RedisService:
    """模拟Redis缓存服务 - 热数据存储"""
    
    def __init__(self):
        self.cache: Dict[str, Any] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """从Redis获取缓存"""
        value = self.cache.get(key)
        if value:
            print(f"  [Redis] 缓存命中: {key}")
        else:
            print(f"  [Redis] 缓存未命中: {key}")
        return value
    
    def set(self, key: str, value: Any, ttl: int = 3600):
        """设置Redis缓存"""
        self.cache[key] = value
        print(f"  [Redis] 写入缓存: {key} (TTL={ttl}s)")
    
    def exists(self, key: str) -> bool:
        """检查key是否存在"""
        return key in self.cache


class MySQLService:
    """模拟MySQL数据库服务 - 冷数据归档"""
    
    def __init__(self):
        self.archive: List[Dict] = []
    
    def archive_session(self, session_id: str, messages: List[Dict]):
        """归档会话到MySQL"""
        print(f"  [MySQL] 归档会话 {session_id} 到冷数据存储")
        self.archive.append({
            "session_id": session_id,
            "messages": messages,
            "archived_at": time.time()
        })
    
    def query_history(self, session_id: str) -> List[Dict]:
        """查询历史会话"""
        print(f"  [MySQL] 查询归档会话: {session_id}")
        for record in reversed(self.archive):
            if record["session_id"] == session_id:
                return record["messages"]
        return []


class MessageQueueService:
    """模拟RabbitMQ消息队列服务"""
    
    def __init__(self):
        self.queue: List[Dict] = []
        self.task_counter = 0
    
    def send_task(self, task_type: str, payload: Dict) -> str:
        """发送异步任务"""
        self.task_counter += 1
        task_id = str(self.task_counter)
        task = {
            "task_id": task_id,
            "task_type": task_type,
            "payload": payload,
            "status": "pending",
            "created_at": time.time()
        }
        self.queue.append(task)
        print(f"  [RabbitMQ] 发送任务: {task_id} (type={task_type})")
        return task_id


class XXLJobAdmin:
    """模拟XXL-Job定时任务管理"""
    
    def register_job(self, job_name: str, cron: str, handler: callable):
        """注册定时任务"""
        print(f"  [XXL-Job] 注册定时任务: {job_name} (cron={cron})")
    
    def trigger_job(self, job_name: str):
        """触发定时任务"""
        print(f"  [XXL-Job] 触发任务: {job_name}")


class AgentType(Enum):
    """智能体类型枚举"""
    ROUTING = "routing"
    RECOMMENDATION = "recommendation"
    CONSULTATION = "consultation"
    PURCHASE = "purchase"
    ASYNC_GENERATION = "async_generation"


@dataclass
class Message:
    """消息数据模型"""
    role: str  # user, assistant, system
    content: str
    timestamp: float = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


@dataclass
class AgentResponse:
    """智能体响应数据模型"""
    content: str
    agent_type: AgentType
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class AbstractAgent(abc.ABC):
    """智能体抽象基类 - 模板方法模式"""
    
    def __init__(self, 
                 agent_type: AgentType,
                 redis_service: RedisService,
                 mysql_service: MySQLService):
        """
        初始化智能体
        降低耦合：依赖外部注入的服务，而非内部创建
        """
        self.agent_type = agent_type
        self.redis = redis_service
        self.mysql = mysql_service
        self.session_memory: List[Message] = []
    
    def handle_message(self, message: Message, session_id: str) -> AgentResponse:
        """
        模板方法：定义消息处理的标准流程
        分层设计：将处理流程分解为可复用的步骤
        """
        print(f"\n[{self.agent_type.value.upper()}] 处理消息: {message.content}")
        
        # 1. 检查缓存（可选优化点）
        cached_response = self._check_cache(message, session_id)
        if cached_response:
            return cached_response
        
        # 2. 管理会话记忆（热冷数据分离）
        self._manage_memory(session_id)
        
        # 3. 业务逻辑处理（子类实现）
        response_content = self._process_business_logic(message)
        
        # 4. 更新记忆
        self._update_memory(message, response_content)
        
        # 5. 返回响应
        return AgentResponse(
            content=response_content,
            agent_type=self.agent_type,
            metadata={"session_id": session_id}
        )
    
    def _check_cache(self, message: Message, session_id: str) -> Optional[AgentResponse]:
        """
        缓存检查逻辑
        降低耦合：通过Redis接口访问，可替换为其他缓存实现
        """
        cache_key = f"agent:{self.agent_type.value}:session:{session_id}:msg:{hash(message.content)}"
        cached = self.redis.get(cache_key)
        
        if cached:
            print(f"  [{self.agent_type.value.upper()}] 返回缓存响应")
            return AgentResponse(**cached)
        
        return None
    
    def _manage_memory(self, session_id: str):
        """
        会话记忆管理 - 热冷数据分离策略
        分层设计：将短期记忆（Redis）和长期归档（MySQL）分开处理
        """
        # 1. 从Redis加载热数据（近期会话）
        redis_key = f"session:{session_id}:hot_memory"
        hot_memory = self.redis.get(redis_key)
        
        if hot_memory:
            self.session_memory = [Message(**msg) for msg in hot_memory]
            print(f"  [{self.agent_type.value.upper()}] 加载热数据: {len(self.session_memory)}条消息")
        else:
            # 2. 热数据不存在，从MySQL归档加载冷数据
            print(f"  [{self.agent_type.value.upper()}] 热数据不存在，查询冷数据归档")
            archived_messages = self.mysql.query_history(session_id)
            
            if archived_messages:
                self.session_memory = [Message(**msg) for msg in archived_messages]
                # 恢复到Redis热数据
                self.redis.set(redis_key, archived_messages, ttl=3600)
                print(f"  [{self.agent_type.value.upper()}] 从冷数据恢复: {len(self.session_memory)}条消息")
            else:
                self.session_memory = []
                print(f"  [{self.agent_type.value.upper()}] 新会话，初始化记忆")
    
    def _update_memory(self, user_message: Message, assistant_response: str):
        """
        更新会话记忆
        降低耦合：记忆管理逻辑封装在基类，子类无需关心
        """
        self.session_memory.append(user_message)
        self.session_memory.append(Message(
            role="assistant",
            content=assistant_response
        ))
        
        # 热数据自动保存
        session_id = user_message.content  # 简化处理
        redis_key = f"session:{session_id}:hot_memory"
        memory_data = [msg.__dict__ for msg in self.session_memory]
        self.redis.set(redis_key, memory_data, ttl=3600)
        
        # 定期归档策略：会话超过一定长度后归档到MySQL
        if len(self.session_memory) > 20:
            print(f"  [{self.agent_type.value.upper()}] 会话过长，触发归档")
            self._archive_session(session_id)
    
    def _archive_session(self, session_id: str):
        """
        归档会话到冷数据存储
        分层设计：将历史数据归档到MySQL，释放Redis内存
        """
        memory_data = [msg.__dict__ for msg in self.session_memory]
        self.mysql.archive_session(session_id, memory_data)
        
        # 清除Redis热数据
        redis_key = f"session:{session_id}:hot_memory"
        self.redis.cache.pop(redis_key, None)
        
        # 重置会话记忆（保留最近5条作为热数据）
        self.session_memory = self.session_memory[-5:]
    
    @abc.abstractmethod
    def _process_business_logic(self, message: Message) -> str:
        """
        抽象方法：子类实现具体的业务逻辑
        模板方法模式的核心：定义算法骨架，子类实现具体步骤
        """
        pass


class RoutingAgent(AbstractAgent):
    """路由智能体 - 负责意图识别和请求分发"""
    
    def __init__(self, 
                 llm_service: LLMService,
                 redis_service: RedisService,
                 mysql_service: MySQLService,
                 sub_agents: Dict[AgentType, AbstractAgent]):
        """
        初始化路由智能体
        降低耦合：通过字典映射子智能体，易于扩展新的智能体类型
        """
        super().__init__(AgentType.ROUTING, redis_service, mysql_service)
        self.llm = llm_service
        self.sub_agents = sub_agents
    
    def _process_business_logic(self, message: Message) -> str:
        """
        路由业务逻辑
        分层设计：1.意图识别 -> 2.路由决策 -> 3.分发处理 -> 4.汇总结果
        """
        # 1. 意图识别
        intent = self._identify_intent(message)
        print(f"  [ROUTING] 识别意图: {intent}")
        
        # 2. 路由到对应子智能体
        target_agent = self._route_to_agent(intent)
        if not target_agent:
            return "抱歉，我暂时无法处理您的请求。"
        
        # 3. 委托子智能体处理
        print(f"  [ROUTING] 路由到: {target_agent.agent_type.value}")
        response = target_agent.handle_message(message, session_id=message.content)
        
        return response.content
    
    def _identify_intent(self, message: Message) -> str:
        """
        意图识别
        降低耦合：通过LLM服务接口调用，可替换不同的LLM实现
        """
        # 构建提示词，包含历史上下文
        context = {
            "history": [msg.__dict__ for msg in self.session_memory],
            "current_message": message.content
        }
        prompt = f"根据以下对话，识别用户意图（recommendation/consultation/purchase/generation）：\n{json.dumps(context, ensure_ascii=False)}"
        
        intent = self.llm.chat(prompt)
        return intent
    
    def _route_to_agent(self, intent: str) -> Optional[AbstractAgent]:
        """
        路由决策
        降低耦合：通过枚举映射，易于维护和扩展路由规则
        """
        intent_mapping = {
            "recommendation": AgentType.RECOMMENDATION,
            "consultation": AgentType.CONSULTATION,
            "purchase": AgentType.PURCHASE,
            "generation": AgentType.ASYNC_GENERATION
        }
        
        agent_type = intent_mapping.get(intent)
        if agent_type:
            return self.sub_agents.get(agent_type)
        
        return None


class RecommendationAgent(AbstractAgent):
    """推荐智能体 - 基于向量检索的商品推荐"""
    
    def __init__(self,
                 vector_search: VectorSearchService,
                 redis_service: RedisService,
                 mysql_service: MySQLService):
        """
        初始化推荐智能体
        降低耦合：依赖注入向量检索服务，可替换不同的检索实现
        """
        super().__init__(AgentType.RECOMMENDATION, redis_service, mysql_service)
        self.vector_search = vector_search
    
    def _process_business_logic(self, message: Message) -> str:
        """
        推荐业务逻辑
        分层设计：1.向量检索 -> 2.结果排序 -> 3.生成推荐文案
        """
        # 1. 向量检索
        results = self.vector_search.search(message.content, top_k=5)
        
        # 2. 构建推荐结果
        if not results:
            return "抱歉，没有找到相关推荐。"
        
        recommendations = []
        for item in results:
            recommendations.append(f"- {item['content']} (相关度: {item['score']:.2f})")
        
        # 3. 生成推荐文案
        response = f"根据您的需求，为您推荐以下商品：\n" + "\n".join(recommendations)
        return response


class ConsultationAgent(AbstractAgent):
    """咨询智能体 - 处理用户咨询问答"""
    
    def __init__(self,
                 llm_service: LLMService,
                 redis_service: RedisService,
                 mysql_service: MySQLService):
        """
        初始化咨询智能体
        降低耦合：依赖注入LLM服务
        """
        super().__init__(AgentType.CONSULTATION, redis_service, mysql_service)
        self.llm = llm_service
    
    def _process_business_logic(self, message: Message) -> str:
        """
        咨询业务逻辑
        分层设计：1.构建上下文 -> 2.LLM生成回答 -> 3.返回结果
        """
        # 构建包含历史对话的上下文
        context_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in self.session_memory
        ]
        context_messages.append({"role": "user", "content": message.content})
        
        # 调用LLM生成回答
        prompt = f"根据以下对话历史，回答用户的问题：\n{json.dumps(context_messages, ensure_ascii=False)}"
        answer = self.llm.generate(prompt)
        
        return f"咨询回复：{answer}"


class PurchaseAgent(AbstractAgent):
    """购买智能体 - 处理购买流程"""
    
    def __init__(self,
                 redis_service: RedisService,
                 mysql_service: MySQLService):
        """
        初始化购买智能体
        """
        super().__init__(AgentType.PURCHASE, redis_service, mysql_service)
    
    def _process_business_logic(self, message: Message) -> str:
        """
        购买业务逻辑
        分层设计：1.解析购买意图 -> 2.创建订单 -> 3.返回订单信息
        """
        # 简化处理：模拟订单创建
        order_id = str(uuid.uuid4())[:8]
        
        response = f"已为您创建订单：\n" \
                  f"- 订单号: {order_id}\n" \
                  f"- 商品: {message.content}\n" \
                  f"- 状态: 待支付\n" \
                  f"请完成支付以确认订单。"
        
        return response


class AsyncGenerationAgent(AbstractAgent):
    """异步生成智能体 - 处理耗时生成任务"""
    
    def __init__(self,
                 message_queue: MessageQueueService,
                 redis_service: RedisService,
                 mysql_service: MySQLService):
        """
        初始化异步生成智能体
        降低耦合：依赖注入消息队列服务，可替换为其他MQ实现
        """
        super().__init__(AgentType.ASYNC_GENERATION, redis_service, mysql_service)
        self.message_queue = message_queue
    
    def _process_business_logic(self, message: Message) -> str:
        """
        异步生成业务逻辑
        分层设计：1.检查缓存 -> 2.创建异步任务 -> 3.返回任务ID -> 4.用户可后续查询
        """
        # 1. 检查是否有缓存的生成结果
        cache_key = f"generation:task:{hash(message.content)}"
        cached_result = self.redis.get(cache_key)
        if cached_result:
            return f"您之前已生成过相同内容，结果如下：\n{cached_result}"
        
        # 2. 创建异步任务
        task_payload = {
            "user_message": message.content,
            "session_id": "demo_session",
            "created_at": time.time()
        }
        
        task_id = self.message_queue.send_task("image_generation", task_payload)
        
        # 3. 返回任务ID，用户可后续查询
        response = f"[OK] 您的生成任务已提交：\n" \
                  f"- 任务ID: {task_id}\n" \
                  f"- 任务类型: 图像生成\n" \
                  f"- 预计完成时间: 2-3分钟\n" \
                  f"您可以稍后查询任务状态和结果。"
        
        return response


class AIServiceFactory:
    """AI服务工厂 - 负责组装和初始化所有组件"""
    
    @staticmethod
    def create_system() -> RoutingAgent:
        """
        创建完整的AI客服系统
        分层设计：基础设施 -> 业务组件 -> 路由层组装
        """
        print("=" * 60)
        print("正在初始化多智能体分层路由系统...")
        print("=" * 60)
        
        # 1. 初始化基础设施层服务
        print("\n[1/3] 初始化基础设施层服务...")
        llm_service = LLMService()
        vector_search = VectorSearchService()
        redis_service = RedisService()
        mysql_service = MySQLService()
        message_queue = MessageQueueService()
        xxl_job = XXLJobAdmin()
        
        # 注册定时任务（模拟数据归档任务）
        xxl_job.register_job("session_archive", "0 0 2 * * ?", lambda: None)
        
        # 2. 初始化业务智能体
        print("[2/3] 初始化业务智能体...")
        sub_agents = {
            AgentType.RECOMMENDATION: RecommendationAgent(
                vector_search, redis_service, mysql_service
            ),
            AgentType.CONSULTATION: ConsultationAgent(
                llm_service, redis_service, mysql_service
            ),
            AgentType.PURCHASE: PurchaseAgent(
                redis_service, mysql_service
            ),
            AgentType.ASYNC_GENERATION: AsyncGenerationAgent(
                message_queue, redis_service, mysql_service
            ),
        }
        
        # 3. 初始化路由智能体
        print("[3/3] 初始化路由智能体...")
        routing_agent = RoutingAgent(
            llm_service, redis_service, mysql_service, sub_agents
        )
        
        print("\n[OK] 系统初始化完成！")
        print("=" * 60)
        
        return routing_agent


def main():
    """主函数：演示多智能体系统的完整工作流程"""
    
    # 创建系统
    routing_agent = AIServiceFactory.create_system()
    
    # 模拟多个用户请求，展示路由分发和不同智能体的处理
    test_cases = [
        "帮我推荐一些手机",
        "请问你们有什么优惠活动？",
        "我要购买iPhone 15",
        "帮我生成一个手机海报",
        "帮我推荐一些手机",  # 重复请求，测试缓存
    ]
    
    print("\n" + "=" * 60)
    print("开始处理用户请求...")
    print("=" * 60)
    
    for i, user_input in enumerate(test_cases, 1):
        print(f"\n{'=' * 60}")
        print(f"【请求 {i}/{len(test_cases)}】用户输入: {user_input}")
        print("=" * 60)
        
        # 创建消息对象
        message = Message(role="user", content=user_input)
        
        # 通过路由智能体处理
        response = routing_agent.handle_message(message, session_id=f"session_{i}")
        
        # 输出响应
        print(f"\n【响应】{response.content}")
        print(f"【处理智能体】{response.agent_type.value}")
    
    # 演示归档流程
    print("\n" + "=" * 60)
    print("演示会话归档...")
    print("=" * 60)
    routing_agent._archive_session("session_1")
    
    # 演示冷数据恢复
    print("\n" + "=" * 60)
    print("演示冷数据恢复...")
    print("=" * 60)
    message = Message(role="user", content="帮我推荐一些手机")
    routing_agent.handle_message(message, session_id="session_1")
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
