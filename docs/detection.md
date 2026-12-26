# How a drone is recognised by its sound

This page explains the idea with the teaching demo in [`demo/`](../demo). DDDS uses the same physics: a spectrogram and a neural network that tells a drone from the wind, a car and a generator. Its network and its training are not described here.

## What a propeller sounds like

Every blade pushes the air once per turn. A motor with 100 turns per second and a propeller with two blades gives 200 pushes per second, so the sound has a tone at 200 Hz and weaker ones at 400, 600, 800 Hz and so on. In a spectrum this is a row of lines at equal distances, a harmonic comb. Four motors never turn at exactly the same speed, the controller changes them all the time, so every line is a small bundle that moves.

The background has its own marks:

| Sound | In the spectrum |
|---|---|
| wind | no lines, strong below 200 Hz, comes in gusts |
| car | a wide hump around 1 kHz from the tyres, weak lines from the engine at 35 to 90 Hz |
| generator | many lines 25 or 50 Hz apart that do not move |

## The comb score

![Spectra of a drone and of a generator with the harmonics marked](assets/comb.png)

1. The sound is cut into pieces of 128 ms and turned into spectra ([`spectrum.py`](../demo/src/dronehear/spectrum.py)).
2. The running median over 41 bins is subtracted. Lines stay, the slope of the wind goes away.
3. For every possible blade frequency from 110 to 458 Hz the program takes the mean level on ten harmonics and subtracts the mean level in the gaps between them. The best result is the score.

The subtraction in step 3 matters. A generator with lines every 50 Hz has a line at 200, 400 and 600 Hz too, and a score that only adds the harmonics takes it for a drone. It also has lines in the gaps, and those pull the score down.

## The small network

One number is not enough, so every second of sound becomes 15 numbers: the comb score and how much it changes, the best frequency and how much it wanders, how strong the steady lines are, how much the loudness changes, and the levels of eight frequency bands. Loudness itself is left out, because a far drone is quiet. A network with one hidden layer of 24 units gives four probabilities: wind, car, generator, drone. It is written in numpy together with its gradients ([`classifier.py`](../demo/src/dronehear/classifier.py)), and a test compares the gradients with finite differences.

![ROC curves and detection against the noise](assets/detection.png)

A single window can be wrong, so the alarm goes on only after three positive windows among the last five.

## How far

![Part of windows with the drone found against distance](assets/distance.png)

The curve is for assumed levels: a drone with 75 dB at 1 m and a background of 45 dB. Sound loses 6 dB with every doubling of the distance. In a noisier place the curve moves to the left. It is a property of these assumptions and says nothing about the range of DDDS.

## What the demo does not show

All sounds are synthetic. The generator of the test sounds is the same program that made the training sounds, only with other random numbers, so these results are better than on real recordings. There are no echoes, no speech, no birds, no music. A garden trimmer, which has a comb in the same range, was kept out of the training on purpose, and the results for it are in the [README](../README.md#what-the-demo-measured).
