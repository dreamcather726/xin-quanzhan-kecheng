# RoboNexus具身智能全栈工程实战课程

## **课程培养目标**

面向零基础及跨行业转型人群，通过真实机器人项目和仿真训练相结合的方式，培养学员从客户需求分析、技术方案设计、软硬件开发、机器人模型训练、仿真验证、Sim2Real、系统集成到项目交付的完整工程能力。

# **一、课程培养的三个层次**

|**层次**|**培养目标**|**核心技术**|
|---|---|---|
|第一层：机器人工程开发|能够开发和集成机器人|嵌入式、底盘驱动、ROS2、SLAM、视觉、机械臂|
|第二层：具身智能算法应用|能够训练和应用机器人策略|Isaac、PPO、模仿学习、ACT、Diffusion Policy|
|第三层：前沿模型应用|能够适配和部署具身智能模型|VLM、VLA、World Model、微调、Sim2Real|

最终让学员具备两种能力：

1. 拿到一台机器人，知道如何从零开始进行工程开发。

2. 拿到一个新的具身智能项目，知道如何选择技术路线、组织研发、训练模型并完成交付。

# 二、**课程总体架构**

## **第一阶段：具身智能产业认知与技术全景**

|**课次**|**课程名称**|**主要教学内容**|
|---|---|---|
|1|具身智能产业认知与行业发展|什么是具身智能；具身智能与传统AI的区别；离身智能与具身智能；机器人产业链；工业机器人、服务机器人、人形机器人、四足机器人；行业发展方向|
|2|机器人产品类型与应用场景|AGV、AMR、机械臂、移动操作机器人、四足机器人、人形机器人；不同机器人适合什么工作；工业、物流、巡检、家庭等应用场景|
|3|一台机器人由哪些部分组成|机械结构、电机、减速器、驱动器、控制板、主控计算平台、相机、雷达、IMU、编码器、通信方式、操作系统、机器人软件框架、AI算法|

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=NTA4ZjI5MzI1MDNlOWUwZDg0MGIyZjYwMzA0NTM0NDhfYTg4MzllZWNlNTg3MjQxN2M1MzcwNDA1NWU5YmIzNGVfSUQ6NzcxNTY5NjAzNDI1NjYzNjk0OF8xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

**第一阶段的最终成果：**

学员能够看懂一台机器人，知道它由什么组成，也能够说清楚一个机器人项目大概涉及哪些技术。

---

## **第二阶段：机器人全栈工程技术开发**

### **M02：底盘驱动与嵌入式运动控制（5节）**

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|4|底盘硬件与电气控制架构|麦克纳姆轮、电机、驱动器、STM32、ESP32、电源、硬件接口|
|5|电机驱动与串口调试|PWM 、GPIO、编码器计数、中断与定时测速、UART 基础与串口收发|
|6|PID闭环控制与运动调试|开环、闭环、PID、速度误差、参数调节|
|7|麦克纳姆轮运动学与全向控制|机器人坐标系、线速度、角速度、正逆运动学、四轮速度分配|
|8<br>|嵌入式通信技术与机器人系统集成|数据编码、UART 串口、自定义通信协议、I²C、SPI、CAN、无线通信、网络协议与通信选型|

**模块成果：** 完成机器人底盘运动控制，能够实现前进、后退、横移、旋转和组合运动。

### **M03：ROS2机器人软件系统开发（8节）**

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|9|Linux系统与ROS2开发环境|Ubuntu、虚拟机、Linux文件系统、常用命令、终端、环境变量、ROS2安装与配置|
|10|ROS2工程基础与功能包开发|ROS2架构、DDS、Node、Workspace、Package、colcon、Python与C\+\+节点、Executor入门|
|11|ROS2话题通信与消息接口|Topic、Publisher、Subscriber、Message、自定义消息、QoS、RQt、话题调试|
|12|ROS2服务与动作通信机制|Service、Client、Server、Action、Goal、Feedback、Result、自定义接口、异步回调、Callback Group|
|13|ROS2机器人建模与仿真|URDF、Xacro、Link、Joint、TF2坐标变换、RViz2、Gazebo物理仿真|
|14|ROS2底盘驱动与运动控制|`/cmd_vel`、Twist、串口驱动、通信协议、底盘运动学、`/odom`、里程计发布|
|15|ROS2传感器接入与数据处理|激光雷达、IMU、摄像头、传感器驱动、标准消息、时间戳、数据处理与可视化|
|16|ROS2系统架构与综合工程开发|功能包划分、节点设计、Component组件化、Lifecycle生命周期节点、多线程Executor、Launch、YAML、Parameter、系统联调|

**模块成果：** 能够搭建ROS2工程，理解不同功能模块如何组织、通信和协作。

### **M04：AI智能交互与视觉感知（6节）**

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|17|OpenCV视觉基础与图像预处理|图像采集、像素、分辨率、BGR/RGB、HSV、图像裁剪、滤波、阈值分割、轮廓检测|
|18|YOLO目标检测原理与模型推理|传统视觉与深度学习视觉的区别、目标检测、Bounding Box、置信度、IoU、预训练模型、OpenCV与YOLO联合应用|
|19|YOLO数据集制作与模型训练|数据采集、数据标注、数据集划分、数据增强、模型训练、模型评估、模型部署与ROS2接入|
|20|AI语音识别与语音合成|音频采集、采样率、ASR、TTS、语音识别、语音合成、本地与云端语音服务|
|21|大语言模型与机器人指令解析|LLM、Token、Prompt、上下文、结构化输出、API调用、本地模型部署、自然语言指令解析|
|22|AI Agent与机器人能力调用|Agent、Tool Calling、Skill、MCP、机器人能力封装、任务调度、执行反馈|

**模块成果：** 完成机器人视觉识别和语音交互，能够将自然语言指令转换成机器人可执行的任务。

### **M05：SLAM与自主导航（5节）**

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|23|激光雷达与机器人运动状态估计|激光雷达测距原理、YDLIDAR X3、LaserScan、IMU、轮式里程计、传感器融合|
|24|SLAM原理与地图构建|SLAM基本原理、激光扫描匹配、前端匹配、后端优化、回环检测、栅格地图、slam\_toolbox|
|25|机器人定位与坐标变换|全局定位、局部运动估计、AMCL、粒子滤波、map、odom、base\_link、TF坐标变换、初始位姿设置|
|26|Nav2导航架构与路径规划|Nav2系统架构、Planner、Controller、全局与局部Costmap、路径规划、路径跟踪、行为树|
|27|Nav2参数调试与自主导航实战|机器人轮廓、代价地图膨胀、障碍物检测、速度限制、导航参数配置、动态避障、异常恢复与故障排查|

**模块成果：** 机器人能够完成建图、定位、自主导航和动态避障等基础任务。

### **M06：机械臂控制与结构设计（6节）**

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|28|机械臂结构与关节控制|自由度、关节、电机、舵机、末端执行器、关节限位|
|29|机械臂正逆运动学|关节空间、笛卡尔空间、坐标变换、正运动学、逆运动学|
|30|机械臂轨迹规划与MoveIt2|轨迹插值、速度规划、碰撞检测、MoveIt2|
|31|视觉标定与物体定位|相机内参、外参、像素坐标、相机坐标、手眼标定|
|32|视觉辅助抓取与放置|YOLO、抓取点识别、姿态估计、坐标转换、抓取控制|
|33|机械臂视觉抓取系统集成与调试|感知与控制接口、抓取任务流程、系统联调、定位误差、抓取失败处理|

**模块成果：** 完成机械臂运动控制、物体识别定位和视觉辅助抓取。

---

## **第三阶段：仿真与具身智能算法训练**

### **M07：Isaac Sim与机器人仿真（4节）**

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=NzRmZjdjNmZlMGQ2YjUyZDBhNjQ3OWNkZjYyMGZkNDJfYzdiMmFkNTY1YTc2N2I0YzNmNzBiNTFjZjkyMTVlYmZfSUQ6NzcxNTY5NjAzMDk2ODc0NDg5N18xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=MjA0ZTg2OTM4YmY1MDgyMjdmODNhYmY3MTZhMjhlYTFfYWJjM2EyNzgwOTZhMDZkZTViNGFkMjlmMjQwMWFmOGVfSUQ6NzcxNTY5NjAzMzAzMjA5NjcwNV8xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=YTBhNjNhOGFhZTAwMjJkZGQxOTQ4NmNiN2RhNDJkZmRfNDJiOGUwMGM3ZTVmOGM1OWRiYzA1ZTNhMWYwMmNmZThfSUQ6NzcxNTY5NjAzMjIwMTg3MDMzOV8xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|34|机器人仿真平台与技术选型|Gazebo、Isaac Sim、Isaac Lab、MuJoCo|
|35|Isaac Sim机器人模型搭建|USD、URDF、Joint、Rigid Body、Collision|
|36|Isaac Sim场景与传感器仿真|场景搭建、相机、雷达、物理属性、ROS2 Bridge|
|37|Isaac Lab训练环境开发|Observation、Action、Reward、Termination、Reset、并行环境|

**模块成果：** 建立与现有机器人结构对应的虚拟机器人和仿真场景。

### **M08：强化学习与机器人策略训练（3节）**

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|38|强化学习原理与机器人任务设计|Agent、Environment、State、Action、Reward、Policy|
|39|PPO算法与策略训练|Actor、Critic、优势函数、策略更新、训练过程|
|40|强化学习评估与优化|奖励设计、训练曲线、成功率、泛化、策略测试|

**模块成果：** 使用Isaac Lab完成PPO强化学习训练。

### **M09：模仿学习与Diffusion Policy（4节）**

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=NGE3YmQ4N2U3N2M3YjQ2MGQxZDAwZDZkNDIxNWI3YWZfNTY3NGU2MjAxNTNmOGEyN2ZjYzE0NjAzNGE0YWM0MjlfSUQ6NzcxNTY5NjAzNDYwNDgyOTcyMF8xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=MjIwOWVjYmE2YTU5MDU0N2E2NjM1Y2MwMDQ4OGJjYzhfZmY3MjVhMWQ5MzYwZDIzMjhkNGNiZjc3OTUyN2ViNDBfSUQ6NzcxNTY5NjAzNTQ4MTM3Mzk5MF8xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|41|机器人遥操作与专家示范|Teleoperation、Leader\-Follower、Observation、Action、Trajectory|
|42|LeRobot数据集与数据处理|Dataset、Episode、数据清洗、数据划分、训练数据|
|43|行为克隆与ACT模型训练|Behavior Cloning、Action Chunking、ACT训练与推理|
|44|Diffusion Policy原理与训练|Diffusion、加噪、去噪、动作序列、模型训练与推理|

**模块成果：** 完成遥操作数据采集、数据集构建和ACT/DP模型训练实验。

### **M10：VLA与世界模型（4节）**

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=MmRjOGFjMzAyYmYwMDNiZDdjYWZiYTNmYzExOTZmMmVfMGViYTNhNTlmZDk4NTFjZTM5OTNkN2IxY2EwZmJlNTFfSUQ6NzcxNTY5NjAzMzg2MjYwMTk4Nl8xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=MzJmZWIyN2U4NjNiMjdmYjllOWZhYjIxYmU3NTYyYTdfZDcyN2U1ZjNiYzBkM2UwNzJmMzk3MWFkZWIxMmIwYzVfSUQ6NzcxNTY5NjAzMjE1NTc4MjEzN18xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=MDMwMDRmNjJkN2I5ZjVhY2QyODE3Y2NkNjkzN2VjYmZfN2M1MjVkMGVmNTA3ZWVlNzY5NTg0NTNkNTkwZDQxZmZfSUQ6NzcxNTY5NjAzNjIwNjk3MTkzMF8xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|45|VLA模型架构与工作原理|VLM、视觉编码器、语言模型、Action Head、预训练模型|
|46|VLA数据集与模型微调|多模态数据、机器人动作数据、Fine\-tuning、LoRA|
|47|VLA模型推理与机器人应用|模型推理、动作解码、控制接口、模型部署|
|48|World Model世界模型与预测式决策|状态预测、未来预测、动作条件预测、潜在空间、模型预测规划|

**模块成果：** 完成VLA模型微调和推理实验，理解世界模型如何预测环境变化。

---

## **第四阶段：Sim2Real、部署与整机工程实战**

### **M11：机器人标定、Sim2Real与部署（4节）**

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|49|机器人整机标定与系统参数辨识|关节零位、编码器校准、底盘运动参数、质量、惯量、摩擦特性、执行器响应、仿真参数匹配|
|50|Sim2Real虚实迁移|仿真与真实差异、Domain Randomization、System Identification|
|51|模型部署与性能优化|本地部署、云端部署、GPU、CPU、ONNX、量化、剪枝、蒸馏|
|52|机器人整机测试与安全验证|功能测试、性能测试、稳定性、异常恢复、安全停止|

**模块成果：** 完成模型部署和虚实迁移实验，理解从仿真到真实机器人的完整过程。

### **M12：整机集成与项目实战（3节）**

|**课次**|**课程名称**|**核心知识点**|
|---|---|---|
|53|AI智能搬运机器人整机集成|语音交互、任务解析、导航、视觉识别、机械臂抓取、系统联调|
|54|不同机器人项目的技术架构拆解|工业巡检机器狗、双臂轮式机器人、机械臂抓取、不同技术路线的选择与实现|
|55|整机工程测试与技术答辩|工程演示、代码说明、接口说明、故障排查、测试报告、项目答辩|

**模块成果：** 完成一个可演示的机器人综合工程项目，并能够理解如何将已有技术迁移到其他机器人平台。

---

## **第五阶段：机器人机械结构设计与产品拓展**

### **第56课：机器人机械结构原理与工程设计**

#### **机器人机械结构的基本组成**

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=M2MwM2E4ZDgyMzRlY2FkYTc1M2FkNGRhMjJlOThlZmNfNzI5ZDU2OTAzNTU2ZGUzM2M0YjkyNmRmOWY0NzE0ZjlfSUQ6NzcxNTY5NjAzNTE1NDI5OTkzNl8xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

**机械臂结构**

关节、连杆、传动机构、轴承与执行器

![Image](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=NGNlMmIzNDM1MmFiMGRlYzczZjE3ZTIzZTM1N2E2NTlfNzY2NmVmOTljZjhmOTU4MDQ2ODIzY2MxOTcwNmRiNDdfSUQ6NzcxNTY5NjAzMzIyNTI5NjkxOV8xNzk3ODYwMDM1OjE3OTc5NDY0MzVfVjM)

**移动底盘结构**

承载平台、电机安装、轮组及传感器安装


