import os
import json
import re
from datetime import datetime
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error
from estimation_model.spearman import Spearman
import math 
from estimation_model.fidelity import Fidelity
from matplotlib.cm import get_cmap
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


class BenchmarkUtils:
    def __init__(self, base_path):
        self.base_path = base_path

    def find_most_recent_folder(self, folder_list: list) -> str | None:
        """Finds the most recent folder based on its date-formatted name."""
        date_format = "%Y-%m-%d_%H-%M-%S"
        date_folders = []
        
        for folder in folder_list:
            try:
                folder_date = datetime.strptime(folder, date_format)
                date_folders.append((folder_date, folder))
            except ValueError:
                print_colored(f"Skipping folder {folder}: Incorrect date format.", "red")
                continue
        
        if not date_folders:
            print("No valid date-formatted folders found.")
            return None
    
        most_recent_folder = max(date_folders, key=lambda x: x[0])[1]
        return most_recent_folder

    # assemble base_folder, folder_name, inference, date, energy_data2.json into a file path (if possible)
    def construct_file_path(self, base_folder, folder_name, sub_dir):
        # Construct the full path dynamically using base_folder
        tpg_folder_path = os.path.join(self.base_path, base_folder, folder_name, sub_dir)
        
        if not os.path.exists(tpg_folder_path):
            self.print_colored(f"Path does not exist: {tpg_folder_path}", "red")
            return None
        
        folder_listdir = os.listdir(tpg_folder_path)
        if not folder_listdir:
            self.print_colored(f"No subfolders found in: {tpg_folder_path}", "red")
            return None
        
        most_recent_folder = self.find_most_recent_folder(folder_listdir)
        if not most_recent_folder:
            return None
        
        inference_file_path = os.path.join(tpg_folder_path, most_recent_folder, "energy_data.json")
        return inference_file_path

    # open json, fetch_data, round values to the 4th, return dictionnary
    def fetch_data(self, file_path):
        try:
            with open(file_path, 'r') as file:
                data = json.load(file)

                # Recursive function to round values to 4 decimal places in the dictionary
                def round_values(d):
                    for key, value in d.items():
                        if isinstance(value, dict):
                            # Recursively round nested dictionaries
                            round_values(value)
                        elif isinstance(value, float):
                            # Round floats to 4 decimal places
                            d[key] = round(value, 4)
    
                # Round all the relevant float values in the data dictionary
                round_values(data)

                return data
        except FileNotFoundError:
            self.print_colored(f"File not found: {file_path}", "red")
            return {}
        except json.JSONDecodeError:
            self.print_colored(f"Error decoding JSON from file: {file_path}", "red")
            return {}


    def print_folder_data(self, folder_name, data_dict, print_all=False):
        data = data_dict.get(folder_name, {})
        if not data:
            self.print_colored(f"No data found for folder: {folder_name}", "red")
            return
        
        if print_all:
            print(json.dumps(data, indent=4))
        else:
            summary_data = data.get('summary', {})
            print(f"{folder_name} summary data:")
            print(json.dumps(summary_data, indent=4))


    # function to import the instruction level benchmarks 
    # -> retrieves summary section of last inference to date YYYY/MM/DD_HH/MM/SS folder for each operation folder 

    # "singleInstruction": {
    #   "singleInstructionExecutionTime": 809.96,
    #   "singleInstructionExecutionTimeUnit": "ns",
    #   "singleInstructionstdDevExecutionTime": 0.0,
    #   "singleInstructionEnergyConsumption": 68.52,
    #   "singleInstructionEnergyConsumptionUnit": "nJ",
    #   "singleInstructionstdDevEnergyConsumption": 1.0229
    # }

    def import_instruction_level_measurements(self, instructions_folder_path):
   
        # Check if the instructions_folder_path directory exists
        if not os.path.exists(instructions_folder_path):
            self.print_colored(f"Error: The instructions_folder_path does not exist: {instructions_folder_path}", "red")
            exit(1)

        # Get the list of subfolders (X, Y, Z, etc.) in the instructions_folder_path folder
        subfolders = [item for item in os.listdir(instructions_folder_path) if os.path.isdir(os.path.join(instructions_folder_path, item))]

        # Create a dictionary to store the single_instruction sections from energy_data.json
        dic_instruction_level_measurements = {}

        # Loop through each subfolder (X, Y, Z)
        for subfolder in subfolders:
            # Construct the path to the inference folder (e.g., instructions_folder_path/X/inference)
            inference_path = os.path.join(instructions_folder_path, subfolder, "inference")

            if os.path.exists(inference_path) and os.path.isdir(inference_path):
                # Use BenchmarkUtils to find the most recent folder inside the inference folder
                most_recent_folder = self.find_most_recent_folder(os.listdir(inference_path))

                if most_recent_folder:
                    # Path to the energy_data.json file
                    energy_data_path = os.path.join(inference_path, most_recent_folder, "energy_data.json")

                    if os.path.exists(energy_data_path):
                        # Open and load the energy_data.json file
                        with open(energy_data_path, "r") as file:
                            energy_data = json.load(file)
                        
                        # Extract the 'singleInstruction' section from the energy_data.json file
                        if 'summary' in energy_data and 'singleInstruction' in energy_data['summary']:
                            # singleInstruction is a key, it can be referenced direclty
                            dic_instruction_level_measurements[subfolder] = energy_data['summary']['singleInstruction']
                        else:
                            self.print_colored(f"No 'singleInstruction' section found in {energy_data_path}", "red")
                    else:
                        self.print_colored(f"energy_data.json not found in {inference_path}", "red")
                else:
                    self.print_colored(f"No recent folder found in {inference_path}", "red")
            else:
                self.print_colored(f"Inference path does not exist or is not a directory for {subfolder}", "red")

        return dic_instruction_level_measurements


    # shape of Graph traversal informations

    # "1059961393" : 
	# {
	# 	"nbEvaluatedPrograms" : 11,
	# 	"nbEvaluatedTeams" : 6,
	# 	"nbExecutionForEachInstr" : 
	# 	{
	# 		"0" : 9,
	# 		"1" : 3,
	# 		"2" : 7,
	# 		"3" : 6,
	# 		"4" : 4
	# 	}
	# }

    # def bind_dataType_instrSet_to_seed(data: dic, dataType_instrSet: str):
    #     binded_data = {}
    #     for key in data:
    #         binded_data[(dataType_instrSet, key)] = data[key]
    #     return binded_data

    def import_graph_traversal_informations(self, tpg_folder_path):

        # Check if the tpg_folder_path directory exists
        if not os.path.exists(tpg_folder_path):
            self.print_colored(f"Error: The tpg_folder_path does not exist: {tpg_folder_path}", "red")
            exit(1)

        # Initialize an empty dictionary to store traversal information
        dic_graph_traversal_informations = {}

        # Get the list of subfolders (X, Y, Z, etc.) in the tpg folder
        subfolders = [item for item in os.listdir(tpg_folder_path) if os.path.isdir(os.path.join(tpg_folder_path, item))]

        # Loop through each subfolder (X, Y, Z)
        for subfolder in subfolders:
            self.print_colored("importing " + str(subfolder), "blue")
            json_file_path = os.path.join(tpg_folder_path, subfolder, 'training', 'executionInfos.json')

            # Check if the JSON file exists
            if os.path.exists(json_file_path):
                try:
                    # Open and read the JSON file
                    with open(json_file_path, 'r') as file:
                        data = json.load(file)

                        # seed: {nbEvalProg, nbEvalTeams, ...} -> (double_base, seed): {nbEvalProg, nbEvalTeams, ...}
                        binded_data = (lambda data, dataType_instrSet: {(dataType_instrSet, key): value for key, value in data.items()})(data, subfolder)

                        for values in binded_data.values():
                            # convert string to list of int 
                            values['traceTeamIds']  = [int(item) for item in values.get('traceTeamIds').split(", ")]    

                        # Update dic_graph_traversal_informations with data from the current file
                        dic_graph_traversal_informations.update(binded_data)
                except Exception as e:
                    self.print_colored(f"Error reading {json_file_path}: {e}", "red")
            else:
                self.print_colored(f"No executionInfos.json found in {json_file_path}.", "red")

        return dic_graph_traversal_informations


    # Shape of graph traversal measurements

    # "1125898167": {
    #     "singleTraversal": {
    #     "singleTraversalAverageExecutionTime": 71.6283,
    #     "singleTraversalStdDevExecutionTime": 0.0,
    #     "singleTraversalexecutionTimeUnit": "us",
    #     "singleTraversalAverageEnergyConsumption": 7.1353,
    #     "singleTraversalPooledstdDevEnergyConsumption": 2.9851,
    #     "singleTraversalEnergyConsumptionUnit": "uJ"
    #     }
    # }

    def import_graph_traversal_measurements(self, tpg_folder_path):

        # Initialize an empty dictionary to store traversal measurements
        dic_graph_traversal_measurements = {}

        # Get the list of subfolders (X, Y, Z, etc.) in the graph_traversal_informations folder
        subfolders = [item for item in os.listdir(tpg_folder_path) if os.path.isdir(os.path.join(tpg_folder_path, item))]

        # Loop through each subfolder (X, Y, Z)
        for subfolder in subfolders:

            # Construct the path to the inference folder (e.g., tpg_folder_path/X/inference)
            inference_path = os.path.join(tpg_folder_path, subfolder, "inference")

            if os.path.exists(inference_path) and os.path.isdir(inference_path):
                # Use BenchmarkUtils to find the most recent folder inside the inference folder
                most_recent_folder = self.find_most_recent_folder(os.listdir(inference_path))

                if most_recent_folder:
                    # Path to the energy_data.json file
                    energy_data_path = os.path.join(inference_path, most_recent_folder, "energy_data.json")

                    if os.path.exists(energy_data_path):
                        # Open and load the energy_data.json file
                        with open(energy_data_path, "r") as file:
                            energy_data = json.load(file)
                            
                        # singleTraversal in the value under the key: seed_number. It is itself a dic
                        for seed_number, seed_data in energy_data.items():
                            if 'singleTraversal' in seed_data:
                                # Store data by seed number and subfolder
                                dic_graph_traversal_measurements[(subfolder, seed_number)] = seed_data['singleTraversal']
                            else:
                                self.print_colored(f"No 'singleTraversal' section found for seed {seed_number} in {energy_data_path}", "red")
                    else:
                        self.print_colored(f"energy_data.json not found in {inference_path}", "red")
                else:
                    self.print_colored(f"No recent folder found in {inference_path}", "red")
            else:
                self.print_colored(f"Inference path does not exist or is not a directory for {subfolder}", "red")

        # rescale data from graph traversal measurements
        if dic_graph_traversal_measurements:
            for key in dic_graph_traversal_measurements:
                # time
                dic_graph_traversal_measurements[key]['singleTraversalAverageExecutionTime'] = \
                    round(dic_graph_traversal_measurements[key]['singleTraversalAverageExecutionTime'] * 1000, 4)
                dic_graph_traversal_measurements[key]['singleTraversalStdDevExecutionTime'] = \
                    round(dic_graph_traversal_measurements[key]['singleTraversalStdDevExecutionTime'] * 1000, 4) 
                dic_graph_traversal_measurements[key]['singleTraversalexecutionTimeUnit'] = "ns"
                
                # energy
                dic_graph_traversal_measurements[key]['singleTraversalAverageEnergyConsumption'] = \
                    round(dic_graph_traversal_measurements[key]['singleTraversalAverageEnergyConsumption'] * 1000, 4)
                dic_graph_traversal_measurements[key]['singleTraversalStdDevEnergyConsumption'] = \
                    round(dic_graph_traversal_measurements[key]['singleTraversalStdDevEnergyConsumption'] * 1000, 4)
                dic_graph_traversal_measurements[key]['singleTraversalEnergyConsumptionUnit'] = "nJ"

        return dic_graph_traversal_measurements

    # retrieve TPG infos from JSON file generated by executionInfos 
    def import_tpg_infos(self, tpg_folder_path):
        # Initialize an empty dictionary to store tpg infos
        dic_tpg_infos = {}

        # Get the list of subfolders (X, Y, Z, etc.) in the tpg_folder_path folder
        subfolders = [item for item in os.listdir(tpg_folder_path) if os.path.isdir(os.path.join(tpg_folder_path, item))]

        # Loop through each subfolder (X, Y, Z)
        for subfolder in subfolders:
            # Construct the path to the training folder (e.g., tpg_folder_path/X/training)
            training_path = os.path.join(tpg_folder_path, subfolder, "training")

            if os.path.exists(training_path) and os.path.isdir(training_path):
                # Path to the tpgInfos.json file
                tpg_infos_path = os.path.join(training_path, "tpgInfos.json")

                if os.path.exists(tpg_infos_path):
                    # Open and load the tpgInfos.json file
                    with open(tpg_infos_path, "r") as file:
                        tpg_data = json.load(file)

                    # Ensure subfolder exists in dic_tpg_infos
                    dic_tpg_infos[subfolder] = {}

                    for teamNumber, nbOutgoingEdges in tpg_data.get("tpg", {}).items():
                        # Store data in dic_tpg_infos
                        dic_tpg_infos[subfolder][teamNumber] = nbOutgoingEdges
                else:
                    self.print_colored(f"tpgInfos.json not found in {training_path}", "red")
            else:
                self.print_colored(f"Training path does not exist or is not a directory for {subfolder}", "red")

        # Return the dictionary
        return dic_tpg_infos



    def print_colored(self, text: str, color_name: str) -> None:
        """Prints text in a given color."""
        color_dict = {
            "orange": "\033[38;2;255;165;0m",
            "red": "\033[38;2;255;0;0m",
            "green": "\033[38;2;0;255;0m",
            "blue": "\033[38;2;0;0;255m",
            "yellow": "\033[38;2;255;255;0m",
        }
        
        
        color_code = color_dict.get(color_name.lower(), "\033[0m")  # Defaults to reset if color not found
        reset_color = "\033[0m"
        print(f"{color_code}{text}{reset_color}")

    # func used to extract dataType_instrSet combination 
    # from the name of a TPG folder
    def extract_dataType_instrSet(self, s: str):
        dataTypes = ["int", "double"]
        instrSets = ["base", "expln"]

        l = []
        for dT in dataTypes:
            for iS in instrSets:
                l.append(dT + "_" + iS)
        
        for e in l:
            if e in s:
                return e
        return ""

    # compute using estimation model
    def compute_graph_traversal_estimations(self, graph_traversal_informations: dict, 
        instruction_level_measurements: dict, instructions: dict, dic_tpg_infos: dict):

        x_values = [2, 3, 4, 5]
        y_values_double2 = [3.2756, 4.8597, 6.4795, 8.0043] # 2nd batch of measures
        y_values_int2 = [1.3102, 1.7033, 2.0964, 2.418] # 2nd batch of measures

        # Reshape x values to be a 2D array (required by sklearn)
        x = np.array(x_values).reshape(-1, 1)
        y_double = np.array(y_values_double2)
        y_int = np.array(y_values_int2)
        
        # Create and fit the linear regression model
        model_double = LinearRegression()
        model_double.fit(x, y_double)

        model_int = LinearRegression()
        model_int.fit(x, y_int)

        self.print_colored("div_double_asm_move_6reg_input1", "orange") #40 20
        graph_traversal_estimations = {}
        for key in graph_traversal_informations:

            # find cost of programs using instr individual cost and instruction usage
            dataType_instrSet = self.extract_dataType_instrSet(key[0])
            if dataType_instrSet == "":
                raise ValueError("TPG folder is not named after \"dataType_instrSet + ...\"")
            seed = key[1]
            graph_traversal_estimations[key] = {'program_latency': 0, 'team_latency': 0}
            for index, instruction in enumerate(instructions[dataType_instrSet]):
                if key[0] == "int_add":
                    # 1 is the index of the addition in the instruction set
                    graph_traversal_estimations[key]['program_latency'] += \
                    graph_traversal_informations[key]['nbExecutionForEachInstr']["1"] *\
                    instruction_level_measurements[instruction]['singleInstructionExecutionTime']
                else:
                    # make sure the dic graph_traversal_informations has a key for this instruction 
                    # (some TPG traversal don't use some/every instruction)
                    if str(index) in graph_traversal_informations[key]['nbExecutionForEachInstr']:
                        graph_traversal_estimations[key]['program_latency'] += \
                        graph_traversal_informations[key]['nbExecutionForEachInstr'][str(index)] *\
                        instruction_level_measurements[instruction]['singleInstructionExecutionTime']

            graph_traversal_estimations[key]['program_latency'] = round(graph_traversal_estimations[key]['program_latency'], 4)

            # find cost of teams using linear Reg 

            # Using LinearReg, Predict the corresponding y value for the new x 
            # 1 outgoingEdge is a special value since the linearReg starts with 2 outgoingEdges 
            for nbOutgEdges in graph_traversal_informations[key]['traceTeamIds']:
                if "int" in dataType_instrSet:
                    if nbOutgEdges == 1:
                        graph_traversal_estimations[key]['team_latency'] += 0.5241 # exceptions
                    else:
                        graph_traversal_estimations[key]['team_latency'] += model_int.predict(np.array(nbOutgEdges).reshape(-1,1))
                else:
                    if nbOutgEdges == 1:
                        graph_traversal_estimations[key]['team_latency'] += 0.5718 # exceptions
                    else:
                        graph_traversal_estimations[key]['team_latency'] += model_double.predict(np.array(nbOutgEdges).reshape(-1,1))
            graph_traversal_estimations[key]["team_latency"] = round(float(graph_traversal_estimations[key]["team_latency"] * 1e3), 4) # convert us to ns  
        return graph_traversal_estimations

    # check if number of keys and each key id are the same 
    def check_keys(self, graph_traversal_measurements, graph_traversal_informations):
        if len(graph_traversal_measurements.keys()) != len(graph_traversal_informations.keys()):
            raise ValueError("length of graph_traversal_measurements : " + \
                str(len(graph_traversal_measurements.keys())) + \
                " differ from length of graph_traversal_informations : " + \
                str(len(graph_traversal_informations.keys())))
        for key in graph_traversal_measurements.keys():
            if graph_traversal_informations.get(key) is None:
                raise ValueError("graph_traversal_measurements, graph_traversal_informations: \
                    the keys differ: " + str(key))

    # Helper function to print observations and estimaties
    def print_observation(self, key, observed, observed_unit, predictedP, predictedT, predictedP_ratio, predictedT_ratio, graph_traversal_informations=None, display=True):
        if display:
            print(f"{key}: Observed: {observed} {observed_unit}, Predicted_Prog: {predictedP} {observed_unit} ({predictedP_ratio}%), Predicted_Team: {predictedT} {observed_unit} ({predictedT_ratio}%)")
            if graph_traversal_informations:
                print(f"{graph_traversal_informations}")
            print()

    # Mean Squared Error (MSE): measures the average squared difference 
    # between predicted values and the actual values in the dataset.
    def MSE(self, observed_values :list, predicted_values: list):
        if len(observed_values) != len(predicted_values):
            raise ValueError("MSE: observed_values and predicted_values must have the same length")
            return 
        MSE = 0 
        for obs, pred in zip(observed_values, predicted_values):
            MSE += pow((obs - pred), 2)
        MSE = round(MSE/len(observed_values),4)
        return MSE

    # Function to calculate metrics and display results
    def calculate_metrics(self, y_true, y_pred, label):
        absolute_errors = list(map(lambda yt, yp: abs(yp - yt), y_true, y_pred))
        mae = round(sum(absolute_errors)/len(y_true), 2)

        log_errors = list(map(lambda yt, yp: pow(math.log(yp+1) - math.log(yt+1),2), y_true, y_pred))
        msle = round(sum(log_errors) / len(y_true), 4)

        my_mse = self.MSE(y_true, y_pred)
        mse = round(mean_squared_error(y_true, y_pred), 4)
        rmse = math.sqrt(mse)
        mape = round(mean_absolute_percentage_error(y_true, y_pred), 4)
        print(f"{label} - MSLE: {msle}, MAE: {mae}, RMSE: {rmse}, MSE: {mse}, my_MSE: {my_mse}, MAPE: {mape}")

    def measurements_plot(self, y_obs, clustering_list, label):
    
        orange_lin_reg = 0

        # Create a list of tuples pairing y_obs, and clustering_list
        tp_list = list(map(lambda a, d: (a, d), y_obs, clustering_list))
        
        # Sort the list by the observed values (y_obs)
        sorted_by_cluster = sorted(tp_list, key=lambda tup: (tup[1], tup[0])) # sorted by 1. cluster id 2. observations

        # Extract sorted y_obs and sorted_clustering_list values
        sorted_y_obs, sorted_clustering_list = zip(*sorted_by_cluster)

        # Create x values as indices for plotting
        x = [i + 1 for i in range(len(y_obs))]

        # Add x indices to each tuple
        sorted_by_cluster = list(map(lambda prev_tup, x: (prev_tup + (x,)), sorted_by_cluster, x))
        
        # for tup in sorted_by_cluster:
        #     print(tup)

        # Create a set of unique graph traversals
        set_clusters = sorted(set(str(e) for e in sorted_clustering_list))  # Sorted for consistent color order 

        # Fixed colors for stable elements
        color_obs = "lightblue"

        if orange_lin_reg == 1:
            color_obs_reg_lin = "orange"
        else:
            # Dynamic color map for graph traversals
            cmap = get_cmap("tab20")  # Choose a colormap with many distinct colors
            traversal_colors = {
                gt: (*cmap(idx / len(set_clusters))[:3], 1.0)  # Keep RGB values, force Alpha to 1.0
                for idx, gt in enumerate(set_clusters)
            }

        # Build regressions and plot for each graph traversal
        for cluster in set_clusters:
            x_lin = []
            y_lin_obs = []
            for tup in sorted_by_cluster:
                if str(tup[1]) == cluster:
                    y_lin_obs.append(tup[0])
                    x_lin.append(tup[2])

            # print(f"x_lin {x_lin}")
            # print(f"y_lin_obs {y_lin_obs}")

            # Prepare data for linear regression
            x_lin = np.array(x_lin).reshape(-1, 1)
            y_lin_obs = np.array(y_lin_obs).reshape(-1, 1)

            # Create and fit the linear regression model
            lin_reg = LinearRegression()
            lin_reg.fit(x_lin, y_lin_obs)

            y_pred_gt = lin_reg.predict(x_lin)

            # Plot regression line and scatter points for graph traversal
            if orange_lin_reg ==1:
                color = color_obs_reg_lin
            else:
                color = traversal_colors[cluster]
            plt.plot(x_lin, y_pred_gt, color=color, label=cluster)
            plt.scatter(x_lin, y_pred_gt, color=color)

        # Plot observations
        plt.scatter(x, sorted_y_obs, color=color_obs, alpha=0.5)
        plt.plot(x, sorted_y_obs, color=color_obs, linestyle="--", label="Actual", alpha=0.5)

        # Custom legend for combined markers and lines
        custom_legend = [
            Line2D([0], [0], color=color_obs, linestyle='--', marker='o', markersize=5, label="Actual"),
        ] + [Line2D([0], [0], color=color_obs_reg_lin if orange_lin_reg == 1 else traversal_colors[gt], 
                linestyle='-', marker='o', markersize=5, label=gt) for gt in set_clusters]

        plt.xlabel("Design Points", fontweight='bold')
        plt.ylabel("Time in ns", fontweight='bold')
        plt.legend(handles=custom_legend, loc="best")
        plt.show()

    # General evaluation function 
    def evaluate_case(self, graph_traversal_measurements, graph_traversal_estimations, graph_traversal_informations, label, cluster_by_graph_traversal, 
        display=True, use_estimations=False):

        y_true, y_pred = [], []
        observations, predictionsP, predictionsT = [], [], []
        clustering_list = []
        for key, value in graph_traversal_measurements.items():
            # key[0] == label  OR  label is part of key[0] --> double_base_program
            # key[0] is data_type_instr_set, key[1] is the seed for this estimation 
                      
            if label in key[0].lower():
                
                if cluster_by_graph_traversal:
                    # graph traversal: [0, 4, 8, 9]
                    clustering_list.append(graph_traversal_informations[key]['traceTeamIds'])
                else:
                    # program name: [P1]
                    # Extract the value after 'P'
                    match = re.search(r'_P(.+)$', key[0])
                    if match:
                        extracted_value = match.group(1)
                        # print(extracted_value)  # Output: 'X'
                        clustering_list.append(extracted_value)
                    else:
                        # If not found, try matching int_base_XXXX, float_base_XXXXXXX, or double_base_XXX
                        match = re.search(r'(int|float|double)_base_(.+)$', key[0])
                        if match:
                            extracted_value = match.group(2)
                            # print(extracted_value)  # Output: 'X'
                            clustering_list.append(extracted_value)
                        else:
                            print("No match found")

                observed = value['singleTraversalAverageExecutionTime']
                observed_unit = value['singleTraversalexecutionTimeUnit']
                
                observations.append(observed)
                
                y_true.append(observed)
                
                if (estimation := graph_traversal_estimations.get(key)) is not None:
                    predictedP = estimation['program_latency']
                    predictedT = estimation['team_latency']

                    predictionsP.append(predictedP)
                    predictionsT.append(predictedT)

                    predictedP_ratio = round(predictedP * 100 / observed, 1)
                    predictedT_ratio = round(predictedT * 100 / observed, 1)

                    y_pred.append(predictedP + predictedT)
                #print(graph_traversal_informations.get(key))
                
                if use_estimations:
                    self.print_observation(key, observed, observed_unit, predictedP, predictedT, predictedP_ratio, predictedT_ratio, graph_traversal_informations.get(key), display)

        # print(clustering_list)
        sp = Spearman()

        # pourcentage
        # tolerance_percentage = 5

        # spearman_rho_P = round(sp.spearman_rank_correlation_with_percentage_tolerance(observations, predictionsP, tolerance_percentage), 4)
        # print("Programs, Spearman's rank correlation, tolerance(" + str(tolerance_percentage) + "%):", spearman_rho_P)

        # spearman_rho_T = round(sp.spearman_rank_correlation_with_percentage_tolerance(observations, predictionsT, tolerance_percentage), 4)
        # print("Teams, Spearman's rank correlation, tolerance(" + str(tolerance_percentage) + "%):", spearman_rho_T)

        # valeur absolue 
        tolerance = 1000 #1000 # ns 

        # Display fidelity - Spearman's rank correlation
        #print(f"tolerance: {tolerance} ns")

        if use_estimations:
            spearman_rho_P = round(sp.spearman_rank_correlation(observations, predictionsP, tolerance), 4)
            print(f"Programs fidelity: {spearman_rho_P}")

            spearman_rho_T = round(sp.spearman_rank_correlation(observations, predictionsT, tolerance), 4)
            print(f"Teams fidelity: {spearman_rho_T}")
        
            self.calculate_metrics(y_true, y_pred, label)

        fd = Fidelity()
        if use_estimations:
            fd.fidelity_plot(observations, predictionsP, predictionsT, clustering_list, label)
        else:
            self.measurements_plot(observations, clustering_list, label)
