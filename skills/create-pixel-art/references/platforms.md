# Engines, old consoles, and store rules

## Put the art in an engine

Every engine needs the same four things. Set them before you judge the art in the game:

1. **Nearest-neighbor filtering,** which keeps each pixel a sharp square. The usual default blends
   neighbors, and looks blurry.
2. **Lossless textures.** Texture compression smears small art.
3. **Whole-number scaling.** At 2.5×, some pixels are wider than others.
4. **Whole-pixel positions.** An engine that centers a sprite with an odd width or height puts it
   between two pixels, so give frames even sizes.

| Engine | Settings | Animations |
| --- | --- | --- |
| Godot 4 | In **Project Settings**: **Rendering > Textures > Canvas Textures > Default Texture Filter** is `Nearest`; under **Display > Window**, the viewport's width and height are the base resolution, **Stretch > Mode** is `viewport`, and **Stretch > Scale Mode** is `integer`. If moving sprites shimmer, turn on **Rendering > 2D > Snap > Snap 2D Transforms to Pixel**. New images import without loss by default | `pixel_art.py godot` writes a SpriteFrames resource for an `AnimatedSprite2D`, or a TileSet for a `TileMapLayer` |
| Unity | For each texture: **Filter Mode** is **Point**, **Compression** is **None**, and **Pixels Per Unit** is the same everywhere, such as the tile size. Add a **Pixel Perfect Camera** to the camera | The 2D Aseprite Importer package reads the `.aseprite` file, and turns each animation into a clip |
| Phaser | `pixelArt: true` in the game's configuration | `this.load.aseprite("hero", "hero.png", "hero.json")`, then `this.anims.createFromAseprite("hero")`. Play a looping one with `repeat: -1` |
| GameMaker | Turn off **Interpolate colours between pixels** in each platform's options | Import the sheet, and cut it by the frame size |
| LÖVE | `love.graphics.setDefaultFilter("nearest", "nearest")`, before any image is loaded | Cut the sheet into quads from the JSON file |
| Web page | `image-rendering: pixelated` in CSS, and a width that is a whole multiple of the image's | A canvas, or `steps()` in a CSS animation |

**The pivot** is in the JSON file and the Aseprite file, but a SpriteFrames resource has no place
for it. In Godot, turn off **Centered** on the `AnimatedSprite2D`, and set its **Offset** to minus
the pivot, such as (−12, −22) for a pivot of (12, 22). The node's position is then the character's
feet. Keep the pivot in the middle of the frame's width, so that a mirrored sprite stays in place.

The Godot exports were tested with Godot 4.7.2. The others follow each engine's documentation, so
check the first asset in the engine before you export the rest.

If thin lines flicker between tiles while the camera moves, the engine is reading a neighbor's
pixels at the tile's edge. Draw the game at its base resolution first, and then enlarge the result.
Otherwise, repeat each tile's edge pixels around it: Godot's **Use Texture Padding** does this, and
so does Aseprite's `--extrude` option.

## Draw within an old console's limits

These limits are what gives each console its look. Follow the ones that show, such as the resolution
and the colors for each sprite, and ask the user whether to follow the rest:

| Console | Screen in pixels | Colors | Sprites |
| --- | --- | --- | --- |
| NES | 256×240, of which many TVs show 224 rows | 64 fixed entries, some of them repeated. Four palettes of three colors for sprites, and four for the background, each with one shared color. One background palette for each 16×16 area | 8×8 or 8×16, 64 on screen, and eight on a row |
| Game Boy | 160×144 | Four shades. Sprites use three of them, plus transparent | 8×8 or 8×16, 40 on screen, and 10 on a row |
| Game Boy Color | 160×144 | 32,768 to choose from. Eight background palettes of four, and eight sprite palettes of three, plus transparent | As on the Game Boy |
| SNES | 256×224 | 256 at once, from 32,768, in palettes of 16 | 8×8 to 64×64, 128 on screen, and 32 on a row |
| Genesis | 320×224 or 256×224 | Four palettes of 16, from 512 | 8×8 to 32×32, 80 on screen, and 20 on a row at 320 wide |
| Game Boy Advance | 240×160 | 256 for the background and 256 for sprites, from 32,768 | 8×8 to 64×64, and 128 on screen |
| PICO-8, a modern fantasy console | 128×128 | 16 fixed colors | 8×8 |

In palettes of 4 or 16, one entry is usually transparent. Larger characters on these consoles are
several sprites side by side. `check --max-colors 3` holds an asset to a limit.

## Tell the stores

Some stores ask how a game's content was made. These rules were read in December 2026, and they
change, so read the current page before the user answers:

- **Steam:** the [content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey)
  asks about generative AI in what ships with the game and players see or hear, including artwork.
- **itch.io:** its [quality guidelines](https://itch.io/docs/creators/quality-guidelines) ask
  creators to mark a project that contains material made by generative AI in the page's "AI
  Disclosure" section, and are strict about asset packs.

Neither page says how it treats art drawn by code that a language model wrote. Give the user both
facts, and let them decide what to disclose.
