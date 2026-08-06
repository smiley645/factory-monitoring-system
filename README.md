# Factory Monitoring System

A real-time manufacturing telemetry ingestion, cost allocation, machine health evaluation, and dashboard analytics system.

## Features
- **Live & Batch Data Telemetry Generator**: Generates realistic telemetry streams for 5 manufacturing machines across 3 production lines (`Line A`, `Line B`, `Line C`).
- **Cost Allocation Engine**: Prevents BI double-counting by dynamically allocating daily line operating costs to shift-level machine production runs proportional to unit volume output.
- **Dynamic Machine Health Evaluator**: Automatically triggers alerts for high defect rates (>5%), maintenance overdues (>180 days), and downtime spikes (>30 mins).
- **Execution Driver (`main.py`)**: Supports batch, stream, and single execution modes.

## Quick Start

### 1. Run Batch Simulation Mode
```bash
python main.py --mode batch --days 3
```

### 2. Run Live Telemetry Stream Mode
```bash
python main.py --mode stream --interval 2 --count 5
```

### 3. Run Single Mode with Output Export
```bash
python main.py --mode single --output sample_output.json
```
