SkillOptim
========================================================================

Skill Optimization simulator cli tool.

This CLI tool takes the following information to optimize the skill
acquisition strategy for the optimization target.

- CSV containing the set of skills to choose from and parameters gained
  through each skill level for specified cost to obtain that skill level.
- External Python script to calculate the optimization target (i.e. DPS,
  Damage, Score etc.), based on the accumulated parameters from each skill
  in the CSV.
- Total cost available for the optimization.

Also, based on the same CSV and optimization target script, you may also
provide a specific build csv with skill name and skill level to output
the optimization target score of the specific build.

Installation
------------------------------------------------------------------------

No Release yet.

~~~shell
> pipx install skilloptim
~~~

Usage
------------------------------------------------------------------------

### Skillset CSV

You will need to provide a CSV file containing the information of skills
with information on each skill level, cost to gain said skill level and
the parameters given by the skill.

The first three columns must be `skill,level,cost` and any following
parameters will be provided to the optimization target script.

Example might be as follows

~~~csv
skill,level,cost,STR,CR,CD,DMG_MULT
Fireball,0,0,0,0,0,0
Fireball,1,1,5,0.02,0,0
Fireball,2,1,8,0.03,0,0
Fireball,3,1,12,0.04,0.05,0
Fireball,4,1,15,0.05,0.10,0
Fireball,5,1,18,0.06,0.15,0
Fireball,6,1,22,0.07,0.20,0
IceShard,0,0,0,0,0,0
IceShard,1,1,0,0.03,0,0
IceShard,2,1,0,0.05,0,0
IceShard,3,1,0,0.07,0,0
IceShard,4,1,0,0.09,0,0
IceShard,5,1,0,0.11,0,0
IceShard,6,1,0,0.13,0,0.01
~~~

Format requirements:

* Each skill must have skill level 0 with cost.
* Each skill must be defined consecutively from level 0 to its max level
* Max level may differ between skills.
* Each parameters will be summed between skills before passing to the
  optimization target function.

### Optimization Target script

Optimization target score will be used to simulate the effectiveness
of a given set of skills to compare different builds and optimize to maximize
this score given the budget cost and the set of skills in CSV.

Optimization target score is calculated using an external python script
with the following Interface

`def compute_score(stats: Dict[str, float]) -> float:`

The stats dictionary will contain all the accumulated stats and can be accessed
with the key being the CSV column title.

Example code to extract all stats from example CSV above.

~~~python
strength = stats.get("STR", 0)
crit_rate = stats.get("CR", 0)
crit_dmg = stats.get("CD", 0)
dmg_mult = stats.get("DMG_MULT", 0)
~~~

The return value must be the score (larger is considered better).  So, your
compute_score function may calculate something like DPS simulation from the
given parameters.

### opt

Optimize based on given CSV, target function and cost

~~~shell
> skilloptim opt [OPTION] CSV
~~~

* -c, --cost `COST`
  * COST is the maximum cost the optimization can use to
    acquire skill levels.
* -o, --optimize-target `SCRIPT_FILE`
  * `SCRIPT_FILE` contains a python script with `compute_score` function
    to calculate the optimization target score based on current Stats
* -C, --config CFG
  * CFG: Path to Configuration File (default: skilloptim.yml)
* `CSV`
  * CSV file containing the skill information.
* -v, --verbose
    * verbosity

### eval

Evaluate the optimization score of a given build.  Outputs the score
and total cost for the build.

~~~shell
> skilloptim eval [OPTION] CSV BUILD_CSV
~~~

* -o, --optimize-target `SCRIPT_FILE`
  * `SCRIPT_FILE` contains a python script with `compute_score` function
    to calculate the optimization target score based on current Stats
* -C, --config CFG
  * CFG: Path to Configuration File (default: skilloptim.yml)
* `CSV`
  * CSV file containing the skill information.
* `BUILD_CSV`
  * CSV file containing the current skill set to evaluate for the optimization
    score.
* -v, --verbose
    * verbosity

#### BUILD_CSV

CSV file containing the skill and level of each skill in a build.

* Columns are `skill,level`
* skill must correspond to the skill name in the skill information CSV
* skill must not be repeated.
* skill must have the level in a build.

### Configuration file

YAML based configuration file (default file name: skilloptim.yaml)
is used to store default settings for the tool.
The command line options will take precedence over the configuration parameters.

Following shows the default settings of the configuration

~~~yaml
cost: 0
target: optimize_target.py
~~~

Known Issues
------------------------------------------------------------------------

Need to be implemented.

Development
------------------------------------------------------------------------

### Building an Executable

Install pyinstaller and package the project.
May want to use venv when executing the pyinstaller.

First, enter venv and install the local package and pyinstaller

~~~shell
>. .venv/Scripts/activate
(.venv) >pip install .
Processing /path/to/proj/SkillOptim
~snip~
Installing collected packages: skilloptim
    Running setup.py install for skilloptim ... done
Successfully installed skilloptim-0.1.0

(.venv) >pip install pyinstaller
~snip~
Successfully installed pyinstaller-3.6
~~~

Use pyinstaller to build the exe file.

~~~shell
(.venv) >pyinstaller skilloptim\cli.py --onefile --name skilloptim
~snip~
13691 INFO: Building EXE from EXE-00.toc completed successfully.
~~~

Executable should be ready in dist/skilloptim.exe

### Versioning

The project will follow the [semver2.0](http://semver.org/) versioning scheme.
With initial development phase starting at 0.1.0 and increasing
minor/patch versions until we deploy the tool to production
(and reach 1.0.0).
The interface relevant to versioning is whatever defined in this
document's "Usage" section (includes all (sub)commands, their cli arguments,
and the format of the configuration file "skilloptim.yaml").

