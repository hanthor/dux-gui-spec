cmake_minimum_required(VERSION 3.21)
project(niri-qt-demo LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
find_package(Qt6 6.4 REQUIRED COMPONENTS Quick)
qt_standard_project_setup()
qt_add_executable(niri-qt-demo main.cpp)
qt_add_qml_module(niri-qt-demo
    URI NiriDemo
    VERSION 1.0
    QML_FILES Main.qml)
target_link_libraries(niri-qt-demo PRIVATE Qt6::Quick)
