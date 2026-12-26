# How the direction and the position are found

Teaching demo, not the code of DDDS. The program is [`locate.py`](../demo/src/dronehear/locate.py).

## Two microphones: a direction

Sound travels 343 m in a second. If two microphones stand 0.5 m apart and the drone is on the left, the left one hears everything up to 1.46 ms earlier. From the delay `t` and the distance `d` between the microphones comes the angle: `sin(angle) = 343 * t / d`.

The delay is found by shifting one signal against the other until they agree best. The version used here is called GCC-PHAT: before the comparison every frequency gets the same weight and only its phase counts. That makes the peak narrow. Without it, a sound made of a few strong tones agrees with itself at many shifts.

Two microphones have a limit that no program removes: a drone in front and a drone behind give the same delay. There is a test for exactly this.

## Four microphones: a position

Four microphones make six pairs, and every pair gives one delay. All points with the same delay lie on a curve, a hyperbola. The answer is the point closest to all six curves. The program sums absolute differences instead of squares, so one wrong delay is outvoted by the other five.

![Error of position and direction against distance](assets/place.png)

The size of the square decides. With 1 m between the microphones the direction is good, but the distance is almost a guess: far away, the curves run nearly parallel. With 20 m the median error is 0.6 m at 60 m, as long as the drone hangs still. Between 80 and 120 m the drone sinks into the noise and every size of the square loses it.

## When the drone flies

A flying drone comes closer to one microphone and goes away from another, so each hears a slightly different tone (the Doppler effect), and the delay changes while it is being measured. For microphones 20 m apart it changes by several milliseconds in a second. The shifted signals no longer agree, and the error grows from centimetres to tens of metres.

What works in the simulation: several small squares far from each other. Every one finds only its direction, from a quarter of a second of sound, and the directions are crossed. In six flights the median error was 3.1 m, against 91 m for one 20 m square. A part of the 3.1 m is the time that the sound needs to arrive: from 100 m it is 0.3 s, and the drone has flown almost 4 m by then.

![A drone flies past three listening places](assets/flight.webp)

DDDS showed the direction live. The position from several nodes is planned.

## Clocks

Microphones on one sound card share one clock. Separate nodes do not. In the simulation, with a 20 m square and a drone 60 m away, a clock error of 1 ms already gives an error of 15 m ([`results.json`](../demo/results.json), section `clocks`). Crossing directions is easier here too: the clocks inside one node agree, and between the nodes a few milliseconds do not matter.
