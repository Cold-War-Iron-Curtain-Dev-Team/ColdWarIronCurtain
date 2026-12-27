#!/bin/bash
# Isolated HOI4 sandbox for the economy runtime fixtures. Never starts or stops Steam.
#   sandbox.sh sway                      start headless Sway (Xwayland on :1) in the foreground
#   sandbox.sh run NAME OVERLAY ARGS...  launch one isolated game in $B/NAME (foreground)
#   sandbox.sh go NAME OVERLAY ARGS...   run until the overlay logs TRR;done, keep NAME.game.log/NAME.error.log
#   sandbox.sh reload NAME OVERLAY       continue NAME's latest TEST_FAIL checkpoint as NAME_r until TRR;done
#   sandbox.sh fixtures [CASE...]        build, run fresh and reload, and check fixtures (arms, terms, licences, joint, industry, gifts, inputs, automation, reserves, disabled too; default: default sea commitments succession)
#   sandbox.sh natural                   build and run --natural at 1949 and 1980, then check goods and accounts
#   sandbox.sh calibration [YEARS] [REPS] run --calibration YEARS (3) REPS times (3) at each bookmark as calSTART_N, check accounts
# STEAM=1 binds the running Steam client read-only so owned DLC load (check "Active DLC" in the log); without it no DLC runs.
# B (default ~/b20) holds every profile, overlay and log; delete it when done. XDISP (default :1) is the nested display.
set -e
B=${B:-$HOME/b20}; XDISP=${XDISP:-:1}
T=$(cd "$(dirname "$0")" && pwd)
G="$HOME/.local/share/Steam/steamapps/common/Hearts of Iron IV"
REAL="$HOME/.local/share/Paradox Interactive/Hearts of Iron IV"
mkdir -p "$B"

sway_() {
  mkdir -p "$B/sway-rt"; chmod 700 "$B/sway-rt"
  printf 'output HEADLESS-1 resolution 1280x720\nxwayland enable\n' > "$B/sway.conf"
  exec env -u WAYLAND_DISPLAY -u SWAYSOCK -u DISPLAY XDG_RUNTIME_DIR="$B/sway-rt" WLR_BACKENDS=headless WLR_RENDERER=gles2 \
    WLR_RENDER_DRM_DEVICE=/dev/dri/renderD129 WLR_LIBINPUT_NO_DEVICES=1 sway -c "$B/sway.conf" -d > "$B/sway.log" 2>&1
}

run_() {
  N=$1; O=$(realpath "$2"); shift 2
  [ -S "/tmp/.X11-unix/X${XDISP#:}" ] || { echo "no X socket for $XDISP; start: sandbox.sh sway" >&2; exit 1; }
  R=$B/$N; mkdir -p "$R"/{profile/mod,home,rt,cache,tmp}; chmod 700 "$R/rt"
  if [ ! -e "$R/profile/settings.txt" ]; then
    sed -E 's/size=\{ x=[0-9]+ y=[0-9]+ \}/size={ x=1280 y=720 }/;s/gui_scale=[0-9.]+/gui_scale=1.0/;s/fullScreen=\w+/fullScreen=no/;s/vsync=\w+/vsync=no/;s/multi_sampling=[0-9]+/multi_sampling=0/;s/shadows=\w+/shadows=no/;s/save_as_binary=\w+/save_as_binary=yes/' "$REAL/settings.txt" > "$R/profile/settings.txt"
    [ -e "$REAL/pdx_settings.txt" ] && sed -E "s/[0-9]+x[0-9]+/1280x720/" "$REAL/pdx_settings.txt" > "$R/profile/pdx_settings.txt"
    cp "$REAL/mod/Cold_War_Iron_Curtain.mod" "$R/profile/mod/"
    { cat "$O/descriptor.mod"; echo "path=\"$O\""; } > "$R/profile/mod/trr.mod"
    echo '{"enabled_mods":["mod/Cold_War_Iron_Curtain.mod","mod/trr.mod"],"disabled_dlcs":[]}' > "$R/profile/dlc_load.json"
  fi
  STEAM_BIND=(); [ -z "${STEAM:-}" ] || { mkdir -p "$R/home/.steam"; STEAM_BIND=(--ro-bind "$HOME/.steam" "$R/home/.steam" --bind /dev/shm /dev/shm); }
  DEV=(); for d in /dev/dri/renderD128 /dev/nvidia0 /dev/nvidiactl /dev/nvidia-modeset /dev/nvidia-uvm /dev/nvidia-uvm-tools; do DEV+=(--dev-bind $d $d); done
  exec env -i HOME="$R/home" XDG_RUNTIME_DIR="$R/rt" XDG_CACHE_HOME="$R/cache" DISPLAY=$XDISP SDL_AUDIODRIVER=dummy LD_LIBRARY_PATH="$G" PATH=/usr/bin:/bin LANG=C.UTF-8 __GL_SYNC_TO_VBLANK=0 __GLX_VENDOR_LIBRARY_NAME=nvidia \
    bwrap --ro-bind / / --dev /dev --proc /proc --bind "$R" "$R" --bind "$R/tmp" /tmp --ro-bind /tmp/.X11-unix /tmp/.X11-unix "${DEV[@]}" "${STEAM_BIND[@]}" --bind "$R/profile" "$REAL" --chdir "$G" --die-with-parent -- "$G/hoi4" "$@"
}

go_() {
  N=$1; O=$2; shift 2
  L=$B/$N/profile/logs; rm -f "$L/game.log"
  "$0" run "$N" "$O" "$@" > "$B/$N.out" 2>&1 &
  P=$!; t0=$(date +%s)
  while kill -0 $P 2>/dev/null; do
    grep -q "TRR;done" "$L/game.log" 2>/dev/null && { sleep 3; break; }
    sleep 5
  done
  kill $P 2>/dev/null || true; wait $P 2>/dev/null || true
  cp "$L/game.log" "$B/$N.game.log" 2>/dev/null || true; cp "$L/error.log" "$B/$N.error.log" 2>/dev/null || true
  D=$(grep -c 'TRR;done' "$B/$N.game.log" 2>/dev/null || true)
  echo "$N: $(( $(date +%s) - t0 ))s, done=${D:-0}"
  [ "${D:-0}" -ge 1 ]
}

reload_() {
  F=$1; O=$2; N=${F}_r; S="$B/$F/profile/save games"
  SAVE=$(ls -t "$S" | grep TEST_FAIL | head -1)
  [ -n "$SAVE" ] || { echo "no checkpoint in $S" >&2; exit 1; }
  R=$B/$N; mkdir -p "$R/profile/save games"; rm -f "$R/profile/save games/"*; cp "$S/$SAVE" "$R/profile/save games/"
  printf '{\n\t"title":\t"x",\n\t"desc":\t"",\n\t"date":\t"x\\n",\n\t"filename":\t"%s",\n\t"is_remote":\tfalse\n}\n' "$SAVE" > "$R/profile/continue_game.json"
  go_ "$N" "$O" -hands_off -continuelastsave -start_speed=5
}

fixtures_() {
  [ $# -gt 0 ] || set -- default sea commitments succession
  rc=0
  for c in "$@"; do
    flag=--$c; mode=$c; [ "$c" = default ] && { flag=; mode=enabled; }
    rm -rf "$B/ov_$c" "$B/$c" "$B/${c}_r"
    python3 "$T/trade_runtime.py" build "$B/ov_$c" $flag > /dev/null
    if [ "$c" = inputs ]; then   # read from plaintext saves, no reload
      if go_ "$c" "$B/ov_$c" -hands_off -start_tag=USA -start_speed=5 -force_text_save; then
        python3 "$T/trade_runtime.py" check --mode inputs "$B/$c.game.log" "$B/$c/profile/save games" | tail -1 || rc=1
      else rc=1; fi
      continue
    fi
    if go_ "$c" "$B/ov_$c" -hands_off -start_tag=USA -start_speed=5 && reload_ "$c" "$B/ov_$c"; then
      python3 "$T/trade_runtime.py" check --mode "$mode" "$B/$c.game.log" "$B/${c}_r.game.log" | tail -1 || rc=1
    else rc=1; fi
  done
  return $rc
}

natural_() {
  for s in 1949 1980; do
    rm -rf "$B/ov_nat$s" "$B/nat$s"
    python3 "$T/trade_runtime.py" build "$B/ov_nat$s" --natural --start $s > /dev/null
    go_ "nat$s" "$B/ov_nat$s" -hands_off -start_tag=USA -start_speed=5
    python3 "$T/trade_settlement.py" check "$B/nat$s.game.log" | tail -1
  done
  python3 "$T/trade_runtime.py" check --mode goods "$B/nat1949.game.log" "$B/nat1980.game.log"
}

calibration_() {
  local years=${1:-3} reps=${2:-3} starts=${3:-"1949 1980"} s i
  for s in $starts; do
    rm -rf "$B/ov_cal$s"
    python3 "$T/trade_runtime.py" build "$B/ov_cal$s" --calibration "$years" --start $s > /dev/null
    for i in $(seq 1 "$reps"); do
      rm -rf "$B/cal${s}_$i"
      go_ "cal${s}_$i" "$B/ov_cal$s" -hands_off -start_tag=USA -start_speed=5 || true
      python3 "$T/trade_settlement.py" check "$B/cal${s}_$i.game.log" | tail -1
    done
  done
}

cmd=$1; shift || true
case $cmd in
  sway) sway_ ;; run) run_ "$@" ;; go) go_ "$@" ;; reload) reload_ "$@" ;;
  fixtures) fixtures_ "$@" ;; natural) natural_ ;; calibration) calibration_ "$@" ;;
  *) sed -n '2,12p' "$0"; exit 2 ;;
esac
