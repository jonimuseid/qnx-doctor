cmake_minimum_required(VERSION 3.20)
project(cmake-qnx C)

# QNX 8.0 CMake project (test fixture): targets QNX via the SDP
# environment and the QNX CMake toolchain file.
set(CMAKE_SYSTEM_NAME QNX)
set(CMAKE_SYSTEM_PROCESSOR aarch64le)
set(CMAKE_C_COMPILER $ENV{QNX_HOST}/usr/bin/qcc)
set(CMAKE_C_COMPILER_TARGET gcc_ntoaarch64le)

add_executable(sensor src/main.c)
target_include_directories(sensor PRIVATE $ENV{QNX_TARGET}/usr/include)
target_compile_definitions(sensor PRIVATE _QNX_SOURCE)
