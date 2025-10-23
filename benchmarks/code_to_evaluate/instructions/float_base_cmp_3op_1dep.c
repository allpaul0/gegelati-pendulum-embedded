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
	
	float op0 = in1[0];
	float op1 = in1[1];
	float op2 = in1[2];
	reg[0] = (reg[0] < op0 ? reg[0] : op0);
	reg[0] = (reg[0] < op1 ? reg[0] : op1);
	reg[0] = (reg[0] < op2 ? reg[0] : op2);
	return reg[0] + op0 + op1 + op2;
}

// Mi
// float op0 = in1[0];
// float op1 = in1[1];
// reg[0] = op0+op1;
// float op2 = in1[2];
// reg[0] = reg[0] + op2;
// reg[0] = (reg[0] < op0 ? reg[0] : op0);
// reg[0] = (reg[0] < op1 ? reg[0] : op1);
// reg[0] = (reg[0] < op2 ? reg[0] : op2);


// Thibaut
	// {
	// 	float op0 = in1[0];
	// 	float op1 = in1[1];
	// 	float op2 = in1[2];
	// 	reg[0] = op0+op1+op2;
	// 	reg[1] = op2 - op1;
	// 	reg[0] = (reg[0] < op0 ? reg[0] : op0);
	// 	reg[0] = (reg[0] < op1 ? reg[0] : op1);
	// 	reg[0] = (reg[0] < op2 ? reg[0] : op2);
	// }
	// return reg[0] + reg[1];