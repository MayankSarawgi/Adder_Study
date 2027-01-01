# Predictions and attack rules (written 30 Dec 2026 before any stress result)
Locked numbers are not changed. Everything here is a stress test.
A1 Same effort: textbook adders were only gate-sized by a one-pass greedy program; jump/hybrid adders got a random search AND a gate clean-up. Give Sklansky, Kogge-Stone, Han-Carlson, Brent-Kung the same: merge pattern FROZEN, gate choices searched (8 starts, keep 4), same clean-up (gs4, 2M steps, best of 4), same 3.36 ns target. Prediction: much of the 18-23% disappears.
A2 Sizes only: Sklansky, same gates, better sizing.
Tie rule as locked: tie unless >=3% and 95% Welch range excludes 0.
A3 Other clocks 2.5, 3.0, 5.0 ns. Prediction: ranking on MOSFETs holds when tight; at 5 ns Brent-Kung style catches up.
A4 Density 25-31% and 58-64%. A5 Recipe: optimise at typical corner only (LibreLane default corners); and tool forbidden to touch the gates (no timing repair).
A6 16 and 64 bit. A7 corners, wire weight. A8 power by transistor-level simulation. A9 corner-case sums on finished netlists.
A1b (added 09:20 UTC after seeing: 2 of 3 equal-effort Sklansky searches match the jump adders, the third lays out 10% slower). Three more Sklansky searches, seeds 4, 5, 6, all reported whatever they give, so that 6 Sklansky searches stand against the 6 repeated jump searches. Test: difference of per-search averages, exact permutation test.
