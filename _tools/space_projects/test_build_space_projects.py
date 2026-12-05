# Run: python _tools/space_projects/test_build_space_projects.py
import os, sys, tomllib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_space_projects as b

names = b.game_names()
good = tomllib.loads('''
[[project]]
id = "sp_lv_test"
name = "Rocket"
desc = "Rocket"
countries = ["USA", "SOV"]

[[project]]
id = "sp_test"
name = "Test"
desc = "Test"
countries = ["USA", "SOV"]
techs = ["advanced_rocket_engines"]
launcher = { USA = "sp_lv_test", SOV = "sp_lv_test" }
news = 1
milestone = "satellite"
[[project.event]]
id = "sp_test_ev"
country = "USA"
name = "Apollo 1 Fire"
desc = "A fire in the cabin."
[[project.event.option]]
id = "sp_test_ev_a"
text = "Ground the programme"
progress = "loss.medium"
''')
assert b.check(good, names) == [], b.check(good, names)
out = b.build_project(good["project"][1])
for part in ("unique_prototype_rewards", "sp_progress.loss.medium", "allowed = { original_tag = USA }",
             "is_special_project_completed = sp:sp_lv_test", "cwic_space_first_satellite = yes", "space_news.1 }", "space_news.101"):
    assert part in out, part

bad = tomllib.loads('[[project]]\nid="x"\nname="x"\ndesc="x"\ntechs=["no_such_tech"]\ntime="forever"\nprojects=["nope"]\nmilestone="nope"\n')
assert len(b.check(bad, names)) == 4, b.check(bad, names)
print("OK")
