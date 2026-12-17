# CAD

`ewi_body.py` builds the body of the Echelis Nightingale in Autodesk Fusion. Run it from Fusion (Utilities > Scripts and
Add-Ins) or through the Fusion MCP script runner with `EWI_REPO` set to the repository root. Each run makes
a new design of about 1,300 timeline features, which takes 15 to 20 minutes. For small changes, edit the
open design and copy the change into the script. Sizes, colours, key styles and lever positions are at the
top of the script.

![turntable](../media/ewi-turntable.gif)

The form takes two ideas from existing instruments:
- from the Roland Aerophone: a straight body with a raised key deck that tapers into the mouthpiece;
- from the Yamaha YDS: a flared brass bell.

The styling is our own, with no maker's details or marks.

| Front | Back | Main keys | Side and pinky keys | Leather | Name | Bead and piping |
|---|---|---|---|---|---|---|
| ![front](../media/ewi-body-front.png) | ![back](../media/ewi-body-back.png) | ![keys](../media/ewi-body-keys.png) | ![pinky](../media/ewi-body-pinky.png) | ![leather](../media/ewi-body-leather.png) | ![name](../media/ewi-body-name.png) | ![trim](../media/ewi-body-trim.png) |

## Body

- **Shell.** Glossy maroon, lofted through superellipse cross-sections. It runs from 66 mm wide under the
  right hand down to a 26 mm mouthpiece socket. Side wings flare out where the hands wrap round.
- **Key deck.** A cream plate that stands 2.5 mm proud of the shell. It is up to 32 mm wide and runs
  from the shoulder to the neck. "ECHELIS" and "NIGHTINGALE" are engraved 0.5 mm deep along its foot, with brass walls.
  A 1.4 mm brass bead runs round the top edge of each deck section. It stops 1 mm short of every key post,
  carrier and stop foot that sits on the edge, so pressed keys still clear it.
- **Leather pads.** Quilted oxblood leather pads, 2 mm thick, sit on both wings between y = 100 and
  330 mm. Cross grooves split them into 20 pads, each edged with 0.7 mm cream piping.
- **Bell.** Polished brass with a rolled bead at the mouth. It is offset 9 mm toward the front, so the
  ports exit through the shoulder behind it.
- **Back.** The OLED window and three menu buttons sit under the right thumb. Above them are the right
  thumb hook on two brass screws, the strap ring and a rubber rest for the left thumb.
- **Mouthpiece.** Espresso, shaped like an alto saxophone piece on a bent neck. A straight spigot sits in the
  socket under a brass ferrule. Above it, a crook bends 18° back toward the player (50 mm radius). The tip then
  carries on along the bent axis: a flat table on the player side, where an alto's reed would sit, and a domed
  beak on the teeth side. The breath bore and the bite channel follow the bend. `MOUTH` in `ewi_body.py`
  sets the bend and the sections.
- **Size.** 684 mm overall with the mouthpiece (SPEC M1: 630-700 mm).
- **Print sections.** The body is split into the bell (110 mm), the bottom (130 mm), the middle (135 mm)
  and the top (230 mm). Each section is 250 mm or less (SPEC M5). The deck plate and shell split at the
  same joints.
- **Joints.** Each upper section carries an 8 mm spigot ring, 2 mm thick with 0.2 mm clearance, that
  slides into the section below. Two brass pan screws pass through the back wall of each joint into bosses
  on the spigot. The bell has its own spigot into the shoulder.

## Keys

There are 22 keys. Every key moves an N52 magnet (4 x 2 mm) over its hall sensor through a pocket in the
shell. Each pocket leaves 0.8 mm of wall over the sensor, so the body stays sealed against condensate.
Sensor positions come from `hardware/gen_pcb.py` `KEYS` and are still approximate (SPEC M4).

- **Main keys (B, A, G, F, E, D, plus the smaller bis Bb and alt F#).** Plungers straight over the sensor.
  Each has an espresso cap with a brass trim ring and an ivory pearl. A coil spring in the pocket lifts the
  cap. A brass collar holds the cap's flange, which is the up stop. The cap's stem bottoming in the pocket
  is the down stop. The magnet travels 2 mm.
- **Levers (palm, side, pinky, octave keys).** Each touch pad sits where an alto player expects it
  (`LEVERS` in the script). An arm reaches back over the sensor. The arm pivots on a nickel pin in a brass
  hinge tube, held by brass pillars with ball caps. The magnet carrier drops through a raised turret into
  the pocket. A spring under the carrier lifts the arm, and a rubber foot on the tail is the up stop.
  Because levers carry the magnet, the key spacing follows the hand while the key boards stay as routed.
  - The two pinky keys pivot beyond their pads, because their sensors are too close for two pivots
    between them.
  - The high F# side key hangs on one outer post, which keeps it clear of the alt F# key.
- **Pinky roller.** A nickel roller on two brass brackets between low Eb and low C.

## Inside

- **Boards.** The four boards come from KiCad STEP files in `step/` (export with
  `kicad-cli pcb export step --subst-models`).
  - The key boards sit flat behind the front wall, with 3 mm between each hall sensor and the wall.
  - Card guides on the shell walls hold each board edge in a 1.6 mm slot.
  - The script asserts that every board clears the wall over its whole length.
- **Main board.** It sits at the back with its parts facing backward. USB-C and the two 3.5 mm jacks
  exit through the shoulder, with PHONES, USB-C and MIDI engraved beside them.
- **Battery.** The 1S cell sits in a cradle in front of the main board: side walls, end stops and ribs to
  the shell.
- **Breath, bite and drain tubing.** Silicone tube, 3.2 mm outside and 1.6 mm bore. The mouthpiece is bored from
  the tip into a small plenum over a 1 mm floor, with two barbs under it.
  - The front barb feeds the MS4525DO breath sensor on the neck board. The sensor is modelled from TE's
    drawing for the single-side-port J-lead part (MS4525DO-SS...S, datasheet 07/2023 p.12): 12.7 x 9.9 mm
    and 7.5 mm tall, with one 2.1 mm port 2.05 mm right of centre that reaches 7.5 mm past the body.
  - The back barb drains condensate down the left side, between the main board's card guides and the
    cradle ribs, and out through a hole in the shoulder. Water never runs toward the sensor or the boards.
  - A bite bladder sits in a 3 mm pocket on the mouthpiece's teeth side, opposite the reed, 14 to 24 mm
    back from the tip. Biting it
    pushes air down a 1 mm channel to a third barb. The channel runs beside the breath bore and never joins it. From the barb, a line runs
    down the right side, past the breath sensor, to the side port of the MP3V5004GP bite sensor. That sensor
    is modelled from NXP's case 1369-01 drawing (98ASA99303D): a body 12.07 mm square and 8 mm tall, with a
    3.05 mm port 2.15 mm right of centre, 7.11 mm up, that reaches 6.35 mm past the body. The bite line is
    a larger tube (2.4 mm bore) on a 2.8 mm barb, because it has to stretch over that port.
  - **Port check.** Both ports come off the same side as pins 5-8. The KiCad placement turns both parts
    180 degrees, so both ports sit on the right (+X). Each tube ends on its port. The only contacts are
    where tubes sit on barbs and ports. Nothing touches the shell, the boards or the other sensor. The
    MS4525DO port height (5.9 mm) is scaled off the drawing, so it is good to about 0.5 mm.

- **Bite bladder.** Moulded silicone, Shore 40A (`BLADDER` in the script).
  - **Shape.** A hollow pillow, 7.8 x 9.8 mm and 3.6 mm tall, with a 0.5 mm wall and rounded top edges.
    It stands about 0.5 mm proud of the mouthpiece and gives about 2.5 mm of squeeze before it bottoms.
  - **Seal.** A 0.4 mm lip round its base snaps into an undercut groove in the pocket walls, 0.6 mm high.
    A bead of RTV silicone seals it. The groove leaves at least 1.2 mm of wall to the mouthpiece's outside
    (checked all round it in Fusion).
  - **Outlet.** A nipple underneath, 1.6 mm OD with a 0.8 mm bore, presses 0.05 mm into a counterbore over
    the bite channel. The air inside the bladder can reach only the channel.
  - **Making it.** Cast it in a two-part mould with a pin core for the cavity, or buy a stock silicone
    bulb of the same size and trim it to the pocket.

| Mouthpiece from the side | Mouthpiece bite pad | Bite bladder from below | Tubing at the neck | Tubing inside the body |
|---|---|---|---|---|
| ![side](../media/ewi-mouthpiece-side.png) | ![bite](../media/ewi-mouthpiece-bite.png) | ![bladder](../media/ewi-bite-bladder.png) | ![neck](../media/ewi-tubing-neck.png) | ![inside](../media/ewi-tubing-inside.png) |

- **Checks.** Fusion's interference check finds no clash between any board or the battery and the shell,
  deck, keys, mouthpiece or tubing. The tubes clear every board, guide and rib; they touch only the barbs
  they slide onto. It also finds no clash between the plunger keys and any lever. Lever-to-lever
  clearance was checked only around the high F# key.

- **Board mounting.** Each board's M2 SMT spacers take a screw from outside the back wall. The screw runs up a
  7 mm printed pillar to the board: to its bare face for the key and neck boards, where it passes through the
  board into the spacer, and to the spacer itself for the main board, whose parts face the back. A 4.4 mm
  counterbore sinks each brass head so a short screw reaches: M2 x 8 for the main board, M2 x 10 for the rest.
  `board_mounts` places them from `MOUNTS` in `hardware/gen_pcb.py`. The pillars clear the drain tube, the
  battery and every joint.
- **Battery cradle.** The 103450 cell sits in a cradle with 0.2 mm clear all round. The cradle is cut back where
  the main board's card guides reached 0.5 mm into the cell's underside; each guide keeps a 0.7 mm lip over
  its slot.

## Not done yet


- Fit a real MS4525DO to confirm its port height, which was scaled off the drawing.
- Cast a test bladder and tune its wall and hardness against the bite sensor's range.
- Magnet strength against the hall sensor's range (SPEC M13).
- Key positions once the key boards are final (SPEC M4).
