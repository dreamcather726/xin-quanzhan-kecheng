# 3-2 实验口播稿｜ROS 2 工作空间与功能包开发

> **教师使用说明**　正文可以直接照读。引用框是给老师的操作提示，代码框中的命令逐条执行。与[实验手册](../ROS2工作空间与功能包开发.md)的 17 个步骤对应。按 Ubuntu 22.04、ROS 2 Humble 和 Bash 演示。建议给跟做和提问留出时间，整节实验约 40～45 分钟。
>
> **录制前**　终端 A 用来建包和构建，终端 B 用来验证。先确认装有 colcon、CMake、g++ 和 Humble。若已有同名包，跳过对应的创建命令，用已有文件讲解。下面的空入口、默认版本和许可证提示以新建包为例。

## 开场｜先让大家看实验结果

> **画面**　打开实验手册开头的目录树，指向两个包，再指向两条 install 路径。此处展示预期结果，不要求学生提前构建。

大家看，今天这节实验做完以后，我在一个新终端里问 ROS 2，能不能找到我们自己创建的 Python 包和 C++ 包？它应该能给我这两条路径。

```text
/home/ttt/robot_ws/install/robot_python_demo
/home/ttt/robot_ws/install/robot_cpp_demo
```

大家先记住路径中间的一个词，叫 install。待会儿我们明明是在 src 里面创建功能包，为什么最后找到的却是 install 里面的目录？今天咱们就顺着这个问题，亲手走一遍。

还有一个问题。我们创建的是两个空包，一行机器人代码都没写，怎么判断实验成功了？咱们最后会分别查两件事，第一，ROS 2 能不能找到包。第二，包里面有没有可以启动的程序。大家先猜一下，这两个问题的答案会一样吗？

## 步骤 01　准备工作空间

> **终端 A**　先加载基础环境。如果已经加载，可以直接核对版本。

```bash
source /opt/ros/humble/setup.bash
```

```bash
echo "$ROS_DISTRO"
```

看到 humble，说明这个终端已经选用了咱们上课用的 ROS 2 版本。刚才执行的 setup.bash 大家先记住，最后还会见到一个同名文件。

```bash
mkdir -p ~/robot_ws/src
```

```bash
cd ~/robot_ws/src
```

```bash
pwd
```

现在看路径。我的用户名叫 ttt，所以这里是 /home/ttt/robot_ws/src。大家的用户名可以不一样，重点看最后两层。

robot_ws 是整个工程的工作空间。里面的 src 用来放我们自己开发的功能包。比如将来做底盘、接雷达、读取电量，功能越来越多，咱们就按各自的职责组织成不同的包。今天先用两个小包练手。

## 步骤 02　创建 Python 功能包

```bash
ros2 pkg create --build-type ament_python robot_python_demo --dependencies rclpy
```

```bash
ls
```

咱们把刚才那条命令拆开看。ros2 pkg create，创建一个功能包。名字叫 robot_python_demo。build-type 后面选了 ament_python，告诉工具这个包按 Python 的方式来构建。最后写了 rclpy，这是用 Python 编写 ROS 2 节点时要用的客户端库。

大家记住咱们刚填的两个值，ament_python 和 rclpy。等会儿打开文件，看看建包工具把它们写到哪儿去了。

> **如果出现许可证警告**　指向 Unknown license 和 TODO。

这里的 TODO 表示许可证还没填。看一下上面的文件创建记录，再看目录是不是已经生成。今天可以继续练习，正式发布项目时要按项目实际情况填写许可证。

## 步骤 03　两个同名目录，代码放在哪里

```bash
cd robot_python_demo
```

```bash
ls -R
```

大家可能会觉得奇怪，我刚刚进入 robot_python_demo，怎么里面还有一个 robot_python_demo？我们顺着文件往下看。

外面这一层有 package.xml、setup.py 和 setup.cfg，它是整个 ROS 2 功能包的根目录。里面同名的目录有一个 __init__.py，这一层是 Python 可以导入的包。下一节课要写电量发布节点，status_publisher.py 就和 __init__.py 放在一起。

再看 resource 下面，还有一个叫 robot_python_demo 的文件。咱们看一下它有多大。

```bash
ls -l resource/robot_python_demo
```

新建包里这个文件通常是零字节。先别删掉它。一个空文件也可以有用，因为它的文件名和安装位置就能提供信息。稍后讲 setup.py 的时候，咱们亲眼看看它会被装到哪里。

## 步骤 04　package.xml 里到底写了什么

```bash
cat package.xml
```

> **画面**　先框选 name 到 license，接着看 depend，最后移动到 export。XML 可以读成三个字母。尖括号不用逐个念。

我们先读一行。大家看，左边是 name，右边是带斜杠的 /name，中间夹着 robot_python_demo。前后这两个标签把一项信息圈出来了。读 XML 文件时，先看标签叫什么，再看中间填的值。

最外层的 package 上有个 format 等于 3。再往下有个 version，值是 0.0.0。这里有两个版本，大家千万别弄混。上面的 3 说的是这份描述文件采用哪一版格式。下面的 0.0.0 才是咱们自己这个软件包的版本。咱们用的 ROS 2 发行版叫 Humble，这是另外一回事。

再往下看。description 写这个包做什么。假设下节课用它发电量，可以写“定时发布机器人电量”。maintainer 写谁负责维护这个包，出了问题联系谁。license 写别人可以在什么许可条件下使用这份代码。这几行先读懂，今天不用改。

接下来我们找一找，创建功能包时写的 rclpy 在哪儿。

```bash
grep depend package.xml
```

看见 depend 中间的 rclpy 了吗？假设我把代码发给另一位同学，他的电脑上缺了这个库。光看我的包名，他怎么知道还需要准备什么？这就是把依赖写在 package.xml 里的用处。工具可以读取这份声明，分析依赖关系，配合 rosdep 检查和安装可解析的外部依赖。仅仅把库名写进文件，电脑不会自动把库下载好。

大家再看下面几行，开头多了一个 test。像 ament_flake8 这类工具是用来检查代码的。咱们把测试用的工具单独列出来，这样一眼就能看出它是在哪个环节用的。

> **停一下**　如果学生问 build_depend、exec_depend 在哪儿，说明它们是可用的标签，本次模板没有逐项写出。

假如只在构建时需要，可以用 build_depend。只在运行时需要，可以用 exec_depend。这里用的 depend 覆盖构建、构建导出和运行这几类依赖。起步阶段，大家只要能说清楚依赖谁、在哪个阶段需要它，就能读懂大部分内容。

```bash
grep build_type package.xml
```

最后看 export 里的 build_type。刚才命令里选的 ament_python 就在这儿。咱们回答一下前面的问题，rclpy 说的是要用哪个库，ament_python 说的是这个包按什么方式构建。两个值都找到了。

现在有了这份说明，知道包叫什么、依赖谁、怎么选构建方式。具体哪些 Python 文件要装，资源要放在哪儿，接着打开 setup.py。

## 步骤 05　setup.py 怎样安排文件和程序入口

```bash
cat setup.py
```

> **画面**　分三次选中代码。第一次从 import 看到 packages，第二次选 data_files，第三次选 entry_points。不要一次滚到底。

先看第一行，咱们从 setuptools 这个 Python 打包工具里请来了两个函数，一个叫 find_packages，一个叫 setup。下面把包名放进了变量 package_name。之后再看到 package_name，大家就把它代入成 robot_python_demo 来读。

往下看 setup 后面有一大对括号，里面一项一项地告诉打包工具怎么安装这个包。name 是名字，version 是版本。刚才在 package.xml 里也见过它们，为什么还要写一遍？

因为两边读文件的工具不同。ROS 的工具要读功能包描述，Python 打包工具也要知道自己正在安装哪个软件包。它们不会因为名字一样就自动同步。如果以后改版本或描述，记得对照两边。

再看 packages 这一行。find_packages 会找可以安装的 Python 包。大家回想刚才哪一层目录里有 __init__.py？对，里面那层。后面 exclude 里写了 test，表示把这个测试包名排除在外。

> **画面**　指向 data_files 的两组括号，先读每组右侧的来源，再读左侧的目标目录。

这里的 data_files 最容易看花眼。我们只做两次“从哪里到哪里”的练习。每组括号左边写安装到哪个目录，右边方括号里列出要拿过去的文件。

第一组，右边是 resource 目录下那个跟包同名的文件。左边的路径比较长，最后是 resource_index/packages。构建后，这个标记文件就会出现在 ament 的包索引目录里。ROS 2 在已加载的安装前缀下查找这个索引，就能定位这个包。

第二组更简单，右边是咱们刚读过的 package.xml，左边是 share 加上包名。也就是说，安装以后，包的描述文件还会有一份放在 share/robot_python_demo 里面。

这两件事先记下来，等构建完我带大家去核对。一个文件告诉工具这里有这个包，另一个文件让工具能读到这个包的详细信息。

往下看 install_requires，里面有 setuptools。这里是 Python 安装工具读的依赖。刚才的 rclpy 声明在 ROS 的 package.xml 里，两处使用的依赖管理方式不同。不要把所有 ROS 包名直接抄到 install_requires 里面。

zip_safe 说的是 Python 包能否从压缩包形式使用。extras_require 下面的 test 列出可选的测试依赖。咱们这节课保持默认，接下来看最下面这个空列表。

> **画面**　指向 console_scripts。以下代码只用来预告下一课，不粘贴到终端，也不写进文件。

```python
'status_publisher = robot_python_demo.status_publisher:main',
```

假设下一节课已经写好了发布电量的程序，入口就可以这么配。咱们从左往右读。等号左边的 status_publisher，是我们将来启动程序时用的名字。右边第一个 robot_python_demo 是 Python 包名，点后面的 status_publisher 对应 status_publisher.py 这个模块，冒号后面的 main 是进入程序以后要调用的函数。

如果把命令名改成 battery，文件名也必须改吗？不用。只要右边仍然指向正确的模块和函数，左边可以单独决定启动时使用的名字。

现在看回自己的文件。方括号里是空的，所以今天不会生成这个启动命令。大家不用提前填，模块和函数都还没有写。

## 步骤 06　setup.cfg 决定入口脚本装在哪里

```bash
cat setup.cfg
```

这个文件很短。上面一组是 develop，下面一组是 install。不同安装方式对应不同的配置项，大家看两行等号右边，是不是都写着同一条路径？

```ini
[develop]
script_dir=$base/lib/robot_python_demo
[install]
install_scripts=$base/lib/robot_python_demo
```

这里的 $base 表示安装前缀。我们把默认安装布局下的路径代进去，大家就看明白了。

```text
安装前缀     /home/ttt/robot_ws/install/robot_python_demo
脚本目录     /home/ttt/robot_ws/install/robot_python_demo/lib/robot_python_demo
```

如果下一节课注册了 status_publisher，安装工具就知道要把生成的启动脚本放到哪儿，ros2 run 也就能按包名去找它了。注意，今天入口列表是空的，脚本目录还没出现也很正常。

咱们现在做个小判断。想改启动命令叫什么，先看哪个文件？看 setup.py 里的 console_scripts。想检查启动脚本安装到了哪个目录呢？看 setup.cfg。以后忘了这两个文件的分工，就用这两个问题来区分。

## 步骤 07　创建 C++ 功能包

```bash
cd ~/robot_ws/src
```

```bash
ros2 pkg create --build-type ament_cmake robot_cpp_demo --dependencies rclcpp
```

```bash
ls
```

刚才我们先回到了工作空间的 src，大家注意这个动作。Python 包和 C++ 包是并排放的。对照第一次建包的命令，包名换了，构建类型换成 ament_cmake，客户端库换成 rclcpp。接下来看看哪些文件跟着变了。

## 步骤 08　分清两层 src

```bash
cd robot_cpp_demo
```

```bash
ls -R
```

现在有个 include，通常放头文件，比如声明一个类有哪些方法。包里面的 src 通常放实现这些方法的 C++ 源文件。

我给大家出个选择题。下一节要新建 monitor.cpp，是放在 robot_ws 下面的 src，还是放在 robot_cpp_demo 下面的 src？选后者。外层 src 放的是完整功能包，里层 src 放这个包自己的源代码。

## 步骤 09　C++ 包为什么也有 package.xml

```bash
cat package.xml
```

```bash
grep depend package.xml
```

```bash
grep build_type package.xml
```

大家自己找三处。第一处，buildtool_depend，里面是 ament_cmake，这是构建时需要的工具。第二处，depend，里面是 rclcpp，这是咱们写 C++ 节点要用的库。第三处，build_type，里面又出现了 ament_cmake，这里指定构建类型。

现在就能回答为什么两个包都有 package.xml 了。无论内部用 Python 还是 C++，ROS 的工具都得知道包叫什么、依赖谁、该怎么构建。有了统一格式，工具就可以一起处理它们。

## 步骤 10　CMakeLists.txt 从第一行读到最后一行

```bash
cat CMakeLists.txt
```

> **画面**　先指文件名。CMakeLists.txt 可读作“C Make Lists 点 T X T”。Linux 区分大小写，提醒大家注意大写 C、M 和 L。

刚才 Python 包里有 setup.py。现在 C++ 包里出现了 CMakeLists.txt。初学 C++ 的同学经常把 CMake、编译器和这个文件混在一起。我们拿下一节课要写的 monitor.cpp 来想一想。

要把源文件变成可以运行的程序，得先确定用哪些源文件，最后生成的程序叫什么，用到哪些库，还得决定把程序装到哪里。咱们把这些要求写进 CMakeLists.txt。CMake 读取它，为选定的构建工具生成规则。比如选用 Make 时，Make 按规则组织编译和链接，其中编译 C++ 代码的工作可以交给 g++。

今天先读自动生成的文件，看看它已经准备了哪些条件。

```bash
cmake --version
```

第一行 cmake_minimum_required 规定 CMake 至少要达到哪个版本。大家把屏幕上的版本号和文件里写的最低要求对照一下。这里说的是 CMake 工具的版本，跟 ROS 2 版本、功能包自己的版本都要区分开。

第二行 project 括号里面是 robot_cpp_demo。想确认有没有写对，就回到 package.xml 看 name。这两个地方应该一致。

再往下有一段 if 到 endif。大家先找中间那一行 add_compile_options。假如编译器是这里判断的 GNU 或 Clang，就启用这些警告选项。Wall 打开一组常见警告，Wextra 再多检查一些，Wpedantic 可以提醒我们某些写法偏离了语言标准。看到警告先读内容，是否构建成功要看最后的结果。

> **画面**　把 package.xml 中的 depend 和下面第二行放在一起对照。

```cmake
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
```

好，到了最容易问的一点。package.xml 里明明已经写了 rclcpp，为什么这里又找一次？

假设我把工程交给大家，package.xml 让你们和工具知道要准备 rclcpp。现在开始配置 C++ 工程了，CMake 还得在这台电脑的环境里找到它提供的配置，后面才能把需要的头文件和库接到具体程序上。这就是 find_package 做的事。

后面大写的 REQUIRED，表示这个依赖必须找到。万一终端报错说找不到 rclcpp，先回头看这个终端有没有加载 Humble，再检查依赖有没有安装。把 REQUIRED 删掉也不会让缺少的库凭空出现。

再看 if 括号里写着 BUILD_TESTING 的这一段。启用测试时会进入这里。模板会找 ament_lint_auto，按测试依赖组织代码检查。里面两行把特定检查标记为已找到，旁边注释说明了模板为什么跳过这些检查。咱们今天读到这里就行。

最后一行 ament_package，它会完成包的注册，安装 package.xml，并生成供其他 CMake 工程查找这个包的配置文件。通常把它放在最后，前面该声明的内容先准备好。

> **停顿提问**　让学生在屏幕上找一找，哪一行写着要编译 monitor.cpp？等几秒再往下讲。

找不到，对吧？因为今天根本还没有这个文件。等下节课有了 monitor.cpp，下面这三行才有具体的对象。

```cmake
add_executable(monitor src/monitor.cpp)
ament_target_dependencies(monitor rclcpp)
install(TARGETS monitor DESTINATION lib/${PROJECT_NAME})
```

> **仅预览**　这三行不加入今天的空包。以后使用时写在 ament_package() 之前，并先准备好对应源文件。

第一行，拿 src/monitor.cpp 生成一个叫 monitor 的可执行目标。第二行，让这个目标使用 rclcpp。第三行，把编译好的程序安装到这个包的 lib 目录下，PROJECT_NAME 就来自上面的 project。

对比一下 Python。Python 在 console_scripts 里把一个命令名连到函数，C++ 在这里把一个目标名连到源文件。最后两边都要把入口装到 ROS 2 能找到的位置。

## 步骤 11　合上文件，试着自己找答案

```bash
cd ~/robot_ws/src
```

```bash
ls robot_python_demo robot_cpp_demo
```

```bash
grep build_type robot_python_demo/package.xml robot_cpp_demo/package.xml
```

```bash
grep '<depend>' robot_python_demo/package.xml robot_cpp_demo/package.xml
```

咱们看四个值。哪两个回答“怎么构建”？ament_python 和 ament_cmake。哪两个回答“用哪个客户端库”？rclpy 和 rclcpp。

再问一个，Python 包为什么今天没有 CMakeLists.txt？因为这次我们选的是 ament_python，安装 Python 模块和注册脚本的工作交给了 setuptools。记住咱们这次选的构建类型，就能理解文件为什么长得不一样。

## 步骤 12　让 colcon 找到源码

```bash
cd ~/robot_ws
```

```bash
pwd
```

```bash
colcon list --base-paths src
```

现在一定要看路径，最后一层是 robot_ws。接下来从这里开始构建，生成的目录就会和 src 并排。

看这三列，左边是包名，中间是源码路径，右边是识别出来的构建类型。到这一步只能说明 colcon 找到了这两份源码。还记得开头展示的 install 路径吗？现在我们来生成它。

## 步骤 13　一次构建两个包

```bash
colcon build --packages-select robot_python_demo robot_cpp_demo
```

大家看 Starting 后面跟的是哪个包，Finished 后面又是哪个包。两边先后顺序可能和我的不同。最后请找到 Summary，确认写着 2 packages finished。

同一条命令为什么能处理两种语言？colcon 负责组织多个包的构建，根据识别到的类型使用相应的构建方式。咱们刚才读的 Python 安装配置和 CMake 配置，现在各自起作用了。

> **若失败**　暂停演示，先看第一个失败包的错误信息。不要在构建失败时继续演示安装查询。

## 步骤 14　亲眼核对 setup.py 里的两组路径

```bash
ls
```

```bash
ls build/robot_cpp_demo
```

```bash
ls install
```

```bash
ls log/latest_build
```

现在多出来三个目录。build 里面是构建过程用的文件，install 里面是安装结果，log 里面是这次操作的记录。以后要修改代码，回到 src 里改。直接修改 install 中的副本，下次构建可能就被覆盖了。

还记得那个零字节的文件吗？刚才咱们说要核对两个位置。下面按默认的分包安装布局来看。

```bash
ls -l install/robot_python_demo/share/ament_index/resource_index/packages/robot_python_demo
```

```bash
ls -l install/robot_python_demo/share/robot_python_demo/package.xml
```

第一条找到了包索引标记，第二条找到了描述文件。请大家把这两条路径跟 setup.py 的 data_files 对照一下。现在回头再读那两组括号，是不是知道每一组装了什么？

## 步骤 15　新终端为什么可能找不到包

> **终端 B**　保留 A。新开同一 Ubuntu 环境的终端 B，先只加载 Humble。不要提前加载自己的工作空间。

```bash
source /opt/ros/humble/setup.bash
```

```bash
ros2 pkg prefix robot_python_demo
```

> **按实际结果选一句**
> **查不到时**　大家看，刚才两个包都构建成功了，这个终端却找不到。我们先别重新构建，看看当前终端知道哪些安装路径。
> **查得到时**　大家看一下它返回的路径。有些同学的终端启动时就加载过工作空间，也可能找到其他位置的同名包。咱们先记下路径，待会儿对照。

```bash
printenv AMENT_PREFIX_PATH | tr ':' '\n'
```

这个变量里面可以有好几个安装前缀。我用 tr 把冒号换成换行，让每个路径占一行。大家先看有没有咱们自己的 robot_ws。

```bash
source ~/robot_ws/install/setup.bash
```

```bash
printenv AMENT_PREFIX_PATH | tr ':' '\n'
```

```bash
ros2 pkg prefix robot_python_demo
```

```bash
ros2 pkg prefix robot_cpp_demo
```

现在再看两次查询。我的两个路径都在 /home/ttt/robot_ws/install 下面。开头那个问题终于可以回答了。咱们在 src 里写代码，构建时把包安装到 install 里，当前终端加载环境以后，ROS 2 就能通过安装前缀下的索引定位这个包。所以 prefix 返回的是安装位置。

大家经常问，两个 setup.bash 文件同名，我到底在加载什么？

第一个在 /opt/ros/humble 下面，它提供课程使用的 ROS 2 基础环境。第二个在我们自己工作空间的 install 下面，是构建生成的环境脚本。这个工作空间叠加在已有环境上。大家以后看到 Underlay，想到下面那层基础环境。看到 Overlay，想到我们加上去的工作空间。

还有一个词叫 source。它让 Bash 在当前终端的 shell 里执行脚本，所以脚本设置的环境变量能留在这里。新开一个独立终端，并不一定继承刚才手动加载的内容。这就是为什么有时换个窗口就得再加载。

> **画面**　列出脚本名称即可，不必逐行朗读自动生成的脚本。

```bash
ls ~/robot_ws/install/*setup.bash
```

最后比较一下 local_setup.bash。它负责加载当前这一层。setup.bash 还会先加载构建时记录的上游环境，再加载当前这一层。所以上游环境已经正确加载时，也可以使用 local_setup.bash。咱们课堂上显式写出 Humble 和工作空间两步，大家看得清楚每一层来自哪里。

## 步骤 16　找到了包，能启动节点了吗

```bash
ros2 pkg list | grep robot
```

筛选结果里可能还有系统自带的包，因为只要名字里含 robot 就会显示。请找出我们自己的 robot_python_demo 和 robot_cpp_demo。

> **补充演示**　查询新建空包的可执行程序。已有节点的包可能列出程序名。

```bash
ros2 pkg executables robot_python_demo
```

```bash
ros2 pkg executables robot_cpp_demo
```

如果刚才建的是空包，大家会发现光标直接回来了。回到开头那两个问题，ROS 2 找得到包吗？找得到。里面已经有我们能启动的程序了吗？还没有。

你能从文件里找到证据吗？Python 这边的 console_scripts 还是空的，C++ 这边还没定义和安装可执行目标。现在就能解释这个结果了。

## 步骤 17　单独重建 C++ 包

> **切回终端 A**　让学生观察这一次 Starting 和 Summary 的变化。

```bash
cd ~/robot_ws
```

```bash
colcon build --packages-select robot_cpp_demo
```

这次我只选了 robot_cpp_demo。看到 1 package finished，表示本轮只完成了一个包。那 Python 包是不是被删掉了？咱们不用猜，回终端 B 再查一次。

## 结果验收与收尾

> **切回终端 B**　把最后两条安装路径与开场画面对照。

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

两个包都还在，四个目录也都能看到。今天最后请大家跟我做一遍文件定位。我说开发中遇到的问题，大家说应该打开哪个文件。

我要看这个包叫什么、依赖谁，打开 **package.xml**。

我要看 Python 模块怎么安装、启动命令对应哪个函数，打开 **setup.py**。

我知道 Python 启动命令叫什么了，想核对脚本安装到哪里，打开 **setup.cfg**。

我要看 C++ 程序用哪些源文件、链接哪些依赖、装到哪里，打开 **CMakeLists.txt**。

最后，包已经构建成功，我换了一个终端却找不到它，先核对当前终端加载了哪个 **setup.bash**。这个脚本通常由工具生成，我们使用它来加载环境。

下节课咱们就用今天建好的两个包。Python 端每秒发一次电量，C++ 端接收电量并判断是否需要告警。到那时，我们再查一次可执行程序，看看今天空着的地方多出了什么。

---

> **教师备课参考**　[ROS 2 Humble 功能包创建教程](https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries/Creating-Your-First-ROS2-Package.html) · [ament_cmake 使用说明](https://docs.ros.org/en/humble/How-To-Guides/Ament-CMake-Documentation.html) · [colcon 环境脚本与工作空间叠加](https://colcon.readthedocs.io/en/released/developer/environment.html)
