#!/bin/bash

# overseerd.sh - The Autonomous Monitor
# Tracks RAM/Storage and Auto-Optimizes

DATA_FILE="/Users/cashie/Overseer/data.json"
LOG_FILE="/Users/cashie/Overseer/overseerd.log"
RAM_THRESHOLD=85

echo "OVERSEERD: INITIALIZING_ENGINE..." >> "$LOG_FILE"

while true; do
    # --- RAM Calculation ---
    PAGE_SIZE=$(pagesize)
    VM_STATS=$(vm_stat)
    
    FREE_PAGES=$(echo "$VM_STATS" | grep "Pages free" | awk '{print $NF}' | sed 's/\.//')
    ACTIVE_PAGES=$(echo "$VM_STATS" | grep "Pages active" | awk '{print $NF}' | sed 's/\.//')
    WIRED_PAGES=$(echo "$VM_STATS" | grep "Pages wired" | awk '{print $NF}' | sed 's/\.//')
    COMPRESSED_PAGES=$(echo "$VM_STATS" | grep "Pages occupied by compressor" | awk '{print $NF}' | sed 's/\.//')
    INACTIVE_PAGES=$(echo "$VM_STATS" | grep "Pages inactive" | awk '{print $NF}' | sed 's/\.//')

    TOTAL_USED_GB=$(echo "scale=2; ($ACTIVE_PAGES + $WIRED_PAGES + $COMPRESSED_PAGES) * $PAGE_SIZE / 1024 / 1024 / 1024" | bc)
    TOTAL_FREE_GB=$(echo "scale=2; ($FREE_PAGES + $INACTIVE_PAGES) * $PAGE_SIZE / 1024 / 1024 / 1024" | bc)
    RAM_PERCENT=$(echo "scale=0; ($TOTAL_USED_GB / ($TOTAL_USED_GB + $TOTAL_FREE_GB)) * 100" | bc)

    # --- Storage Calculation ---
    DISK_INFO=$(df -h / | tail -1)
    DISK_AVAIL=$(echo "$DISK_INFO" | awk '{print $4}' | sed 's/Gi//')
    DISK_PERCENT=$(echo "$DISK_INFO" | awk '{print $5}' | sed 's/%//')

    # --- Real-Time Telemetry (Phase 4) ---
    CPU_LOAD=$(top -l 1 | grep "CPU usage" | awk '{print $3}' | sed 's/%//')
    PROC_COUNT=$(ps -Ax | wc -l | xargs)

    # --- Heuristic Threshold (Phase 4) ---
    # If CPU is very high (>80%), lower RAM threshold to be more aggressive
    DYNAMIC_THRESHOLD=$RAM_THRESHOLD
    if (( $(echo "$CPU_LOAD > 80" | bc -l) )); then
        DYNAMIC_THRESHOLD=75
    fi

    # --- Write JSON State ---
    TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')
    cat <<EOF > "$DATA_FILE"
{
    "timestamp": "$TIMESTAMP",
    "ram": {
        "used_gb": "$TOTAL_USED_GB",
        "free_gb": "$TOTAL_FREE_GB",
        "percent": $RAM_PERCENT,
        "threshold": $DYNAMIC_THRESHOLD
    },
    "storage": {
        "avail_gb": "$DISK_AVAIL",
        "percent": $DISK_PERCENT
    },
    "telemetry": {
        "cpu_load": "$CPU_LOAD",
        "proc_count": $PROC_COUNT
    }
}
EOF

    # --- Auto-Optimization Logic ---
    if [ "$RAM_PERCENT" -gt "$DYNAMIC_THRESHOLD" ]; then
        if [ "$OVERSEER_ALLOW_PURGE" = "1" ]; then
            echo "[$TIMESTAMP] RAM_THRESHOLD_EXCEEDED: TRIGGERING_PURGE" >> "$LOG_FILE"
            sudo purge
            echo "[$TIMESTAMP] PURGE_COMPLETE" >> "$LOG_FILE"
        else
            echo "[$TIMESTAMP] RAM_THRESHOLD_EXCEEDED: PURGE_SKIPPED (OBSERVE_ONLY_MODE)" >> "$LOG_FILE"
        fi
    fi

    sleep 10
done
