# Barnacle Bay room comparison

![Web original, previous C64 and current Twilight rooms](twilight-rooms.png)

The right column shows the current cartridge’s room banks in the VICE PAL palette. The docks have a crescent moon and distinct doorways. The tavern uses warmer wood and a red rug. The [simplified shop](shop.png) uses a dark wall, smaller groups of shelf objects and a cyan glass case to separate the merchandise from Quibble. Green vines and a darker sky frame the hut in the jungle.

![NPC size and border study using the previous backgrounds](cast-options.png)

The rightmost figures are in the current game. The study keeps the older backgrounds fixed so you can judge the figures alone. Removing the extra outline saves two display pixels on each side. The converter reserves local colors for the characters and restores small features such as eyes and hat trim by hand.

## Earlier experiments

[View all five rooms at full resolution](rooms.png) · [Compare the cast before and after the character pass](cast.png)

![Web rooms, earlier cartridge and color experiment](rooms.png)

The middle column decodes the background banks from the cartridge before the character pass. Both C64 columns use the RGB values of the unfiltered PAL capture in VICE. The exact colors and how much the pixels blend will vary on a real display. The right column is an experiment with a different palette, stronger greens and ordered dithering. It obeys the same cell limits as the cartridge.

## What changes during conversion

The web scene measures 320 × 150. The cartridge stores 160 × 120 double-width pixels. That halves the horizontal detail and takes 20% off the height. The picture gets wider in proportion, and narrow features such as eyes, lettering and fishing lines can vanish. More cartridge banks can hold more pictures. These limits apply to the individual picture on screen.

Each 4 × 8 block of multicolor pixels shares black and three local colors. In the first conversion, faces competed with the scenery for those colors. The first character pass scales up the original character art, adds a dark contour, and prioritizes the character colors when picking each block's three inks. The [cast comparison](cast.png) shows this change with the rest of the scene held steady.

The converter's original palette also differs from the PAL capture. For example, it assumes a much darker blue than the one the emulator shows. On the beach, 1,358 of the 1,502 sampled pixels with green stronger than blue and at least 25% stronger than red became dark gray. The forest lost its depth and the sky became a dominant flat blue.

## Original art plan

Start with the beach. Keep the existing layout and reserve hand-drawn pixels for the things players need to recognize. Use the right column as a guide to light and shade. Its repeated patterns are too prominent to apply everywhere.

| Room | What to keep from the original | What to change |
| --- | --- | --- |
| Beach | Pink horizon, dark water and green canopy | Restrict blue and black dithering to the sky and sea. Hand-draw the sun, its reflection and the bottle. Keep the sand a quiet brown. |
| Dock | Warm pools of light against a dark pier | Darken the roofs. Reserve yellow for windows and lamps. Redraw the doorways and rod in clean strokes. |
| Tavern | Warm wood and a red rug | Separate the wall from the floor with distinct brown and gray values. Make the rug red and keep the walls behind faces plain. |
| Shop | Teal walls with small brass highlights | Use black and cyan sparingly between planks. Group the shelf clutter into simpler shapes and keep the jar and compass bright. |
| Jungle | Layered green leaves and moonlight | Outline a few foreground leaf clusters in green. Keep the canopy dark and use the moon, window and beard as the lightest shapes. |

If the proportions remain distracting, a 144-line scene would get much closer to the web image's height. It would leave seven text rows, so dialogue and inventory would have to share space. Test one room and its interface before changing the whole layout.
