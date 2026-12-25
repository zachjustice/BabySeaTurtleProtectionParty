#!/bin/sh
# Every still, for the names given: all.sh <out> [names]
cd "$(dirname "$0")"; out=$1; shift
for n in ${@:-god mecha turrets demons weapons}; do case $n in
  god) j="hero:1200:1200 front:800:640 side:800:640 back:800:640 game:1600:960";; mecha) j="hero:1200:1300 front:640:760 side:640:760 back:640:760 game:1600:960";;
  demons) j="hero:1200:800 front:1200:480 side:1200:480 back:1200:480 levels:1200:640 game:1600:960";;
  *) j="hero:1200:800 front:1200:480 side:1200:480 back:1200:480 game:1600:960";; esac
  node shoot.mjs $out $(for q in $j; do echo $n:$q; done) & done; wait
