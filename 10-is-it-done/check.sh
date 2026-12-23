#!/bin/sh
# The end-of-build checker: from each site, can this box reach everything it needs, by name, on the right port?
# usage: sh check.sh   (runs inside each app container via docker exec)
for site in orders-a orders-b; do
  for dep in db:5432 cache:6379 directory:389 payapi:8443; do
    h=${dep%%:*}; p=${dep##*:}
    r=$(docker exec $site python -c "
import socket
try: socket.create_connection(('$h',$p),timeout=2).close(); print('PASS')
except socket.gaierror: print('FAIL name does not resolve')
except OSError: print('FAIL port closed')")
    echo "$site  $h:$p  $r"
  done
done
