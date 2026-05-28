"""
Example: Generate All Dashboards
=================================
This script demonstrates how to generate all dashboards for a student
using the DashboardGenerator.
"""

from analytics.dashboard_generator import DashboardGenerator

# Example 1: Generate all dashboards for a student
print("Example 1: Generate all dashboards")
print("=" * 60)

# Replace with actual child_id from your system
child_id = "e287d0ac"  # Example child_id

# Create generator instance
generator = DashboardGenerator()

# Generate all dashboards
dashboard_paths = generator.generate_all_dashboards(child_id)

# Display results
print("\nGenerated dashboards:")
for dash_type, path in dashboard_paths.items():
    print(f"  {dash_type}: {path}")

print("\n" + "=" * 60)

# Example 2: Generate only teacher dashboard
print("\nExample 2: Generate teacher dashboard only")
print("=" * 60)

teacher_path = generator.generate_teacher_dashboard(child_id)
if teacher_path:
    print(f"Teacher dashboard: {teacher_path}")
else:
    print("Failed to generate teacher dashboard")

print("\n" + "=" * 60)

# Example 3: Generate only student dashboard
print("\nExample 3: Generate student dashboard only")
print("=" * 60)

student_path = generator.generate_student_dashboard(child_id)
if student_path:
    print(f"Student dashboard: {student_path}")
else:
    print("Failed to generate student dashboard")

print("\n" + "=" * 60)
