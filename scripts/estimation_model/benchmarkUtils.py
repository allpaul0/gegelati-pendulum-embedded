import os
import json
import re
from datetime import datetime
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error
from spearman import Spearman
import math 
from fidelity import Fidelity

class BenchmarkUtils:
    def __init__(self, base_path):
        self.base_path = base_path

    # inside the inference/ folder, find the most recent folder (ordered by date of creation)
    def find_most_recent_folder(self, folder_list):
        date_format = "%Y-%m-%d_%H-%M-%S"
        date_folders = []
        
        for folder in folder_list:
            try:
                # creates a datetime object from the given string.
                folder_date = datetime.strptime(folder, date_format)
                date_folders.append((folder_date, folder))
            except ValueError:
                self.print_colored(f"Skipping folder {folder}: Incorrect date format.", "red")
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

    def import_instruction_level_analysis(self, instructions_folder_path):
   
        # Check if the instructions_folder_path directory exists
        if not os.path.exists(instructions_folder_path):
            self.print_colored(f"Error: The instructions_folder_path does not exist: {instructions_folder_path}", "red")
            exit(1)

        # Get the list of subfolders (X, Y, Z, etc.) in the instructions_folder_path folder
        subfolders = [item for item in os.listdir(instructions_folder_path) if os.path.isdir(os.path.join(instructions_folder_path, item))]

        # Create a dictionary to store the single_instruction sections from energy_data.json
        dic_instruction_level_analysis = {}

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
                            dic_instruction_level_analysis[subfolder] = energy_data['summary']['singleInstruction']
                        else:
                            self.print_colored(f"No 'singleInstruction' section found in {energy_data_path}", "red")
                    else:
                        self.print_colored(f"energy_data.json not found in {inference_path}", "red")
                else:
                    self.print_colored(f"No recent folder found in {inference_path}", "red")
            else:
                self.print_colored(f"Inference path does not exist or is not a directory for {subfolder}", "red")

        return dic_instruction_level_analysis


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

    # def bind_instrSet_dataType_to_seed(data: dic, instrSet_dataType: str):
    #     binded_data = {}
    #     for key in data:
    #         binded_data[(instrSet_dataType, key)] = data[key]
    #     return binded_data

    def import_graph_informations(self, tpg_folder_path):

        # Check if the tpg_folder_path directory exists
        if not os.path.exists(tpg_folder_path):
            self.print_colored(f"Error: The tpg_folder_path does not exist: {tpg_folder_path}", "red")
            exit(1)

        # Initialize an empty dictionary to store traversal information
        dic_graph_informations = {}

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
                        binded_data = (lambda data, instrSet_dataType: {(instrSet_dataType, key): value for key, value in data.items()})(data, subfolder)

                        for values in binded_data.values():
                            # convert string to list of int 
                            values['traceTeamIds']  = [int(item) for item in values.get('traceTeamIds').split(", ")]    

                        # Update dic_graph_informations with data from the current file
                        dic_graph_informations.update(binded_data)
                except Exception as e:
                    self.print_colored(f"Error reading {json_file_path}: {e}", "red")
            else:
                self.print_colored(f"No executionInfos.json found in {json_file_path}.", "red")

        return dic_graph_informations


    # Shape of graph traversal analysis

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

    def import_graph_traversal_analysis(self, tpg_folder_path):

        # Initialize an empty dictionary to store traversal analysis
        dic_graph_traversal_analysis = {}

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
                                dic_graph_traversal_analysis[(subfolder, seed_number)] = seed_data['singleTraversal']
                            else:
                                self.print_colored(f"No 'singleTraversal' section found for seed {seed_number} in {energy_data_path}", "red")
                    else:
                        self.print_colored(f"energy_data.json not found in {inference_path}", "red")
                else:
                    self.print_colored(f"No recent folder found in {inference_path}", "red")
            else:
                self.print_colored(f"Inference path does not exist or is not a directory for {subfolder}", "red")

        # rescale data from graph traversal analysis
        if dic_graph_traversal_analysis:
            for key in dic_graph_traversal_analysis:
                # time
                dic_graph_traversal_analysis[key]['singleTraversalAverageExecutionTime'] = \
                    round(dic_graph_traversal_analysis[key]['singleTraversalAverageExecutionTime'] * 1000, 4)
                dic_graph_traversal_analysis[key]['singleTraversalStdDevExecutionTime'] = \
                    round(dic_graph_traversal_analysis[key]['singleTraversalStdDevExecutionTime'] * 1000, 4) 
                dic_graph_traversal_analysis[key]['singleTraversalexecutionTimeUnit'] = "ns"
                
                # energy
                dic_graph_traversal_analysis[key]['singleTraversalAverageEnergyConsumption'] = \
                    round(dic_graph_traversal_analysis[key]['singleTraversalAverageEnergyConsumption'] * 1000, 4)
                dic_graph_traversal_analysis[key]['singleTraversalStdDevEnergyConsumption'] = \
                    round(dic_graph_traversal_analysis[key]['singleTraversalStdDevEnergyConsumption'] * 1000, 4)
                dic_graph_traversal_analysis[key]['singleTraversalEnergyConsumptionUnit'] = "nJ"

        return dic_graph_traversal_analysis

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



    def print_colored(self, text, color_name):
        color_dict = {
            "orange": "\033[38;2;255;165;0m",
            "red": "\033[38;2;255;0;0m",
            "green": "\033[38;2;0;255;0m",
            "blue": "\033[38;2;0;0;255m",
            "yellow": "\033[38;2;255;255;0m",
            # Add more colors as needed
        }
        
        color_code = color_dict.get(color_name.lower(), "\033[0m")  # Defaults to reset if color not found
        reset_color = "\033[0m"
        print(f"{color_code}{text}{reset_color}")


    # compute using estimation model
    def compute_graph_traversal_estimations(self, graph_traversal_informations: dict, 
        instruction_level_analysis: dict, instructions: dict, dic_tpg_infos: dict):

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
            instrSet_dataType = key[0]
            seed = key[1]
            graph_traversal_estimations[key] = {'program_latency': 0, 'team_latency': 0}
            for index, instruction in enumerate(instructions[instrSet_dataType]):
                if key[0] == "int_add":
                    #pourquoi +1
                    graph_traversal_estimations[key]['program_latency'] += \
                    graph_traversal_informations[key]['nbExecutionForEachInstr'][str(index+1)] *\
                    instruction_level_analysis[instruction]['singleInstructionExecutionTime']
                else:
                    graph_traversal_estimations[key]['program_latency'] += \
                    graph_traversal_informations[key]['nbExecutionForEachInstr'][str(index)] *\
                    instruction_level_analysis[instruction]['singleInstructionExecutionTime']

            graph_traversal_estimations[key]['program_latency'] = round(graph_traversal_estimations[key]['program_latency'], 4)

            # find cost of teams using linear Reg 

            # Using LinearReg, Predict the corresponding y value for the new x 
            # 1 outgoingEdge is a special value since the linearReg starts with 2 outgoingEdges 
            for nbOutgEdges in graph_traversal_informations[key]['traceTeamIds']:
                if "int" in instrSet_dataType:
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
    def check_keys(self, graph_traversal_analysis, graph_informations):
        if len(graph_traversal_analysis.keys()) != len(graph_informations.keys()):
            raise ValueError("length of graph_traversal_analysis : " + \
                str(len(graph_traversal_analysis.keys())) + \
                " differ from length of graph_informations : " + \
                str(len(graph_informations.keys())))
        for key in graph_traversal_analysis.keys():
            if graph_informations.get(key) is None:
                raise ValueError("graph_traversal_analysis, graph_informations: \
                    the keys differ: " + str(key))

    # Helper function to print observations and estimaties
    def print_observation(self, key, observed, observed_unit, predictedP, predictedT, predictedP_ratio, predictedT_ratio, graph_informations=None, display=True):
        if display:
            print(f"{key}: Observed: {observed} {observed_unit}, Predicted_Prog: {predictedP} {observed_unit} ({predictedP_ratio}%), Predicted_Team: {predictedT} {observed_unit} ({predictedT_ratio}%)")
            if graph_informations:
                print(f"{graph_informations}")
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

    # General evaluation function 
    def evaluate_case(self, graph_traversal_analysis, graph_traversal_estimations, graph_informations, label, display=True):
        y_true, y_pred = [], []
        observations, predictionsP, predictionsT = [], [], []
        list_graph_traversal = []
        for key, value in graph_traversal_analysis.items():
            # key[0] is data_type_instr_set, key[1] is the seed for this estimation 
            if key[0] == label and (estimation := graph_traversal_estimations.get(key)) is not None:
                
                # print(graph_informations.get(key))
                graph_traversal = graph_informations[key]['traceTeamIds']
                list_graph_traversal.append(graph_traversal)

                observed = value['singleTraversalAverageExecutionTime']
                observed_unit = value['singleTraversalexecutionTimeUnit']
                
                predictedP = estimation['program_latency']
                predictedT = estimation['team_latency']

                observations.append(observed)
                predictionsP.append(predictedP)
                predictionsT.append(predictedT)

                predictedP_ratio = round(predictedP * 100 / observed, 1)
                predictedT_ratio = round(predictedT * 100 / observed, 1)

                y_true.append(observed)
                y_pred.append(predictedP + predictedT)
                #print(graph_informations.get(key))
                self.print_observation(key, observed, observed_unit, predictedP, predictedT, predictedP_ratio, predictedT_ratio, graph_informations.get(key), display)

        # print(list_graph_traversal)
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
        
        spearman_rho_P = round(sp.spearman_rank_correlation(observations, predictionsP, tolerance), 4)
        print(f"Programs fidelity: {spearman_rho_P}")

        spearman_rho_T = round(sp.spearman_rank_correlation(observations, predictionsT, tolerance), 4)
        print(f"Teams fidelity: {spearman_rho_T}")
        
        self.calculate_metrics(y_true, y_pred, label)

        fd = Fidelity()
        fd.fidelity_plot(observations, predictionsP, predictionsT, list_graph_traversal, label)

