FROM ros:humble

# 安装基本工具和 RViz2
RUN apt update && apt install -y \
    build-essential \
    python3-colcon-common-extensions \
    python3-pip \
    python3-vcstool \
    git curl wget lsb-release gnupg2 \
    libeigen3-dev libyaml-cpp-dev libassimp-dev \
    libgl1-mesa-dev libglu1-mesa-dev \
    libqt5core5a libqt5gui5 libqt5widgets5 \
    qtbase5-dev \
    ros-humble-rviz2 \
    sudo \
    && rm -rf /var/lib/apt/lists/*

# 创建用户 cairui
ARG USER_UID
ARG USER_GID
RUN groupadd -g $USER_GID cairui && useradd -ms /bin/bash -u $USER_UID -g cairui cairui

# 给 cairui 用户添加 sudo 权限
RUN usermod -aG sudo cairui

# 设置用户密码
RUN echo "cairui:950905" | chpasswd

# 切换到 cairui 用户
USER cairui
WORKDIR /home/cairui

# 设置 ROS 环境变量
RUN echo "source /opt/ros/humble/setup.bash" >> /home/cairui/.bashrc
