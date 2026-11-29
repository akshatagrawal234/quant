cmake_minimum_required(VERSION 3.10)
project(QuantEngine)

set(CMAKE_CXX_STANDARD 20)

find_package(ZeroMQ REQUIRED)
# If missing, install with vcpkg install zeromq

add_executable(engine main.cpp)
target_link_libraries(engine libzmq)
