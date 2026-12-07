# Mikhail Gorbachev the Stalinist, the Kaganovich line: the October 1980 plenum (sov_katushev.20) to 1991.
# Leaders plan: Mikhail Gorbachev (1980-1991), FP Confrontation; goal: restore true Stalinism.
from late import tree
SPEC = dict(key='gorbachev_st', prefix='SOV_gs_', tree='SOV_Gorbachev_Stalinist', ns='sov_gorb_st', title='Gorbachev the Stalinist',
    plans=[10, 11, 12], start='1980.10.21', end='1991.12.25', end_label='1991',
    intro=('The October Plenum: Gorbachev Elected', 'sov_katushev.20: the young Stalinist from Stavropol inherits Katushev\'s purged Party', 'sov_katushev.20'),
    meter=('Mobilisation', 'SOV_gs_mob', 20, 'how far the country has been put back on the Stalinist footing: plans, discipline, the cult of the leader.', 'Mobilisation'),
    hero_h='Gorbachev\'s Union, 1980 to 1991: true Stalinism restored', sub='M. S. Gorbachev (Stalinist) · October 1980 to 1991 · draft 1',
    hero_p='In the Kaganovich line Katushev purges the cyberneticians and hands the Party to Mikhail Gorbachev, a young believer in the Stalin of the plans and of discipline. The leaders plan gives him confrontation and one goal: restore true Stalinism. Mobilisation is the meter.',
    branches=[
     ('Restore True Stalinism', [('Restore True Stalinism', 'The plan\'s goal: Mobilisation +5, Party content'),
        ('The Short Course Reprinted', 'Mobilisation +5, stability up'), ('Stalin\'s Name Restored', 'Volgograd becomes Stalingrad again: Mobilisation +5, people irritated'),
        ('The Cadres Decide Everything', 'Party content'), ('A New Vozhd', 'Gorbachev\'s portraits in every office: Mobilisation +10, stability up'),
        ('A Collective Presidium', 'Party content, Mobilisation -5'), ('The Organs Strengthened', 'KGB efficiency up'),
        ('The XXVII Congress', 'Stability up', '1986.02.25'), ('A New Short Course', 'Mobilisation +5'), ('Seventy Years of October', 'Stability up, Mobilisation +5', '1987.11.07')]),
     ('The Mobilised Economy', [('Plan, Not Market', 'Planning speed up'), ('Shock Construction Sites', 'Military production up, Mobilisation +5'),
        ('Labour Armies for Siberia', 'Manpower up, people irritated'), ('Gosplan Supreme', 'Planning speed up'),
        ('Norms Raised', 'Productivity up, people irritated, Mobilisation +5'), ('Bonuses for Norms Met', 'Productivity up, people content'),
        ('The Food Programme', 'Food up', '1982.05.24'), ('Heavy Industry First', 'Military production up'), ('The Kolkhozes Disciplined', 'Food up, Mobilisation +5'),
        ('The Twelfth Plan Fulfilled', 'Stability up', '1990.06.01')]),
     ('Vigilance', [('Vigilance', 'KGB efficiency up'), ('Dissidents to the Camps', 'Mobilisation +5, people irritated'),
        ('Close the Borders', 'Stability up'), ('Jamming Western Radio', 'Party content'), ('Show Trials', 'Mobilisation +10, stability down'),
        ('Quiet Arrests', 'Stability up'), ('Psychiatric Hospitals', 'KGB efficiency up, people irritated'), ('A Society Watched', 'Mobilisation +5'),
        ('The Republics Disciplined', 'Republic opinions down, stability up'), ('Order Restored', 'Stability up')])],
    fp=('Confrontation', [('Confrontation', 'The plan\'s foreign line: war support up'), ('No Talks in Geneva', 'War support up'),
        ('The SS-20 Forward', 'Military production up'), ('Cuba and Nicaragua Armed', 'CUB opinion up, NIC opinion up'),
        ('Victory in Afghanistan', 'Army experience, war support up'), ('A Negotiated Withdrawal', 'Stability up'),
        ('Back the Sandinistas', 'NIC opinion up'), ('Pressure on the West', 'War support up'), ('A Ring of Allies', 'Stability up'), ('Military Superiority', 'War support up')]),
    ev=[['1980.10.21', 'Gorbachev elected', 'sov_katushev.20', 'Katushev tree']])
N, START, END, ORDER, META, TABLES = tree(SPEC)
SLIP = 90
