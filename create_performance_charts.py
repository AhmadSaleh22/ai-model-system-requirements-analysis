"""
Create Performance Visualizations for Thesis
Generates charts comparing model performance
"""

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

# Binary Classification Results
binary_results = {
    'SVM': {'accuracy': 0.9072, 'precision': 0.9083, 'recall': 0.9072, 'f1': 0.9069},
    'Naive Bayes': {'accuracy': 0.8711, 'precision': 0.8734, 'recall': 0.8711, 'f1': 0.8704},
    'Logistic Regression': {'accuracy': 0.8660, 'precision': 0.8704, 'recall': 0.8660, 'f1': 0.8648},
    'Random Forest': {'accuracy': 0.8196, 'precision': 0.8252, 'recall': 0.8196, 'f1': 0.8173}
}

# Multi-Class Results
multiclass_results = {
    'SVM': {'accuracy': 0.7396, 'precision': 0.7509, 'recall': 0.7396, 'f1_macro': 0.6107},
    'Naive Bayes': {'accuracy': 0.6771, 'precision': 0.7547, 'recall': 0.6771, 'f1_macro': 0.5623},
    'Logistic Regression': {'accuracy': 0.7188, 'precision': 0.7354, 'recall': 0.7188, 'f1_macro': 0.6032},
    'Random Forest': {'accuracy': 0.5938, 'precision': 0.6194, 'recall': 0.5938, 'f1_macro': 0.4699}
}

# Literature Comparison
literature_comparison = {
    'Rahman 2023': 0.81,
    'Binkhonain 2023': 0.63,
    'Our SVM (Binary)': 0.9072,
    'Our SVM (Multi)': 0.7396
}

print("Creating performance charts...")

# Chart 1: Binary Classification Comparison
fig, ax = plt.subplots(figsize=(12, 6))

models = list(binary_results.keys())
metrics = ['accuracy', 'precision', 'recall', 'f1']
x = np.arange(len(models))
width = 0.2

for i, metric in enumerate(metrics):
    values = [binary_results[model][metric] for model in models]
    ax.bar(x + i*width, values, width, label=metric.capitalize())

ax.set_xlabel('Models', fontsize=12, fontweight='bold')
ax.set_ylabel('Score', fontsize=12, fontweight='bold')
ax.set_title('Binary Classification Performance Comparison (FR vs NFR)', fontsize=14, fontweight='bold')
ax.set_xticks(x + width * 1.5)
ax.set_xticklabels(models)
ax.legend(loc='lower right')
ax.set_ylim([0.75, 1.0])
ax.grid(axis='y', alpha=0.3)

# Add value labels on bars
for i, metric in enumerate(metrics):
    values = [binary_results[model][metric] for model in models]
    for j, v in enumerate(values):
        ax.text(j + i*width, v + 0.01, f'{v:.3f}', ha='center', va='bottom', fontsize=8)

plt.tight_layout()
plt.savefig('outputs/chart_binary_comparison.png', dpi=300, bbox_inches='tight')
print("✓ Created: outputs/chart_binary_comparison.png")
plt.close()

# Chart 2: Multi-Class Classification Comparison
fig, ax = plt.subplots(figsize=(12, 6))

models = list(multiclass_results.keys())
metrics = ['accuracy', 'f1_macro']
x = np.arange(len(models))
width = 0.35

for i, metric in enumerate(metrics):
    values = [multiclass_results[model][metric] for model in models]
    label = 'F1-Macro' if metric == 'f1_macro' else 'Accuracy'
    ax.bar(x + i*width, values, width, label=label)

ax.set_xlabel('Models', fontsize=12, fontweight='bold')
ax.set_ylabel('Score', fontsize=12, fontweight='bold')
ax.set_title('Multi-Class NFR Classification Performance', fontsize=14, fontweight='bold')
ax.set_xticks(x + width / 2)
ax.set_xticklabels(models)
ax.legend()
ax.set_ylim([0.4, 0.8])
ax.grid(axis='y', alpha=0.3)

# Add value labels
for i, metric in enumerate(metrics):
    values = [multiclass_results[model][metric] for model in models]
    for j, v in enumerate(values):
        ax.text(j + i*width, v + 0.01, f'{v:.3f}', ha='center', va='bottom', fontsize=8)

plt.tight_layout()
plt.savefig('outputs/chart_multiclass_comparison.png', dpi=300, bbox_inches='tight')
print("✓ Created: outputs/chart_multiclass_comparison.png")
plt.close()

# Chart 3: Literature Comparison
fig, ax = plt.subplots(figsize=(10, 6))

studies = list(literature_comparison.keys())
accuracies = list(literature_comparison.values())

colors = ['#ff9999', '#ffcc99', '#66b3ff', '#99ff99']
bars = ax.barh(studies, accuracies, color=colors)

ax.set_xlabel('Accuracy', fontsize=12, fontweight='bold')
ax.set_title('Comparison with Published Literature', fontsize=14, fontweight='bold')
ax.set_xlim([0.5, 1.0])
ax.grid(axis='x', alpha=0.3)

# Add value labels
for i, (study, acc) in enumerate(zip(studies, accuracies)):
    ax.text(acc + 0.01, i, f'{acc:.1%}', va='center', fontweight='bold')

# Highlight our results
bars[2].set_edgecolor('green')
bars[2].set_linewidth(3)
bars[3].set_edgecolor('green')
bars[3].set_linewidth(3)

plt.tight_layout()
plt.savefig('outputs/chart_literature_comparison.png', dpi=300, bbox_inches='tight')
print("✓ Created: outputs/chart_literature_comparison.png")
plt.close()

# Chart 4: Model Performance Overview (Radar Chart)
fig = plt.figure(figsize=(12, 10))

categories = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
N = len(categories)

# Binary Classification Radar
ax1 = fig.add_subplot(221, projection='polar')
angles = [n / float(N) * 2 * np.pi for n in range(N)]
angles += angles[:1]

for model in models[:2]:  # SVM and NB
    values = [binary_results[model]['accuracy'],
              binary_results[model]['precision'],
              binary_results[model]['recall'],
              binary_results[model]['f1']]
    values += values[:1]
    ax1.plot(angles, values, 'o-', linewidth=2, label=model)
    ax1.fill(angles, values, alpha=0.1)

ax1.set_xticks(angles[:-1])
ax1.set_xticklabels(categories)
ax1.set_ylim(0.75, 1.0)
ax1.set_title('Binary Classification - Top Models', fontsize=12, fontweight='bold', pad=20)
ax1.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
ax1.grid(True)

# Chart 5: Training vs Test Accuracy
ax2 = fig.add_subplot(222)

models_short = ['SVM', 'NB', 'LR', 'RF']
train_acc = [0.9987, 0.9819, 0.9742, 1.0000]
test_acc = [0.9072, 0.8711, 0.8660, 0.8196]

x = np.arange(len(models_short))
width = 0.35

ax2.bar(x - width/2, train_acc, width, label='Training', alpha=0.8)
ax2.bar(x + width/2, test_acc, width, label='Testing', alpha=0.8)

ax2.set_xlabel('Models', fontweight='bold')
ax2.set_ylabel('Accuracy', fontweight='bold')
ax2.set_title('Training vs Testing Accuracy (Binary)', fontsize=12, fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(models_short)
ax2.legend()
ax2.set_ylim([0.8, 1.05])
ax2.grid(axis='y', alpha=0.3)

# Add overfitting indicators
for i, (train, test) in enumerate(zip(train_acc, test_acc)):
    gap = train - test
    if gap > 0.10:
        ax2.text(i, train + 0.01, '⚠️', ha='center', fontsize=12)

# Chart 6: Multi-Class by NFR Type (using test data)
ax3 = fig.add_subplot(223)

nfr_types = ['Security', 'Usability', 'Performance', 'Operability', 'Availability']
f1_scores = [0.85, 0.80, 0.79, 0.76, 0.80]  # SVM results

bars = ax3.barh(nfr_types, f1_scores, color='skyblue')
ax3.set_xlabel('F1-Score', fontweight='bold')
ax3.set_title('NFR Type Classification Performance (SVM)', fontsize=12, fontweight='bold')
ax3.set_xlim([0, 1.0])
ax3.grid(axis='x', alpha=0.3)

# Color code by performance
for i, (bar, score) in enumerate(zip(bars, f1_scores)):
    if score >= 0.8:
        bar.set_color('#90EE90')  # Light green
    elif score >= 0.75:
        bar.set_color('#FFD700')  # Gold
    else:
        bar.set_color('#FFA07A')  # Light salmon
    ax3.text(score + 0.01, i, f'{score:.2f}', va='center', fontweight='bold')

# Chart 7: Domain Ambiguity Comparison
ax4 = fig.add_subplot(224)

domains = ['E-Commerce', 'Healthcare', 'Banking', 'Ride-Share', 'Smart Home']
ambiguity_pct = [22.7, 27.3, 26.1, 43.5, 52.2]

colors_amb = ['green' if x < 30 else 'orange' if x < 45 else 'red' for x in ambiguity_pct]
bars = ax4.bar(domains, ambiguity_pct, color=colors_amb, alpha=0.7)

ax4.set_ylabel('Ambiguity Percentage (%)', fontweight='bold')
ax4.set_title('Requirements Ambiguity by Domain', fontsize=12, fontweight='bold')
ax4.set_ylim([0, 60])
ax4.grid(axis='y', alpha=0.3)

# Add threshold line
ax4.axhline(y=30, color='orange', linestyle='--', linewidth=1, label='Acceptable (30%)')
ax4.legend()

# Add value labels
for i, (bar, pct) in enumerate(zip(bars, ambiguity_pct)):
    ax4.text(i, pct + 1, f'{pct:.1f}%', ha='center', va='bottom', fontweight='bold')

plt.xticks(rotation=45, ha='right')

plt.tight_layout()
plt.savefig('outputs/chart_comprehensive_overview.png', dpi=300, bbox_inches='tight')
print("✓ Created: outputs/chart_comprehensive_overview.png")
plt.close()

# Chart 8: Detailed Model Comparison Table Visual
fig, ax = plt.subplots(figsize=(14, 8))
ax.axis('tight')
ax.axis('off')

# Binary classification table
table_data_binary = []
table_data_binary.append(['Model', 'Accuracy', 'Precision', 'Recall', 'F1-Score', 'Rank'])
for i, (model, metrics) in enumerate(binary_results.items(), 1):
    table_data_binary.append([
        model,
        f"{metrics['accuracy']:.4f}",
        f"{metrics['precision']:.4f}",
        f"{metrics['recall']:.4f}",
        f"{metrics['f1']:.4f}",
        str(i)
    ])

table1 = ax.table(cellText=table_data_binary, cellLoc='center', loc='upper center',
                  bbox=[0, 0.55, 1, 0.4])
table1.auto_set_font_size(False)
table1.set_fontsize(10)
table1.scale(1, 2)

# Style header row
for i in range(6):
    cell = table1[(0, i)]
    cell.set_facecolor('#4472C4')
    cell.set_text_props(weight='bold', color='white')

# Highlight best values in each column
for col in range(1, 5):
    best_val = max([float(table_data_binary[row][col]) for row in range(1, 5)])
    for row in range(1, 5):
        if float(table_data_binary[row][col]) == best_val:
            table1[(row, col)].set_facecolor('#90EE90')
            table1[(row, col)].set_text_props(weight='bold')

# Multi-class table
table_data_multi = []
table_data_multi.append(['Model', 'Accuracy', 'Precision', 'Recall', 'F1-Macro', 'Rank'])
for i, (model, metrics) in enumerate(multiclass_results.items(), 1):
    table_data_multi.append([
        model,
        f"{metrics['accuracy']:.4f}",
        f"{metrics['precision']:.4f}",
        f"{metrics['recall']:.4f}",
        f"{metrics['f1_macro']:.4f}",
        str(i)
    ])

table2 = ax.table(cellText=table_data_multi, cellLoc='center', loc='lower center',
                  bbox=[0, 0, 1, 0.4])
table2.auto_set_font_size(False)
table2.set_fontsize(10)
table2.scale(1, 2)

# Style header row
for i in range(6):
    cell = table2[(0, i)]
    cell.set_facecolor('#4472C4')
    cell.set_text_props(weight='bold', color='white')

# Highlight best values
for col in range(1, 5):
    best_val = max([float(table_data_multi[row][col]) for row in range(1, 5)])
    for row in range(1, 5):
        if float(table_data_multi[row][col]) == best_val:
            table2[(row, col)].set_facecolor('#90EE90')
            table2[(row, col)].set_text_props(weight='bold')

# Add titles
ax.text(0.5, 0.98, 'Binary Classification Results (FR vs NFR)',
        ha='center', va='top', fontsize=14, fontweight='bold')
ax.text(0.5, 0.52, 'Multi-Class Classification Results (NFR Types)',
        ha='center', va='top', fontsize=14, fontweight='bold')

plt.savefig('outputs/chart_detailed_comparison.png', dpi=300, bbox_inches='tight')
print("✓ Created: outputs/chart_detailed_comparison.png")
plt.close()

print("\n" + "="*80)
print("✅ All performance charts created successfully!")
print("="*80)
print("\nGenerated Charts:")
print("  1. chart_binary_comparison.png - Binary classification metrics")
print("  2. chart_multiclass_comparison.png - Multi-class performance")
print("  3. chart_literature_comparison.png - Comparison with published works")
print("  4. chart_comprehensive_overview.png - Complete performance overview")
print("  5. chart_detailed_comparison.png - Detailed comparison tables")
print("\nAll charts saved in: outputs/")
print("="*80)
