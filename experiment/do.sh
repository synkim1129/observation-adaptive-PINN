#!/bin/bash

loadindex=240
shiftphase="2.5*np.pi/4"
shiftphase_safe=$(echo "$shiftphase" | sed 's/\//_/g')
expname="diff1000ep$loadindex"

# Base paths
BASE_DIR="data/$expname"
JUST_DIR="$BASE_DIR/just"
SHIFT_DIR="$BASE_DIR/shift_$shiftphase_safe"
shiftn="shift_$shiftphase_safe"

# Check and create base directories
mkdir -p "$JUST_DIR"
mkdir -p "$SHIFT_DIR"

# Original file
just_FILE="just_5p.py"
justexp_FILE="just_now.py"
sed "s/expname/$expname/" $just_FILE > $justexp_FILE

# Run modified file
python3 $justexp_FILE --mu=1.7894e-05 --rho=1.225 --dt=4 --load_index=$loadindex --load_date_time="2024-11-19 18:26:48" --average_sequence_length=30000 --n_forcing=10

find_FILE="findtargetfreq_tosh.py"
findexp_FILE="findtargetfreq_now.py"
sed "s/expname/$expname/" $find_FILE > $findexp_FILE

output=$(python3 $findexp_FILE)
targetfreq=$(echo "$output" | grep -oP "TARGET_FREQ=\K.*")
echo "Target Frequency: $targetfreq"

shift_FILE="shift_tosh.py"
shift1_FILE="imsi_shift.py"
shift2_FILE="imsi2_shift.py"
shift3_FILE="shift_now.py"
sed "s/expname/$expname/" $shift_FILE > $shift1_FILE
sed "s/targetfreq/$targetfreq/" $shift1_FILE > $shift2_FILE
sed "s|shiftphase|$shiftphase|" $shift2_FILE > $shift3_FILE

rm -rf imsi_shift.py imsi2_shift.py
python3 $shift3_FILE

forc_FILE="forcing_5p.py"
forc1_FILE="imsi_forcing.py"
forcexp_FILE="forcing_now.py"
sed "s/expname/$expname/" $forc_FILE > $forc1_FILE
sed "s|shiftname|$shiftn|" $forc1_FILE > $forcexp_FILE

rm -rf imsi_forcing.py

python3 $forcexp_FILE --mu=1.7894e-05 --rho=1.225 --dt=4 --load_index=$loadindex --load_date_time="2024-11-19 18:26:48" --average_sequence_length=30000 --n_forcing=10
