# 3. The world

**Do not build ten places. Build one, and change the light.** The bridge in Return to Sender is lonely in the moonlight, home at sunset and dangerous in red. It is the same bridge.

## Places that are ready

| Call | What you get |
|---|---|
| `nightline(sh, mood="night")` | the bridge over the clouds with lanterns, letters on strings and the round gate |
| `town(sh)` or `Yard(sh)` | a small town square: houses and shops on three sides, flags, shelves full of letters, the way to the bridge |
| `grey(sh)` | the grey world made of lost letters |
| `golden(sh)` | the same world after the sun came back |
| `redgate(sh)` | the gate, open, with the storm behind it |

Build your own from `rbox`, `blob`, `tube`, `prism`, `house`, `crate` and `paint(name, color)`. A place needs three layers: something close and blurred, the hero, something far away in the haze. Without the close layer it looks like a toy on a table.

## Light

`heaven(mood)` makes the sky, the haze and one big light. Moods: night, deep, sunset, day, snow, rain, dawn, red, grey, gold.

| Feeling | Light |
|---|---|
| lonely | `night`, big moon behind the hero, one warm lantern far away |
| home | `sunset`, low sun from the side, warm windows |
| danger | `red`, light from below or from the door, black edges |
| hopeless | `grey`, no sun, one red thing in the picture |
| hope | `dawn`, light comes back on one face first |

- `sun_at=(direction, height)`. Low suns (15 to 30 degrees) look like film, a high sun looks like a game.
- `fill=0.4`: little light from the sky, dark shadows. `fill=0.9`: soft and friendly.
- `keyl(sh, from, to, size, color, power)`: a soft lamp for a face. Put it beside the camera, not at the camera. Check that it does not wipe out the shadows you need.
- `lamp(name, place, color, power)`: a small warm lamp. Two or three of them make a place feel lived in.
- Cold light in the back, warm light on the face: the quickest way to make plastic blocks look expensive.

## Air

`flakes` snow, `rainfall` rain, `drift` fog, `embers` sparks, `flutter` loose paper, `Birds` letters folded into birds, `Dust` clouds of dust. Something should always float through the picture. Dust stays **thin and low**, or it eats the hero.
