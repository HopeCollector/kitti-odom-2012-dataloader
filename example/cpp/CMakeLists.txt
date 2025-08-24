cmake_minimum_required(VERSION 3.15)
project(pcloader_example LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 1. 先找 Python（会提供 Python::Python 目标）
find_package(Python3 REQUIRED COMPONENTS Interpreter Development)

# 2. 再去找 pybind11 头文件
#    如果 kaist-dataloader 已安装到当前虚拟环境，这里能自动找到
find_package(pybind11 REQUIRED PATHS ${Python3_SITELIB}/pybind11)

# 3. 生成可执行文件
add_executable(embed_loader main.cc)

# 4. 链接
target_link_libraries(embed_loader PRIVATE pybind11::embed Python3::Python)