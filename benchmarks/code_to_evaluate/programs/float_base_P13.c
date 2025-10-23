/**
 * File generated with GEGELATI v1.3.1
 * On the 2024-10-04 09:50:24
 * With the CodeGen::ProgramGenerationEngine.
 */

#include "TPGPrograms.h"
#include "externHeader.h"
extern float* in1;

float P0(){
	float reg[8] = {0, 0, 0, 0, 0, 0, 0, 0};
	{
		float op0 = reg[7];
		float op1 = in1[1];
		reg[3] = op0 * op1;
	}
	{
		float op0 = in1[1];
		float op1 = in1[0];
		reg[4] = ((op0) < (op1)) ? (op1) : (op0);
	}
	{
		float op0 = reg[4];
		float op1 = reg[3];
		reg[5] = op0 * op1;
	}
	{
		float op0 = reg[5];
		float op1 = in1[0];
		reg[4] = op0 - op1;
	}
	{
		float op0 = reg[4];
		float op1 = reg[4];
		reg[0] = op0 + op1;
	}
	return reg[0];
}