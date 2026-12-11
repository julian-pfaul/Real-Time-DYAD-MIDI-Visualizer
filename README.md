This project is based on the DYAD Visualization of the MAM4U web app by smalin https://www.musanim.com/MAM4U/app/ (last accessed on December 12th 2026).

Hello music friends!
Having discovered the released MAM4U web app shortly after smalin released his video about it on December 3rd, I was immediately fascinated by the DYAD Visualization.

The following description of what DYAD is, was taken from smalins website https://www.musanim.com/MAM4U/:
"DYAD The twelve pitch classes around the circle of fifths. Every pair that sounds together is joined by a line colored by the interval between them."

Seeing the DYAD Visualization made me VERY curious, what structures I can to recognize. I wanted to see my music visualized in "real time," so I coded a python program and finalized an interactive version of the DYAD Visualization https://github.com/julian-pfaul/Real-Time-DYAD-MIDI-Visualizer.
image

<img width="4412" height="1856" alt="image" src="https://github.com/user-attachments/assets/7c536f41-424b-4bb3-8dca-3a647d2e5416" />

All you need is a MIDI input device and python with the pygame library.

There are modes to switch between a chromatic and a circle of fifths arrangement of the pitch classes. The colors are different to the visualizations of MAM4U.

If you want sound, during the visualization you have to use a program of your own. I personally just have a MuseScore instance on the background with my choosen soundfont.
