"""Project 1+2: Shot map + passing network — Argentina vs France, World Cup Final 2022.
Data: StatsBomb Open Data (match 3869685). Tools: pandas + mplsoccer."""
import json
import pandas as pd
import matplotlib.pyplot as plt
from mplsoccer import Pitch
from collections import Counter

with open('events_final.json') as f:
    events = json.load(f)
df = pd.json_normalize(events, sep='_')

# ---------- SHOT MAP ----------
shots = df[df['type_name'] == 'Shot'].copy()
shots['xg'] = shots['shot_statsbomb_xg']
shots['is_goal'] = shots['shot_outcome_name'] == 'Goal'
# exclude shootout (period 5)
shots_reg = shots[shots['period'] < 5]

for team in ['Argentina', 'France']:
    s = shots_reg[shots_reg['team_name'] == team]
    print(f"{team}: {len(s)} shots, xG total = {s['xg'].sum():.2f}, goals = {s['is_goal'].sum()}")

fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))
for ax, team, color in zip(axes, ['Argentina', 'France'], ['#75AADB', '#0055A4']):
    pitch = Pitch(pitch_type='statsbomb', pitch_color='#22312b', line_color='white')
    pitch.draw(ax=ax)
    s = shots_reg[shots_reg['team_name'] == team]
    for _, sh in s.iterrows():
        x, y = sh['location'][0], sh['location'][1]
        ax.scatter(x, y, s=sh['xg'] * 1400 + 40,
                   facecolor='#FFD700' if sh['is_goal'] else color,
                   edgecolor='black' if sh['is_goal'] else 'white',
                   linewidth=1.6 if sh['is_goal'] else 0.7, alpha=0.9, zorder=5)
    ax.set_title(f"{team} — {len(s)} shots, xG {s['xg'].sum():.2f}, {s['is_goal'].sum()} goals\n"
                 f"(marker size = xG, gold = goal)", color='white', fontsize=12)
fig.patch.set_facecolor('#22312b')
plt.tight_layout(rect=[0, 0, 1, 0.90])
plt.savefig('shot_map_final.png', dpi=200, facecolor=fig.get_facecolor())
print("saved shot_map_final.png")

# top shots by xG
top = shots_reg.sort_values('xg', ascending=False).head(5)
for _, sh in top.iterrows():
    print(f"Top shot: {sh['player_name']} ({sh['team_name']}) min {sh['minute']} xG {sh['xg']:.2f} -> {sh['shot_outcome_name']}")

# ---------- PASSING NETWORK (Argentina, until first substitution) ----------
subs = df[(df['type_name'] == 'Substitution') & (df['team_name'] == 'Argentina')]
first_sub_min = int(subs['minute'].min()) if len(subs) else 120
print("Argentina first substitution minute:", first_sub_min)

passes = df[(df['type_name'] == 'Pass') & (df['team_name'] == 'Argentina') &
            (df['minute'] < first_sub_min) & (df['pass_outcome_name'].isna()) &
            (df['pass_type_name'] != 'Throw-in')].copy()
passes = passes[passes['pass_recipient_name'].notna()]
print("Argentina successful open passes before first sub:", len(passes))

# average positions
locs = passes.groupby('player_name')['location'].apply(
    lambda L: (sum(l[0] for l in L) / len(L), sum(l[1] for l in L) / len(L)))
counts = passes['player_name'].value_counts()
pairs = Counter(zip(passes['player_name'], passes['pass_recipient_name']))

# pass-end involvement share (Chapter 7 style)
involved = Counter()
for _, p in passes.iterrows():
    involved[p['player_name']] += 1
    involved[p['pass_recipient_name']] += 1
total_ends = sum(involved.values())
print("Top involvement (share of pass-ends):")
for name, c in involved.most_common(5):
    print(f"  {name}: {c} ends = {100*c/total_ends:.1f}%")
print("Top pairs:")
for (a, b), c in pairs.most_common(5):
    print(f"  {a} -> {b}: {c}")

fig, ax = plt.subplots(figsize=(11, 7.5))
pitch = Pitch(pitch_type='statsbomb', pitch_color='#22312b', line_color='white')
pitch.draw(ax=ax)
max_count = counts.max()
SHORT = {
    'Emiliano Martínez': 'Martínez', 'Cristian Gabriel Romero': 'Romero',
    'Nicolás Hernán Otamendi': 'Otamendi', 'Nahuel Molina Lucero': 'Molina',
    'Nicolás Alejandro Tagliafico': 'Tagliafico', 'Rodrigo Javier De Paul': 'De Paul',
    'Enzo Fernandez': 'Enzo Fernández', 'Alexis Mac Allister': 'Mac Allister',
    'Lionel Andrés Messi Cuccittini': 'Messi', 'Julián Álvarez': 'J. Álvarez',
    'Ángel Fabián Di María Hernández': 'Di María',
}
for name, (x, y) in locs.items():
    ax.scatter(x, y, s=300 + 1400 * counts[name] / max_count, color='#75AADB',
               edgecolor='white', linewidth=1.2, zorder=5)
    label = SHORT.get(name, name.split()[-1])
    yoff = 5.2 if y < 72 else -6.0
    ax.text(x, y + yoff, label, color='white', ha='center', fontsize=10, zorder=7,
            bbox=dict(boxstyle='round,pad=0.25', facecolor='#22312b', edgecolor='none', alpha=0.75))
for (a, b), c in pairs.items():
    if c >= 4 and a in locs and b in locs:
        x1, y1 = locs[a]; x2, y2 = locs[b]
        ax.plot([x1, x2], [y1, y2], color='white', alpha=min(0.15 + c / 30, 0.85),
                linewidth=c / 2.2, zorder=3)
top_name, top_c = involved.most_common(1)[0]
ax.set_title(f"Argentina passing network — WC Final 2022 (until first sub, min {first_sub_min})\n"
             f"Most involved: {top_name} — {100*top_c/total_ends:.1f}% of all pass-ends",
             color='white', fontsize=12)
fig.patch.set_facecolor('#22312b')
plt.tight_layout()
plt.savefig('passing_network_argentina.png', dpi=200, facecolor=fig.get_facecolor())
print("saved passing_network_argentina.png")
