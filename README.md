**English** | [Polski](README.pl.md)

![DDDS: the radar screen in Rzeszow turns magenta when a phone plays a drone, next to it the live spectrogram of the teaching demo](docs/assets/banner.webp)

[![CI](https://github.com/hapole0n/ddds/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/ddds/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/demo-Python_3.11+-000080)
![Licence](https://img.shields.io/badge/licence-texts_reserved,_demo_MIT-808080)

# DDDS, Distributed Drone Detection System

DDDS finds small, low flying drones, first of all by their sound. It listens with 4 to 8 microphones, says whether it hears a drone, and shows the direction on a radar. In 2026 it took 2nd place of 16 at Detect and Defend in Rzeszów and, together with the team AeroRozum, 2nd place of 18 in the counter-UAS challenge in Tampere.

**The code is not public: this is my own development and I keep it for the product.** This page shows what the system does. The folder [`demo/`](demo) has a separate, small teaching program about the same physics, written for this page.

![Second place in Rzeszow and the award in Tampere](docs/assets/stages.webp)

<sub>Photos: European Defense Tech Hub (Rzeszów), Ultrahack (Tampere).</sub>

## What worked live

At the demonstrations DDDS ran on one laptop with 4 to 8 external microphones connected at once.

- **Recognising a drone by its sound.** A neural network on the sound tells a drone from the wind, a car and a generator.
- **The direction to the drone,** from the differences between the times at which the sound reaches the microphones.
- **The radar and the map on the screen.** In the film at the top a phone plays a drone, and the radar turns from blue to magenta.

![Krakow: the live spectrogram of the sound, and the map of DDDS with a simulation](docs/assets/krakow.webp)

<sub>Kraków, March 2026. Left: live spectrogram, the last five seconds of sound, with the loudness on the right. Right: the map running a **simulation** of nodes and drones. Texts on that screen are blurred.</sub>

## What is only planned

None of this is built yet:

- planned: cheap nodes that do the calculation themselves,
- planned: a mesh network between them that works without the internet,
- planned: a radio scanner next to the microphones,
- planned: the position of the drone from several nodes,
- planned: a ranking by the value of the protected place, the time left and the confidence of the detection,
- planned: alerts to an operator.

![Scheme: the part that worked live and the planned part](docs/assets/scheme.svg)

The next film is a drawing of the plan. The area, the range of 1.5 km and all numbers in it are invented.

![Planned network of nodes in an invented area, with a ranking for the operator](docs/assets/network.webp)

## The events of 2026

| When | Event | What we showed | Result |
|---|---|---|---|
| 6-8 March | Detect and Defend, Rzeszów | sound, direction, radar | **2nd of 16** |
| 26-28 March | EUDIS Defence Hackathon, Kraków | live spectrogram, map with a simulation | no prize |
| 9-11 June | Drone Innovation Hackathon 2, Tampere | joint system with AeroRozum: sound and cameras | **2nd of 18** |
| 19-21 June | European Defense Tech Hackathon, Warsaw | with AeroRozum, 3D design by Kateryna Zinchuk | took part |

In Tampere the joint system found the drones in all runs of levels 1 and 2 and in 3 of 4 runs of level 3. The camera detectors were the work of AeroRozum. In the film below their motion detector follows a small drone in Nokia Arena, and the window on the right enlarges it.

![The motion detector of AeroRozum follows a small drone in Nokia Arena](docs/assets/arena.webp)

![Four detectors in Nokia Arena, and the three of DDDS](docs/assets/tampere.webp)

In June 2026 the detectors were also tried on a range near Warsaw with controlled explosions.

![Range test near Warsaw with a colour and a thermal camera, and a photo from the hackathon](docs/assets/range_test.webp)

More photos, day by day: [docs/timeline.md](docs/timeline.md). A page about the motion detector: [docs/motion-detector.md](docs/motion-detector.md).

## The teaching demo: a program that hears a drone

`demo/` is a Python package that needs only numpy. It makes synthetic sounds (a drone, wind, a car, a generator), recognises the drone and finds where it is. **It is not the code of DDDS, and its numbers say nothing about DDDS.**

![Demo: a synthetic drone flies past three listening places, the alarm goes on and the directions cross](docs/assets/flight.webp)

### What the demo measured

3000 windows of one second, half of them with a drone at -20 to 15 dB against the background. None was used in the training (4000 other windows).

| | Small network | Comb score alone |
|---|---|---|
| area under the ROC curve | **0.944** | 0.784 |
| drones found at 1 % false alarms | **73 %** | 5 % |
| the same, drone louder than -5 dB | 97 to 100 % | 0 to 23 % |

![ROC curves and detection against the noise](docs/assets/detection.png)

- In 21 minutes of wind, traffic and generators 6 single windows were wrong, and the alarm (three windows of five) stayed off.
- Direction from two microphones 0.5 m apart: median error 1.2 to 1.6 degrees up to 60 degrees to the side, at 0 dB. At 75 degrees it is 4.4.
- Position from four microphones in a 20 m square, drone hanging still 60 m away: median error 0.6 m. A 1 m square gives 49 m, but its direction is good to 0.4 degrees.
- **It takes a garden trimmer for a drone in 99.5 % of windows.** The trimmer was not in the training, and it has the same kind of comb.

All numbers are in [`demo/results.json`](demo/results.json). `dronehear evaluate` makes them again in 4 to 8 minutes.

### One part in depth: why several small groups of microphones

![Error of position and direction for squares of three sizes](docs/assets/place.png)

The size of the square decides how well four microphones measure the distance, so one wide square looks like the best idea. It works only while the drone hangs still. A flying drone comes closer to one microphone and goes away from another. The delay between them changes while it is being measured, and the correlation falls apart. In six simulated flights a 20 m square had a median error of 91 m.

Three small squares of 1 m, each finding only a direction, had 3.1 m in the same flights. Every small group hears almost the same sound in all its microphones, and the crossing of the directions gives the place. More: [docs/direction.md](docs/direction.md), [docs/detection.md](docs/detection.md).

### What went wrong and what I changed

| Mistake in the demo | How it showed | Change |
|---|---|---|
| The windows of sound were cut without fading. Cut edges of strong low wind noise fall at the same moment in every channel. | The position was the middle of the microphones, always | A smooth fade before the correlation, and a test with wind |
| The moving source used the distance at the moment of hearing instead of the moment of sending. | A test expected 1096 Hz from the Doppler effect and got 1087 | The sending time is calculated back from the arrival time |
| One 20 m square for a flying drone. | Median error 91 m | Three small squares and crossed directions |
| The running median was taken at every eighth frequency to save time. | Up to 23 dB of error in single bins | The exact median, made faster with `np.partition` |
| The comb score alone as a detector. | 5 % found at 1 % false alarms | 15 features and a small network |

### Run it

```bash
git clone https://github.com/hapole0n/ddds
cd ddds/demo
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                                               # 45 tests
dronehear demo                                       # a flight past three listening places
dronehear synth drone.wav --kind car --snr 5         # a car and a drone in a wav file
dronehear listen drone.wav                           # or your own wav file
pip install -e ".[mic]" && dronehear mic             # the microphone of the computer
```

The notebook [`hears_a_drone.ipynb`](demo/notebooks/hears_a_drone.ipynb) goes through every step with pictures.

## Structure

| Folder | What |
|---|---|
| [`demo/`](demo) | teaching package `dronehear`, tests, notebook, `results.json` |
| [`docs/`](docs) | [detection](docs/detection.md), [direction](docs/direction.md), [motion detector](docs/motion-detector.md), [timeline](docs/timeline.md), photos |
| [`tools/`](tools) | scripts that draw the pictures on this page |

Films in full length are in the [release](https://github.com/hapole0n/ddds/releases/latest).

## Limitations

- This page gives no range and no error rate of DDDS itself.
- The demo knows only synthetic sound. It was not checked on recordings of real drones, there are no echoes in it, and the test sounds come from the same program as the training sounds.
- `dronehear mic` was not tried with a real microphone.

## Join or invest

The team now: Oleh Kropyva (founder) and Dmytro Verheles. I am looking for people for:

- sound and neural networks,
- hardware and circuit boards,
- C or C++ and firmware,

and for investors. Write to **mail@kropyva.com**.

## About

Founder: Oleh Kropyva, master's student at Lublin University of Technology. Teams: Denys Kril and Karol Skroban in Rzeszów; Denys Kril, Ihor Paukov and Aleks Nowacki in Kraków; Dmytro Verheles and Illia Lipsha in Tampere, with Yehor Tereshchenko and Vladyslav Stadnichuk of AeroRozum. I was the captain of DDDS.

![Two in the morning in Rzeszow, and the capybara of the team in Krakow](docs/assets/night.webp)

The photos in `docs/diary/` were put into git in December 2026, each commit carries the date on which its photo was taken. Everything else carries the day on which it was written.

## Licence

Texts, drawings, photos and films: all rights reserved, see [LICENSE](LICENSE). The program in `demo/` and the scripts in `tools/`: MIT. Photos by European Defense Tech Hub and Ultrahack belong to their authors and are not covered by any licence here.
