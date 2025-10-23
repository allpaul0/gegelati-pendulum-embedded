#include <PendulumExecutionEnvironment.h>

#ifndef STM32
#define _USE_MATH_DEFINES
#else
#define M_PI           3.14159265358979323846  // Pi constant because not always included in all cmath header implementations
#endif

#include <cmath>
#include <vector>
#include <cstdlib>
#include <cstdint>


#if PENDULUM_TRACE == 1
#include <iostream>
#endif


extern "C" {
    #include <TPGGraph.h>
    // Pointer shared with the TPG C CodeGen to access environment data
    #if TYPE_INT == 1
    int* in1;
    #else
    double* in1;
    #endif
}

const double PendulumExecutionEnvironment::MAX_SPEED = 8.0;
const double PendulumExecutionEnvironment::MAX_TORQUE = 2.0;
const double PendulumExecutionEnvironment::TIME_DELTA = 0.05;
const double PendulumExecutionEnvironment::G = 9.81;
const double PendulumExecutionEnvironment::MASS = 1.0;
const double PendulumExecutionEnvironment::LENGTH = 1.0;

double PendulumExecutionEnvironment::generateRandDouble(double min, double max){
	double r = (double)rand() / RAND_MAX;
	return (r * (max - min)) + min;
}

void PendulumExecutionEnvironment::setAngle(double newValue) {
    this->currentState[0] = newValue;
    this->modifiedState[0] = newValue * COEFF_DYNAMIC_OPPENING;
}

void PendulumExecutionEnvironment::setVelocity(double newValue) {
    this->currentState[1] = newValue;
    this->modifiedState[1] = newValue * COEFF_DYNAMIC_OPPENING;
}


void PendulumExecutionEnvironment::setThird(double newValue) {
    this->modifiedState[2] = newValue;
}

void PendulumExecutionEnvironment::setForth(double newValue) {
    this->modifiedState[3] = newValue;
}


double PendulumExecutionEnvironment::getAngle() const {
    return this->currentState[0];
}

double PendulumExecutionEnvironment::getVelocity() const {
    return this->currentState[1];
}

void PendulumExecutionEnvironment::reset(size_t seed) {
    srand(seed);
    setAngle(generateRandDouble(-M_PI, M_PI));
    setVelocity(generateRandDouble(-1.0, 1.0));
}

void PendulumExecutionEnvironment::reset(double initalAngle, double initialVelocity, double thirdValue, double forthValue){
    this->setAngle(initalAngle);
    this->setVelocity(initialVelocity);
    this->setThird(thirdValue);
    this->setForth(forthValue);
}

double PendulumExecutionEnvironment::getActionFromID(const uint64_t &actionID) {
    double result = (actionID == 0) ? 0.0 : this->availableActions.at((actionID - 1) % availableActions.size());
    return (actionID <= availableActions.size()) ? result : -result;
}

void PendulumExecutionEnvironment::doAction(uint64_t& actionID) {
    // Get the action
    double currentAction = getActionFromID(actionID);
    currentAction *= PendulumExecutionEnvironment::MAX_TORQUE;

    // Get current state
    double angle = this->getAngle();
    double velocity = this->getVelocity();

    // Update angular velocity
    velocity = velocity + ((-3.0) * G / (2.0 * LENGTH) * (sin(angle + M_PI)) +
                           (3.f / (MASS * LENGTH * LENGTH)) * currentAction) * TIME_DELTA;
    velocity = std::fmin(std::fmax(velocity, -MAX_SPEED), MAX_SPEED);

    // Update angle
    angle = angle + velocity * TIME_DELTA;

    // Save new pendulum state
    this->setAngle(angle);
    this->setVelocity(velocity);
}


void PendulumExecutionEnvironment::startInference(int nbSteps){

	for(int i = 0; i < nbSteps; i++){
		this->currentStep = i;
		uint64_t action = (uint64_t)inferenceTPG();
#if INSTRUCTION_LEVEL_ANALYSIS == 0 && GRAPH_LEVEL_ANALYSIS == 0 
        this->doAction(action);
#endif

#if PENDULUM_TRACE == 1
		std::cout << *this << " === Step " << i << ", action : " << getActionFromID(action) << std::endl;
#endif
	}

	this->currentStep = -1;
}


#if PENDULUM_TRACE == 1
std::ostream& operator<<(std::ostream& os, const PendulumExecutionEnvironment& pendulum){
    return os << "Pendulum current state : { Angle = " << pendulum.getAngle() << ", Velocity = " << pendulum.getVelocity() << "}";
}
#endif
