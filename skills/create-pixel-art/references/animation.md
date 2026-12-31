# Animating pixel art

This page gives poses, frame counts, and timing for the motions that most games need. Treat every
number as a starting point, and tune it in the game: a move that must react to a button should start
within a frame or two, however good a longer wind-up looks.

## What makes motion read

- **Poses first.** The key poses tell the action, and the frames between only smooth it. If the key
  poses don't read as still pictures, more frames won't help.
- **Timing gives weight.** Hold a pose to give it importance, and skip through fast parts. A heavy
  swing has a long wind-up and one short strike. Give each frame its own time, with `ms=[…]`.
- **Wind-up.** Move a little the opposite way before a big move: crouch before a jump, and pull back
  before a punch.
- **Follow-through.** Hair, cloth, and tails arrive a frame or two after the body, and swing past
  the point where it stops.
- **Squash and stretch.** Flatten a soft body when it lands, and lengthen it when it moves fast.
  Keep its area about the same, or it seems to grow.
- **Curves.** Hands, feet, and heads move along curves, not straight lines.
- **Whole pixels.** A part can't move by half a pixel. For slower motion than one pixel a frame,
  change the shading or the outline by a pixel instead of moving the part.
- **Fewer frames.** Each frame must differ from the last enough to matter. Frames that change only a
  few scattered pixels make the art shimmer.

## Draw every frame from one function

Write a function that takes a pose, and draws the whole body from it, so the parts keep their size
in every frame. `joint` gives the end of a limb at an angle, and `knee` gives the bend of a leg or
an arm between two points:

```python
def hero(bob=0, near=(3, 0), far=(-3, 0)):
    """Feet are given from the hip's column and the ground. `bob` lowers the body."""
    c = Canvas(32, 40)
    hip = (16, 27 + bob)
    for foot, key, side in ((far, "5", -1), (near, "6", 1)):        # the far leg first, and darker
        top, sole = (hip[0] + side, hip[1]), (16 + foot[0], 33 + foot[1])
        c.stroke([top, knee(top, sole, 4, 4), sole], key, 3)
        c.rect(sole[0] - 1, sole[1], 5, 2, key)
    ...
```

Place the feet first, and let the knees follow. A foot on the ground stays on one row, and moves
back by about the same distance in each frame, or it seems to slide.

## Walk

A walk has four poses, repeated for the other leg. These values suit a character 24 to 28 px tall,
with legs 8 px long. The feet are measured from the hip's column, with positive numbers ahead of it:

| Frame | Pose | Body | Near foot | Far foot |
| --- | --- | --- | --- | --- |
| 0 | Contact: the front heel lands | Middle | +5 | −5 |
| 1 | Down: the weight settles | 1 px lower | +3 | −6, up 1 |
| 2 | Passing: one leg passes the other | Middle | 0 | −2, up 3 |
| 3 | Up: the body rises over the leg | 1 px higher | −3 | +3, up 2 |
| 4–7 | The same four poses, with the legs swapped | | | |

- Match the walk to the game's speed. Here a foot on the ground moves back 10 px in four frames (2,
  3, 3, and 2). At 100 ms a frame, the feet grip only if the character moves 25 px a second, so give
  the user that number.
- Swing each arm with the opposite leg, from the shoulder and almost straight. A forearm that lies
  across the belly looks like an arm in a sling.
- If a long coat or a skirt hides the lifted foot, move it farther from the hem, such as to −7 in
  frame 1.
- Move the head and the body together, and let a scarf or a cape follow one frame later.
- Give each frame 100 to 120 ms. For a four-frame walk, keep the contact and passing poses, at about
  twice the time.

## Run

Use six or eight frames of 60 to 100 ms. Compared with a walk, lean the body forward, lengthen the
stride, bend the arms, raise the knees and the back foot, and let both feet leave the ground in one
or two frames. The body moves up and down more.

## More legs, and wings

Use one list of steps for every leg, and start each leg at its own frame. All feet then travel the
same distance, so the body doesn't seem to stretch and shrink. In a loop of eight frames:

| Motion | How the legs take turns |
| --- | --- |
| Walk on four legs | Each foot lands by itself: a hind foot, then the front foot on the same side, then the other hind foot, then the other front foot. So each front leg runs two frames behind the hind leg on its side |
| Trot | A front leg moves with the hind leg of the other side, and the two pairs take turns |
| Run on four legs | The hind legs push off almost together, and then the front legs land. The key poses are the body stretched out, and the body gathered, with all four feet under it and off the ground |
| Six legs | The front and hind legs of one side move with the middle leg of the other side, and the two groups take turns |
| Eight legs | Two groups of four take turns, and legs that are side by side are in different groups |

- Let the hips and the shoulders rise and fall separately, each with its own legs. The head follows
  the shoulders a frame later.
- A crab walks sideways: the legs on the side that it walks toward pull, and the others push.
- A small sprite has no room for eight legs. Draw two or three on each side.
- For wings, draw the highest and the lowest position first. A wing is stretched out on its way
  down, and folded at its joint on its way up. The body rises a little as the wings go down. Four to
  eight frames are enough.

## Common motions

| Motion | Frames | Timing in ms | What matters |
| --- | --- | --- | --- |
| Idle | 2–8 | 120–300 each | Breathe by lowering the upper body 1 px while the feet stay. Make a blink or a glance an animation of its own, which the game plays now and then |
| Walk | 8, or 4 for a small sprite | 100–120 each for 8, and about 200 each for 4 | Planted feet, and opposite arms |
| Run | 6–8 | 60–100 each | A forward lean, and moments in the air |
| Jump | 3–5 poses | Set by the game | Crouch, rise with the body stretched, peak, fall, and land flattened. The game picks the frame by speed, so don't time it as a loop |
| Melee attack | 5–7 | 80, 120, 60, 120, 100 | Wind up, hold, strike with a smear, hold the end, and recover |
| Shot | 3 | 60 each | A bright flash on the first frame, then a kick backward |
| Hurt | 1–2 | 80–150 each | Bend away from the hit, with the head and arms lagging. The game adds the flash |
| Death | 6–10 | 80–150 each, and hold the last | A clear fall, a small bounce, and stillness |
| Hop, for a slime or a ball | 6 | 160, 120, 60, 120, 60, 100 | Rest, squash, stretch, float, fall, and squash |
| Pickup | 4–8 | 70–160 each | Turn it by narrowing it, and hold the widest frame. Floating up and down is the game's job |
| Explosion | 7–10 | 50 at first, 120 at the end | See `world.md` |

Three things sell an attack:

- **The hold.** The longest frames are the wind-up and the end of the swing, not the swing itself.
- **The smear.** On the strike, draw the path of the blade as one bright, tapered shape, with no
  outline, for one frame. The eye reads it as speed.
- **The step.** The whole body moves into the strike: the front foot goes forward, and the head
  follows.

The game often stops both characters for a few frames when a hit lands. That belongs in its code,
not in the sheet.

## Loops

- The last frame leads into the first, and doesn't repeat it. The frame after the end is frame 0.
- `check` warns when the last frame repeats the first, and when the step between them is much larger
  than the others.
- Mark a motion that plays once with `loop=False`, such as an attack, a death, or an effect.

## Directions

- **Side view:** draw one direction, and let the game mirror it. Draw both only if the character
  isn't symmetric in a way that matters, such as an eye patch.
- **Top-down:** draw three views, toward the player, away, and to the side, and mirror the side.
  Keep the head's height the same in all of them, or the character jumps as it turns.
- Start with the view that players see most, and finish its walk before you draw the others.

## Safety

Light that flashes can cause seizures in people with photosensitive epilepsy. The Web Content
Accessibility Guidelines (WCAG) allow no more than [three flashes in any one
second](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html), unless
the flashing area is small. Saturated red counts as well as light. `check` names an animation in
which more than a quarter of the frame flashes faster than that. Keep screen flashes and large
effects under the limit, and ask the user whether the game has a setting to turn flashing off.

## Check each animation

1. The key poses tell the action by themselves.
2. Feet on the ground stay on one row, and don't slide.
3. The head, the hands, and the body keep their size.
4. Nothing flickers: no lone pixel appears for one frame.
5. The loop has no jump, and no repeated frame.
6. Someone has watched it move, at its real size.

## More to read

From SLYNYRD's Pixelblog: [an introduction with run
cycles](https://www.slynyrd.com/blog/2018/8/19/pixelblog-8-intro-to-animation), [walk
cycles](https://www.slynyrd.com/blog/2024/5/24/pixelblog-50-human-walk-cycle), [a dog's walk and a
bird's wings](https://www.slynyrd.com/blog/2020/1/23/pixelblog-25-motion-cycles), [melee
attacks](https://www.slynyrd.com/blog/2018/9/8/pixelblog-9-melee-attacks), and [top-down
characters](https://www.slynyrd.com/blog/2025/3/24/pixelblog-55-top-down-character-animation). From
Game Developer: [animating four-legged
beasts](https://www.gamedeveloper.com/art/animating-four-legged-beasts)
