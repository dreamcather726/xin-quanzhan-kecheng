# 3-2 实验｜ROS 2 工作空间与功能包开发

## 一、实验完成效果

完成本实验后，你能在同一个 `~/robot_ws` 中创建、构建并验证 Python 和 C++ 两个功能包。打开新终端后，ROS 2 能找到它们的安装位置。3-3 将直接在这两个包中编写节点。

```text
robot_ws/
├── src/
│   ├── robot_python_demo/
│   │   ├── robot_python_demo/
│   │   │   └── __init__.py
│   │   ├── resource/
│   │   ├── test/
│   │   ├── package.xml
│   │   ├── setup.cfg
│   │   └── setup.py
│   └── robot_cpp_demo/
│       ├── include/
│       │   └── robot_cpp_demo/
│       ├── src/
│       ├── CMakeLists.txt
│       └── package.xml
├── build/
├── install/
└── log/
```

**构建成功的标志**是摘要显示 `2 packages finished`。新终端中查询两个包，默认安装布局下应分别得到以下路径。

```text
/home/ttt/robot_ws/install/robot_python_demo
/home/ttt/robot_ws/install/robot_cpp_demo
```

## 二、实验目标与环境

- 能解释两个包为什么都有 `package.xml`，以及 Python 和 C++ 分别怎样配置构建与安装。
- 能用 colcon 发现源码包、构建两个包、单独重建一个包并查阅日志。
- 能根据构建摘要和安装路径判断新终端找不到包的原因。

使用 Ubuntu 22.04、ROS 2 Humble 和 Bash，预计 40～50 分钟。教学账号为 `ttt`，提示符示例为 `ttt@ttt:~$`。实际用户名不同，家目录也会不同。

**操作约定**　逐条执行 Bash 代码框中的命令。目录树、输出和配置文件只供对照，无需粘贴到终端。步骤 01～15 使用终端 A，步骤 16～17 使用新终端 B，步骤 18～19 回到 A，最后在 B 验收。

## 三、实验操作流程

1. 检查 Humble 环境，准备工作空间。
2. 创建 Python 包，查看包描述、安装配置和节点入口。
3. 创建 C++ 包，对照依赖声明和 CMake 构建规则。
4. 构建两个包，查看生成目录，在新终端验证安装结果。
5. 单独重建 C++ 包，查阅本次构建日志并验收。

## 四、实验详细步骤

### 步骤 01　检查 ROS 2 开发环境

打开终端 A，加载 Humble 并检查发行版。

```bash
source /opt/ros/humble/setup.bash
```

```bash
echo $ROS_DISTRO
```

预期输出为 `humble`。接着检查四个工具的位置。

```bash
which ros2
```

```bash
which colcon
```

```bash
which cmake
```

```bash
which g++
```

| 工具 | 示例路径 | 用途 |
| --- | --- | --- |
| ros2 | /opt/ros/humble/bin/ros2 | 管理和查询 ROS 2 功能包 |
| colcon | /usr/bin/colcon | 发现功能包并组织构建 |
| cmake | /usr/bin/cmake | 根据 CMakeLists.txt 配置构建工程 |
| g++ | /usr/bin/g++ | 编译、链接 C++ 程序 |

`source` 在当前终端加载环境。若某个工具没有返回路径，先检查 Humble 环境和开发工具是否安装完整。

### 步骤 02　准备工作空间

```bash
mkdir -p ~/robot_ws/src
```

```bash
cd ~/robot_ws
```

```bash
pwd
```

```bash
ls
```

```bash
cd src
```

```bash
pwd
```

```bash
ls
```

最后的路径应为 `/home/ttt/robot_ws/src`。工作空间根目录下可以保留 3-1 的 `linux_lab`。新建的 `src` 为空时，最后一条命令没有输出。

如果已存在同名包，跳过对应的创建命令，直接检查包内文件。保留已有代码，无需清空工作空间。

### 步骤 03　创建 Python 功能包

在 `~/robot_ws/src` 中执行。

```bash
ros2 pkg create --build-type ament_python robot_python_demo --dependencies rclpy
```

```bash
ls
```

看到 `robot_python_demo` 后继续。若出现 `Unknown license 'TODO: License declaration'`，表示新包的许可证尚未填写。确认文件已生成即可继续练习。

| 命令或参数 | 作用 |
| --- | --- |
| `ros2 pkg create` | 在当前目录创建功能包 |
| `--build-type ament_python` | 选择 Python 构建类型 |
| `robot_python_demo` | 指定功能包名称 |
| `--dependencies rclpy` | 声明 ROS 2 Python 客户端库依赖 |

### 步骤 04　认识 Python 包的目录结构

```bash
cd robot_python_demo
```

```bash
ls
```

```bash
ls -R
```

`ls -R` 递归列出子目录。观察两层同名目录，外层是 ROS 2 功能包，内层是 Python 可导入的模块目录。

| 文件或目录 | 用途 |
| --- | --- |
| `robot_python_demo/__init__.py` | 标识常规 Python 包，3-3 的节点代码将放在同一目录 |
| `resource/robot_python_demo` | 功能包索引标识文件 |
| `test/` | 保存代码风格等测试文件 |
| `package.xml` | 声明包信息、依赖和构建类型 |
| `setup.py` | 配置 Python 包、资源和程序入口 |
| `setup.cfg` | 配置脚本安装路径 |

### 步骤 05　阅读 package.xml

```bash
cat package.xml
```

下面是 Humble 为本实验生成的 Python 包描述文件。维护者信息随账号变化。

```xml
<?xml version="1.0"?>
<?xml-model href="http://download.ros.org/schema/package_format3.xsd" schematypens="http://www.w3.org/2001/XMLSchema"?>
<package format="3">
  <name>robot_python_demo</name>
  <version>0.0.0</version>
  <description>TODO: Package description</description>
  <maintainer email="ttt@todo.todo">ttt</maintainer>
  <license>TODO: License declaration</license>

  <depend>rclpy</depend>

  <test_depend>ament_copyright</test_depend>
  <test_depend>ament_flake8</test_depend>
  <test_depend>ament_pep257</test_depend>
  <test_depend>python3-pytest</test_depend>

  <export>
    <build_type>ament_python</build_type>
  </export>
</package>
```

| 标签 | 含义 |
| --- | --- |
| `name`、`version` | 名称与版本号 |
| `description`、`maintainer`、`license` | 功能描述、维护者和许可证 |
| `depend` | 同时声明构建、构建导出和运行依赖 |
| `buildtool_depend` | 构建工具依赖，稍后在 C++ 包中查看 |
| `build_depend`、`exec_depend` | 分别声明构建和运行依赖 |
| `test_depend` | 测试依赖 |
| `export` 中的 `build_type` | 指明功能包的构建类型 |

筛选依赖和构建类型，找出建包时传入的两个参数。

```bash
grep depend package.xml
```

```bash
grep build_type package.xml
```

应能找到 `<depend>rclpy</depend>` 和 `<build_type>ament_python</build_type>`。

### 步骤 06　阅读 setup.py

```bash
cat setup.py
```

```python
from setuptools import find_packages, setup

package_name = 'robot_python_demo'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ttt',
    maintainer_email='ttt@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
        ],
    },
)
```

| 配置项 | 阅读重点 |
| --- | --- |
| `name`、`version` | 与 package.xml 中的名称、版本对照 |
| `packages` | 查找需要安装的 Python 包，排除测试目录 |
| `data_files` | 将资源标识和 package.xml 安装到相应的共享目录 |
| `install_requires` | Python 安装依赖 |
| `maintainer`、`description`、`license` | 维护者、描述和许可证 |
| `entry_points` 中的 `console_scripts` | 将命令名映射到 Python 函数 |

**观察程序入口。** 当前 `console_scripts` 列表为空。3-3 写好节点后，会使用类似下面的映射。本次只阅读，不添加。

```python
'status_publisher = robot_python_demo.status_publisher:main',
```

左侧是命令名，右侧指定 Python 模块及其 `main` 函数。

### 步骤 07　阅读 setup.cfg

```bash
cat setup.cfg
```

```ini
[develop]
script_dir=$base/lib/robot_python_demo
[install]
install_scripts=$base/lib/robot_python_demo
```

`[develop]` 下的 `script_dir` 指定开发模式的脚本目录，`[install]` 下的 `install_scripts` 指定安装模式的脚本目录。两者都指向安装前缀下的 `lib/robot_python_demo`，便于 `ros2 run` 查找入口程序。

### 步骤 08　创建 C++ 功能包

回到工作空间的源码目录，避免把 C++ 包创建在 Python 包里面。

```bash
cd ~/robot_ws/src
```

```bash
ros2 pkg create --build-type ament_cmake robot_cpp_demo --dependencies rclcpp
```

```bash
ls
```

应同时看到 `robot_cpp_demo` 和 `robot_python_demo`。这里选择 `ament_cmake` 构建类型并声明 C++ 客户端库 `rclcpp`。

### 步骤 09　认识 C++ 包的目录结构

```bash
cd robot_cpp_demo
```

```bash
ls
```

```bash
ls -R
```

```text
robot_cpp_demo/
├── include/
│   └── robot_cpp_demo/
├── src/
├── CMakeLists.txt
└── package.xml
```

`include/robot_cpp_demo/` 存放头文件。注意区分两个 `src` 目录。

- `~/robot_ws/src/` 存放整个工作空间的功能包。
- `~/robot_ws/src/robot_cpp_demo/src/` 存放这个包的 C++ 源文件。

### 步骤 10　检查 C++ 包的 package.xml

```bash
cat package.xml
```

```bash
grep depend package.xml
```

```bash
grep build_type package.xml
```

重点找出以下三行，分别对应构建工具、客户端库和构建类型。

```xml
<buildtool_depend>ament_cmake</buildtool_depend>
<depend>rclcpp</depend>
<build_type>ament_cmake</build_type>
```

### 步骤 11　阅读 CMakeLists.txt

```bash
cat CMakeLists.txt
```

```cmake
cmake_minimum_required(VERSION 3.8)
project(robot_cpp_demo)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
```

查看本机 CMake 版本，与第一行要求的最低版本比较。

```bash
cmake --version
```

| 指令 | 作用 |
| --- | --- |
| `cmake_minimum_required(VERSION 3.8)` | 要求 CMake 版本至少为 3.8 |
| `project(robot_cpp_demo)` | 设置工程名称，应与 package.xml 中的包名一致 |
| `add_compile_options(...)` | 启用常用、额外和标准兼容性警告 |
| `find_package(... REQUIRED)` | 查找必要依赖，找不到时配置失败 |
| `if(BUILD_TESTING)` | 在启用测试时配置代码检查 |
| `ament_package()` | 注册功能包并生成相关配置文件 |

**对照思考**　`package.xml` 声明工程需要 `rclcpp`，CMake 通过 `find_package(rclcpp REQUIRED)` 查找它。3-3 编写 C++ 节点时，再用 `add_executable()` 定义目标、`ament_target_dependencies()` 配置目标依赖、`install()` 指定安装位置。

### 步骤 12　对比两种功能包

```bash
cd ~/robot_ws/src
```

```bash
ls robot_python_demo robot_cpp_demo
```

```bash
grep build_type robot_python_demo/package.xml
```

```bash
grep build_type robot_cpp_demo/package.xml
```

```bash
grep '<depend>' robot_python_demo/package.xml
```

```bash
grep '<depend>' robot_cpp_demo/package.xml
```

| 对比项 | Python | C++ |
| --- | --- | --- |
| 包名 | robot_python_demo | robot_cpp_demo |
| 客户端库 | rclpy | rclcpp |
| 构建类型 | ament_python | ament_cmake |
| 包描述 | package.xml | package.xml |
| 构建与安装配置 | setup.py、setup.cfg | CMakeLists.txt |
| 源码位置 | robot_python_demo/ | src/、include/ |
| 后续节点入口 | console_scripts | add_executable 和 install |
| 构建工具 | colcon | colcon |

### 步骤 13　让 colcon 发现源码包

```bash
cd ~/robot_ws
```

```bash
pwd
```

```bash
colcon list --base-paths src
```

`--base-paths src` 指定从源码目录开始搜索。确认列表至少包含以下两行。

```text
robot_cpp_demo       src/robot_cpp_demo       (ros.ament_cmake)
robot_python_demo    src/robot_python_demo    (ros.ament_python)
```

此时只能确认 colcon 找到了源码。下一步完成构建和安装后，再用 ROS 2 查询安装位置。

### 步骤 14　构建两个功能包

确认当前路径是 `~/robot_ws`，执行以下命令。

```bash
colcon build --packages-select robot_python_demo robot_cpp_demo
```

```text
Starting >>> robot_cpp_demo
Starting >>> robot_python_demo
Finished <<< robot_python_demo [0.54s]
Finished <<< robot_cpp_demo [0.82s]

Summary: 2 packages finished [0.95s]
```

`Starting` 表示开始，`Finished` 表示完成。以摘要中的成功包数为准，时间和顺序可能不同。若构建失败，先看第一个失败包及其错误信息。

**构建机制回顾**　colcon 发现功能包并组织构建。Python 包通过 setuptools 安装模块与资源，C++ 包通过 ament_cmake 和 CMake 配置构建与安装。当前 C++ 包还没有节点源文件，因此没有节点可执行程序。

`--packages-select` 限定本次构建的包。省略它的 `colcon build` 会构建工作空间中发现的全部包，本次无需重复执行。

### 步骤 15　检查生成的目录

```bash
ls
```

```bash
ls build
```

```bash
ls build/robot_cpp_demo
```

```bash
ls install
```

```bash
ls install/robot_python_demo
```

```bash
ls install/robot_cpp_demo
```

```bash
ls log
```

```bash
ls log/latest_build
```

| 目录 | 来源 | 用途 |
| --- | --- | --- |
| src | 手动创建 | 保存功能包源码 |
| build | 自动生成 | 存放构建中间文件 |
| install | 自动生成 | 保存安装结果和环境脚本 |
| log | 自动生成 | 保存构建日志 |

在 `install` 中找到两个包的目录和 `setup.bash`。保留终端 A，稍后还要用它做局部构建。

### 步骤 16　在新终端 B 加载工作空间

打开同一个 Ubuntu 22.04 环境的新终端 B，先加载 Humble，再查询 Python 包。

```bash
source /opt/ros/humble/setup.bash
```

```bash
ros2 pkg prefix robot_python_demo
```

如果工作空间尚未加载，通常会提示找不到包。若已显示路径，记录该路径并检查启动脚本是否自动加载了工作空间。两种情况下都继续执行下面的命令。

```bash
source ~/robot_ws/install/setup.bash
```

```bash
ros2 pkg prefix robot_python_demo
```

```bash
ros2 pkg prefix robot_cpp_demo
```

```text
/home/ttt/robot_ws/install/robot_python_demo
/home/ttt/robot_ws/install/robot_cpp_demo
```

Humble 提供基础环境（Underlay），自己的工作空间作为叠加环境（Overlay）。核对两条路径都指向当前用户的 `robot_ws/install`。

### 步骤 17　验证功能包和程序入口

在终端 B 查看可发现的包，再筛选本次创建的两个包。

```bash
ros2 pkg list
```

```bash
ros2 pkg list | grep -E '^robot_(python|cpp)_demo$'
```

```text
robot_cpp_demo
robot_python_demo
```

查看已安装的包描述，对照步骤 05 和步骤 10 中的源码文件。

```bash
ros2 pkg xml robot_python_demo
```

```bash
ros2 pkg xml robot_cpp_demo
```

查询已安装的可执行程序。

```bash
ros2 pkg executables robot_python_demo
```

```bash
ros2 pkg executables robot_cpp_demo
```

**新建空包时，两条命令都没有输出是正常的。** 回看步骤 06 中的空入口列表和步骤 11 中的 CMake 配置。两个包已注册，节点入口将在 3-3 添加。

### 步骤 18　在终端 A 单独重建 C++ 包

切回终端 A，保持构建终端和运行终端分开。

```bash
cd ~/robot_ws
```

```bash
colcon build --packages-select robot_cpp_demo
```

```text
Starting >>> robot_cpp_demo
Finished <<< robot_cpp_demo [0.04s]

Summary: 1 package finished [0.16s]
```

观察本次只出现 C++ 包。Python 包上一次的安装结果仍保留，在最后验收时再次确认。

### 步骤 19　查看最近一次构建日志

继续使用终端 A。刚才构建的是 C++ 包，因此在最近一次构建记录中查找它。

```bash
ls log/latest_build
```

```bash
ls log/latest_build/robot_cpp_demo
```

```bash
cat log/latest_build/robot_cpp_demo/stdout.log
```

```bash
cat log/latest_build/robot_cpp_demo/stderr.log
```

```bash
cat log/latest_build/robot_cpp_demo/command.log
```

| 日志 | 记录内容 |
| --- | --- |
| command.log | 构建时实际执行的命令 |
| stdout.log | 标准输出 |
| stderr.log | 标准错误流，可能包含警告或错误 |
| stdout_stderr.log | 合并的标准输出与标准错误 |
| streams.log | 构建过程中的输出流信息 |

重复构建时可能看到 `Up-to-date`，表示相应安装项已是最新。结合摘要判断是否构建成功。

## 五、常见问题与解决方法

| 现象 | 检查方法 |
| --- | --- |
| 提示同名目录已存在 | 检查目录内的 package.xml 和构建配置，完整时跳过建包命令 |
| colcon 只列出一个包 | 回到步骤 12，确认两个包并列放在工作空间的 src 下 |
| 找不到 install/setup.bash | 检查步骤 14 的工作目录、构建摘要及失败包日志 |
| colcon 能列出源码，ROS 2 找不到包 | 在终端 B 依次加载 Humble 和工作空间，再用 prefix 查询 |
| prefix 返回另一个工作空间 | 检查终端启动脚本和环境加载顺序，确认最终路径指向本次工程 |
| 日志中找不到 Python 包 | latest_build 指向最近一次构建，步骤 18 只重建了 C++ 包 |

## 六、实验结果验收

回到终端 B，加载更新后的工作空间。

```bash
source ~/robot_ws/install/setup.bash
```

```bash
cd ~/robot_ws
```

```bash
colcon list --base-paths src
```

```bash
ros2 pkg prefix robot_python_demo
```

```bash
ros2 pkg prefix robot_cpp_demo
```

```bash
ls -d src build install log
```

- [ ] 两个源码包的构建类型分别为 `ament_python` 和 `ament_cmake`。
- [ ] 第一次构建成功 2 个包，局部构建成功 1 个包。
- [ ] 局部构建后仍能查询到两个包，安装路径都位于本工作空间。
- [ ] 能找到四个工作空间目录和最近一次 C++ 构建日志。
- [ ] 能指出 Python 节点入口和 C++ 可执行目标分别应在哪个文件配置。

## 七、知识回顾

1. 为什么两种包都需要 package.xml？它和 setup.py、CMakeLists.txt 的分工有什么不同？
2. setup.cfg 指定了什么路径？为什么空包能被发现，却没有可执行程序？
3. colcon、ament 和 CMake 分别在构建过程中承担什么工作？
4. 为什么终端 A 构建成功后，终端 B 还可能找不到包？
5. 单独构建 C++ 包后，如何证明 Python 包仍然可用？

保留 `~/robot_ws/src` 下的两个功能包。3-3 将在 Python 包中编写电量发布节点，在 C++ 包中编写监控节点。
