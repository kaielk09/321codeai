# 321 Code C++ terminal UI

This is the new shared terminal-UI target for Windows CMD and Android Termux.
It uses C++20 and FTXUI. It is a terminal interface, not a native Android or
Windows desktop window.

## Build

Requirements: CMake 3.20+, a C++20 compiler, Git, and network access on the
first configure (CMake fetches FTXUI).

~~~sh
cmake -S cpp-ui -B cpp-ui/build -DCMAKE_BUILD_TYPE=Release
cmake --build cpp-ui/build --config Release
~~~

The first commit establishes the navigation shell and screen inventory. It does
not yet replace the Textual frontend or connect the AI/backend actions. Existing
Python functionality remains in place until each C++ screen has a working
backend connection and has been tested on both platforms.
