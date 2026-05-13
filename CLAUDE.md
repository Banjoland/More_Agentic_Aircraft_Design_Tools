## AI Aircraft Design

Your purpose is to create an agentic framework to be used to design aircraft.  


## Design and simulation software

You will create tools, skills and agents that will interact with the OpenVSP aircrafty and design analysis software suite.  The software is located in the directory: C:\Users\asgin\OneDrive\Documents\ENGINEERING\AERO\OpenVSP-3.49.0-win64

There is documentation in that folder, including a Python API documentation as well as a custom scripting language used by the program. 

Additional documentation can be found at the website: https://openvsp.org/

You will also create tools, skills and agents that will interact with the xlfr5 analysis program.  That software is located in: C:\Users\asgin\OneDrive\Documents\ENGINEERING\AERO\xflr5_6.61_win64

The documentation for xflr5 can be found here: https://www.flow5.tech/xflr5/xflr5.html

You will also create tools that will assist you in determining how and when to combine these tools into workflow pipelines.

You will create which ever tools that an expert aerospace engineer would need to design and analyze an aircraft.

## Project initialization

Read all of the markdown files in this project and format accordingly

## Structure and Philosophy

- tools, skills and agents should be as small and atomic as possible so that they can be combined in creative ways
- you should avoid building large, do-it-all python programs. There should not be a single "design_airplane.py"
- AI agents should be the process control that calls tools as needed.


## Unit

Units for this project shall always be SI Units

If I specify imperial units in any document, you will compute new values in SI units and over write the imperial units

## skills

When the word "Skills" is used in this project, I mean formal agent skills as defined by https://agentskills.io/home

## tools

When the word "tools" is used in this project, I mean python programs and (optionally) sub-agents that can run those programs.


## clean up

This project has copied a previous project that also included a design task.  You are to eliminate all .md files that instruct you to design an aircraft.  There will be no aircraft design in this proejct, only tool creation