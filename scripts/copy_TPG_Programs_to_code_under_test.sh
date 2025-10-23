#!/bin/bash

# Define source and destination base directories
SRC_BASE="TPG/TPG_programs_float_base"
DEST_BASE="benchmarks/code_to_evaluate"

# Ensure destination directory exists
mkdir -p "$DEST_BASE"

# Find all matching files and copy them to the destination
to_copy=$(find "$SRC_BASE" -type f -path "*/CodeGen/src/TPGPrograms.c")
echo "$to_copy"

for file in $to_copy; do
    # Extract PX number from path
    PX=$(echo "$file" | sed -n 's|.*/float_base_\(P[0-9]\+\)/.*|float_base_\1|p')
    echo "$PX"
    
    if [[ -n "$PX" ]]; then
        # Define destination file path
        DEST_FILE="$DEST_BASE/${PX}.c"
        
        # Copy file
        cp "$file" "$DEST_FILE"
        echo "Copied $file -> $DEST_FILE"
    fi
done