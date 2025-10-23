/**
 * File generated with GEGELATI v1.3.1
 * On the 2024-06-07 10:10:23
 * With the CodeGen::TPGGenerationEngine.
 */

#include "TPGGraph.h"
#include "TPGPrograms.h"
#include <limits.h>
#include <assert.h>
#include <float.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>


float inferenceTPG() {	

	float val = -2048.0;
	float TXScore = P0();
	float bestprogram = ((val) < (TXScore)) ? (TXScore) : (val); 
	
	return bestprogram;
}
