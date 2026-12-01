
const fs = require("node:fs");
const path = require("node:path");
const cp = require("node:child_process");
const assert = require("node:assert/strict");
const out = "scratch/cwic-bugfix-200/f";

function edit(group, file, update) {
  const source = "Cold War Iron Curtain/" + file;
  const git = cp.execFileSync("git", ["status", "--porcelain", "--", source], {encoding: "utf8"});
  const buffer = git ? cp.execFileSync("git", ["show", "HEAD:" + source]) : fs.readFileSync(source);
  const original = buffer.toString("latin1");
  const eol = original.includes("\r\n") ? "\r\n" : "\n";
  assert.equal(original.replace(/\r\n/g, "").includes("\n") && eol === "\r\n", false, source + " has mixed line endings");
  const updated = update(original.replace(/\r\n/g, "\n"));
  assert.notEqual(updated, original.replace(/\r\n/g, "\n"), source);
  const destination = path.join(out, String(group), source);
  fs.mkdirSync(path.dirname(destination), {recursive: true});
  fs.writeFileSync(destination, updated.replace(/\n/g, eol), "latin1");
}

function replace(text, old, next) {
  if (old instanceof RegExp) {
    assert.equal([...text.matchAll(new RegExp(old.source, "g" + old.flags.replace("g", "")))].length, 1, old.source);
  } else {
    assert.equal(text.split(old).length, 2, old);
  }
  return text.replace(old, next);
}

function entry(text, indent, name, update) {
  const start = text.indexOf("\n" + indent + name + " = {");
  assert.ok(start >= 0, name);
  const end = text.indexOf("\n" + indent + "}", start + 1);
  assert.ok(end > start, name);
  return text.slice(0, start) + update(text.slice(start, end)) + text.slice(end);
}

edit(181, "common/decisions/trieste_crisis.txt", text => {
  text = replace(text, "on_cancel = YUG_koper.2", "on_cancel = YUG_koper.1");
  return replace(text, "            set_global_flag = ita_annexed_koper\n", "");
});
edit(181, "events/trieste_crisis.txt", text => {
  return replace(text, /name = ITA_koper\.1\.a[\s\S]*?transfer_state = 1673\n        \}/, "$&\n\t\tset_global_flag = ita_annexed_koper");
});

edit(183, "common/decisions/west_african_federation.txt", text => {
  text = entry(text, "\t", "partially_sierra_leone", section => {
    return replace(section, /^\t{5}create_country_leader = \{\n\t{6}name = [^\n]+\n\t{6}picture = "Felix_Houphouet_Boigny\.dds"\n\t{6}ideology = pan_africanism\n\t{5}\}\n/m, "");
  });
  text = entry(text, "\t", "align_the_gambia", section => replace(section, "target = SEN", "target = GAM"));
  return entry(text, "\t", "partially_the_gambia", section => replace(section, "puppet = SEN", "puppet = GAM"));
});

edit(186, "common/ideas/CHI_Ideas.txt", text => {
  for (const manufacturer of ["CSBC_Corporation", "gongxian_arsenal", "taiyuan_arsenal"]) {
    text = entry(text, "\t\t", manufacturer, section => replace(section,
      /(\t{4})OR = \{\n\t{5}CHI = \{(\n\t{6}has_completed_focus = [A-Za-z0-9_]+\n\t{6}has_completed_focus = [A-Za-z0-9_]+\n\t{5}\})[ \t]*\n\t{4}\}/,
      "$1CHI = {\n\t\t\t\t\tOR = {$2\n\t\t\t\t}"
    ));
  }
  return text;
});

edit(188, "common/ideas/IC_Manufactorers.txt", text => {
  text = entry(text, "\t\t", "Minsk_Tractors_Works", section => replace(section,
    /original_tag = SOV[ \t]*\n\n\t{4}has_completed_focus = BERMAL_Ramp_Up_Tractors/,
    "original_tag = SOV\n\t\t\t}\n\n\t\t\tavailable = {\n\t\t\t\thas_completed_focus = BERMAL_Ramp_Up_Tractors"
  ));
  return entry(text, "\t\t", "Eni", section => replace(section,
    "original_tag = ITA\n\t\t\t\tOR = {",
    "original_tag = ITA\n\t\t\t}\n\n\t\t\tavailable = {\n\t\t\t\tOR = {"
  ));
});

edit(190, "common/ideas/Indonesia.txt", text =>
  entry(text, "\t\t", "INO_Indonesian_Economic_Boom", section => replace(section,
    "set_temp_variable = { money_to_gain = 5 }",
    "set_temp_variable = { money_to_gain = 5 }\n\t\t\t\tadd_money_with_tooltip_effect = yes"
  ))
);

edit(191, "common/ideas/KOR.txt", text => entry(text, "\t\t", "KOR_national_security_act", section => {
  section = replace(section, "compliance_growth_on_our_occupied_states = -0.1", "compliance_growth_on_our_occupied_states = 0.1");
  for (const modifier of ["resistance_damage_to_garrison", "resistance_growth", "resistance_target"]) {
    section = replace(section, modifier + "_on_our_occupied_states = 0.1", modifier + "_on_our_occupied_states = -0.1");
  }
  return section;
}));

edit(192, "common/ideas/MNC_Effects.txt", text =>
  entry(text, "        ", "cwic_mnc_elite_capture_t5", section => replace(section, "consumer_goods_factor = 0.01", "consumer_goods_factor = 0.10"))
);

edit(193, "common/ideas/New_Ideologies_Ideas.txt", text => {
  text = entry(text, "\t\t", "Turkish_Reperations", section => replace(section, "tag = HOL", "tag = TUR"));
  text = entry(text, "\t\t", "TUR_Peripheral_Pact", section => replace(section, "tag = TUR", "tag = ISR"));
  text = entry(text, "\t\t", "cultural_rev_anarchy4", section => {
    section = replace(section, "stability_weekly = -0.08", "stability_weekly = -0.008");
    return replace(section, "war_support_weekly = 0.08", "war_support_weekly = 0.008");
  });
  for (const idea of ["Office_of_Minority_Business_Enterprise", "ERA_Amendment", "War_Powers_Resolution"]) {
    text = entry(text, "\t\t", idea, section => replace(section,
      "allowed_civil_war = {\n\t\t\t\thas_government = communism\n\t\t\t}",
      "allowed_civil_war = {\n\t\t\t}"
    ));
  }
  for (const [idea, oldTag, tag] of [["french_advisors", "YUG", "FRA"], ["cuban_advisors", "YUG", "CUB"], ["thai_advisors", "BRD", "SIA"]]) {
    text = entry(text, "\t\t", idea, section => replace(section, "has_war_with = " + oldTag, "has_war_with = " + tag));
  }
  return text;
});

edit(200, "common/ideas/PRC_50s.txt", text => entry(text, "\t\t", "PRC_50s_People_s_War_of_Liberation_1", section => {
  section = replace(section, "army_attack_factor = 0.35", "attack_bonus_against = 0.35");
  return replace(section, "army_defence_factor = 0.1", "defense_bonus_against = 0.1");
}));

