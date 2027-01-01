# documented recipe: small slow start, then tighten. new seeds. args: name spine seed
XB=1 XALL=1 SPINE=$2 ./opt/pfx2 sa lf2 4.2 60 $3 new/$1.start.v $1 > /tmp/log/$1.s1 2>&1
SPINE=$2,31 ./opt/gs4 new/$1.start.v 3.80 100 $(($3+10)) new/$1.mid.v $1 6 std > /tmp/log/$1.s2 2>&1
SPINE=$2,31 ./opt/gs4 new/$1.mid.v 3.36 330 $(($3+20)) new/$1.v $1 4 std > /tmp/log/$1.s3 2>&1
