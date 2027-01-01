set -ex
export PATH=$HOME/.nix-profile/bin:$PATH
N=https://releases.nixos.org/nixos/26.11/nixos-26.11.3765.6aa7b2cef3e5/nixexprs.tar.xz
( mkdir -p /home/user/pdk_dl/x; cd /home/user/pdk_dl; curl -s -o s.tar.bz2 https://conda.anaconda.org/litex-hub/noarch/open_pdks.sky130a-1.0.471_0_g97d0844-20240223_100318.tar.bz2; tar -xjf s.tar.bz2 -C x; echo PDK_OK ) &
B(){ nix build -f $N --no-link --print-out-paths "$@"; }
nix profile add -f $N openroad yosys magic-vlsi netgen-vlsi klayout verilator
nix build -o py314 --impure --expr "let p = import (fetchTarball \"$N\") {}; in p.python314.withPackages (ps: [ ps.tkinter ps.pip ])"
py314/bin/python -m venv --system-site-packages ll314
ll314/bin/pip install -q librelane==3.0.17 pandas gdstk
echo "$(B stdenv.cc.cc.lib)/lib:$(B expat.out)/lib:$(B zlib.out)/lib" > /home/user/.ll_ldpath2
wait; echo ALL_OK
