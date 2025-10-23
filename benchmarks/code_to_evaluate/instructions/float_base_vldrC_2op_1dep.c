/**
 * File generated with GEGELATI v1.3.1
 * On the 2024-10-04 09:50:24
 * With the CodeGen::ProgramGenerationEngine.
 */

#include "TPGPrograms.h"
#include "externHeader.h"
extern float* in1;
// volatile float v0;
// volatile float v1;
// volatile float v2;  

// float P0() {
	
// 	float op0 = in1[0];
// 	float op1 = in1[1];
// 	v0 = op0;
// 	v1 = op1;
// 	v2 = op1;
// 	return op0;
// }

float P0() {
	
	float op0 = in1[0];
	op0 = op0 + op0;
	float op1 = in1[1];
	op0 = op0 + op1;

	return op0;
}

