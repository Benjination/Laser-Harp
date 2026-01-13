## Triggers (CircuitPython)

import board
import digitalio
import time
import usb_midi
import adafruit_midi

from adafruit_midi.control_change import ControlChange
from adafruit_midi.note_off import NoteOff
from adafruit_midi.note_on import NoteOn

DEBOUNCE_MS = 20  # adjust if needed (10–30ms typical)

class NoteTrigger:
    def __init__(self, in_pin, note_name, debounce_ms=DEBOUNCE_MS):
        # input setup
        self.in_pin = digitalio.DigitalInOut(in_pin)
        self.in_pin.direction = digitalio.Direction.INPUT
        self.in_pin.pull = digitalio.Pull.DOWN  # keep as-is for your wiring

        # note / state
        self.note_name = note_name
        self.is_on = False  # whether we've sent NoteOn (debounced)
        self.out_pin = None

        # debounce state
        self.debounce_ms = debounce_ms
        self._last_raw = False
        self._stable = False
        self._last_change = time.monotonic()

    def attachLED(self, out_pin):
        self.out_pin = digitalio.DigitalInOut(out_pin)
        self.out_pin.direction = digitalio.Direction.OUTPUT
        # reflect current debounced state
        if self.out_pin:
            self.out_pin.value = self._stable

    def _debounced_value(self):
        """Return debounced boolean based on DEBOUNCE_MS window."""
        now = time.monotonic()
        raw = self.in_pin.value

        if raw != self._last_raw:
            self._last_raw = raw
            self._last_change = now  # reset timer on any edge

        # if input has stayed the same long enough, accept it as stable
        if (now - self._last_change) * 1000 >= self.debounce_ms:
            if self._stable != self._last_raw:
                self._stable = self._last_raw

        return self._stable

    def update(self, midi):
        value = self._debounced_value()

        # mirror debounced state to LED if present
        if self.out_pin:
            self.out_pin.value = value

        # Rising edge: beam active -> send NoteOn once
        if value and not self.is_on:
            self.is_on = True
            midi.send(NoteOn(self.note_name, 100))  # velocity 100; tweak if you like
            # print(f"{self.note_name} ON")

        # Falling edge: beam inactive -> send NoteOff once
        if (not value) and self.is_on:
            self.is_on = False
            midi.send(NoteOff(self.note_name, 0))
            # print(f"{self.note_name} OFF")

## Initiate MIDI
midi = adafruit_midi.MIDI(midi_out=usb_midi.ports[1], out_channel=0)

## Define Notes
notes = [
    NoteTrigger(board.GP0,  "E6"),
    NoteTrigger(board.GP1,  "D6"),
    NoteTrigger(board.GP2,  "C6"),
    NoteTrigger(board.GP3,  "A5"),
    NoteTrigger(board.GP4,  "G5"),
    NoteTrigger(board.GP5,  "E5"),
    NoteTrigger(board.GP6,  "D5"),
    NoteTrigger(board.GP7,  "C5"),
    NoteTrigger(board.GP16, "A4"),
    NoteTrigger(board.GP17, "G4"),
    NoteTrigger(board.GP18, "E4"),
    NoteTrigger(board.GP19, "D4"),
    NoteTrigger(board.GP20, "C4"),
]

## Optional LEDs
## notes[0].attachLED(board.GP17)
## notes[1].attachLED(board.GP16)

## Main loop
while True:
    for note in notes:
        note.update(midi)
    time.sleep(0.005)  # 5ms loop; combined with 20ms debounce is snappy and stable
