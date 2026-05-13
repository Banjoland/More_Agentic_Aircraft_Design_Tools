## Simulation

You will create tools, skills and subagents to utlize VSPAERO and xlfr5 to analyze aircraft.  The user will supply a SIM_SPEC.md file when they want to design an aircraft.  The SIM_SPEC file will list the analysis that the user wishes to perform.


## Comprehensive List of Aeronautical Aircraft Analyses

Aeronautical engineers use a very broad range of analyses because aircraft performance, safety, manufacturability, certification, cost, and operability are all tightly coupled. Below is a fairly exhaustive breakdown of the major categories and subcategories of aircraft analysis used across conceptual design, preliminary design, detailed design, testing, certification, and operations.  You will create the tools, skills ans subagents that are capable of using VSPAREO and xflr5 to be able to perform as many of the following analysis tasks as possible:

---

# 1. Aerodynamic Analysis

## Basic Aerodynamics
- Lift coefficient prediction
- Drag coefficient prediction
- Moment coefficient prediction
- Pressure distribution
- Boundary layer analysis
- Flow separation prediction
- Reynolds number effects
- Compressibility effects
- Laminar vs turbulent flow
- Airfoil analysis
- Wing-body interference
- Downwash/upwash analysis

## Stability and Control Aerodynamics
- Static longitudinal stability
- Static directional stability
- Static lateral stability
- Dynamic stability modes
  - Phugoid
  - Short period
  - Dutch roll
  - Spiral mode
  - Roll subsidence
- Control surface effectiveness
- Trim analysis
- Stick-fixed stability
- Stick-free stability
- Neutral point determination
- Static margin analysis

## High-Lift Systems
- Flap performance
- Slat performance
- Krueger flap analysis
- Multi-element airfoil analysis
- Stall behavior
- Takeoff/landing lift augmentation

## Transonic/Supersonic/Hypersonic
- Shock wave analysis
- Wave drag
- Area ruling
- Supersonic inlet analysis
- Expansion fans
- Hypersonic heating
- Shock-boundary-layer interaction

## CFD (Computational Fluid Dynamics)
- RANS analysis
- LES analysis
- DNS analysis
- Euler simulations
- Potential flow
- Viscous flow
- Multiphase flow
- Detached eddy simulation
- Overset mesh analysis
- Adaptive mesh refinement

## Rotorcraft Aerodynamics
- Rotor wake analysis
- Blade-vortex interaction
- Autorotation analysis
- Retreating blade stall
- Rotor inflow modeling

## Propeller/Propulsion Aerodynamics
- Propeller efficiency
- Propwash effects
- Slipstream interaction
- Distributed propulsion effects
- Pusher/puller configuration effects

---

# 2. Flight Mechanics and Performance

## Aircraft Performance
- Takeoff distance
- Landing distance
- Climb performance
- Cruise performance
- Glide performance
- Ceiling analysis
- Range analysis
- Endurance analysis
- Fuel burn estimation
- Specific excess power
- Turn performance
- Acceleration performance
- Payload-range analysis

## Maneuver Analysis
- Sustained turn rate
- Instantaneous turn rate
- Load factor capability
- Energy-maneuverability analysis
- Pull-up/push-over analysis

## Mission Analysis
- Mission fuel fraction
- Multi-leg mission analysis
- Loiter analysis
- Combat radius
- Payload optimization
- Airline route optimization

## Flight Dynamics
- 6-DOF simulation
- Nonlinear dynamics
- State-space analysis
- Eigenvalue analysis
- Pilot-in-the-loop simulation

---

# 3. Structural Analysis

## Static Structural Analysis
- Stress analysis
- Strain analysis
- Deflection analysis
- Margin of safety calculations
- Load path analysis
- Free-body analysis

## Finite Element Analysis (FEA)
- Linear static FEA
- Nonlinear FEA
- Contact analysis
- Composite layup analysis
- Shell/beam/solid element analysis

## Buckling Analysis
- Euler buckling
- Panel buckling
- Local buckling
- Global buckling
- Post-buckling behavior

## Fatigue and Damage Tolerance
- Fatigue life prediction
- Crack growth analysis
- Miner’s rule accumulation
- Fail-safe analysis
- Safe-life analysis
- Damage-tolerant design

## Aeroelasticity
- Flutter analysis
- Divergence analysis
- Control reversal
- Gust response
- Flexible aircraft dynamics

## Composite Structures
- Ply stress analysis
- Delamination analysis
- Failure criteria
  - Tsai-Wu
  - Hashin
  - Maximum stress
- Sandwich panel analysis

## Impact and Crashworthiness
- Bird strike analysis
- Blade-out analysis
- Crash energy absorption
- Landing impact analysis

---

# 4. Loads Analysis

## Flight Loads
- Maneuver loads
- Gust loads
- Rolling pullout loads
- Taxi loads
- Landing loads
- Engine thrust loads

## Ground Loads
- Hard landing analysis
- Braking loads
- Nose gear shimmy
- Towing loads

## Dynamic Loads
- Vibration loads
- Transient response
- Shock loads
- Resonance analysis

## Aeroelastic Loads
- Flutter-induced loads
- Buffet loads
- Dynamic pressure effects

---

# 5. Propulsion Analysis

## Jet Engine Analysis
- Thermodynamic cycle analysis
- Compressor performance
- Turbine performance
- Combustion analysis
- Nozzle analysis
- Thrust prediction
- Specific fuel consumption

## Propeller Analysis
- Blade element momentum theory
- Efficiency maps
- Cavitation (marine crossover)
- Noise generation

## Electric Propulsion
- Battery performance
- Motor thermal analysis
- Power electronics analysis
- Distributed electric propulsion

## Fuel Systems
- Fuel slosh analysis
- Fuel transfer analysis
- Fuel starvation analysis

---

# 6. Thermal Analysis

## Heat Transfer
- Conduction
- Convection
- Radiation

## Aircraft Thermal Management
- Avionics cooling
- Battery cooling
- Engine cooling
- ECS (environmental control system)

## Aerothermal Analysis
- Supersonic heating
- Hypersonic stagnation heating
- Thermal protection systems

---

# 7. Materials Analysis

## Material Characterization
- Yield strength
- Ultimate strength
- Fracture toughness
- Fatigue properties

## Environmental Effects
- Corrosion analysis
- Hydrogen embrittlement
- UV degradation
- Thermal cycling

## Composite Material Behavior
- Resin cure analysis
- Fiber orientation optimization
- Moisture absorption

---

# 8. Vibrations and Acoustics

## Structural Vibrations
- Modal analysis
- Harmonic response
- Random vibration
- Transient vibration

## Acoustics
- Cabin noise analysis
- Aeroacoustic analysis
- Propeller noise
- Jet noise
- Sonic boom prediction

---

# 9. Avionics and Control Systems Analysis

## Flight Control Analysis
- Control law development
- Stability augmentation
- Fly-by-wire analysis
- Autopilot tuning

## Guidance/Navigation
- INS/GPS integration
- Sensor fusion
- Kalman filtering

## Systems Integration
- Hardware-in-the-loop simulation
- Fault tolerance analysis
- Redundancy analysis

---

# 10. Safety and Reliability Analysis

## Reliability Engineering
- MTBF analysis
- Fault tree analysis
- FMEA/FMECA
- Reliability block diagrams

## Certification Analysis
- FAR/CS compliance
- Safety assessment
- Hazard analysis
- Failure condition classification

## Risk Analysis
- Probabilistic risk assessment
- Operational hazard analysis

---

# 11. Manufacturing and Production Analysis

## Manufacturability
- Tolerance stack-up
- Assembly analysis
- Tooling analysis
- Composite manufacturability

## Cost Analysis
- Life-cycle cost
- Direct operating cost
- Production cost estimation

---

# 12. Human Factors and Operations

## Cockpit Ergonomics
- Pilot visibility
- Reach analysis
- Workload analysis

## Operational Analysis
- Dispatch reliability
- Maintenance analysis
- Airport compatibility
- Turnaround analysis

---

# 13. Systems Engineering Analysis

## Weight and Balance
- CG analysis
- Inertia tensor estimation
- Loading envelope analysis

## Systems Integration
- Hydraulic system analysis
- Electrical power analysis
- Environmental systems analysis

---

# 14. Specialized Aircraft Analyses

## UAV/Drone Analysis
- Autonomous flight analysis
- Swarm coordination
- Battery endurance optimization

## Stealth Analysis
- Radar cross section (RCS)
- Infrared signature
- Electromagnetic compatibility

## Spaceplane/Reentry
- Reentry heating
- Orbital mechanics
- TPS sizing

## Naval Aviation
- Carrier landing analysis
- Arresting gear loads
- Corrosion/salt exposure

---

# 15. Optimization and Multidisciplinary Design

## Design Optimization
- Shape optimization
- Topology optimization
- Genetic algorithms
- Adjoint optimization

## Multidisciplinary Design Optimization (MDO)
- Aero-structural optimization
- Performance-weight optimization
- Cost-performance optimization

---

# 16. Experimental and Validation Analysis

## Wind Tunnel Testing
- Force balance testing
- Pressure tap measurements
- PIV flow visualization

## Flight Test Analysis
- Parameter identification
- Performance validation
- Handling qualities evaluation

## Structural Testing
- Static proof testing
- Fatigue testing
- Vibration testing

---

# 17. Regulatory and Certification Analysis

## Regulatory Bodies
- FAA compliance
- EASA compliance
- Military airworthiness compliance

## Certification-Specific Analyses
- Bird strike compliance
- Lightning strike analysis
- HIRF analysis
- Evacuation timing
- Fire/smoke analysis

---

# 18. Emerging Areas

## AI/Autonomy
- Autonomous navigation
- AI-assisted flight control
- Fault-detection AI
- Swarm behavior optimization

## Sustainable Aviation
- Hydrogen aircraft analysis
- SAF compatibility
- Hybrid-electric mission analysis
- Contrail prediction
- Climate impact modeling

## Urban Air Mobility / eVTOL
- Rotor interaction analysis
- Transition flight analysis
- Noise footprint analysis
- Redundant propulsion safety

---

# Overall Design Philosophy

A modern aircraft program usually combines many of these simultaneously in a multidisciplinary loop:
- Aerodynamics
- Structures
- Propulsion
- Controls
- Thermal
- Manufacturing
- Certification
- Cost
- Operations

This coupling is why modern aircraft design increasingly uses:
- Multidisciplinary Design Optimization (MDO)
- Digital twins
- AI-assisted optimization
- Large-scale simulation orchestration
- Surrogate models
- Reduced-order models
- Agentic engineering workflows