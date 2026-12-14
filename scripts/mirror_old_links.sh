#!/bin/sh
# Keeps the OLD subscribe links alive. Phones that subscribed before the move still read
#   sultan-gaming.github.io/{isl,laliga,epl,ucl}-calendar/<x>.ics and teams/*.ics
# so after every rebuild, copy the fresh feeds into those repos (cloned next to this one) and push.
# Usage (from football-calendars/):  sh scripts/mirror_old_links.sh
set -e
for pair in isl:isl-calendar laliga:laliga-calendar epl:epl-calendar ucl:ucl-calendar; do
  sub=${pair%%:*}; repo=${pair#*:}
  [ -d "../$repo/.git" ] || git clone -q --depth 1 "https://github.com/sultan-gaming/$repo.git" "../$repo"
  cp "$sub/$sub.ics" "../$repo/$sub.ics"
  mkdir -p "../$repo/teams" && cp "$sub"/teams/*.ics "../$repo/teams/"
  ( cd "../$repo" && git add -A && { git diff --cached --quiet || { git -c user.name=sultan-gaming -c user.email=sultan-gaming@users.noreply.github.com commit -qm "Mirror feeds from football-calendars/$sub" && git pull -q --rebase && git push -q; }; } )
done
echo "old links mirrored"
