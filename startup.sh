#!/bin/bash
# Laser Harp Auto-Start Script
# Place this file at: /home/pi/startup.sh
# Make executable with: chmod +x /home/pi/startup.sh

# Wait for system to fully boot
sleep 10

# Start FluidSynth in background
echo "Starting FluidSynth..."
nohup fluidsynth -a pulseaudio -m alsa_seq -p "FLUID Synth" /home/pi/soundfonts/Keyboard_Cat.sf2 \
  > /home/pi/fluidsynth.log 2>&1 &

# Wait for FluidSynth to initialize
sleep 5

# Auto-connect MIDI when Pico appears
echo "Waiting for Pico connection..."
for i in {1..30}; do
    # Check if Pico is connected (look for a new client)
    PICO_CLIENT=$(aconnect -l | grep -E "client [0-9]+:" | grep -v "kernel\|FLUID\|System" | head -1 | grep -o "client [0-9]*" | cut -d' ' -f2)
    FLUID_CLIENT=$(aconnect -l | grep "FLUID Synth" | head -1 | grep -o "client [0-9]*" | cut -d' ' -f2)
    
    if [ ! -z "$PICO_CLIENT" ] && [ ! -z "$FLUID_CLIENT" ]; then
        echo "Connecting Pico (client $PICO_CLIENT) to FluidSynth (client $FLUID_CLIENT)..."
        aconnect ${PICO_CLIENT}:0 ${FLUID_CLIENT}:0
        echo "Laser Harp ready!"
        break
    fi
    
    echo "Attempt $i/30: Waiting for Pico..."
    sleep 2
done

echo "Startup script completed. Check /home/pi/fluidsynth.log for FluidSynth status."