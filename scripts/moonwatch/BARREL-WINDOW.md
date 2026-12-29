# A through-window in the mainplate

[DTK's 3861](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows this opening in the bottom of the barrel recess in frames 34, 36 and 46, and from the dial side in 45. Group 007 separates from 001 for display. Both surfaces must leave the same hole.

Register seven pivot axes and six fasteners from [the train survey](evidence/train_fit.py) to each 800 px image. Exclude the barrel axis and opening from registration. Compare the projected **through** area of the exported GLB to the connected bright region at gray 220. These views guided the contour. They are four observations of one watch. The older local comparison in [revision 42](REVISION-42.md) used a different reference frame.

| DTK | Intersection / union, old → new | Centroid error, native px | New area / photo |
| --- | ------------------------------- | ------------------------- | ---------------- |
| 34  | 0.42 → 0.75                     | 11.7 → 3.7                | 0.90             |
| 36  | 0.43 → 0.78                     | 11.8 → 3.4                | 0.96             |
| 45  | 0.54 → 0.82                     | 14.1 → 6.4                | 0.84             |
| 46  | 0.41 → 0.73                     | 11.9 → 4.0                | 0.95             |

In model mm, move the broad opening out and round both ends. Preserve the separate narrow slot, a land inside the pocket wall and room around the central bore. The common through area grows from 5.294 to 6.183 mm². It still runs small, particularly in 45 where one end falls short. The plate thickness, shadow and imperfect alignment of fixed seats limit agreement.

DTK 4 shows brass through the window. In 32 the smooth rim spans about 159 px in radius and the teeth on the other face reach roughly 177–178 px. The 009 cover radius of 5.53 gives a ratio of 0.896, up from 0.839. This assumes comparable reproduction scales for the two faces. Registering just the fasteners on one face would favor a smaller cover. Its absolute size remains uncertain. The cover continuously backs about 81% of the opening. Its upper edge clears the pocket wall by at least 0.300 in the exported pose. Enlarging it by another 7% causes interference. No tooth, pivot or motion changes.

Run the standalone mesh and interference checks from the repository root. The optional comparison needs the earlier export and JPEGs extracted with `pdfimages -j PRINT.pdf DIR/img`. It repeats the registration at gray cutoffs 215, 220 and 230.

```sh
python scripts/moonwatch/evidence/barrel_window.py
python scripts/moonwatch/evidence/barrel_window.py --photos DIR --before before.glb
```
