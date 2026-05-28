"""Quick test: verify dashboard data pipeline works end-to-end."""
import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dashboard.data_bridge import get_all_students, get_student_dashboard_data

students = get_all_students()
print(f"Students found: {len(students)}")
for s in students:
    print(f"  - {s['name']}  (id={s['child_id'][:8]}, sessions={s['total_sessions']})")

# Test full dashboard data for first student
if students:
    sid = students[0]["child_id"]
    print(f"\n--- Loading dashboard data for {students[0]['name']} ---")
    try:
        data = get_student_dashboard_data(sid)
        print(f"Keys returned: {list(data.keys())}")
        if "error" in data:
            print(f"ERROR: {data['error']}")
        else:
            profile = data.get("profile", {})
            print(f"Profile name: {profile.get('name', 'MISSING')}")
            eng = data.get("engagement", {})
            print(f"Engagement: total_sessions={eng.get('total_sessions')}, this_week={eng.get('sessions_this_week')}")
            acc = data.get("accuracy", {})
            print(f"Accuracy: overall={acc.get('overall_accuracy_pct')}")
            print(f"Per-module accuracy: {acc.get('per_module_accuracy', {})}")
            spd = data.get("speed", {})
            print(f"Speed: avg_time={spd.get('avg_time_per_question_seconds')}")
            tl = data.get("sessions_timeline", [])
            print(f"Sessions timeline: {len(tl)} entries")
            if tl:
                print(f"  First: {tl[0]}")
                print(f"  Last:  {tl[-1]}")
            print(f"Module counts: {data.get('module_session_counts', {})}")
            print(f"Streak: {data.get('streak')}")
            print(f"Velocity keys: {list(data.get('velocity', {}).keys())}")
            print(f"Predictive keys: {list(data.get('predictive', {}).keys())}")
    except Exception as e:
        traceback.print_exc()
        print(f"EXCEPTION: {e}")
