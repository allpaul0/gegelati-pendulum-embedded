#define _USE_MATH_DEFINES // To get M_PI
#include <math.h>

#include "instructions.h"

void fillInstructionSet(Instructions::Set& set) {
	auto minus = [](float a, float b) -> float { return a - b; };
	auto add = [](float a, float b) -> float { return a + b; };
	auto mult = [](float a, float b) -> float { return a * b; };
	auto div = [](float a, float b) -> float { return a / b; };
	auto max = [](float a, float b) -> float { return std::max(a, b); };
	//auto ln = [](float a) -> float { return std::log(a); };
	//auto exp = [](float a) -> float { return std::exp(a); };

	set.add(*(new Instructions::LambdaInstruction<float, float>(minus, "$0 = $1 - $2;")));
	set.add(*(new Instructions::LambdaInstruction<float, float>(add, "$0 = $1 + $2;")));
	set.add(*(new Instructions::LambdaInstruction<float, float>(mult, "$0 = $1 * $2;")));
	set.add(*(new Instructions::LambdaInstruction<float, float>(div, "$0 = $1 / $2;")));
	set.add(*(new Instructions::LambdaInstruction<float, float>(max, "$0 = (($1) < ($2)) ? ($2) : ($1);")));
	//set.add(*(new Instructions::LambdaInstruction<float>(exp, "$0 = exp($1);")));
	//set.add(*(new Instructions::LambdaInstruction<float>(ln, "$0 = log($1);")));
}

void deleteInstructions(Instructions::Set& set)
{
	for (unsigned int i = 0; i < set.getNbInstructions(); i++) {
		delete (&set.getInstruction(i));
	}
}