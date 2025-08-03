#!/bin/bash

# ==============================================================================
# Automated Statistical Analysis Script
#
# This script runs a series of pyinstrument commands for network analysis.
# It iterates through predefined configurations and commands a specified
# number of times, generating a unique, numbered output file for each run.
# ==============================================================================

# --- Configuration ---

# Number of times to run each command
TOTAL_RUNS=50

# Base paths (modify these if your directory structure changes)
BASE_DIR="/home/samuelbarata/labs/big_clos"
NETPRISM_SCRIPT="/home/samuelbarata/netprism/netprism/main.py"

# Common command arguments
TOPOLOGY_FILE="$BASE_DIR/big_clos.clab.yaml"
CERT_FILE="$BASE_DIR/clab-20_5/.tls/ca/ca.pem"

# Arrays for configurations and commands to run
# Add or remove items here to change the scope of the script
CONFIGS=("20_5" "10_2" "2_1")
COMMANDS=("bgp-peers" "sys-info")

# --- Main Execution Logic ---

echo "Starting statistical analysis..."
echo "Total runs per command: $TOTAL_RUNS"
echo "----------------------------------------"

# Main loop for the number of runs (e.g., 1 to 50)
for i in $(seq 1 $TOTAL_RUNS); do
  # Format the iteration number with a leading zero (e.g., 01, 02, ... 50)
  ITERATION_NUM=$(printf "%02d" $i)

  echo ""
  echo ">>> Starting Run #$ITERATION_NUM of $TOTAL_RUNS <<<"

  # Loop through each command type (bgp-peers, sys-info)
  for cmd in "${COMMANDS[@]}"; do

    # Loop through each configuration (20_5, 10_2, 2_1)
    for config in "${CONFIGS[@]}"; do

      # Define the output directory for the current configuration
      OUTPUT_DIR="$BASE_DIR/output/$config"
      # Create the directory if it doesn't already exist
      mkdir -p "$OUTPUT_DIR"

      # Construct the final output filename with the command and iteration number
      # Example: /path/to/output/20_5/bgp-peers_01.json
      OUTPUT_FILE="$OUTPUT_DIR/${cmd}_${ITERATION_NUM}.json"

      echo "  - Running command '$cmd' for config '$config'..."
      echo "    Outputting to: $OUTPUT_FILE"

      # Execute the pyinstrument command with the dynamic parameters
      pyinstrument -r json -o "$OUTPUT_FILE" \
        "$NETPRISM_SCRIPT" \
        --force-terminal \
        -t "$TOPOLOGY_FILE" \
        --cert-file "$CERT_FILE" \
        --inv-filter "${config}=yes" \
        "$cmd" > /dev/null 2>&1

    done
  done
done

echo ""
echo "----------------------------------------"
echo "Analysis complete. All runs finished."
