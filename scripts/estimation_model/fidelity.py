import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from sklearn.linear_model import LinearRegression
import numpy as np
from matplotlib.cm import get_cmap

orange_lin_reg = 0

class Fidelity:  

    def fidelity_plot(self, y_obs, y_pred_progs, y_pred_teams, clustering_list, label):
        # Create a list of tuples pairing y_obs, y_pred_progs, y_pred_teams, and clustering_list
        tp_list = list(map(lambda a, b, c, d: (a, b, c, d), y_obs, y_pred_progs, y_pred_teams, clustering_list))
        
        # Sort the list by the observed values (y_obs)
        sorted_by_cluster = sorted(tp_list, key=lambda tup: (tup[1], tup[3])) # sorted by 1. cluster id 2. prediction_progs 

        # Extract sorted y_obs, y_pred_progs, y_pred_teams, and sorted_clustering_list values
        sorted_y_obs, sorted_y_pred_progs, sorted_y_pred_teams, sorted_clustering_list = zip(*sorted_by_cluster)

        # Create x values as indices for plotting
        x = [i + 1 for i in range(len(y_pred_progs))]

        # Add x indices to each tuple
        sorted_by_cluster = list(map(lambda prev_tup, x: (prev_tup + (x,)), sorted_by_cluster, x))
        
        # for tup in sorted_by_cluster:
        #     print(tup)

        # Create a set of unique graph traversals
        set_clusters = sorted(set(str(e) for e in sorted_clustering_list))  # Sorted for consistent color order 

        # Fixed colors for stable elements
        color_obs = "lightblue"
        color_pred_progs = "red"
        color_pred_teams = "green"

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
                if str(tup[3]) == cluster:
                    y_lin_obs.append(tup[0])
                    x_lin.append(tup[4])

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

        # Plot predictions for programs
        plt.scatter(x, sorted_y_pred_progs, color=color_pred_progs)
        plt.plot(x, sorted_y_pred_progs, color=color_pred_progs, linestyle="--", label=label + " Programs")

        # Plot predictions for teams
        plt.scatter(x, sorted_y_pred_teams, color=color_pred_teams)
        plt.plot(x, sorted_y_pred_teams, color=color_pred_teams, linestyle="--", label=label + " Teams")

        # Custom legend for combined markers and lines
        custom_legend = [
            Line2D([0], [0], color=color_obs, linestyle='--', marker='o', markersize=5, label="Actual"),
            Line2D([0], [0], color=color_pred_progs, linestyle='--', marker='o', markersize=5, label=label + " Programme"),
            Line2D([0], [0], color=color_pred_teams, linestyle='--', marker='o', markersize=5, label=label + " Teams"),
        ] + [Line2D([0], [0], color=color_obs_reg_lin if orange_lin_reg == 1 else traversal_colors[gt], 
                linestyle='-', marker='o', markersize=5, label=gt) for gt in set_clusters]

        plt.xlabel("Design Points", fontweight='bold')
        plt.ylabel("Time in ns", fontweight='bold')
        plt.legend(handles=custom_legend, loc="best")
        plt.show()


# observations_db = [9744.3, 15020.2, 4657.4, 4657.4, 15020.2, 4633.6, 10371.8, 15020.2, 15020.2, 15020.2, 15020.2, 15020.2, 4633.6, 15020.2, 4657.5, 17188.1, 15020.2, 12495.3, 12864.1, 9744.3, 15020.2, 4657.4, 4633.6, 4633.6, 7825.9, 15020.2, 15020.2, 4633.6, 15020.2, 15020.2, 4633.6, 4633.6, 12471.4, 15020.2, 4657.5, 4633.6, 15020.2, 4657.4, 15020.2, 4657.4, 15020.2, 4633.6, 15020.2, 15032.1, 4633.6, 4633.6, 4657.4, 4657.4, 4657.4, 15032.1, 4657.4, 4633.6, 4633.6, 13614.7, 15020.2, 15020.2, 4633.6, 15020.2, 4657.4, 4657.5, 7825.9, 15020.2, 4633.6, 4657.5, 15020.2, 15020.2, 15020.2, 4633.6, 4633.6, 15020.2, 15020.2, 15020.2, 4657.4, 7825.9, 12495.3, 4633.6, 4657.4, 4633.6, 16699.7, 15020.2, 4657.4, 15020.2, 15020.2, 4657.5, 15020.2, 4633.6, 4633.6, 10371.8, 15020.2, 7825.9, 15020.2, 4633.6, 13614.7, 4633.6, 4633.6, 4657.4, 9744.3, 12876.2, 4657.4, 15020.2]
# predictions_db_programs = [1288.8861, 1706.292, 739.6325, 739.6325, 1432.1059, 739.6325, 1432.1059, 1706.292, 1706.292, 1706.292, 1706.292, 1432.1059, 739.6325, 1432.1059, 739.6325, 1611.24, 1706.292, 1706.292, 1706.292, 1288.8861, 1706.292, 739.6325, 739.6325, 739.6325, 1026.3496, 1432.1059, 1432.1059, 739.6325, 1432.1059, 1432.1059, 739.6325, 739.6325, 1873.0625, 1706.292, 739.6325, 739.6325, 1706.292, 739.6325, 1706.292, 739.6325, 1706.292, 739.6325, 1706.292, 1706.292, 739.6325, 739.6325, 739.6325, 739.6325, 739.6325, 1432.1059, 739.6325, 739.6325, 739.6325, 1432.1059, 1432.1059, 1706.292, 739.6325, 1706.292, 739.6325, 739.6325, 1026.3496, 1432.1059, 739.6325, 739.6325, 1706.292, 1432.1059, 1432.1059, 739.6325, 739.6325, 1706.292, 1432.1059, 1706.292, 739.6325, 1026.3496, 1706.292, 739.6325, 739.6325, 739.6325, 1611.24, 1706.292, 739.6325, 1706.292, 1432.1059, 739.6325, 1706.292, 739.6325, 739.6325, 1432.1059, 1432.1059, 1026.3496, 1706.292, 739.6325, 1432.1059, 739.6325, 739.6325, 739.6325, 1288.8861, 1288.8861, 739.6325, 1706.292]
# predictions_db_teams= [20478.81, 17889.43, 20478.81, 20478.81, 21050.61, 21173.32, 21050.61, 26609.6, 27618.39, 26609.6, 26609.6, 21050.61, 21173.32, 21050.61, 21173.32, 21050.61, 26609.6, 20478.81, 17889.43, 21622.41, 27618.39, 21173.32, 21173.32, 21173.32, 7588.67, 21050.61, 21050.61, 21173.32, 21050.61, 21050.61, 21173.32, 21173.32, 20478.81, 26609.6, 20478.81, 21173.32, 26609.6, 20478.81, 26609.6, 21173.32, 17889.43, 7588.67, 17889.43, 17889.43, 21173.32, 21173.32, 21173.32, 20478.81, 21173.32, 21050.61, 21173.32, 21173.32, 21173.32, 21050.61, 21050.61, 17889.43, 21173.32, 17889.43, 21173.32, 21173.32, 7588.67, 21050.61, 21173.32, 21173.32, 20478.81, 21050.61, 21050.61, 7588.67, 21173.32, 17889.43, 21050.61, 26609.6, 20478.81, 7588.67, 27618.39, 21173.32, 20478.81, 21173.32, 21050.61, 26609.6, 21173.32, 17889.43, 21050.61, 21173.32, 17889.43, 21173.32, 21173.32, 21050.61, 21050.61, 7588.67, 26609.6, 21173.32, 21050.61, 21173.32, 21173.32, 21173.32, 21622.41, 20478.81, 21173.32, 27618.39]

# fidelity_plot(observations_db, predictions_db_programs, predictions_db_teams)