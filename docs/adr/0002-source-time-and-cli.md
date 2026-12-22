# 0002 · Source time and the development v1 revision

Accepted · 2026-12-22

## Source time

A camera may have a negative or nonzero origin, decode preroll and a variable
frame rate. Define frame 0 and tick 0 together at the first visible instant
of the selected video after container edits. Apply edit lists once. Record
the mapping to original timestamps and stream identity. Apply the same
origin to audio so that lead and lag remain measurable. A leading gap before
video is outside the nonnegative video selection.

A frame range selects whole displayed frames. A tick range selects the exact
intersection with each display interval. At 25 fps, [20, 100) ms yields
20, 40 and 20 ms of three successive pictures. A cut at 100 ms can reuse the
third picture on both sides without sharing any presentation time. Never
interpolate a new picture merely to make a cut. Delay output quantization
until the output timeline is known and report the delivered interval.

Echo the supplied rational base. Reduce both endpoints in seconds for
comparisons and future time-based cache keys. For instance, 30 ticks at
1000/30000 and 1000 ticks at 1/1000 both end at one second from zero.
A frame range needs the actual presentation map before comparison to time.
Validation can compute fractions and intersections without reading media.
Decoding, edit-list mapping, audio sync and tail duration still need media tests.

## Compatibility

This explicit pre-release revision keeps shot contract 1. Restrict static
yaw and roll to [-180, 180) and represent deliberate turns in a future
unwrapped track. Keep ShotResult a validation receipt. A future prepared
artifact must separately identify its asset, camera, time map and output.

The independent error envelope replaces contractVersion on errors with
errorVersion and origin, including usage failures. Update pinned consumers
together. Keep diagnostics outside the shot contract. After release, assign
a new version to incompatible changes in the affected protocol.
