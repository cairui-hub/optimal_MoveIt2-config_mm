import os
import re
import sys
import pandas as pd

# Column names (22 metrics)
metric_names = [
    "average_waypoint_distance",
    "final_path_avg_condition_number",
    "final_path_avg_min_singular_value",
    "final_path_clearance",
    "final_path_correct",
    "final_path_length",
    "final_path_max_condition_number",
    "final_path_min_min_singular_value",
    "final_path_smoothness",
    "final_path_time",
    "path_plan_avg_condition_number",
    "path_plan_avg_min_singular_value",
    "path_plan_clearance",
    "path_plan_correct",
    "path_plan_length",
    "path_plan_max_condition_number",
    "path_plan_min_min_singular_value",
    "path_plan_smoothness",
    "path_plan_time",
    "process_time",
    "solved",
    "time"
]

# Regular expressions for matching motion, scene, planner, and data blocks
scene_pattern = re.compile(r"scene_name:\s*(\w+)_(?:tr|vr)")
motion_pattern = re.compile(r"Experiment (?P<robot_tag>TR|VR)start_(?:tr|vr)_(?P<motion_id>motion\d+)")
planner_pattern = re.compile(r"^(\w+)\s+\(ompl\)")
data_block_pattern = re.compile(
    r"([-+]?(?:\d*\.\d+(?:[eE][-+]?\d+)?|inf|nan)|true|false)(?=\s*;|\s*$)",
    re.IGNORECASE
)



# Container for all parsed rows
rows = []

# Input log directory from command-line arguments
log_dir = sys.argv[1]

# Function to parse metric data starting from a given index until the end marker is found.
def parse_until_end_of_block(index, lines, end_marker="."):
    run_results = []
    i = 1
    while index + i < len(lines):
        line = lines[index + i].strip()
        if line == end_marker:
            break
        if data_block_pattern.match(line):
            raw_values = line.strip("; ").split(";")
            values = [safe_convert(v.strip()) for v in raw_values]

            # For incomplete planner results, pad missing metric values with None to ensure proper alignment
            if len(values) < len(metric_names):
                padding = [None] * (len(metric_names) - len(values))
                values = padding + values
            
            run_results.append(values)
        i += 1
    return run_results

# Function to safely convert a value to a float or handle errors
def safe_convert(value):
    if value.lower() == "true":
        return 1
    elif value.lower() == "false":
        return 0
    # Check for extremely large values before attempting float conversion
    if value in {"1.79769e+308", "inf"}:
        return None  # Handle extremely large values directly
    try:
        return float(value)
    except ValueError:
        return None  # In case the value is not valid

# Iterate through all .log files in the given directory
for filename in os.listdir(log_dir):
    if filename.endswith(".log"):
        with open(os.path.join(log_dir, filename), "r") as file:
            lines = file.readlines()

            motion = scene = planner = None
            index = 0

            while index < len(lines):
                line = lines[index]

                # Match scene name
                scene_match = scene_pattern.search(line)
                if scene_match:
                    scene = scene_match.group(1)

                # Match motion name
                motion_match = motion_pattern.search(line)
                if motion_match:
                    robot_tag = motion_match.group("robot_tag")
                    motion = motion_match.group("motion_id")

                # Match planner name
                planner_match = planner_pattern.match(line.strip())
                if planner_match:
                    planner = planner_match.group(1)

                    # Parse until a specific end marker is reached
                    metrics_per_run = parse_until_end_of_block(index, lines, end_marker=".")
                    for run_metrics in metrics_per_run:
                        rows.append([scene, motion, planner] + run_metrics)

                index += 1

# Convert the rows into a pandas DataFrame
df = pd.DataFrame(rows, columns=["scene", "motion", "planner"] + metric_names)

# Define a custom order for the 'scene' column
scene_order = ["os", "sr", "dr"]
df["scene"] = pd.Categorical(df["scene"], categories=scene_order, ordered=True)

# Define a custom order for the 'planner' column
planner_order = ["PDST", "EST", "ProjEST", "BiEST", "RRT", "RRTConnect", "RRTstar", "TRRT", "BiTRRT", "LBTRRT", "STRIDE", "FMT", "BFMT", 
"PRM", "LazyPRM", "PRMstar", "LazyPRMstar", "SBL", "SPARS", "SPARStwo", "KPIECE", "BKPIECE", "LBKPIECE"]
df["planner"] = pd.Categorical(df["planner"], categories=planner_order, ordered=True)

# Sort the final DataFrame by scene, then motion, then planner
df.sort_values(by=["scene", "motion", "planner"], inplace=True)

# Extract key metrics for focused analysis
analysis_metrics = [
    "solved",
    "time",
    "final_path_length",
    "final_path_smoothness",
    "final_path_avg_condition_number"
]
df_analysis = df[["scene", "motion", "planner"] + analysis_metrics].copy()

# Rename selected columns for clarity in analysis
df_analysis.rename(columns={
    "final_path_length": "path_length",
    "final_path_smoothness": "path_smoothness",
    "final_path_avg_condition_number": "avg_condition_number"
}, inplace=True)

# Save both full data and analysis subset to an Excel file with two sheets
with pd.ExcelWriter(f'benchmark_results_{robot_tag}.xlsx') as writer:
    df.to_excel(writer, sheet_name="raw_data", index=False)
    df_analysis.to_excel(writer, sheet_name="analysis_data", index=False)

print("Data parsing complete. Results saved to Excel with two sheets.")