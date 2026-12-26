# The motion detector in Tampere

In June 2026 DDDS joined the team AeroRozum for the counter-UAS challenge of the Drone Innovation Hackathon 2 in Nokia Arena. DDDS brought the idea of listening. The camera detectors were the work of AeroRozum. This page describes one of them, because its film shows well how a small drone is found in a picture.

![The motion detector in Nokia Arena](assets/arena.webp)

## What can be read from the film

- **`shake compensated dx, dy`.** The camera moves a little. The program measures by how many pixels the whole picture moved between two frames and takes that away. What still moves is a thing and not the camera.
- **`motion ... px`.** The yellow box is drawn around a small group of pixels that changed, with its area.
- **`Filter rejected temporal, unconfirmed, direction`.** Three counters of candidates that were thrown away. The names say what the filters look at: whether the candidate stays for some time, whether later frames confirm it, and whether its direction makes sense. The film does not show more, so I do not write more.

## What is in the public repository

An earlier, simpler version is in the teammates' repository [Yegmina/UltrahackNOKIA-CounterUAS](https://github.com/Yegmina/UltrahackNOKIA-CounterUAS), function `detect_rgb_motion`:

1. the frame becomes grey and is blurred with a 7x7 filter,
2. the previous frame is subtracted, differences above 22 of 255 count as motion,
3. single pixels are removed,
4. groups smaller than 6 pixels or larger than 8 % of the picture are dropped, and so are long thin ones (sides more than 6 to 1),
5. the smaller the group, the higher its score.

The compensation of the shake and the three filters from the film are not in that version.

## Why not only a camera

In the film the drone is a dozen or so pixels wide, in a picture 640 pixels wide, and it flies behind the white frames and out again. A camera needs a free view and light. Sound goes around a corner, but it gets lost in noise. The joint system in Tampere had both.
