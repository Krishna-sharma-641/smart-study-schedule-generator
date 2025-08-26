import streamlit as st
import pandas as pd
from datetime import datetime, time, timedelta
from scheduler import StudyScheduler
from pdf_export import create_pdf

def main():
    # Page configuration
    st.set_page_config(
        page_title="Smart Study Schedule Generator",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .subject-card {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f0f2f6;
        margin-bottom: 1rem;
        border-left: 4px solid #1f77b4;
    }
    .time-slot {
        background-color: #e6f3ff;
        padding: 0.5rem;
        border-radius: 0.3rem;
        margin-bottom: 0.5rem;
    }
    .difficulty-1 { border-left: 4px solid #4caf50; }
    .difficulty-2 { border-left: 4px solid #8bc34a; }
    .difficulty-3 { border-left: 4px solid #ffc107; }
    .difficulty-4 { border-left: 4px solid #ff9800; }
    .difficulty-5 { border-left: 4px solid #f44336; }
    .remove-btn {
        background-color: #ff4b4b;
        color: white;
        border: none;
        padding: 0.3rem 0.6rem;
        border-radius: 0.3rem;
        cursor: pointer;
        font-size: 0.8rem;
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<h1 class="main-header">📚 Smart Study Schedule Generator</h1>', unsafe_allow_html=True)
    
    # Initialize session state for subjects if not exists
    if "subjects" not in st.session_state:
        st.session_state.subjects = []
    
    # Sidebar for user inputs
    with st.sidebar:
        st.header("⚙️ Your Study Preferences")
        
        # Available days and time with multiple intervals
        st.subheader("🕒 Available Study Time")
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        available_time = {}
        
        for day in days:
            st.markdown(f"**{day}**")
            
            # Initialize session state for time slots if not exists
            if f"{day}_time_slots" not in st.session_state:
                st.session_state[f"{day}_time_slots"] = [{"start": time(9, 0), "end": time(12, 0)}]
            
            # Display existing time slots
            for i, slot in enumerate(st.session_state[f"{day}_time_slots"]):
                with st.container():
                    col1, col2, col3 = st.columns([3, 3, 1])
                    with col1:
                        start = st.time_input(
                            "Start", 
                            value=slot["start"], 
                            key=f"{day}_start_{i}",
                            label_visibility="collapsed"
                        )
                    with col2:
                        end = st.time_input(
                            "End", 
                            value=slot["end"], 
                            key=f"{day}_end_{i}",
                            label_visibility="collapsed"
                        )
                    with col3:
                        if st.button("❌", key=f"{day}_remove_{i}"):
                            if len(st.session_state[f"{day}_time_slots"]) > 1:
                                st.session_state[f"{day}_time_slots"].pop(i)
                            st.rerun()
            
            # Add new time slot button
            if st.button("➕ Add another time slot", key=f"{day}_add"):
                st.session_state[f"{day}_time_slots"].append({"start": time(14, 0), "end": time(16, 0)})
                st.rerun()
            
            available_time[day] = st.session_state[f"{day}_time_slots"]
            
            st.markdown("---")
        
        # Subjects input with difficulty levels
        st.subheader("📝 Your Subjects")
        
        # Add new subject
        new_subject = st.text_input("Add a new subject")
        add_col1, add_col2 = st.columns([2, 1])
        with add_col1:
            new_difficulty = st.slider("Difficulty", 1, 5, 3, key="new_difficulty")
        with add_col2:
            if st.button("Add Subject", use_container_width=True):
                if new_subject and new_subject not in [s["name"] for s in st.session_state.subjects]:
                    st.session_state.subjects.append({
                        "name": new_subject,
                        "difficulty": new_difficulty
                    })
                    st.rerun()
        
        # Display current subjects with remove buttons
        st.markdown("**Your Subjects:**")
        if not st.session_state.subjects:
            st.info("No subjects added yet. Add subjects above.")
        else:
            subjects_to_remove = []
            for i, subject in enumerate(st.session_state.subjects):
                difficulty_class = f"difficulty-{subject['difficulty']}"
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    st.markdown(f"""
                    <div class="subject-card {difficulty_class}">
                        <strong>{subject['name']}</strong> 
                        <span style="font-size: 0.9em;">(Difficulty: {subject['difficulty']}/5)</span>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    if st.button("Remove", key=f"remove_{i}"):
                        subjects_to_remove.append(i)
            
            # Remove subjects after iteration
            for i in sorted(subjects_to_remove, reverse=True):
                st.session_state.subjects.pop(i)
            
            if subjects_to_remove:
                st.rerun()
    
    # Main content area
    if st.session_state.subjects:
        st.header("📅 Your Study Plan")
        
        # Prepare data for display
        subject_list = [s["name"] for s in st.session_state.subjects]
        difficulty_levels = {s["name"]: s["difficulty"] for s in st.session_state.subjects}
        
        col1, col2 = st.columns(2)
        with col1:
            with st.expander("📋 Subjects & Difficulties"):
                for subject in st.session_state.subjects:
                    st.write(f"**{subject['name']}** - Difficulty: {subject['difficulty']}/5")
        
        with col2:
            with st.expander("🕒 Available Time"):
                for day, slots in available_time.items():
                    st.write(f"**{day}**:")
                    for slot in slots:
                        st.write(f"  {slot['start'].strftime('%H:%M')} - {slot['end'].strftime('%H:%M')}")
        
        if st.button("✨ Generate Schedule", type="primary", use_container_width=True):
            with st.spinner("Creating your optimal study schedule..."):
                schedule = generate_schedule(subject_list, difficulty_levels, available_time)
                display_schedule(schedule)
                
                # PDF Export
                pdf_path = create_pdf(schedule)
                with open(pdf_path, "rb") as f:
                    pdf_data = f.read()
                
                st.success("Schedule generated successfully!")
                st.download_button(
                    label="📄 Download PDF Schedule",
                    data=pdf_data,
                    file_name="study_schedule.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
    else:
        st.info("👈 Please add your subjects in the sidebar to get started.")

def generate_schedule(subject_list, difficulty_levels, available_time):
    scheduler = StudyScheduler(subject_list, difficulty_levels, available_time)
    return scheduler.generate_schedule()

def display_schedule(schedule):
    # Create a calendar view
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    # Display schedule as a table
    st.subheader("📊 Schedule Overview")
    schedule_data = []
    for day in days:
        day_sessions = schedule.get(day, [])
        if day_sessions:
            for session in day_sessions:
                schedule_data.append({
                    "Day": day,
                    "Time": f"{session['start'].strftime('%H:%M')} - {session['end'].strftime('%H:%M')}",
                    "Subject": session['subject'],
                    "Duration": f"{session['duration']} min"
                })
        else:
            schedule_data.append({
                "Day": day,
                "Time": "No sessions",
                "Subject": "-",
                "Duration": "-"
            })
    
    df = pd.DataFrame(schedule_data)
    st.dataframe(df, use_container_width=True)
    
    # Visual calendar view
    st.subheader("📅 Weekly Calendar View")
    cols = st.columns(7)
    for i, day in enumerate(days):
        with cols[i]:
            st.markdown(f"**{day}**")
            day_sessions = schedule.get(day, [])
            if day_sessions:
                for session in day_sessions:
                    # Find the difficulty for this subject
                    difficulty = 3
                    for subj in st.session_state.subjects:
                        if subj["name"] == session['subject']:
                            difficulty = subj["difficulty"]
                            break
                    
                    difficulty_class = f"difficulty-{difficulty}"
                    
                    st.markdown(f"""
                    <div class="time-slot {difficulty_class}">
                        <strong>{session['start'].strftime('%H:%M')} - {session['end'].strftime('%H:%M')}</strong><br>
                        {session['subject']}<br>
                        <small>{session['duration']} min</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No study sessions")

if __name__ == "__main__":
    main()
