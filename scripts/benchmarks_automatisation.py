import os
import shutil
import subprocess
import csv
import json
from estimation_model.benchmarkUtils import BenchmarkUtils

utils = BenchmarkUtils(base_path=os.getcwd())

def get_code_to_evaluate_list(base_path, results_path, category):
    path = os.path.join(base_path, "benchmarks", "code_to_evaluate", category)
    results_category_path = os.path.join(results_path, category)
    
    if not os.path.exists(path):
        print_colored(f"Path does not exist: {path}", "red")
        return []
    code_to_evaluate_list = os.listdir(path)

    # Filter out files that already have a corresponding .json file in results_path
    code_to_evaluate_list = [
        f for f in code_to_evaluate_list
        if not os.path.exists(os.path.join(results_category_path, f.removesuffix(".c") + ".json"))
    ]
    
    return code_to_evaluate_list

def copy_source_code(source, destination):
    shutil.copyfile(source, destination)

def run_benchmark():
    cmd = "./startAllEnergyBenches.rb --skip CodeGen --skip Analysis --skip PlotResults --same-seed 0 benchmarks -v --graph_level_analysis"
    return subprocess.call(cmd, shell=True)

def save_results(code_file, inference_path, results_path, category):
    most_recent_folder = utils.find_most_recent_folder(os.listdir(inference_path))
    if most_recent_folder:
        source = os.path.join(inference_path, most_recent_folder, "energy_data.json")
        destination = os.path.join(results_path, category, code_file.removesuffix(".c") + ".json")
        shutil.copyfile(source, destination)
        utils.print_colored("results: " + source + "\n " + destination, "orange")

def run_objdump(code_file, category):
    output_filename = f"benchmarks/disassembly/{category}/{code_file.removesuffix('.c')}_disassembly.txt"
    utils.print_colored("objdump: " + output_filename, "orange")
    cmd = f"/opt/gcc-arm-none-eabi-10.3-2021.10/bin/arm-none-eabi-objdump -d benchmarks/float_base_template/CodeGen/PendulumEmbeddedSTMProject.elf > {output_filename}"
    subprocess.call(cmd, shell=True)

def parse_filename(filename, category):
    
    """Parse the filename into its respective components."""
    if category == "instructions":
        parts = filename.removesuffix(".json").split("_")
        
        if len(parts) != 5:
            utils.print_colored(f"parsing json instruction skipping unexpected filename format: {filename}", "red")
            return None
        
        data_type, instruction_set, instruction_type, occurrences, dependency = parts
        occurrences = occurrences.replace("op", "")  # Remove 'op' suffix
        dependency = dependency.replace("dep", "")  # Remove 'dep' suffix
        
        return data_type, instruction_set, instruction_type, occurrences, dependency

    elif category == "programs":

        parts = filename.removesuffix(".json").split("_")
        
        if len(parts) != 3:
            utils.print_colored(f"parsing json program skipping unexpected filename format: {filename}", "red")
            return None
        
        data_type, instruction_set, program_id = parts
        program_id = program_id.replace("P", "")  # Remove 'P' prefix

        return data_type, instruction_set, program_id

def benchmarking():
    """Main function to execute benchmarking workflow."""
    base_path = os.getcwd()
    results_path = os.path.join(base_path, "benchmarks", "benchmarks_results")
    
    for category in ["instructions", "programs"]:
        code_to_evaluate_list = get_code_to_evaluate_list(base_path, results_path, category)
        print(f"Files under test ({category}):", code_to_evaluate_list)
        confirm = input("Do you want to proceed with benchmarking these files? (y/n): ")
        if confirm.lower() != "y":
            print("Benchmarking aborted.")
            return
        if not code_to_evaluate_list:
            continue
    
        for code_file in code_to_evaluate_list:
            source = os.path.join(base_path, "benchmarks", "code_to_evaluate", category, code_file)
            destination = os.path.join(base_path, "benchmarks", "float_base_template", "CodeGen", "src", "TPGPrograms.c")
            copy_source_code(source, destination)
            
            if run_benchmark() != 0:
                utils.print_colored(f"startAllEnergyBenches exited with errors, folder: {code_file}", "red")
                return

            inference_path = os.path.join(base_path, "benchmarks", "float_base_template", "inference")
            save_results(code_file, inference_path, results_path, category)
            run_objdump(code_file, category)

def analyse_results():
    base_path = os.getcwd()
    results_path = os.path.join(base_path, "benchmarks", "benchmarks_results")
    h_period_us = round(1/(84), 4)  # 84 MHz (1/84e6)*1e6 = 0.0119 us
    
    for category, headers in [("instructions", ["Data Type", "Instr Set", "Instr Type", "Occ", "Dep", "Seed", "Lat (us)", "Energy (uJ)", "Instr Latency", "Instr CC"]),
                              ("programs", ["Data Type", "Instr Set", "Program Id", "Seed", "Lat (us)", "Energy (uJ)"])]:
        csv_file = os.path.join(results_path, f"{category}_summary.csv")
        category_path = os.path.join(results_path, category)
        data_list = []
        
        for json_filename in os.listdir(category_path):
            if json_filename.endswith(".json"):    
                parsed = parse_filename(json_filename, category)
            if not parsed:
                continue
                
            json_path = os.path.join(category_path, json_filename)
            with open(json_path, 'r') as json_file:
                try:
                    data = json.load(json_file)
                    seed = next(iter(data))  # Extract first key (seed)
                    single_traversal = data[seed].get("singleTraversal", {})
                    latency = single_traversal.get("singleTraversalAverageExecutionTime", "N/A")
                    energy = single_traversal.get("singleTraversalAverageEnergyConsumption", "N/A")
                    data_list.append([*parsed, seed, latency, energy])
                except (json.JSONDecodeError, KeyError):
                    print(f"Skipping invalid JSON file: {json_filename}")
        
        # Sorting the data list based on category
        if category == "instructions":
            data_list.sort(key=lambda x: (x[2], int(x[3])))  # Sort by instruction_type, then occurrences

            # Compute Instr Latency & Instr CC
            for i in range(1, len(data_list)):
                if data_list[i][3] > '1':  # Occurrences > 1
                    prev_latency = float(data_list[i-1][6]) if data_list[i-1][6] != "N/A" else 0
                    curr_latency = float(data_list[i][6]) if data_list[i][6] != "N/A" else 0
                    instr_latency = round(curr_latency - prev_latency,4)
                    instr_CC = round(instr_latency / h_period_us, 4)
                    data_list[i].append(instr_latency)
                    data_list[i].append(instr_CC)
        elif category == "programs":
            data_list.sort(key=lambda x: int(x[2]))  # Sort by program_id
        
        # Writing sorted data to CSV
        with open(csv_file, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(headers)
            writer.writerows(data_list)
        
        utils.print_colored(f"CSV file updated: {category}_summary.csv", "blue")
    
if __name__ == "__main__":
    benchmarking()
    analyse_results()