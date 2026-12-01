const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const decisionPath = 'Cold War Iron Curtain/common/decisions/US_HOUSE.txt';
const working = process.argv.includes('--working');
const original = (working ? fs.readFileSync(decisionPath) : execFileSync('git', ['--no-lazy-fetch', 'show', `HEAD:${decisionPath}`])).toString('utf8');
const newline = original.includes('\r\n') ? '\r\n' : '\n';
let script = original.replaceAll('\r\n', '\n');

const names = [
  'Food_Stamp_Act', 'Fair_Tax_Act', 'Coal_Act', 'Crime_Control_and_Safe_Streets_Act',
  'Occupational_Safety_and_Health_Act', 'Consumer_Product_Safety_Act', 'Foreign_Assistance_Act', 'Equal_Pay_Act',
  'Public_Broadcasting_Act', 'Revenue_and_Expenditure_Control_Act', 'Economic_Stabilization_Act', 'Metric_Conversion_Act',
  'State_Education_Autonomy_Act_Vote', 'Student_Freedom_of_Choice_Act_Vote', 'Balanced_Budget_Amendment_Act_Vote',
  'Universal_Childcare_Benefits_Act_Vote', 'Enviromental_Protection_Act84_Vote', 'Enviromental_Protection_Act88_Vote',
  'Drug_Addiction_Treatment_Act_Vote', 'Chaffee_Gephardt_Tax_Reform_Act_Vote',
  'Fostercare_and_Adoption_Reform_Act_Vote', 'FEC', 'American_Manufacturing_Modernization_Act_Vote',
  'Federal_Energy_Reorganization_Act_Vote', 'Alternative_Energy_Development_Fund_Act_Vote',
  'Government_Guaranteed_Jobs_Program_Vote', 'Peace_Corps_Expansion_Act_Vote',
  'National_Oil_Import_Authority_Act_Vote', 'Federal_Energy_Corporation_Act_Vote',
  'Consumer_Protection_Act84_Vote', 'Energy_Modernization_Act_Vote',
  'Civil_and_Voting_Rights_Restoration_and_Enforcement_Act_Vote', 'Civil_Rights_Act91_Vote', 'McCarran_Walter_Act_Override',
];

function bill(name) {
  const pattern = new RegExp(`^\\t${name}\\s*=\\s*\\{[^\\n]*\\n[\\s\\S]*?^\\t\\}[^\\n]*$`, 'm');
  const found = script.match(pattern);
  if (!found) throw new Error(`Missing block ${name}`);
  return found[0];
}

if (process.argv.includes('--inspect')) {
  const first = Number(process.argv[3] || 0);
  const last = Number(process.argv[4] || names.length);
  for (const name of names.slice(first, last)) {
    let block;
    try { block = bill(name); } catch (error) { console.log(error.message); continue; }
    console.log(block.split('\n').filter((line) => !/senate_|house_|USA_(begin|record|finish)|usa_(current|vote)|bipartisan|vote_passed|always = no|allowed =|visible =|ai_will_do|fire_only_once|days_remove|parliament\.1|us_congress\.100|USA_CONGRESS_DECISION_VOTE_TT|^\s*lobby_/.test(line)).join('\n'));
  }
}
