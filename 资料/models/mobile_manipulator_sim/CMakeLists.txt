cmake_minimum_required(VERSION 3.8)
project(mobile_manipulator_sim LANGUAGES NONE)

find_package(ament_cmake REQUIRED)
install(DIRECTORY config launch urdf DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/home_arm.py DESTINATION lib/${PROJECT_NAME})
install(PROGRAMS scripts/teleop.py DESTINATION lib/${PROJECT_NAME} RENAME teleop)
ament_package()
