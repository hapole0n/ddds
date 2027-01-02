**English** | [Polski](README.pl.md)

![DDDS: the radar screen in Rzeszow, shown live, turns magenta when a phone plays a drone. Next to it a 3D model of the listening post, planned, not built yet](docs/assets/banner.webp)

<sub>Left film: the radar, shown live in Rzeszów. Right film: **3D model, planned, not built yet**.</sub>

[![CI](https://github.com/hapole0n/ddds/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/ddds/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/demo-Python_3.11+-000080)
![Licence](https://img.shields.io/badge/licence-texts_reserved,_demo_MIT-808080)

# DDDS, Distributed Drone Detection System

DDDS finds small, low flying drones, first of all by their sound. It listens with 4 to 8 microphones, says whether it hears a drone, and shows the direction on a radar. In 2026 it took 2nd place of 16 at Detect and Defend in Rzeszów and, together with the team AeroRozum, 2nd place in the counter-UAS challenge in Tampere.

**The code is not public, I keep it for the product.** DDDS is my idea, and friends come to hackathons with me and help with everything. This page shows what the system does. The folder [`demo/`](demo) has a separate, small teaching program about the same physics, written for this page.

I am looking for people for the team (sound and neural networks, hardware, C or C++ and firmware) and for investors: [Join or invest](#join-or-invest), mail@kropyva.com.

![Second place in Rzeszow and the award in Tampere](docs/assets/stages.webp)

<sub>Left: the team of the weekend and Benjamin, who organised the hackathon, on the stage in Rzeszów. Right: the award in Tampere. Photos: European Defense Tech Hub (Rzeszów), Ultrahack (Tampere).</sub>

## What worked live

At the demonstrations DDDS ran on one laptop with 4 to 8 external microphones connected at once.

- **Recognising a drone by its sound.** A neural network on the sound tells a drone from the wind, a car and a generator.
- **The direction to the drone,** from the differences between the times at which the sound reaches the microphones.
- **The radar on the screen.** In the radar film at the top a phone plays a drone, and the radar turns from blue to magenta.
- **The map on the screen.** It has shown a real drone too. In Kraków, on the picture below, the nodes and drones were simulated.

![Krakow: the live spectrogram of the sound, and the map of DDDS with a simulation](docs/assets/krakow.webp)

<sub>Kraków, March 2026. Left: live spectrogram, the last five seconds of sound, with the loudness on the right. Right: the map running a **simulation** of nodes and drones. Texts on that screen are blurred.</sub>

## The planned post

![Film of a 3D model: the listening post in a foggy field, the camera goes around it and a drone flies past. Planned, not built yet](docs/assets/post.webp)

**3D model, planned, not built yet.** The film in full size is in the [release](https://github.com/hapole0n/ddds/releases/tag/v1.0.0).

This is how one listening post could look. What its parts are meant for:

- **Four microphones on arms** hear the sound at slightly different times, and the direction is calculated from these differences. Foam covers keep the wind off them.
- **The wind sensor** on top tells how much of the noise can come from the wind. **The weather sensor** at the side measures the temperature, because the speed of sound depends on it.
- **The LoRa antenna** is for radio messages to other posts, without the internet.
- **The solar panel** charges the **LiFePO4 battery** in the box, where the electronics board is too.
- **The tripod** has legs of adjustable length for uneven ground, and the tube above it sets the height of the microphones.

![Two close views of the 3D model: the microphones with the wind sensor, and the box with the solar panel and the weather sensor. Planned, not built yet](docs/assets/post-close.webp)

3D model, planned, not built yet.

[![Exploded view of the 3D model with the names of 27 parts. The post is planned, not built yet](docs/assets/post-exploded.webp)](docs/model/model-exploded.webp)

3D model, planned, not built yet. A click opens the full size.

<sub>3D design of the post for EDTH in Warsaw: Kateryna Zinchuk. This model: Blender, December 2026, after the blueprint by Ihor Paukov (15.04.2026).</sub>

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
| 9-11 June | Drone Innovation Hackathon 2, Tampere | joint system with AeroRozum: sound and cameras | **2nd place in the counter-UAS challenge** |
| 19-21 June | European Defense Tech Hackathon, Warsaw | with AeroRozum, 3D design by Kateryna Zinchuk | took part |

In Tampere the joint system found the drones in all runs of levels 1 and 2 and in 3 of 4 runs of level 3. The camera detectors were the work of AeroRozum. In the film below their motion detector follows a small drone in Nokia Arena, and the window on the right enlarges it.

![The motion detector of AeroRozum follows a small drone in Nokia Arena](docs/assets/arena.webp)

![Four detectors in Nokia Arena, and the three of DDDS](docs/assets/tampere.webp)

In June 2026 the detectors were also tried on a range near Warsaw with controlled explosions.

![Range test near Warsaw with a colour and a thermal camera, and a photo from the hackathon](docs/assets/range_test.webp)

<sub>Range film: left the thermal camera, right the colour camera, smoke of a controlled explosion. There is no drone in the picture.</sub>

More photos, day by day: [docs/timeline.md](docs/timeline.md). A page about the motion detector: [docs/motion-detector.md](docs/motion-detector.md).

## The teaching demo: a program that hears a drone

`demo/` is a Python package that needs only numpy. It makes synthetic sounds (a drone, wind, a car, a generator), recognises the drone and finds where it is. **It is not the code of DDDS, and its numbers say nothing about DDDS.**

![Demo: a synthetic drone flies past three listening places, the alarm goes on and the directions cross](docs/assets/flight.webp)

### What the demo measured

3000 windows of one second, half of them with a drone at -20 to 15 dB against the background. None was used in the training (4000 other windows).

| | Small network | Comb score alone |
|---|---|---|
| area under the ROC curve | **0.944** (0.935 to 0.951) | 0.784 (0.767 to 0.801) |
| drones found at 1 % false alarms | **73 %** (71 to 76) | 5 % (3 to 7) |
| the same, drone louder than -5 dB | 97 to 100 % | 0 to 23 % |

![ROC curves and detection against the noise](docs/assets/detection.png)

In brackets: 95 % intervals from drawing the test windows again 1000 times, for one trained network. The threshold for 1 % false alarms (0.715) was chosen on the same test windows. It is saved with the model, and `dronehear` uses it.

- Alarms without a drone: 21 different sounds of one minute (wind, traffic, generators) gave 6 single windows over the threshold, and the alarm (three windows of five) stayed off.
- Direction from two microphones 0.5 m apart: median error 1.2 to 1.6 degrees up to 60 degrees to the side, at 0 dB. At 75 degrees it is 4.4. 40 trials for every angle.
- Position from four microphones in a 20 m square, drone hanging still 60 m away: median error 0.6 m. A 1 m square gives 49 m, but its direction is good to 0.4 degrees. 30 trials for every distance, in white noise.
- **It takes a garden trimmer for a drone in 199 of 200 windows.** The trimmer was not in the training, and it has the same kind of comb.

All numbers are in [`demo/results.json`](demo/results.json). `dronehear evaluate` makes them again in 4 to 8 minutes.

### One part in depth: why several small groups of microphones

![Error of position and direction for squares of three sizes](docs/assets/place.png)

The size of the square decides how well four microphones measure the distance, so one wide square looks like the best idea. In the simulation it works only while the drone hangs still. A flying drone comes closer to one microphone and goes away from another. The delay between them changes while it is being measured, and the correlation falls apart.

| Median error, 6 flights of 300 m in wind, traffic and generators | Microphones | All | Single flights |
|---|---|---|---|
| one 20 m square, flying drone | 4 | **91 m** | 82 to 102 m |
| the same square, places and backgrounds, drone hanging still | 4 | **0.6 m** | 0.3 to 0.9 m |
| three 1 m squares, flying drone, directions crossed | 12 | **3.1 m** | 2.4 to 4.0 m |

The second line is the control: the place and the noise are the same, only the motion is gone. The third line also has three times as many microphones, so it does not show how much of the gain comes from the number and how much from the arrangement.

Every small group of microphones hears almost the same sound in all its microphones, and the crossing of the directions gives the place. More: [docs/direction.md](docs/direction.md), [docs/detection.md](docs/detection.md).

### What went wrong and what I changed

| Mistake in the demo | How it showed | Change |
|---|---|---|
| The windows of sound were cut without fading. Cut edges of strong low wind noise fall at the same moment in every channel. | With strong wind the direction was wrong by 11 degrees, with the fade by 0.0 (seed 5 of the test) | A smooth fade before the correlation, and a test with wind |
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
pytest                                               # 47 tests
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
| [`docs/`](docs) | [detection](docs/detection.md), [direction](docs/direction.md), [motion detector](docs/motion-detector.md), [timeline](docs/timeline.md), photos, pictures of the 3D model |
| [`tools/`](tools) | scripts that draw the pictures on this page |

Films in full length are in the [release](https://github.com/hapole0n/ddds/releases/tag/v1.0.0).

## Limitations

- This page gives no range and no error rate of DDDS itself.
- The demo knows only synthetic sound. It was not checked on recordings of real drones, there are no echoes in it, and the test sounds come from the same program as the training sounds.
- `dronehear mic` was not tried with a real microphone.

## Join or invest

The team now: Oleh Kropyva (founder) and Dmytro Verheles. I am looking for people in:

- sound and neural networks,
- hardware and circuit boards,
- C or C++ and firmware,

and for investors. Write to **mail@kropyva.com**.

## About

Founder: Oleh Kropyva, master's student at Lublin University of Technology. Teams: Denys Kril and Karol Skroban in Rzeszów; Denys Kril, Ihor Paukov and Aleks Nowacki in Kraków; Dmytro Verheles and Illia Lipsha in Tampere, with Yehor Tereshchenko and Vladyslav Stadnichuk of AeroRozum. I was the captain of DDDS.

![Two in the morning in Rzeszow, and the capybara of the team in Krakow](docs/assets/night.webp)

The photos in `docs/diary/` were put into git in December 2026, each commit carries the date on which its photo was taken. Everything else carries the day on which it was written.

## Licence

Texts, drawings, photos, films and the pictures of the 3D model: all rights reserved, see [LICENSE](LICENSE). The program in `demo/` and the scripts in `tools/`: MIT. Photos by European Defense Tech Hub and Ultrahack belong to their authors and are not covered by any licence here.
