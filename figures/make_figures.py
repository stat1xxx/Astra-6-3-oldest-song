"""Figures for the README, from data/notes.csv and the Nationalmuseet photo of the stone."""
import os, csv, sys
import numpy as np, cv2, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'notes.csv'))))
INK, GRID, CY, GOLD = '#1b2430', '#d9dee5', '#0a8fb0', '#c98a00'
LC = ['#0a8fb0', '#c98a00', '#2e8b57', '#b03a2e']
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': INK, 'axes.grid': True, 'grid.color': GRID,
                     'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 150})
# 1. where the 37 signs are on the stone
photo = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'media', 'stone-detail.jpg')
im = cv2.cvtColor(cv2.imread(photo), cv2.COLOR_BGR2RGB); sc = im.shape[1] / 411
fig, ax = plt.subplots(figsize=(6.2, 8.4)); ax.imshow(im); ax.axis('off'); ax.grid(False)
for r in rows:
    x, y = float(r['stone_x']) * sc, float(r['stone_y']) * sc; c = LC[int(r['line']) - 1]
    ax.add_patch(plt.Rectangle((x - 9 * sc, y - 9 * sc), 18 * sc, 18 * sc, fill=False, ec=c, lw=1.6))
    ax.text(x, y - 11 * sc, r['n'], color=c, ha='center', va='bottom', fontsize=7, fontweight='bold')
ax.set_title('The 37 musical signs, numbered in playing order', fontsize=11)
fig.text(0.5, 0.02, 'Photo: Nationalmuseet (Denmark), CC BY-SA 3.0', ha='center', fontsize=7, color='#666')
fig.tight_layout(); fig.savefig(os.path.join(HERE, '01-signs-on-stone.png')); plt.close(fig)
# 2. the melody, line by line
order = ['E4', 'F#4', 'G4', 'A4', 'B4', 'C#5', 'D5', 'E5']
fig, ax = plt.subplots(figsize=(10, 3.8))
for r in rows:
    s, d, k = float(r['start_s']), float(r['dur_s']), order.index(r['pitch'])
    ax.add_patch(plt.Rectangle((s, k - 0.35), d - 0.04, 0.7, color=LC[int(r['line']) - 1]))
ax.set_yticks(range(len(order)), order); ax.set_xlim(0, 18.5); ax.set_ylim(-0.7, 7.7); ax.set_xlabel('seconds')
for k, (t, lab) in enumerate(((0, 'While you live, shine'), (4.56, 'Don’t grieve at all'), (9.12, 'Life is short'), (13.68, 'Time takes its toll'))):
    ax.text(t + 0.1, 7.45, lab, color=LC[k], fontsize=9, va='center')
fig.tight_layout(); fig.savefig(os.path.join(HERE, '02-melody.png')); plt.close(fig)
# 3. which pitches the song uses
cnt = [sum(1 for r in rows if r['pitch'] == p) for p in order]
beats = [sum(int(r['beats']) for r in rows if r['pitch'] == p) for p in order]
fig, ax = plt.subplots(figsize=(7.5, 3.4)); x = np.arange(len(order))
ax.bar(x - 0.2, cnt, 0.4, color=CY, label='notes'); ax.bar(x + 0.2, beats, 0.4, color=GOLD, label='beats held')
ax.set_xticks(x, order); ax.legend(frameon=False); ax.set_ylabel('count')
fig.tight_layout(); fig.savefig(os.path.join(HERE, '03-pitches.png')); plt.close(fig)
print('figures written')
