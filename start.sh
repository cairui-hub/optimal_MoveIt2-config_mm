#!/bin/bash

# allow Docker containers to access the X11 display
xhost +local:docker

# restart the mongodb container
docker restart mongodb

# restart the ros2 container
docker restart ros2-dev

# enter the ros2-dev container interactive interface
docker exec -it -e DISPLAY=$DISPLAY ros2-dev bash