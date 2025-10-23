#include <stdio.h>
#include <time.h>   // for clock_gettime()

#include "seeds_nbActionsToTerminal.h"
#include "TPGGraph.h" 
#include "TPGPrograms.h"

float* env;

int main(void) {
    unsigned int seeds = NB_SEED;
    unsigned acc = 0;
    float states[2];
    env = states;

    // struct timespec start, end;
    // long total_ns = 0;

    for (int j = 0; j < 1e5; j++) {
        for (int i = 0; i < seeds; i++) 
        {    
            env[0] = angles[i];
            env[1] = velocities[i];

            // clock_gettime(CLOCK_MONOTONIC, &start);

            acc += inferenceTPG();

            // clock_gettime(CLOCK_MONOTONIC, &end);
            // total_ns += (end.tv_sec - start.tv_sec) * 1000000000L + (end.tv_nsec - start.tv_nsec);
        }
    }
    

    printf("acc: %d\n", acc);
    // printf("Total time spent in inferenceTPG: %ld ns (%.3f ms)\n", total_ns, total_ns / 1e6);

    return 0;
}
