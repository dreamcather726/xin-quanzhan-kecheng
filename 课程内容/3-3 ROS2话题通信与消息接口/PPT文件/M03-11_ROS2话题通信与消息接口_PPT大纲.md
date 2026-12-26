# M03-11 ROS 2 节点开发、话题通信与消息接口

**M03 ROS2 机器人软件系统开发｜3-3 · 5 章 · 36 页 · 约 90 分钟**

**贯穿任务：** 沿用 3-2 已创建的 `robot_python_demo` 和 `robot_cpp_demo` 功能包，从创建第一个 Python 节点开始，通过定时器周期性生成模拟电量数据，使用 ROS 2 话题实现 Python 与 C++ 节点之间的通信，完成机器人状态记录、低电量告警、自定义消息接口开发及 QoS 通信故障排查，最终形成完整的机器人电量监控系统，为 3-4 服务通信与机器人状态查询奠定基础。

**统一开发环境：** Ubuntu 22.04 LTS、ROS 2 Humble、Bash。

**课堂安排：** 前四章通过系统架构图、原理示意图、代码片段、通信流程和预期运行结果进行知识讲解，全部现场演示、终端操作及上机实验集中在第五章。

## 第一章：ROS 2 节点与话题通信机制

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P01 | ROS 2 节点开发、话题通信与消息接口 | 课程封面，引出机器人电量监控任务：如何让多个功能节点共享同一份机器人状态数据 |
| P02 | 第一章：ROS 2 节点与话题通信机制 | 章节起始页，建议用时 12 分钟。回顾功能包、可执行程序与运行中节点的关系，用电量发布、记录和监控说明一发多收。 |
| P03 | 什么是话题通信 | 介绍 Topic 的定义、作用与基本特点，通过 talker、listener 和 `/chatter` 理解异步数据通信、发布订阅模式及节点之间的松耦合关系 |
| P04 | 发布者与订阅者 | 区分 Node、Publisher、Subscription 和 Topic，讲解一发一收、一发多收、多发多收的通信拓扑，理解节点与通信端点之间的关系。以电量发布端、记录端和监控端为例，说明同一份数据如何供两个节点使用 |
| P05 | ROS 2 底层通信架构与自动发现 | 使用统一架构图讲解 Node、rclpy/rclcpp、RCL、RMW、DDS 与网络通信之间的关系，理解跨语言通信、自动发现及去中心化通信机制，不深入展开 DDS 内部协议 |
| P06 | Topic 与 Message 的关系 | 区分话题名称、消息类型、消息字段与具体消息实例，通过 `/chatter` 和 `/robot_status` 理解数据通道与数据格式之间的关系，介绍强类型通信、序列化与反序列化的基本概念 |

## 第二章：ROS 2 节点开发基础

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P07 | 第二章：ROS 2 节点开发基础 | 章节起始页，建议用时 18 分钟。从 3-2 的 Python 功能包开始，逐步完成节点注册、运行和定时回调。 |
| P08 | Python 节点的基本结构 | 定位 `robot_python_demo/robot_python_demo/status_publisher.py`，介绍 rclpy、Node 基类、依赖导入及 Python 节点程序的基本组成 |
| P09 | 节点类与状态管理 | 在 P08 代码基础上定义节点类与构造函数，理解继承、`super()`、`self`、实例属性和节点名称，使用 `get_logger()` 输出日志，通过 `self.battery_percent` 保存电量状态 |
| P10 | 节点运行与事件处理机制 | 在已有节点代码中补充 `main()` 函数，讲解 `rclpy.init()`、节点创建、`rclpy.spin()`、`destroy_node()` 和 `rclpy.shutdown()`，理解事件等待、执行器与回调函数之间的基本关系 |
| P11 | Python 节点注册与运行 | 展示完整基础节点代码，拆解 setup.py 中的 `console_scripts` 配置，串联源文件、入口函数、colcon 构建、环境加载、`ros2 run` 与节点发现的完整流程。左侧展示基础节点代码，右侧对照入口与启动流程，标出模块名、入口函数和节点名 |
| P12 | 定时器与回调函数的工作原理 | 在当前节点中添加 `self.create_timer(1.0, self.on_timer)`，理解定时周期、回调函数注册、事件就绪及执行器调度，区分传入函数与直接调用函数，通过时间轴展示周期性回调的执行过程 |
| P13 | 周期性更新机器人状态 | 在定时回调中更新 `self.battery_percent`，模拟电量从 22% 开始每秒降低一个百分点，保持 0～100% 的有效范围，展示 21%、20%、19% 的连续日志，引出跨节点数据共享需求 |

## 第三章：发布订阅通信与消息接口开发

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P14 | 第三章：发布订阅通信与消息接口开发 | 章节起始页，建议用时 25 分钟。把定时器产生的电量封装为标准消息，接入两个订阅端，再用自定义消息补充采样时间和发布序号。 |
| P15 | std_msgs 标准消息类型 | 介绍 Bool、Int32、UInt32、Float32、Float64、String 等常用基础消息，理解 `.data` 字段、数据类型选择、有效范围及应用场景 |
| P16 | Header 消息与时间戳 | 介绍 `std_msgs/Header` 的基本结构，重点讲解 `stamp` 的作用及采样时刻与接收时刻的区别，简单认识 `frame_id` 的坐标系标识作用，为自定义消息中的时间信息设计做好准备。对照同一条样本的采样时刻与接收时刻，说明消息在传输和处理过程中会产生延迟 |
| P17 | 机器人常用标准消息接口 | 总览 `geometry_msgs/msg/Twist`、`sensor_msgs/msg/Imu`、`sensor_msgs/msg/LaserScan`、`sensor_msgs/msg/Image`、`nav_msgs/msg/Odometry` 等常用标准消息，建立消息类型与机器人应用场景之间的对应关系，具体字段解析留到后续课程 |
| P18 | 消息类型选择与通信匹配 | 根据数据结构和业务语义选择消息类型，明确电量消息的数值、单位及有效范围，区分有效电量 0% 与未收到有效数据；理解话题名称、消息类型与兼容 QoS 是通信匹配的基本条件 |
| P19 | Python 发布者开发 | 在前面持续完善的节点代码中声明 std_msgs 依赖，使用 `create_publisher()` 创建 Float32 发布者，理解消息类型、话题名称和 QoS 参数，在定时器回调中构造消息、设置字段并调用 `publish()` |
| P20 | Python 订阅者开发 | 在同一功能包中创建 `status_recorder` 节点及运行入口，通过 `create_subscription()` 创建订阅者并绑定回调函数，理解消息接收、字段读取、数据有效性检查和最新状态缓存 |
| P21 | C++ 订阅节点与低电量告警 | 创建 `status_monitor` 节点，对比 rclpy 与 rclcpp 的节点创建、订阅接口、回调函数及运行机制，回顾 `add_executable`、`ament_target_dependencies` 和 `install` 三项关键构建规则，仅对有效且低于 20% 的电量数据触发告警 |
| P22 | Python 与 C++ 跨语言通信 | 展示 Python 发布节点、Python 记录节点及 C++ 监控节点之间的一发双收关系，串联消息发布、通信匹配、接收与回调处理的完整过程，理解统一消息接口对跨语言通信的作用，引出采样时间与发布序号的需求 |
| P23 | 自定义消息格式与 RobotStatus 设计 | 介绍 `.msg` 文件的存放位置、命名规范、基础数据类型、字段名称及嵌套标准消息的基本语法，设计包含 `std_msgs/Header header`、`uint32 sequence` 和 `float32 battery_percent` 的 RobotStatus.msg，明确字段含义、单位与有效范围 |
| P24 | 自定义接口包与编译配置 | 介绍独立接口包 `robot_interfaces` 的目录结构及接口与业务分离的设计思想，讲解 ament_cmake、package.xml、CMakeLists.txt、rosidl_default_generators、rosidl_default_runtime 和 `rosidl_generate_interfaces()` 的作用。结合目录树说明 .msg 定义字段、package.xml 声明依赖、CMakeLists.txt 配置接口生成规则 |
| P25 | 消息接口的编译生成与验证 | 通过流程图讲解 `.msg → IDL → 多语言代码生成 → 编译安装` 的完整过程，理解接口包与业务包之间的依赖关系、构建顺序及环境加载，介绍 `ros2 interface list` 与 `ros2 interface show` 的验证方式 |
| P26 | Python 与 C++ 使用自定义消息 | 对比 Python 消息导入、C++ 消息头文件引用、依赖声明及字段访问方式，将电量发布、状态记录和低电量监控三个节点统一切换为 RobotStatus 类型，使用采样时间与发布序号核对同一条消息 |

## 第四章：QoS 与通信调试

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P27 | 第四章：QoS 与通信调试 | 章节起始页，建议用时 10 分钟。记录端持续收到电量，监控端却没有数据。沿节点发现、话题名称、消息类型和 QoS 逐项排查。 |
| P28 | 话题名称与通信域 | 讲解绝对名称、相对名称、命名空间及 ROS_DOMAIN_ID 的基本概念，理解完整话题名称对通信匹配的影响，以及通信域对节点发现范围的影响；不展开复杂重映射与多机器人部署 |
| P29 | QoS 服务质量策略 | 介绍 QoS 的定义与作用，重点讲解 Reliability、History、Depth、Durability 四种核心策略，理解 Reliable、Best Effort、Keep Last、Keep All、Volatile 和 Transient Local 对消息传输及历史数据保留的影响 |
| P30 | QoS 兼容性与工程应用 | 理解 Requested/Offered 请求与提供模型，重点分析可靠性和持久性的兼容规则，通过匹配关系图对比能够通信与无法通信的情况，建立 QoS 配置与通信故障之间的关系 |
| P31 | ROS 2 通信调试与故障排查 | 系统介绍 `ros2 node list/info`、`ros2 topic list/info/echo/pub/hz/type`、`ros2 interface show` 及 `rqt_graph` 等调试工具，建立从节点发现、话题名称、消息类型、QoS 兼容性到最新样本更新状态的故障排查流程。按排查顺序组织命令，用 ros2 topic info --verbose /robot_status 比较发布端与订阅端的 QoS |

## 第五章：机器人电量监控综合实验

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P32 | 第五章：机器人电量监控综合实验 | 章节起始页，建议用时 25 分钟。四个连续实验共用同一工作空间，依次完成周期采样、话题发布、跨语言监控和 QoS 故障排查。 |
| P33 | 实验一：Python 节点与周期性状态更新 | **5 分钟。** 在上一节课创建的 Python 功能包中，完成 `status_publisher.py` 的节点类、实例属性、定时器回调及运行入口配置。通过 colcon 构建、环境加载及 `ros2 run` 启动节点。模拟电量从 22% 开始每秒降低一个百分点，最低为 0%，使用 `ros2 node list` 验证节点名称，并检查 21%、20%、19% 的连续日志。保留节点代码作为后续实验的数据源 |
| P34 | 实验二：标准消息与话题发布 | **4 分钟。** 在实验一基础上，引入 `std_msgs/msg/Float32`，创建 `/robot_status` 发布者，将定时器生成的电量写入 `Float32.data` 并发布。重新构建、加载环境并运行节点，使用 `ros2 topic list`、`ros2 topic info`、`ros2 topic echo` 与 `ros2 topic hz` 验证话题名称、消息类型、电量内容及约 1 Hz 的发布频率 |
| P35 | 实验三：自定义消息与跨语言通信 | **10 分钟。** 使用实验准备好的接口包配置骨架，补齐 RobotStatus.msg，完成接口构建及 `ros2 interface show` 验证。停止原 Float32 发布端，将 Python 电量发布节点、Python 状态记录节点和 C++ 低电量监控节点统一配置为 RobotStatus 类型。提前启动两个订阅节点，确认通信端点就绪，再从 22% 启动电量发布端。使用 `rqt_graph` 验证一发双收结构，对照采样时间、发布序号和电量字段，确认 21%、20% 不告警，19% 触发低电量告警 |
| P36 | 实验四：QoS 通信故障与排查 | **6 分钟。** 沿用实验三的 RobotStatus 消息及三个节点，将发布端与记录端配置为 Best Effort，监控端配置为 Reliable，制造监控节点无法接收数据的故障。使用 `ros2 node list`、`ros2 topic info --verbose /robot_status` 等命令对比通信端点，仅将监控端修改为 Best Effort 并重启，验证监控端恢复接收数据。再次检查通信拓扑、有效数据缓存与低电量告警，完成机器人电量监控系统的最终验收 |

## 实验准备与交付

第五章共 25 分钟，四个连续实验共用一个 ROS 2 工作空间，沿用同一组电量数据、通信话题及告警规则。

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

实验二用 `Float32` 验证发布链路。实验三保留话题名，停止旧发布端，统一切换到 `RobotStatus`。实验四沿用这三个节点，只调整 QoS 配置。

### 四、实验准备要求

- 沿用 3-2 已经创建并验证的 Python 与 C++ 功能包。
- 提前准备 Python 节点、C++ 订阅节点及自定义接口包的配置骨架。
- 准备可切换 Reliable 和 Best Effort 的通信端点配置。
- 每个新终端先加载 `/opt/ros/humble/setup.bash`。
- 完成构建后，在运行终端加载 `~/robot_ws/install/setup.bash`。
- 保留最新有效电量、采样时间及发布序号的缓存代码，供 3-4 的机器人状态查询使用。

### 五、实验三时间安排（P35，共 10 分钟）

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
- 提交 QoS 修复前后的端点信息及运行结果，能够解释通信故障产生的原因。
- 保留最新有效样本缓存，能够区分有效电量为 0% 与尚未收到有效数据。

## 课程时间与页数汇总

理论与代码讲解 65 分钟，四个连续实验 25 分钟。实验时长按教师提供代码和配置骨架、学员补齐关键代码估算，不含从零独立编写全部程序的时间。

| 章节 | 章节名称 | 页码 | 页数 | 建议时长 |
| --- | --- | --- | --- | --- |
| 第一章 | ROS 2 节点与话题通信机制 | P01～P06 | 6 | 12 分钟 |
| 第二章 | ROS 2 节点开发基础 | P07～P13 | 7 | 18 分钟 |
| 第三章 | 发布订阅通信与消息接口开发 | P14～P26 | 13 | 25 分钟 |
| 第四章 | QoS 与通信调试 | P27～P31 | 5 | 10 分钟 |
| 第五章 | 机器人电量监控综合实验 | P32～P36 | 5 | 25 分钟 |
| **合计** |  | **P01～P36** | **36** | **90 分钟** |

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
| Deadline、Lifespan 的工程应用 | 3-7 传感器数据处理或进阶资料 |
| 传感器通信频率与带宽分析 | 3-7 传感器数据处理 |
| rosbag2 数据录制与回放 | 3-7 传感器数据处理 |
| frame_id 与坐标变换的详细应用 | 3-5 TF2 坐标变换 |
