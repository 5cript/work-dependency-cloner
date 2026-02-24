cmake_minimum_required(VERSION 3.21)

project(work-dependency-cloner
    VERSION 0.1.0
    DESCRIPTION "A Python based tool to clone work dependencies."
    HOMEPAGE_URL "https://github.com/5cript/work-dependency-cloner"
)

include(cmake/python.cmake)

setup_virtual_python_environment(
    CREATE_VIRTUAL_ENVIRONMENT
    VENV_PATH "${CMAKE_BINARY_DIR}/cloner_venv"
    REQUIREMENTS_FILE "${CMAKE_CURRENT_LIST_DIR}/requirements.txt"
    PYTHON_VERSION "3.10"
)

set(WORK_DEPENDENCIES_JSON_PATH "${CMAKE_CURRENT_LIST_DIR}/../../work_dependencies.json")
set(DEPENDENCIES_TARGET_PATH "${CMAKE_CURRENT_LIST_DIR}/../../dependencies")
cmake_path(NORMAL_PATH WORK_DEPENDENCIES_JSON_PATH)
cmake_path(NORMAL_PATH DEPENDENCIES_TARGET_PATH)

add_custom_command(
    OUTPUT "${CMAKE_BINARY_DIR}/cloned_dependencies.stamp"
    COMMAND "${PYTHON_EXECUTABLE}" "${CMAKE_CURRENT_LIST_DIR}/dependency-cloner.py"
            --config "${WORK_DEPENDENCIES_JSON_PATH}"
            --target "${DEPENDENCIES_TARGET_PATH}"
    COMMAND ${CMAKE_COMMAND} -E touch "${CMAKE_BINARY_DIR}/cloned_dependencies.stamp"
    DEPENDS "${CMAKE_CURRENT_LIST_DIR}/dependency-cloner.py"
            "${WORK_DEPENDENCIES_JSON_PATH}"
            "${PYTHON_EXECUTABLE}"
)

add_custom_target(
    clone_dependencies ALL
    DEPENDS "${CMAKE_BINARY_DIR}/cloned_dependencies.stamp"
)