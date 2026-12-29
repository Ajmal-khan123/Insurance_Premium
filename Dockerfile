# use python 3.11 as a basic image

from python:3.11-slim


# set work directory

WORKDIR /the/workdir/app


# copy requirement and dependency
COPY requirements.txt

run 