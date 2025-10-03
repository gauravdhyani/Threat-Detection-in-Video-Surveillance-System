import pandas as pd
import matplotlib.pyplot as plt

# Read the CSV file into a DataFrame
df = pd.read_csv(r'.\Graph\output_data.csv', parse_dates=['Timestamp'])

# Create subplots
fig, (ax1, ax2, ax3, ax4) = plt.subplots(4, 1, figsize=(10, 15), sharex=True)

# Plotting with smooth curves, markers, and line styles
ax1.plot_date(df['Timestamp'], df['Speed (FPS)'], label='Speed (FPS)', color='blue', marker='s', linestyle='-', linewidth=2)
ax2.plot_date(df['Timestamp'], df['Memory (MB)'], label='Memory (MB)', color='green', marker='s', linestyle='-', linewidth=2)
ax3.plot_date(df['Timestamp'], df['CPU (%)'], label='CPU (%)', color='orange', marker='s', linestyle='-', linewidth=2)
ax4.plot_date(df['Timestamp'], df['Accuracy'], label='Accuracy', color='red',marker='s',linestyle='-', linewidth=2)  # Remove marker parameter

# Customize the subplots
ax1.set_ylabel('Speed (FPS)')
ax2.set_ylabel('Memory (MB)')
ax3.set_ylabel('CPU (%)')
ax4.set_ylabel('Accuracy')
ax4.set_xlabel('Timestamp')

# Add legends
ax1.legend()
ax2.legend()
ax3.legend()
ax4.legend()

# Add grid to all subplots
ax1.grid(True)
ax2.grid(True)
ax3.grid(True)
ax4.grid(True)

# Enhance layout
plt.tight_layout()

# Show the plot
plt.show()
