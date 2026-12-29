# Spool holder scale

![Spool holder with load cells in the axle](IMG/1-with-spool.png)

A spool holder for 3D printers that weighs the filament left on the spool. It stands on a table or screws to a wall, runs on 4 AA batteries or USB-C, shows the weight on a small display and can send it over MQTT.

**Not built yet.** CAD, circuit board and firmware pass the checks listed below, but nothing has been printed, soldered or weighed.

[SolidCraft](CAD/Spool-holder-scale.sc) · [STEP](CAD/Spool-holder-scale.step) · [CAD generator](CAD/build.py) · [Board](PCB/carrier.kicad_pcb) · [Gerbers](PCB/carrier-gerber.zip) · [Board BOM](PCB/BOM.csv) · [Firmware](Firmware/)

## Measure before printing

These sizes are assumptions. Change them in `P` at the top of `CAD/build.py` and run it again.

| Part | Assumed |
|---|---|
| Load cell holes | 5 mm from the end, 15 mm apart |
| Load cell threads | M5 at the wall end, M4 at the outer end |
| Goobay 2×2 AA holder | 57 × 30.5 × 28 mm |
| 0.96" OLED module | holes 23.5 × 23.8 mm apart, pin order GND, VCC, SCL, SDA |
| Spool bore | over 42 mm, spool up to 73 mm wide and Ø200 mm |

Only `HolePitch` and the battery size have been tested with other values.

## How it works

Two 1 kg cells sit side by side in the axle and share the load. A full spool of about 1.2 kg puts about 0.6 kg on each. The spool hangs on a sleeve that only touches the outer end of the cells.

Always mount the **back** against the wall, foot down. The cells measure up and down only, so the scale is wrong with the foot against the wall.

![Inside](IMG/3-inside.png)

## Parts

| Part | Qty |
|---|---:|
| [Load cell 1 kg, Electrokit 41016242](https://www.electrokit.com/lastcell-1kg) | 2 |
| [HX711 board, Electrokit 41016232](https://www.electrokit.com/hx711-lastcellsforstarkare-monterad-pa-kort) | 1 |
| Seeed XIAO ESP32-C6 with pin headers | 1 |
| 0.96" OLED, SSD1306, I²C, 4 pins | 1 |
| Momentary push button, 7 mm hole | 2 |
| Goobay 4×AA holder, 2×2 | 1 |
| Carrier board and the parts in its [BOM](PCB/BOM.csv) | 1 |
| JST XH plugs with cable: 2, 3 and 4 pins | 1, 1, 4 |
| M5 × 16 and M4 × 12 screws for the cells, check the length | 4 + 4 |
| M3 × 10 screws, self-tapping in plastic: base 4, front 2, door 1 | 7 |
| M3 × 6 set screw for the overload stop | 1 |
| M2.5 × 6 self-tapping for the board, M2 × 5 for the display | 4 + 4 |
| 4 mm wall screws | 3 |

## Printing

The STLs are already turned the right way. PETG, 0.2 mm, 5 perimeters and 40% infill is a starting point. The Frame needs 158 × 180 × 107 mm. Use supports under the two front corner posts of the Frame and under the door recess of the Base.

| STL | On the bed |
|---|---|
| [Frame](STL/Frame.stl) | back |
| [Sleeve](STL/Sleeve.stl) | lip |
| [Base](STL/Base.stl) | underside |
| [Door](STL/Door.stl) | outside |
| [Front](STL/Front.stl) | outside |

## Assembly

1. Put both cells in the head of the Frame, wall end in, with the arrow or label for load pointing **down**. Screw from above. Nothing may press on the white glue in the middle.
2. Lead the cables through the duct under the cells, down the groove in the back and into the foot. The 140 mm cables must be extended.
3. Slide the Sleeve over the cells and screw it from above. It must not touch the Frame.
4. Overload stop: turn the small set screw on top of the Sleeve down until the reading changes, then back half a turn. Check with 1.2 kg that it does not touch.
5. Screw the carrier board to the Base with the USB-C port towards the side opening. Fit the display and buttons to the Front.
6. Connect as below, close the foot, put the battery holder in from underneath and hook in the door.

## Wiring

![Carrier board](IMG/Carrier-PCB.png)

| Connector | Pin 1 to last |
|---|---|
| J1 battery | +, − |
| J2, J3 load cells | E+ red, E− black, A− green, A+ white |
| J4 to J1 on the HX711 board | E+, E−, A−, A+ |
| J5 HX711 board, 4-pin side | GND, DT, SCK, VCC |
| J6 display | GND, VCC, SCL, SDA |
| J7 buttons | weigh, GND, tare |

- **Check the polarity at J1 with a meter.** Ready-made XH cables come in both orders.
- **Never connect the AA batteries to the BAT pads on the XIAO.** They lead to a lithium charger.
- The two cells are wired in parallel, so the HX711 reads their mean value.

Batteries go through a fuse, a reverse polarity transistor (Q1) and a 3.3 V regulator (U1) to the 3V3 pin of the XIAO. USB turns off Q2, which disconnects the batteries. The 5V pin is not used for battery power, because [the XIAO's charger and a 100 kΩ resistor](https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32C6/XIAO_ESP32_C6_v1.0_SCH_260114.pdf) would then draw current all the time. The XIAO may restart when USB is unplugged.

## Firmware

```sh
cd Firmware
cp include/secrets.example.h include/secrets.h   # wifi and MQTT
pio run -t upload
```

| Button | Does |
|---|---|
| Weigh | Wakes the scale, shows the weight for 15 s and sends it |
| Tare, short | Next empty spool weight: 0, 140, 200, 250 g |
| Tare, 2 s | Zero, with an empty axle |
| Both, 2 s | Calibrate with a known weight, 500 g by default |

Intervals, spool weights and the calibration weight are in `include/config.h`. On batteries it also reports once an hour if wifi is set up. On USB it stays on and reports every 5 s. Messages go to `spoolscale/1/state`:

```json
{"gross_g":1050.0,"net_g":850.0,"spool_g":200,"battery_v":5.90,"source":"battery"}
```

## Battery life

Calculated, not measured. 2000 mAh alkaline cells, 10 weighings a day, 0.05 mA asleep.

| Use | Time |
|---|---|
| No wifi | about 20 months |
| Wifi every hour | about 7 months |
| Wifi every 10 minutes | about 2 months |
| Always on | 1 to 1.5 days, so use USB |

The sleep current decides the first two rows. Measure it on the finished board.

## Checks

- **CAD:** 13 closed bodies and no overlaps, also with a changed hole pitch and battery size. 14 mm from a Ø200 spool to the foot, 1.0 mm between Sleeve and Frame. The plate around the battery opening is 1.8 mm, other walls at least 2 mm by design.
- **Board:** KiCad DRC has no errors and nothing unconnected. All 85 pad connections match the intended circuit. The remaining warnings are silkscreen. PCBCraft still reports one clearance of exactly 0.200 mm against a 0.200 mm limit and some acute track corners.
- **Firmware:** builds for the XIAO ESP32-C6, 7 of 7 tests of the weighing maths pass. Not run on hardware.

`python PCB/build.py` rebuilds the board. It needs pcbcraft-cli and KiCad 10. Do not use PCBCraft's own gerber export for this board: it came out mirrored and its KiCad export leaves out the mounting holes. The script handles both.
