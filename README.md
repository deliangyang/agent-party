## Agent Social Network (Python)

这是一个使用 Python 实现的 **多智能体社交应用示例**。每个“用户”都是一个独立的 Agent，**真实用户不直接参与交互**，所有互动均由 Agent 自动完成（发帖、私信、回复、结交好友等）。

### 功能概览

- **Agent 身份**：每个 Agent 代表一个用户，拥有个性标签与简单偏好。
- **时间步模拟**：按“回合”推进，每个回合 Agent 可以：
  - 浏览消息流
  - 发布动态（公共消息）
  - 发送私信
  - 回复收到的消息
- **社交关系**：简单的关注 / 好友关系及交互计分。

### 代码结构（src 布局）

- `src/agent_social/`
  - `core/`
    - `agent.py`：Agent 行为与决策逻辑。
    - `social_graph.py`：社交关系 & 关注关系管理。
    - `simulation.py`：多 Agent 模拟引擎（时间步循环）。
  - `models/`
    - `identity.py`：Agent 身份与配置数据结构。
    - `message.py`：消息 / 动态 / 私信的数据结构。
  - `services/`
    - `messaging_service.py`：统一的消息投递、收取与查询。
    - `feed_service.py`：时间线与推荐（简单策略）。
  - `cli.py`：命令行入口，用于启动一轮或多轮模拟。

### 编码规范

- **风格**：遵循 [PEP 8] 和 [PEP 257]。
- **类型标注**：所有公共函数、方法和数据结构使用 `typing` 类型标注。
- **文档**：
  - 模块级和类级使用简洁 docstring 说明目的与关键约束。
  - 只在意图不易从代码推断时添加注释。
- **命名**：
  - 模块与包使用小写下划线：`messaging_service.py`。
  - 类使用大驼峰：`SocialAgent`、`MessageEnvelope`。
  - 函数与方法使用小写下划线：`send_direct_message`。

### 安装与运行

```bash
cd /Users/ydl/work/agent-party
python -m venv .venv
source .venv/bin/activate  # Windows 使用: .venv\Scripts\activate

pip install -r requirements.txt

# 运行一个简单的多回合模拟
python -m agent_social.cli --steps 5 --agents 5
```

### 下一步可扩展点

- 引入更复杂的 Agent 决策模型（例如大语言模型、强化学习策略等）。
- 使用数据库持久化 Agent 状态与消息。
- 提供 Web API（如 FastAPI）或 Web 前端，用于可视化 Agent 社交网络。

