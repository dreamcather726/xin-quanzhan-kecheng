cmake_minimum_required(VERSION 3.8)
project(robot_description LANGUAGES NONE)

find_package(ament_cmake REQUIRED)

# 把四个资源目录安装到 share/robot_description 下。
install(
  DIRECTORY urdf launch rviz worlds
  DESTINATION share/${PROJECT_NAME}
  PATTERN "__pycache__" EXCLUDE
)

ament_package()
