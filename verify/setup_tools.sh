#!/bin/bash
# Installs the exact chip tools used in this study into one folder (default ~/adder_tools).
# Needs Linux (x86-64) with Nix (https://nixos.org/download) and about 15 GB of disk. Delete the folder to uninstall.
set -e
T=${ADDER_TOOLS:-$HOME/adder_tools}; mkdir -p "$T/pdk"; cd "$T"
export NIX_CONFIG="extra-experimental-features = nix-command flakes"
# pinned package set, so everyone gets the same OpenROAD, Yosys, Magic, Netgen and KLayout
N=https://releases.nixos.org/nixos/26.11/nixos-26.11.3765.6aa7b2cef3e5/nixexprs.tar.xz
echo "1/3 chip tools"
nix profile add --profile "$T/profile" -f $N openroad yosys magic-vlsi netgen-vlsi klayout verilator iverilog
echo "2/3 LibreLane 3.0.17"
nix build -o py314 --impure --expr "let p = import (fetchTarball \"$N\") {}; in p.python314.withPackages (ps: [ ps.tkinter ps.pip ])"
py314/bin/python -m venv --system-site-packages venv
venv/bin/pip install -q librelane==3.0.17 pandas
B(){ nix build -f $N --no-link --print-out-paths "$1"; }
echo "$(B stdenv.cc.cc.lib)/lib:$(B expat.out)/lib:$(B zlib.out)/lib" > ldpath
echo "3/3 SKY130 chip library (open_pdks 1.0.471)"
if [ ! -d pdk/share/pdk/sky130A ]; then
  curl -fsSL -o pdk.tar.bz2 https://conda.anaconda.org/litex-hub/noarch/open_pdks.sky130a-1.0.471_0_g97d0844-20240223_100318.tar.bz2
  tar -xjf pdk.tar.bz2 -C pdk; rm pdk.tar.bz2
fi
echo "Setup finished in $T"
