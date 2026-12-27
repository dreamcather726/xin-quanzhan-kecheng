# M03-11 ROS 2 节点开发、话题通信与消息接口

**M03 ROS2 机器人软件系统开发｜3-3 · 4 章 · 37 页 · 约 90 分钟**

**贯穿任务：** 沿用 3-2 已创建的 `robot_python_demo` 和 `robot_cpp_demo` 功能包，从创建第一个 Python 节点开始，通过定时器周期性生成模拟电量数据，使用 ROS 2 话题实现 Python 与 C++ 节点之间的通信，完成机器人状态记录、低电量告警、自定义消息接口开发及基础通信验证，最终形成完整的机器人电量监控系统，为 3-4 服务通信与机器人状态查询奠定基础。

**统一开发环境：** Ubuntu 22.04 LTS、ROS 2 Humble、Bash。

**课堂安排：** 前三章通过系统架构图、原理示意图、代码片段、通信流程和预期运行结果进行知识讲解，全部现场演示、终端操作及上机实验集中在第四章。

## 第一章：ROS 2 节点与话题通信机制

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P01 | ROS 2 节点开发、话题通信与消息接口 | 课程封面，引出机器人电量监控任务：如何让多个功能节点共享同一份机器人状态数据 |
| P02 | 第一章：ROS 2 节点与话题通信机制 | 章节起始页，建议用时 15 分钟。回顾功能包、可执行程序与运行中节点的关系，用电量发布、记录和监控说明一发多收。 |
| P03 | 什么是话题通信 | 介绍 Topic 的定义、作用与基本特点，通过 talker、listener 和 `/chatter` 理解异步数据通信、发布订阅模式及节点之间的松耦合关系 |
| P04 | 发布者与订阅者 | 区分 Node、Publisher、Subscription 和 Topic，讲解一发一收、一发多收、多发多收的通信拓扑，理解节点与通信端点之间的关系。以电量发布端、记录端和监控端为例，说明同一份数据如何供两个节点使用 |
| P05 | ROS 2 底层通信架构与自动发现 | 使用统一架构图讲解 Node、rclpy/rclcpp、RCL、RMW、DDS 与网络通信之间的关系，理解跨语言通信、自动发现及去中心化通信机制，不深入展开 DDS 内部协议 |
| P06 | 话题名称与通信域 | 讲解绝对名称、相对名称、命名空间及 ROS_DOMAIN_ID 的基本概念，理解完整话题名称对通信匹配的影响，以及通信域对节点发现范围的影响；不展开复杂重映射与多机器人部署 |
| P07 | 话题通信的基本匹配条件 | 在网络可达的课堂环境中，核对通信域、完整话题名、消息类型和 QoS 兼容性。以 /chatter 与 String 为例，初识 Reliable 与 Best Effort。 |
| P08 | 话题通信的完整工作流程 | 区分发现与匹配、持续收发两个阶段。跟踪 Hello ROS 2! 从 publish() 到订阅回调的路径。 |
| P09 | 话题通信编程模型 | 将 Node、Publisher、Subscription 与 spin 对应到程序结构，说明定时器与订阅回调各自的作用。 |
| P10 | 从功能包到 ROS 2 节点 | 找到 3-2 的 robot_python_demo 包，沿源码、入口注册、构建、加载和运行梳理开发流程。 |

## 第二章：ROS 2 节点开发基础

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P11 | 第二章：ROS 2 节点开发基础 | 章节起始页，建议用时 20 分钟。从 3-2 的 Python 功能包开始，逐步完成节点注册、运行和定时回调。 |
| P12 | Python 节点的基本结构 | 定位 `robot_python_demo/robot_python_demo/status_publisher.py`，介绍 rclpy、Node 基类、依赖导入及 Python 节点程序的基本组成 |
| P13 | 节点类与状态管理 | 在 P12 代码基础上定义节点类与构造函数，理解继承、`super()`、`self`、实例属性和节点名称，使用 `get_logger()` 输出日志，通过 `self.battery_percent` 保存电量状态 |
| P14 | 节点运行与事件处理机制 | 在已有节点代码中补充 `main()` 函数，讲解 `rclpy.init()`、节点创建、`rclpy.spin()`、`destroy_node()` 和 `rclpy.shutdown()`，理解事件等待、执行器与回调函数之间的基本关系 |
| P15 | Python 节点注册与运行 | 展示完整基础节点代码，拆解 setup.py 中的 `console_scripts` 配置，串联源文件、入口函数、colcon 构建、环境加载、`ros2 run` 与节点发现的完整流程。左侧展示基础节点代码，右侧对照入口与启动流程，标出模块名、入口函数和节点名 |
| P16 | 定时器与回调函数的工作原理 | 在当前节点中添加 `self.create_timer(1.0, self.on_timer)`，理解定时周期、回调函数注册、事件就绪及执行器调度，区分传入函数与直接调用函数，通过时间轴展示周期性回调的执行过程 |
| P17 | 周期性更新机器人状态 | 在定时回调中更新 `self.battery_percent`，模拟电量从 22% 开始每秒降低一个百分点，保持 0～100% 的有效范围，展示 21%、20%、19% 的连续日志，引出跨节点数据共享需求 |

## 第三章：发布订阅通信与消息接口开发

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P18 | 第三章：发布订阅通信与消息接口开发 | 建议用时 30 分钟。电量只在本机打印，怎样让记录节点和告警节点共同使用？ |
| P19 | ROS 2 标准消息与接口定义 | 区分话题、消息类型和实例。通过 ros2 interface show 的预期输出认识 .msg、data 字段和 String、Bool、Int32、Float32。 |
| P20 | 机器人常用标准消息接口 | 将 Twist、Odometry、LaserScan、Imu、Image、BatteryState 对应到设备与业务，说明先用 Float32 演示单值传输的原因。 |
| P21 | 电量消息接口设计 | /robot_status 使用 std_msgs/msg/Float32，data 为百分数，65.0 表示 65%。有效范围 0～100，每秒发布一次，低于 20% 告警。 |
| P22 | Python 发布者开发 | 声明 std_msgs 依赖，在 StatusPublisher 中用 create_publisher() 创建发布者，定时回调填充并发布消息。整数 10 表示 Keep Last 的历史深度，不是发布频率。 |
| P23 | Python 订阅者开发 | 在 status_recorder.py 中保存 create_subscription() 返回的对象，注册回调、读取 msg.data，补充 setup.py 运行入口。 |
| P24 | 消息数据处理与状态缓存 | 拒绝 NaN、无穷大与越界值，保留上一条有效样本。以 None 表示尚无有效数据，0% 有效。记录本地有效样本数，为 3-4 查询做准备。 |
| P25 | C++ 订阅节点开发 | 在 robot_cpp_demo 中创建 status_monitor.cpp，对照 rclcpp、消息头文件、订阅对象、回调参数和 spin 与 Python 的对应关系。 |
| P26 | 低电量告警与 C++ 节点构建 | 校验后判断电量是否低于 20%。回顾 package.xml、find_package、add_executable、ament_target_dependencies 与 install。 |
| P27 | Python 与 C++ 跨语言通信 | 观察一发双收。两个节点启动时间不同，本地计数可能不同，怎样确认它们收到的是同一次采样？ |
| P28 | 自定义消息格式与 RobotStatus 设计 | 为 RobotStatus.msg 定义 std_msgs/Header header、uint32 sequence、float32 battery_percent。区分采样与接收时间，电量不依赖坐标系，frame_id 可留空。 |
| P29 | 自定义接口包与工程结构 | 认识独立的 ament_cmake 包 robot_interfaces、msg 目录和两个业务包对接口包的依赖。 |
| P30 | 自定义消息的编译生成配置 | 对照 package.xml 与 CMakeLists.txt 说明 rosidl_default_generators、rosidl_default_runtime、接口包组及 rosidl_generate_interfaces() 的 DEPENDENCIES std_msgs。 |
| P31 | 消息接口的构建与跨语言使用 | 说明 .msg 到 IDL 和多语言接口的生成过程、依赖构建与环境加载。用 ros2 interface show robot_interfaces/msg/RobotStatus 核对字段，比较 Python 导入与 C++ 头文件。 |
| P32 | 基于自定义消息的机器人电量监控系统 | 停止旧类型端点，三节点统一改用 RobotStatus。发布端填写采样时间和递增序号，两个订阅端核对同一轮运行的样本并分别缓存、告警。 |
| P33 | 话题通信调试与运行验证 | 先用 ros2 node list/info 和 rqt_graph 查节点与拓扑，再用 ros2 topic list/type/info 核对话题和类型，最后用 echo、hz 检查内容及接收频率。QoS 兼容排查留到 3-7。 |

## 第四章：机器人电量监控综合实验

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P34 | 第四章：机器人电量监控综合实验 | 建议用时 25 分钟。共用同一工作空间，依次完成周期采样、标准消息通信、自定义接口与跨语言验证。 |
| P35 | 实验一：Python 节点与周期性状态更新 | **5 分钟。** 在上一节课创建的 Python 功能包中，完成 `status_publisher.py` 的节点类、实例属性、定时器回调及运行入口配置。通过 colcon 构建、环境加载及 `ros2 run` 启动节点。模拟电量从 22% 开始每秒降低一个百分点，最低为 0%，使用 `ros2 node list` 验证节点名称，并检查 21%、20%、19% 的连续日志。保留节点代码作为后续实验的数据源 |
| P36 | 实验二：标准消息与话题发布 | **10 分钟。** 在实验一基础上，引入 `std_msgs/msg/Float32`，创建 `/robot_status` 发布者，将定时器生成的电量写入 `Float32.data` 并发布。重新构建、加载环境并运行节点，使用 `ros2 topic list`、`ros2 topic info`、`ros2 topic echo` 与 `ros2 topic hz` 验证话题名称、消息类型、电量内容及约 1 Hz 的接收频率。用预置的记录端及监控端验证一发双收，检查异常值不覆盖有效缓存 |
| P37 | 实验三：自定义消息与跨语言通信 | **10 分钟。** 使用实验准备好的接口包配置骨架，补齐 RobotStatus.msg，完成接口构建及 `ros2 interface show` 验证。停止全部 Float32 端点，将 Python 电量发布节点、Python 状态记录节点和 C++ 低电量监控节点统一配置为 RobotStatus 类型。提前启动两个订阅节点，确认通信端点就绪，再从 22% 启动电量发布端。使用 `rqt_graph` 验证一发双收结构，对照采样时间、发布序号和电量字段，确认 21%、20% 不告警，19% 触发低电量告警 |

## 实验准备与交付

第四章共 25 分钟，三个连续实验共用一个 ROS 2 工作空间，沿用同一组电量数据、通信话题及告警规则。

### 一、实验工程目录

```plaintext
robot_ws/
└── src/
    ├── robot_python_demo/
    │   ├── robot_python_demo/
    │   │   ├── __init__.py
    │   │   ├── status_publisher.py
    │   │   └── status_recorder.py
    │   ├── package.xml
    │   ├── setup.py
    │   └── setup.cfg
    │
    ├── robot_cpp_demo/
    │   ├── src/
    │   │   └── status_monitor.cpp
    │   ├── CMakeLists.txt
    │   └── package.xml
    │
    └── robot_interfaces/
        ├── msg/
        │   └── RobotStatus.msg
        ├── package.xml
        └── CMakeLists.txt
```

### 二、自定义消息接口

`RobotStatus.msg`

```plaintext
# 机器人状态消息

# 数据采样时间
std_msgs/Header header

# 消息发布序号
uint32 sequence

# 电量百分比，范围 0.0～100.0
float32 battery_percent
```

其中，Header 用于记录数据采样时间，本课电量状态不依赖空间坐标系，`frame_id` 可以留空。

### 三、最终系统架构

```text
Python 发布节点 status_publisher
    每秒更新模拟电量，写入采样时间和发布序号
                  │
                  ▼
           /robot_status
    robot_interfaces/msg/RobotStatus
    header.stamp · sequence · battery_percent
                  │
                  ├──▶ Python 记录节点 status_recorder
                  │    校验数据，缓存最新有效电量、采样时间和序号
                  │
                  └──▶ C++ 监控节点 status_monitor
                       校验数据，仅在有效电量低于 20% 时告警
```

实验二用 `Float32` 验证发布链路。实验三保留话题名，停止旧类型端点，统一切换到 `RobotStatus`。

### 四、实验准备要求

- 沿用 3-2 已经创建并验证的 Python 与 C++ 功能包。
- 提前准备 Python 节点、C++ 订阅节点及自定义接口包的配置骨架。
- 每个新终端先加载 `/opt/ros/humble/setup.bash`。
- 完成构建后，在运行终端加载 `~/robot_ws/install/setup.bash`。
- 保留最新有效电量、采样时间及发布序号的缓存代码，供 3-4 的机器人状态查询使用。

### 五、实验三时间安排（P37，共 10 分钟）

| 环节 | 用时 | 检查结果 |
| --- | --- | --- |
| 对照接口包目录与配置骨架 | 1 分钟 | 找到 `msg/`、`package.xml` 和 `CMakeLists.txt` |
| 补齐 `RobotStatus.msg` | 1 分钟 | 包含采样时间、发布序号和电量 |
| 构建并验证接口 | 2 分钟 | 加载环境后用 `ros2 interface show robot_interfaces/msg/RobotStatus` 核对字段 |
| 修改 Python 发布与记录节点 | 2 分钟 | 发布端写入时间戳和序号，记录端缓存有效样本 |
| 补齐 C++ 监控回调 | 2 分钟 | 检查有效范围和低于 20% 的告警条件 |
| 构建业务包，启动并验证 | 2 分钟 | 先启动两个订阅端，再启动发布端。核对一发双收和 19% 告警 |

## 实验验收

- 展示 Python 节点的完整代码结构，能够说明节点创建、运行入口注册、构建及启动流程。
- 展示定时器产生的周期性电量数据，理解定时周期与回调函数的关系。
- 展示 ROS 2 话题名称、消息类型、发布频率及实时消息内容。
- 展示 Python 与 C++ 节点的一发双收通信拓扑。
- 提交 RobotStatus.msg 自定义消息定义及接口构建验证结果。
- 验证采样时间、发布序号与电量数据在通信过程中的一致性。
- 确认有效电量 21%、20% 不触发告警，19% 触发低电量告警。
- 保留最新有效样本缓存，能够区分有效电量为 0% 与尚未收到有效数据。

## 课程时间与页数汇总

理论与代码讲解 65 分钟，三个连续实验 25 分钟。实验时长按教师提供代码和配置骨架、学员补齐关键代码估算，不含从零独立编写全部程序的时间。

| 章节 | 章节名称 | 页码 | 页数 | 建议时长 |
| --- | --- | --- | --- | --- |
| 第一章 | ROS 2 节点与话题通信机制 | P01～P10 | 10 | 15 分钟 |
| 第二章 | ROS 2 节点开发基础 | P11～P17 | 7 | 20 分钟 |
| 第三章 | 发布订阅通信与消息接口开发 | P18～P33 | 16 | 30 分钟 |
| 第四章 | 机器人电量监控综合实验 | P34～P37 | 4 | 25 分钟 |
| **合计** | | **P01～P37** | **37** | **90 分钟** |

## 后续课程知识点分配

以下内容不再作为本节课的详细教学内容。

| 知识点 | 后续安排 |
| --- | --- |
| DDS 内部协议、主流 DDS 实现选型 | 进阶补充资料 |
| MultiArray 数组消息详细使用 | 进阶补充资料 |
| 自定义消息的数组、常量及复杂嵌套结构 | 进阶接口开发资料 |
| Namespace、Remapping 工程应用 | 3-8 Launch 与多节点系统管理 |
| Twist 消息解析与使用 | 3-6 底盘运动控制 |
| Odometry 消息解析与使用 | 3-6 底盘运动控制 |
| Imu、LaserScan、Image 消息解析 | 3-7 传感器数据处理 |
| Time、Duration 与数据时间同步 | 3-7 传感器数据处理 |
| QoS 策略、端点兼容与接收故障实验 | 3-7 传感器数据处理 |
| Deadline、Lifespan 的工程应用 | 3-7 传感器数据处理或进阶资料 |
| 传感器通信频率与带宽分析 | 3-7 传感器数据处理 |
| rosbag2 数据录制与回放 | 3-7 传感器数据处理 |
| frame_id 与坐标变换的详细应用 | 3-5 TF2 坐标变换 |
