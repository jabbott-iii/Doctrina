# Tilesets, backgrounds, interface art, and effects

Read the part that matches the asset. Everything in `drawing.md` applies here too.

## Tilesets

### Make tiles that repeat

- Start from one flat middle color, and add a few clusters. A texture with many small, sharp marks
  turns into noise as soon as it repeats.
- Let the clusters cross the tile's edges, and come back in on the other side.
  `shifted(x, y, wrap=True)` does this, so draw a stone once, and place it anywhere.
- Avoid any mark that stands out, such as one bright flower, because it repeats as a grid that
  players notice at once. Give such marks tiles of their own, and place them rarely.
- For a large area, propose two or three plain variants, and mix them, with the calmest one the most
  common.
- Save each tile that repeats in a file of its own, with `Canvas.save`. Look at it side by side with
  itself, and read what the command says about seams:

  ```bash
  python3 art/pixel_art.py tile sprites/dirt.png -o art/review/dirt.png
  ```

- Keep the ground calmer and darker, or duller, than the characters who stand on it.

### Make ground of any shape

Ground that a level designer can paint in any shape needs 47 tiles, because each tile's look depends
on which of its eight neighbors are ground too. You don't draw 47. Draw five, and the tool builds
the rest from their quarters:

| Tile | Its neighbors | What to draw |
| --- | --- | --- |
| `alone` | None | Edges on all four sides |
| `row` | Left and right | An edge at the top and at the bottom |
| `column` | Above and below | An edge at the left and at the right |
| `cross` | All four sides, and no corners | Only the four inner corners, where two edges meet |
| `full` | All eight | No edge at all |

```python
from pixel_art import blob_tiles, save_tiles, tile_map

ground = blob_tiles(alone, row, column, cross, full)          # five canvases of one size
save_tiles(HERE.parent / "sprites/ground.png", ground, PALETTE)
plan = ["....####....",
        ".##..####...",
        "############"]                                  # "#" is ground
tile_map(ground, plan).save(HERE / "review/ground.png", PALETTE, zoom=4)
```

- `HERE` is the script's folder, as in the example in `SKILL.md`.
- Give all five tiles the same `full` texture under their edges, so the pattern runs on from tile to
  tile.
- Edges can differ: grass on top, a rim at the sides, and shadow below.
- Look at the map before you go on. Include a hole, a one-tile column, a step, and an inner corner.
- The sheet's JSON file lists each tile's neighbors as a sum: 1 for above, then 2, 4, 8, 16, 32, 64,
  and 128 clockwise from the top right corner to the top left one. In a Godot project, the `godot`
  command turns it into a TileSet whose terrain is ready to paint.

### Isometric tiles

Draw the ground lines as steps two pixels wide and one pixel tall, so a tile's top is twice as wide
as it is tall, such as 32×16. Use even sizes. A true 30° angle makes uneven steps.

## Backgrounds

- **Work in layers,** each in its own file: the sky, one or two far layers, a near layer, and
  sometimes something in front of the player. The game moves the far layers more slowly than the
  near ones, which gives depth (parallax).
- **Make each layer paler and simpler with distance.** Far layers have fewer colors, less contrast,
  and a hue close to the sky's. If the background holds the eye longer than the character does,
  flatten it.
- **Make each layer repeat** from left to right, at a width that is at least the base resolution's.
- **Build the sky from three to five bands.** `gradient(0, 0, 320, 110, "qrsi")` draws bands with a
  narrow dithered border between them. Choose neighbors that are close in lightness: a strongly
  dithered sky flickers when the camera moves, and competes with the game.
- **Test it behind the real characters,** on a mock screen at the base resolution. Every character
  has to stand out against every layer that can be behind it.

## Interface art

- **Use the game's pixel size.** An interface drawn at a finer resolution makes the whole game look
  unfinished.
- **Panels:** draw one small panel, such as 12×12 with borders of 4 px, and stretch it by its nine
  parts: the corners stay, and the edges and the middle repeat.
  `panel.nine_slice(96, 32, 4, 4, 4, 4)` shows it at another size. Give the four margins to the
  engine, and keep them the same for every panel.
- **Buttons:** draw every state that the game uses: normal, selected, pressed, and disabled. A
  pressed button moves down a pixel and loses its light edge. Show the selected one by a shape, such
  as a frame or an arrow, not only by a color.
- **Icons:** draw one object for each icon, in one size, such as 16×16, with the same light and
  outline as the characters. Turn long objects, such as a sword, along the diagonal, which gives
  them the most room. Compare the silhouettes of all the icons, because players tell them apart by
  shape. An empty one, such as a lost heart or an unlit lamp, still has to stand out from the
  background.
- **Text:** use a font made for pixels, at a whole multiple of the size it was drawn for, and only
  if its license allows use in a game.
- **Contrast:** the Web Content Accessibility Guidelines (WCAG) ask for at least 4.5:1 between text
  and its background, 3:1 for large text, and 3:1 for icons and controls. `check --background` names
  a part of an icon that stays below 3:1 with a color, if it is more than a fifth of the icon.

## Effects

Effects are the one place to leave the outline out, and to use the brightest colors in the palette.
Draw them so that they end clean: the last frame holds a few small pieces, and then the game removes
the sprite.

- **Explosion,** 7 to 10 frames:
  1. A flash: one bright, solid shape, for about 50 ms.
  2. A fireball made of overlapping circles. It reaches most of its size in the first two frames,
     then grows slowly. Hot colors sit inside darker ones: white, yellow, orange, red.
  3. Sparks fly ahead of the fire, for two or three frames.
  4. The bright colors shrink and go out from the outside in, and dark smoke replaces them.
  5. The smoke rises, breaks into separate puffs, and each puff shrinks. Give these frames 100 ms or
     more.
- **Hit spark,** three or four frames: a star or a few short lines, largest on the first or second
  frame, then gone.
- **Slash:** see "Common motions" in `animation.md`.
- **Dust,** four to six frames: two or three puffs that spread, rise a little, and shrink.
- **Fire,** four to eight frames in a loop: tongues that rise, split, and vanish at the top. Keep
  the base still.
- **Projectiles:** switch between two frames, or turn by quarter turns. Give a player's shots and an
  enemy's shots different shapes, not only different colors.
- **Fading out:** shrink a shape, or break it apart. Don't make it partly transparent, unless the
  style guide allows it.
- **Lamplight and glows:** light changes the colors of what it falls on. Move each lit color one
  shade up its ramp, and one more close to the lamp. A see-through disc laid over the scene looks
  muddy instead, and flat, like a bubble. Go through the shades from the lightest to the darkest, so
  that no pixel changes twice:

  ```python
  for width, height in ((88, 72), (44, 36)):                 # the whole area, then the middle
      for dark, light in (("3", "4"), ("2", "3"), ("1", "2")):
          wall.ellipse(x - width // 2, y - height // 2, width, height, light, on=dark)
  ```

  The light looks best if it ends at the scenery's own shapes, such as whole bricks, instead of on
  a smooth circle. If the engine adds the light, draw it only in the mock screen.

## More to read

- [Top-down tiles](https://www.slynyrd.com/blog/2019/8/27/pixelblog-20-top-down-tiles) and
  [isometric pixel art](https://www.slynyrd.com/blog/2022/11/28/pixelblog-41-isometric-pixel-art),
  [parallax backgrounds](https://www.slynyrd.com/blog/2019/11/12/pixelblog-23-parallax-scrolling),
  and [interface basics](https://www.slynyrd.com/blog/2020/2/23/pixelblog-26-uxui-design-basics),
  from SLYNYRD
- [Quarter-tile autotiling](https://www.boristhebrave.com/2023/05/31/quarter-tile-autotiling/) and
  the [classification of
  tilesets](https://www.boristhebrave.com/2021/11/14/classification-of-tilesets/), from Boris the
  Brave
