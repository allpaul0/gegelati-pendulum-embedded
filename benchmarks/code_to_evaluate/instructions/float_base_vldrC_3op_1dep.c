/**
 * File generated with GEGELATI v1.3.1
 * On the 2024-10-04 09:50:24
 * With the CodeGen::ProgramGenerationEngine.
 */

#include "TPGPrograms.h"
#include "externHeader.h"
extern float* in1;

float P0() {
	
	float op0 = in1[0];
	float op1 = in1[1];
	op0 = op0 + op1;
	float op2 = in1[2];
	op0 = op0 + op2;

	return op0;
}
