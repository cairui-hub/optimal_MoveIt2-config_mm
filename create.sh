#!/bin/bash

export USER_UID=$(id -u)
export USER_GID=$(id -g)

# build the image
docker build --build-arg USER_UID=$USER_UID --build-arg USER_GID=$USER_GID -t ros2-dev ./docker_env

# create docker network
docker network create ros-mongo-network || true

# create the mongodb container
docker run -d \
  --name mongodb \
  --network ros-mongo-network \
  -p 33829:27017 \
  -v ./my_ws/src/mm_mp_benchmark/databases/db:/data/db \
  mongo:3.2

# create the ros2 container
xhost +local:docker
docker run -it \
  --name ros2-dev \
  -e DISPLAY=$DISPLAY \
  -e QT_X11_NO_MITSHM=1 \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -v ./my_ws:/home/cairui/my_ws \
  ros2-dev
