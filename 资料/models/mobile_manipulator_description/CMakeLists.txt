cmake_minimum_required(VERSION 3.12)
project(mobile_manipulator_description LANGUAGES NONE)

find_package(ament_cmake REQUIRED)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
find_package(xacro REQUIRED)

set(robot_urdf "${CMAKE_CURRENT_BINARY_DIR}/mobile_manipulator.urdf")
add_custom_command(
  OUTPUT "${robot_urdf}"
  COMMAND xacro -o "${robot_urdf}" urdf/mobile_manipulator.urdf.xacro
  DEPENDS urdf/mobile_manipulator.urdf.xacro urdf/sensors.xacro
  WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
  VERBATIM
)
add_custom_target(generate_robot_urdf ALL DEPENDS "${robot_urdf}")

set(arm_visual_links
  arm_base_link
  arm_turret_link
  arm_upper_arm_link
  arm_forearm_link
  arm_wrist_link
  gripper_base_link
  gripper_upper_gear_link
  gripper_lower_gear_link
  gripper_upper_finger_link
  gripper_lower_finger_link
  gripper_upper_coupler_link
  gripper_lower_coupler_link
)
set(arm_visual_dir "${CMAKE_CURRENT_BINARY_DIR}/arm_link_visuals")
foreach(link IN LISTS arm_visual_links)
  list(APPEND arm_visuals "${arm_visual_dir}/${link}.dae")
endforeach()
file(GLOB arm_cad_visuals CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/meshes/arm/*.dae")
add_custom_command(
  OUTPUT ${arm_visuals}
  COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/scripts/bake_arm_visuals.py"
    "${robot_urdf}" "${CMAKE_CURRENT_SOURCE_DIR}/meshes/arm" "${arm_visual_dir}" ${arm_visual_links}
  DEPENDS generate_robot_urdf "${robot_urdf}" scripts/bake_arm_visuals.py ${arm_cad_visuals}
  VERBATIM
)
add_custom_target(generate_arm_visuals ALL DEPENDS ${arm_visuals})

install(DIRECTORY config launch meshes urdf worlds DESTINATION share/${PROJECT_NAME})
install(FILES ${arm_visuals} DESTINATION share/${PROJECT_NAME}/meshes/arm_link_visuals)
install(FILES "${robot_urdf}" DESTINATION share/${PROJECT_NAME}/urdf)

ament_package()
