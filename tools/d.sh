#!/bin/sh
# d.sh ASM START END : listing slice (string comparison)
awk -v a="x$2" -v b="x$3" '("x" $1)>=a && ("x" $1)<=b' /z/Claude/GT2-NET/analysis/$1.asm | cut -c1-8,18- | sed 's/  */ /g'
