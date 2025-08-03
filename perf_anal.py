import os
import csv
import json
import re

def find_function_time(node, function_name):
    """
    Recursively searches through the nested dictionary for a specific function name
    and returns its 'time' value.

    Args:
        node (dict): The current node (frame) in the call stack tree.
        function_name (str): The name of the function to find.

    Returns:
        float or None: The time value of the found function, or None if not found.
    """
    # Check if the current node is the one we're looking for
    if node.get('function') == function_name:
        return node.get('time')

    # If not, search in its children
    if 'children' in node and isinstance(node['children'], list):
        for child in node['children']:
            result = find_function_time(child, function_name)
            # If we found the function in a child, return the result immediately
            if result is not None:
                return result

    # If we've searched all children and haven't found it, return None
    return None

def extract_data_from_files(root_folder, output_csv_file):
    """
    Traverses a directory, extracts specific fields from JSON files,
    and writes the data to a CSV file.

    Args:
        root_folder (str): The path to the root directory to start traversal.
        output_csv_file (str): The path to the CSV file to save the results.
    """
    file_pattern = re.compile(r'(sys-info|bgp-peers)_(\d+)\.json')

    with open(output_csv_file, 'w', newline='') as csvfile:
        csv_writer = csv.writer(csvfile)

        # Define the full header for the CSV file
        header = [
            'file_type', 'folder', 'execution_id', 'duration',
            'root_frame_time', 'root_child_time', 'bgp_peers_time',
            'sys_info_time', 'run_time', 'print_report_time', 'print_table_time'
        ]
        csv_writer.writerow(header)

        for subdir, _, files in os.walk(root_folder):
            for filename in files:
                match = file_pattern.match(filename)
                if match:
                    file_type = match.group(1)
                    execution_id = match.group(2)
                    folder_name = os.path.basename(subdir)

                    file_path = os.path.join(subdir, filename)

                    try:
                        with open(file_path, 'r') as f:
                            data = json.load(f)
                    except (json.JSONDecodeError, FileNotFoundError) as e:
                        print(f"Could not read or parse {file_path}: {e}")
                        continue

                    # Safely extract top-level and nested data using .get()
                    duration = data.get('duration')
                    root_frame = data.get('root_frame', {})
                    root_frame_time = root_frame.get('time')

                    # Safely get the first child's time
                    root_children = root_frame.get('children', [])
                    root_child_time = None
                    if root_children and isinstance(root_children, list) and len(root_children) > 0:
                        root_child_time = root_children[0].get('time')

                    # Recursively find the time for specific functions
                    # The function name to search for depends on the file type
                    target_function = 'bgp_peers' if file_type == 'bgp-peers' else 'sys_info'
                    bgp_peers_time = find_function_time(root_frame, 'bgp_peers')
                    sys_info_time = find_function_time(root_frame, 'sys_info')
                    run_time = find_function_time(root_frame, 'run')
                    print_report_time = find_function_time(root_frame, 'print_report')
                    print_table_time = find_function_time(root_frame, 'print_table')

                    # Assemble the row data
                    row_data = [
                        file_type, folder_name, execution_id, duration,
                        root_frame_time, root_child_time, bgp_peers_time,
                        sys_info_time, run_time, print_report_time, print_table_time
                    ]

                    csv_writer.writerow(row_data)

    print(f"Data extraction complete. Results saved to '{output_csv_file}'")

if __name__ == "__main__":
    root_directory = 'output'
    if not os.path.exists(root_directory):
        exit(1)

    csv_output_filename = 'output.csv'
    extract_data_from_files(root_directory, csv_output_filename)
