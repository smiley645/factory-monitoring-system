"""
Primary Execution Driver & Pipeline Trigger for Factory Monitoring System.
Usage:
    python main.py --mode batch --days 3
    python main.py --mode stream --interval 2 --count 5
    python main.py --mode single
"""

import sys
import time
import json
import argparse
import logging
from pathlib import Path
from datetime import datetime, timezone

import config
from generator.data_generator import generate_live_telemetry_event, generate_batch_telemetry
from preprocessing.preprocess import clean_and_allocate

# Setup Logger
def setup_logging(verbose: bool = False):
    """
    Configures application logging to file and console.
    """
    log_level = logging.DEBUG if verbose else logging.INFO
    logger = logging.getLogger("factory_monitoring")
    logger.setLevel(log_level)
    logger.handlers = []  # Clear previous handlers

    # File Handler
    file_handler = logging.FileHandler(config.LOG_FILE_PATH, encoding="utf-8")
    file_formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Stream Handler
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_formatter = logging.Formatter("[%(levelname)s] %(message)s")
    stream_handler.setFormatter(stream_formatter)
    logger.addHandler(stream_handler)

    return logger


def run_single_mode(logger: logging.Logger, output_path: str = None) -> dict:
    """
    Runs a single telemetry generation, preprocessing, and cost allocation cycle.
    """
    logger.info("⚡ Running Single Telemetry Cycle...")
    raw_payload = generate_live_telemetry_event()
    processed_payload = clean_and_allocate(raw_payload)

    summary = processed_payload["summary"]
    logger.info("✅ Single Cycle Completed Successfully!")
    logger.info(f"   • Total Units Produced: {summary['total_units_produced']}")
    logger.info(f"   • Total Defects: {summary['total_defect_count']} ({summary['factory_defect_rate_pct']}%)")
    logger.info(f"   • Total Downtime: {summary['total_downtime_minutes']} mins")
    logger.info(f"   • Total Allocated Cost: ${summary['total_allocated_cost']:,.2f}")

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(processed_payload, f, indent=2)
        logger.info(f"📁 Processed payload saved to: {output_path}")

    return processed_payload


def run_batch_mode(logger: logging.Logger, num_days: int = 1, output_path: str = None) -> dict:
    """
    Runs multi-day historical batch simulation and cost allocation pipeline.
    """
    logger.info(f"📊 Running Batch Simulation for {num_days} day(s)...")
    raw_payload = generate_batch_telemetry(num_days=num_days)
    processed_payload = clean_and_allocate(raw_payload)

    summary = processed_payload["summary"]
    logger.info("✅ Batch Simulation Completed Successfully!")
    logger.info(f"   • Generated Runs: {summary['total_runs']}")
    logger.info(f"   • QC Defect Logs: {summary['total_qc_logs']}")
    logger.info(f"   • Total Units Produced: {summary['total_units_produced']}")
    logger.info(f"   • Factory Defect Rate: {summary['factory_defect_rate_pct']}%")
    logger.info(f"   • Total Downtime: {summary['total_downtime_minutes']} mins")
    logger.info(f"   • Total Allocated Operating Cost: ${summary['total_allocated_cost']:,.2f}")

    # Display dynamic machine health summary
    logger.info("🏭 Machine Health Overview:")
    for m in processed_payload["machines"]:
        alerts_str = f" - Alerts: {', '.join(m['active_alerts'])}" if m["active_alerts"] else ""
        logger.info(f"   [{m['machine_id']}] {m['machine_name']} ({m['line_id']}): {m['status_badge']}{alerts_str}")

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(processed_payload, f, indent=2)
        logger.info(f"📁 Batch payload saved to: {output_path}")

    return processed_payload


def run_stream_mode(logger: logging.Logger, interval: int = 5, count: int = 0):
    """
    Runs continuous real-time telemetry stream simulator.
    """
    logger.info(f"🔄 Starting Live Telemetry Stream (Interval: {interval}s, Iterations: {'Infinite' if count <= 0 else count})...")
    iteration = 0
    try:
        while True:
            iteration += 1
            timestamp_str = datetime.now(timezone.utc).strftime("%H:%M:%S")
            logger.info(f"\n--- [Tick #{iteration} at {timestamp_str} UTC] ---")
            
            raw_payload = generate_live_telemetry_event()
            processed = clean_and_allocate(raw_payload)
            s = processed["summary"]
            
            logger.info(
                f"Tick #{iteration} | Units: {s['total_units_produced']} | "
                f"Defects: {s['total_defect_count']} ({s['factory_defect_rate_pct']}%) | "
                f"Downtime: {s['total_downtime_minutes']}m | Cost: ${s['total_allocated_cost']:,.2f}"
            )

            if count > 0 and iteration >= count:
                logger.info(f"🏁 Completed specified {count} stream iteration(s). Stopping stream.")
                break

            time.sleep(interval)
    except KeyboardInterrupt:
        logger.info("\n🛑 Stream stopped by user (KeyboardInterrupt).")


def main():
    parser = argparse.ArgumentParser(description="Factory Monitoring System - Execution Driver")
    parser.add_argument(
        "--mode",
        choices=["single", "batch", "stream"],
        default="batch",
        help="Pipeline execution mode: single, batch, or stream (default: batch)"
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=config.UPDATE_INTERVAL_SECONDS,
        help="Update interval in seconds for stream mode (default: 5)"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=1,
        help="Number of days to simulate in batch mode (default: 1)"
    )
    parser.add_argument(
        "--count",
        type=int,
        default=0,
        help="Number of stream iterations (0 for continuous loop)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Optional path to output JSON file"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable detailed debug logs"
    )

    args = parser.parse_args()
    logger = setup_logging(verbose=args.verbose)

    logger.info("==================================================")
    logger.info("🏭 Factory Monitoring System - Pipeline Driver")
    logger.info("==================================================")

    if args.mode == "single":
        run_single_mode(logger, output_path=args.output)
    elif args.mode == "batch":
        run_batch_mode(logger, num_days=args.days, output_path=args.output)
    elif args.mode == "stream":
        run_stream_mode(logger, interval=args.interval, count=args.count)


if __name__ == "__main__":
    main()
