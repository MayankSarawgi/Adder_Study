#!/bin/bash
cat $1 | xargs -P${2:-3} -L1 bash -c './go2.sh $0 $1 $2 $3 "${4/_/ }" $5 $6; echo done $0 >> q.done'
