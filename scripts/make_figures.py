import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# Dataset
models = ['Qwen2.5-0.5B', 'Qwen2.5-1.5B', 'Qwen2.5-3B']
mb = np.array([485, 1111, 2099])
prefill_j = np.array([0.0941, 0.1452, 0.2712])
decode_j = np.array([0.4410, 0.7616, 1.3038])

# Fit lineare su decode (usando solo 0.5B e 1.5B, predici 3B)
x_fit = np.array([485, 1111])
y_fit = np.array([0.4410, 0.7616])
b, a = np.polyfit(x_fit, y_fit, 1)

# Fit lineare su prefill (tutti i punti, per mostrare che non regge)
b_p, a_p = np.polyfit(mb, prefill_j, 1)

# --- Figura 1: 2 pannelli ---
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Pannello prefill
ax = axes[0]
ax.scatter(mb, prefill_j, s=100, c='tab:blue', label='measured', zorder=3)
x_line = np.linspace(0, 2200, 100)
ax.plot(x_line, a_p + b_p * x_line, '--', color='tab:blue', alpha=0.5, label=f'linear fit (b={b_p:.6f})')
ax.set_xlabel('Model file size (MB)')
ax.set_ylabel('J/token (prefill, net)')
ax.set_title('Prefill: J/token vs model size')
ax.grid(True, alpha=0.3)
ax.legend()
for i, m in enumerate(models):
    ax.annotate(m.split('-')[1], (mb[i], prefill_j[i]), textcoords='offset points', xytext=(5, 5), fontsize=8)

# Pannello decode
ax = axes[1]
ax.scatter(mb, decode_j, s=100, c='tab:red', label='measured', zorder=3)
ax.plot(x_line, a + b * x_line, '--', color='tab:red', alpha=0.7, label=f'fit on 0.5B+1.5B: a={a:.3f}, b={b:.6f}')
ax.set_xlabel('Model file size (MB)')
ax.set_ylabel('J/token (decode, net)')
ax.set_title('Decode: J/token vs model size (linear model)')
ax.grid(True, alpha=0.3)
ax.legend()
for i, m in enumerate(models):
    ax.annotate(m.split('-')[1], (mb[i], decode_j[i]), textcoords='offset points', xytext=(5, 5), fontsize=8)
# Predizione per 3B
pred_3b = a + b * 2099
ax.annotate(f'pred 3B: {pred_3b:.3f}', xy=(2099, pred_3b), xytext=(1700, 1.15),
            arrowprops=dict(arrowstyle='->', color='gray'), fontsize=9, color='gray')

plt.tight_layout()
plt.savefig('figures/j_per_token_vs_size.png', dpi=150)
print('Saved figures/j_per_token_vs_size.png')
plt.close()

# --- Figura 2: ratio decode/prefill ---
ratio = decode_j / prefill_j
fig, ax = plt.subplots(figsize=(7, 5))
bars = ax.bar(models, ratio, color=['tab:blue', 'tab:orange', 'tab:green'])
ax.set_ylabel('Decode / Prefill J/token ratio')
ax.set_title('Decode costs 4.7-5.3x more than prefill per token')
ax.grid(True, alpha=0.3, axis='y')
for bar, r in zip(bars, ratio):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05, f'{r:.2f}x', ha='center', fontsize=10)
plt.tight_layout()
plt.savefig('figures/decode_prefill_ratio.png', dpi=150)
print('Saved figures/decode_prefill_ratio.png')
plt.close()

print('')
print('=== Fit summary ===')
print(f'Decode linear fit (on 0.5B+1.5B): a = {a:.4f} J/token, b = {b:.6f} J/MB')
print(f'Prediction for 3B: {a + b*2099:.4f} J/token (measured: 1.3038)')
print(f'Prefill linear fit (all 3): a = {a_p:.4f}, b = {b_p:.6f}')

