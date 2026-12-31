# Drawing pixel art

This page covers shape, line, color, light, and cleanup. Read it before you draw an asset, and use
the fault table at the end when you look at one.

## Decide how much detail fits

Small sprites have room for a few ideas only. Choose what the player must see, and exaggerate it:

| Height | What fits |
| --- | --- |
| 8–12 px | One shape in two or three colors. A face is two dots, or nothing |
| 16–24 px | A head a third to a half of the height, eyes 1×2 px, one accessory, and two or three shades for each material |
| 32–48 px | A readable face, hair or a hood with its own shape, a belt, boots, and three or four shades for each material |
| 64 px and up | Real proportions, separate fingers, and folds. Every frame takes several times longer to draw |

Make important parts larger than life: the head, the hands, the weapon, and whatever moves.

## Shape

- Before you draw, write down the three or four features that make the subject recognizable, the
  most important first. For a crab, that is a wide, flat shell, two large claws, eyes on stalks, and
  legs out to the sides. Think of how the real thing is built, not of how other games draw it.
- For a main character or an important enemy, draw three different silhouettes first. Line them up
  with `review`, and develop the strongest one.
- Start with the whole asset in flat middle shades, and look at the silhouette on the review page. A
  stranger should be able to name it.
- Give each character one feature that no other one has, such as a hat, a long scarf, or a wide
  shield, and let it change the silhouette.
- Leave gaps. An arm that stays inside the body's outline disappears, so move it out, or give it an
  edge. Keep a gap between the body and what a hand holds, too. The outline takes a pixel on each
  side of a gap, so leave at least three.
- Lean, tilt, and offset. A symmetric, upright figure looks like a stamp, not a character.
- Build large masses from `ellipse`, `polygon`, and `stroke`, and place anything under about 12 px
  by hand with `grid`.

## Large pieces

A portrait, a title screen, or anything above about 64 px needs a plan for its light and dark areas
before it needs any detail:

1. Sketch the whole piece at its final size in three grays: dark, middle, and light. It should read
   from across a room.
2. Replace each gray with colors of the same lightness.
3. Split the large areas into surfaces, each with its own shade.
4. Add detail last, most of it at the one place where the eye should rest.

Keep the whole piece at the same stage of finish as you go. A finished face on an unfinished body
hides mistakes in the proportions.

## Lines

A pixel line is a staircase, and its quality depends on the lengths of its steps:

- Straight lines repeat one step length, such as 2, 2, 2, or a regular pattern, such as 2, 1, 2, 1.
- Curves change step length in one direction at a time: 5, 3, 2, 1, 1, 2, 3, 5 is smooth, and 3, 1,
  3, 2 is not. A step that breaks the pattern is called a jaggy, and it looks like a bump.
- Outlines are one pixel thick, and turn corners through the diagonal. A corner pixel that touches
  both of its neighbors by a side makes the line look thick there. `stroke` leaves it out, and so
  does `outline` on the outside of a corner. On the inside of one, as in an L, the pixel has to
  stay, or the background shows through.

Three kinds of outline are common. Choose one for the whole game, in the style guide:

- **Dark:** one near-black color all around, which `outline("k")` draws. It separates the art from
  light and middle backgrounds, so it suits a game whose backgrounds vary. On a dark one the line
  disappears, and the light colors inside it have to stand out.
- **Colored:** each part's outline is a darker shade of that part, which looks softer.
  `outline({"3": "1", "7": "5"})` gives each fill color its own, and needs one for every color at
  the edge.
- **None:** the shape stands out by its colors alone. This needs a background that is much lighter
  or darker, and suits effects and scenery.

## Color

A ramp is a row of shades of one material, from dark to light. Good ramps make pixel art look rich:

- **Change the hue along the ramp,** not only the lightness. Shadows turn toward blue or purple, and
  lights turn toward yellow. A green ramp can run from blue-green to yellow-green. Adding black or
  white alone makes colors look dirty or chalky.
- **Make the steps clearly different.** Neighboring shades need a difference in lightness of roughly
  10 to 20 percentage points, or they melt together at real size.
- **Put the strongest color in the middle** of the ramp, and calm the ends.
- **Share colors between ramps.** One dark purple can end the skin, the leather, and the stone
  ramps. This ties the art together, and keeps the palette small.
- **Judge in grays.** If two parts have the same lightness, they merge, whatever their hues.
- **Never let hue carry meaning alone.** About 1 in 12 men and 1 in 200 women have a color vision
  deficiency, most often between red and green. Give friend and foe, or health and poison, a
  different shape or lightness as well.

`python3 art/pixel_art.py palette art/palette.hex -o art/review/palette.png` prints each color's
lightness, colorfulness, and hue, and names pairs that look the same. Read the ramps from that list:
lightness should rise in even steps, and the hue should move in one direction.

Keep the strongest contrast and the purest colors for what the player acts on. Backgrounds use
lighter or duller colors that lie close together.

For variants, such as team colors or a stronger enemy, `recolored` swaps one ramp for another. If
the variant also behaves differently, change its silhouette too, with horns or a larger shield, so
players can tell in time.

## Light

- Pick the light's direction once, and shade every asset from it. Light from above suits characters
  that the game mirrors, because light from one side would switch sides when they turn around.
- Shade by surface. Ask which way each part faces: the top of a hood is light, its underside is
  dark, and the side in between is the middle shade.
- Never shade in rings that follow the outline inward. This is called pillow shading, and it makes
  everything look like a cushion.
- Make the light and dark areas different in size and shape. If a light band runs exactly along a
  dark one, with steps of the same length, the eye sees stripes. This is called banding.
- Add the shadow that one part throws on another: under a hood, under an arm, and between legs.
- Show the material by how it takes light:

  | Material | Light |
  | --- | --- |
  | Cloth, stone, and soil | Wide, soft areas, with no bright highlight |
  | Skin | Warm shadows, and small light areas on the forehead, nose, and cheeks |
  | Metal | Dark and light side by side, with thin, sharp highlights |
  | Glass, slime, and water | A small, bright highlight toward the light, and a paler edge on the far side |
  | Leaves and grass | Clusters of leaf shapes, light on top and dark below, never single dots |

## Overlap

Parts of one color merge where they cross. Draw the nearer part on a canvas of its own, and paste it
with `edge`. This adds a thin line in the ramp's darkest shade, only where the part covers other
art:

```python
arm = Canvas(32, 40).stroke([shoulder, elbow, hand], "3", 3)
arm.stroke([(x - 1, y - 1) for x, y in (shoulder, elbow)], "4", 1, on="3")  # light from above left
c.paste(arm, edge="1")
```

The highlight lies one pixel closer to the light than the middle of the arm. Along the middle, it
would be pillow shading. Where a part is joined to the body, as at a shoulder, the line would cut it
off, so draw a few pixels of the part's own color over it there.

Draw from back to front: the far arm, the far leg, the cape, the near leg, the body, the head, and
the near arm. Use darker shades for the far limbs, so the player can tell the legs apart in a walk.

## Faces

At 16 to 32 px, a face is mostly eyes. Make them the darkest pixels on the lightest area, 1×2 px
each, with one or two pixels between them. Leave the mouth out, unless the character smiles or
shouts. Turn a face by moving its features toward the side it looks at, not by redrawing the head.
Two dark dots side by side look like eyes anywhere on a figure, so place buttons and rivets one
above the other.

## Texture, dithering, and smoothing

- **Texture:** suggest it with a few clusters of three or more pixels, and leave the rest flat.
  Texture everywhere is noise.
- **Dithering** mixes two colors in a checkered pattern, to show a shade between them. Use it on
  large, calm areas, between colors that are close in lightness, and only near the border of the
  two. Leave it out of small sprites and moving parts, where it flickers. `gradient` keeps it to the
  borders of its bands.
- **Smoothing by hand,** or anti-aliasing, places a middle shade at the corner of a step to soften
  it. Use it inside large sprites only. On the outer edge it leaves a halo as soon as the background
  changes, and under about 32 px it only blurs.

## Faults to look for

| What you see | Why | Fix |
| --- | --- | --- |
| You can't tell what it is at 1× | The silhouette is a blob, or there is too much detail | Exaggerate the shape, and remove details |
| It looks like a cushion | Pillow shading | Choose one light direction, and shade by surface |
| Stripes along an edge | Banding | Change the length of one band's steps, or remove the band |
| A bumpy curve | Jaggies | Make the steps grow or shrink in one direction |
| A thick spot in a line | A corner pixel that touches both neighbors by a side | Remove the corner pixel |
| Specks | Lone pixels | Remove each one, or join it to a cluster. Keep an eye or a sparkle that you want |
| A flat, plastic look | Every material has the same light, or the ramps keep one hue | Shade each material its own way, and change the hue along the ramp |
| Dirty colors | Shadows made by adding black | Turn the shadows toward blue or purple |
| Parts merge | The same shade on both sides of a border | Add a dark edge, or change one part's lightness |
| Two edges that touch by accident | A hand that ends exactly on the belt, or a hat on the frame's edge | Overlap them clearly, or leave a gap |
| Noise | Dithering or texture everywhere | Keep one busy area for each asset, and flatten the rest |
| Blurry edges | Partly transparent pixels, or scaled art | Redraw at the real size, with solid pixels |
| It doesn't fit the game | Different pixel size, outline, or light from the other assets | Line it up with approved art, and match them |

## More to read

- [Pixel art outlines](https://lospec.com/articles/pixel-art-outlines) and
  [colored outlines](https://lospec.com/articles/pixel-art-outlines-part-2-using-color), from Lospec
- [Anti-aliasing
  fundamentals](https://pixelparmesan.com/blog/anti-aliasing-fundamentals-for-pixel-artists), from
  Pixel Parmesan
- [Color palettes](https://www.slynyrd.com/blog/2018/1/10/pixelblog-1-color-palettes), from SLYNYRD
- [Pixel art tutorial](https://www.androidarts.com/pixtut/pixelart.htm), from Arne Niklas Jansson
