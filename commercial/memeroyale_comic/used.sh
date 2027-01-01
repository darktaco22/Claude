#!/bin/bash
# MB used against the 14 000 MB limit of all commands together: processes + /dev/shm
echo $(( $(ps -eo rss= | awk '{s+=$1} END{print int(s/1024)}') + $(df -m /dev/shm | awk 'NR==2{print $3}') ))
