# M03-12 ROS 2 服务与动作通信机制

**M03 ROS 2 机器人软件系统开发｜3-4 · 3 章 · 28 页 · 约 60 分钟**

**课程主线**　沿用 3-3 的电量监控案例，讲解持续发布、按需查询和长时间任务的区别。先查询一次电量，再下发巡检目标，观察每个点的进度反馈、完成结果与取消结果。

**技术环境**　Ubuntu 22.04 LTS、ROS 2 Humble、Python 3 和 `rclpy`。自定义接口沿用 `ament_cmake` 和 `rosidl`。

| 章节 | 页码 | 页数 | 建议用时 |
| --- | --- | ---: | ---: |
| Service 服务通信与节点开发 | P01～P10 | 10 | 25 分钟 |
| 异步通信与回调处理机制 | P11～P16 | 6 | 10 分钟 |
| Action 动作通信与机器人任务管理 | P17～P28 | 12 | 25 分钟 |
| **合计** | **P01～P28** | **28** | **60 分钟** |

## 第一章：Service 服务通信与节点开发

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P01 | ROS 2 服务与动作通信机制 | 课程封面。用“查询当前电量、下发巡检任务、查看执行进度”三个场景引出本课任务。（1 分钟） |
| P02 | 第一章：Service 服务通信与节点开发 | 章节起始页，本章含封面共 25 分钟。回顾 `/robot_status` 每秒发布一次、记录节点保存最新有效样本的过程。引出新需求，用户打开监控界面时，怎样立即读取已经保存的电量？（1 分钟） |
| P03 | 什么是 Service 服务通信 | 同一份电量数据有两种用法。仪表盘通过 Topic 持续接收更新，用户点击“查询”时，客户端通过 Service 请求一次最新状态。用表格对比发布订阅与请求响应、`.msg` 与 `.srv`，说明查询可以直接读取缓存。（3 分钟） |
| P04 | Service 通信模型与工作原理 | 用时序图标出 Client、Server、Request、Response。跟踪服务发现、请求发送、服务端回调、响应返回和客户端接收。说明中间件如何传递数据，客户端如何根据请求标识匹配响应。（2 分钟） |
| P05 | 标准服务接口与数据结构 | 读懂 `.srv` 中的请求区、`---` 分隔符和响应区。对比 `std_srvs/srv/Trigger` 的空请求与 `std_srvs/srv/SetBool` 的布尔请求，解释响应中的 `success` 和 `message`。（2 分钟） |
| P06 | 自定义服务接口与 QueryStatus 设计 | 单台机器人使用空请求。响应中的 `has_sample` 表示是否收到过有效样本，`fresh` 表示最近一次有效接收距今是否在 3 秒内，`status` 复用 RobotStatus。时间轴示例中，记录端在第 2 秒收到 63%，第 5 秒查询仍有效，第 6 秒已过期。区分发布端采样时间与记录端本地接收时间。（4 分钟） |
| P07 | 自定义服务接口的配置与构建 | 在 `robot_interfaces/srv/` 新增 `QueryStatus.srv`，将文件加入原有 `rosidl_generate_interfaces()`，保留 `RobotStatus.msg` 和 `std_msgs` 依赖。构建、加载工作空间，用 `ros2 interface show` 核对字段。（3 分钟） |
| P08 | Python 服务端开发 | 在 `status_recorder.py` 中用 `create_service()` 创建 `/query_status`。将 3-3 的缓存扩展为最新有效 RobotStatus 消息和本地接收时刻，服务回调直接读取。对比从未收到样本、有效 0%、正常电量和样本过期四种响应。（4 分钟） |
| P09 | Python 客户端开发 | 在新建的 `robot_tasks` 功能包中编写 `query_client.py`。用 `create_client()` 指定服务类型和名称，通过 `wait_for_service()` 限时等待，创建 `QueryStatus.Request()`，用 `call_async()` 发出请求。（3 分钟） |
| P10 | Service 服务通信调试 | 按“找到服务、核对类型、查看字段、发起调用”的顺序使用 `ros2 service list`、`ros2 service type`、`ros2 interface show` 和 `ros2 service call`。对比找不到服务与服务返回无样本，衔接下一章的等待和超时处理。（2 分钟） |

## 第二章：异步通信与回调处理机制

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P11 | 第二章：异步通信与回调处理机制 | 章节起始页，本章共 10 分钟。客户端发出电量查询后，需要等到什么时候才能读取结果？（1 分钟） |
| P12 | 同步、异步与阻塞机制 | 比较直接等待响应与先发出请求、稍后处理结果。说明异步发送之后也可以主动等待，例如单次电量查询。（2 分钟） |
| P13 | call_async 与 Future 对象 | 区分创建客户端和发出请求。用 `QueryStatus.Request()` 创建空请求，`call_async()` 返回 Future。单次查询在 `main()` 中用 `spin_until_future_complete()` 等待，检查 `done()` 后通过 `result()` 读取响应。动作客户端将用 `add_done_callback()` 接收结果。（3 分钟） |
| P14 | 服务就绪与查询结果 | 区分找不到服务、响应超时和成功收到 `has_sample=False`。用 `wait_for_service()` 与等待响应的两个时间段解释终端输出。（2 分钟） |
| P15 | Executor 执行器与回调 | 用 `spin()` 说明节点如何等待并处理事件。巡检执行期间还要接收取消请求，示例使用双线程执行器。（1 分钟） |
| P16 | Callback Group 回调组 | 用巡检和取消两个回调说明 `ReentrantCallbackGroup` 允许回调重叠执行。读懂示例中的配置即可。（1 分钟） |

## 第三章：Action 动作通信与机器人任务管理

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P17 | 第三章：Action 动作通信与机器人任务管理 | 章节起始页，本章共 25 分钟。模拟巡检 5 个点，每点耗时 2 秒。围绕“任务是否被接受、走到第几个点、能否中途停止、最后完成了多少”引出 Action，联系导航和机械臂抓取场景。（1 分钟） |
| P18 | Action 通信模型与组成 | 介绍 Action Client、Action Server、Goal、Feedback 和 Result。用时序图串起发送目标、确认接受、异步请求结果、持续接收反馈和取得最终结果。区分“接受了任务”和“完成了任务”。（2 分钟） |
| P19 | Action 底层通信架构 | 拆解 `/run_task/_action/` 下的三个服务 `send_goal`、`get_result`、`cancel_goal` 和两个话题 `feedback`、`status`。用 UUID 关联同一目标，区分业务进度与目标状态，例如“完成 2 个点”和“执行中”。（2 分钟） |
| P20 | Action 目标生命周期与状态机 | 重点跟踪两条路径。目标从 `ACCEPTED` 进入 `EXECUTING`，正常完成到达 `SUCCEEDED`，受理取消后经 `CANCELING` 到达 `CANCELED`。简要说明 `ABORTED` 表示执行中止。（2 分钟） |
| P21 | 自定义动作接口与 RunTask 设计 | 设计 `RunTask.action`。文件按 Goal、Result、Feedback 排列，用两行 `---` 分隔。目标给出总点数，结果记录已完成点数及原因，反馈报告当前完成点数。以完成 2 个点、目标 5 个点计算进度 40%。（3 分钟） |
| P22 | 自定义动作接口的配置与构建 | 在 `robot_interfaces/action/` 新增 `RunTask.action`，加入现有接口生成列表，在 `package.xml` 中补充 `action_msgs` 依赖。构建后使用 `ros2 interface show robot_interfaces/action/RunTask` 核对三个区段。（2 分钟） |
| P23 | Python ActionServer 开发 | 创建 `ActionServer`，指定 `RunTask` 类型、`/run_task` 名称和执行回调。目标回调检查巡检点数，取消回调决定是否受理取消请求。（3 分钟） |
| P24 | 巡检任务执行与进度反馈 | 从目标读取 `total_points`，每完成一个模拟巡检点就调用 `publish_feedback()`。全部完成后调用 `succeed()`，返回实际完成点数和说明。（2 分钟） |
| P25 | Python ActionClient 开发 | 等待动作服务端，调用 `send_goal_async()` 并注册反馈回调。目标被接受后保存目标句柄，用 `get_result_async()` 请求最终结果。对照五次进度和一次最终结果。（3 分钟） |
| P26 | 巡检中的任务取消 | 客户端收到第 3 个点的反馈后调用 `cancel_goal_async()`。服务端受理后，在执行循环检查 `is_cancel_requested` 并调用 `canceled()`。用最终的 `CANCELED` 和实际完成点数确认取消生效。（2 分钟） |
| P27 | Action 通信调试 | 用 `ros2 action list`、`ros2 action info` 确认动作服务端，结合 `ros2 action send_goal --feedback` 识别目标、反馈和结果。（1 分钟） |
| P28 | Topic、Service 与 Action 的选型及组合应用 | 对照同一台机器人的三个接口。`/robot_status` 持续发布电量，`/query_status` 按需查询一次，`/run_task` 执行巡检并报告进度。解释为什么巡检还在进行时，电量查询就能返回。（2 分钟） |
