import os
import json
from benchmarkUtils import BenchmarkUtils

utils = BenchmarkUtils(base_path=os.path.abspath(os.getcwd()))

#    Find the formula that best fits the graph traversal measurements using instruction level measurements and 
# Retrieve the a priori informations about the graph traversal under the form of a dictionnary. 
# dic{seed, nbEvaluatedPrograms, nbEvaluatedTeams, nbExecutionForEachInstr}
#
# These are empiricall observations made after the training of the TPG, on a given testing set. 
# Those statistics are used to estimate the energy consumption and latency of the TPG on a given board.
 
TPG_folder = "TPG_instructions_float_base" #"TPG_10v" # "TPG_programs_double_base" #"TPG_programs_int_base"  #"TPG_programs_double_base"
use_estimations = False

# retrieve the graph dic{seed, time/energy} 
graph_traversal_measurements = utils.import_graph_traversal_measurements(TPG_folder)

for key, value in graph_traversal_measurements.items():
    print(f"{key}: {value}")

if (use_estimations):
    
    # retrieve graph traversal informations dic{instr_set_data_type, seed: nbEvaluatedPrograms, 
    # nbEvaluatedTeams, nbExecutionForEachInstr, traceTeamIds}
    graph_traversal_informations = utils.import_graph_traversal_informations(TPG_folder)
    
    # retrieve TPG infos (TPG structure). For each team of the graph, its number of outgoing edges
    dic_tpg_infos = utils.import_tpg_infos(TPG_folder)

    # check that graph_traversal_measurements and graph_traversal_informations have the same keys
    utils.check_keys(graph_traversal_measurements, graph_traversal_informations)

    # retrieve the intruction level benchmarks on mc dic{seed, time/energy} 
    instruction_level_measurements_double = utils.import_instruction_level_measurements("TPG_microbenchmarks_double")
    instruction_level_measurements_int = utils.import_instruction_level_measurements("TPG_microbenchmarks_int")
    instruction_level_measurements = instruction_level_measurements_int | instruction_level_measurements_double

    instructions = {
    "double_base": ["sub_double_asm_move", "add_double_asm_move", "mult_double_asm_move", "div_double_asm_move_6reg_input1", 
    "cmp_double_asm_move"],
    "int_base": ["sub_int", "add_int", "mult_int", "div_int_input0", "max_int"],
    "int_base_optimize_O0": ["sub_int", "add_int", "mult_int", "div_int_input0", "max_int"],
    "int_add": ["add_int"]
    }

    # compute graph traversal estimations
    graph_traversal_estimations = utils.compute_graph_traversal_estimations(graph_traversal_informations, 
    instruction_level_measurements, instructions, dic_tpg_infos)
else:
    graph_traversal_informations = {}
    graph_traversal_estimations = {}

# Example calls with different configurations

# utils.evaluate_case(graph_traversal_measurements, graph_traversal_estimations, graph_traversal_informations, "int_base", 
# display=False)
# utils.evaluate_case(graph_traversal_measurements, graph_traversal_estimations, graph_traversal_informations, "int_base", 
# cluster_by_graph_traversal=False, display=False)
# utils.evaluate_case(graph_traversal_measurements, graph_traversal_estimations, graph_traversal_informations, "double_base", 
# cluster_by_graph_traversal=False, display=False)

utils.evaluate_case(graph_traversal_measurements, graph_traversal_estimations, graph_traversal_informations, "float_base", 
    cluster_by_graph_traversal=False, display=False, use_estimations=False)