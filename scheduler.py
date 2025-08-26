import random
from datetime import datetime, time, timedelta

class StudyScheduler:
    def __init__(self, subjects, difficulties, available_time):
        self.subjects = subjects
        self.difficulties = difficulties
        self.available_time = available_time
        self.schedule = {day: [] for day in available_time.keys()}
        
    def generate_schedule(self):
        # Calculate total available time in minutes
        total_available_minutes = self.calculate_total_available_time()
        
        # Calculate time allocation based on difficulty
        subject_time_allocation = self.allocate_time_based_on_difficulty(total_available_minutes)
        
        # Distribute subjects across days
        self.distribute_subjects(subject_time_allocation)
        
        return self.schedule
    
    def calculate_total_available_time(self):
        total_minutes = 0
        for day, time_slots in self.available_time.items():
            for slot in time_slots:
                start, end = slot["start"], slot["end"]
                if start < end:
                    time_diff = datetime.combine(datetime.today(), end) - datetime.combine(datetime.today(), start)
                    total_minutes += time_diff.total_seconds() / 60
        return total_minutes
    
    def allocate_time_based_on_difficulty(self, total_minutes):
        # Calculate weights based on difficulty (higher difficulty = more time)
        total_weight = sum(self.difficulties.values())
        subject_time = {}
        
        for subject, difficulty in self.difficulties.items():
            # Allocate time proportionally to difficulty
            subject_time[subject] = (difficulty / total_weight) * total_minutes
        
        return subject_time
    
    def distribute_subjects(self, subject_time_allocation):
        # Create a list of subjects sorted by difficulty (hardest first)
        sorted_subjects = sorted(self.difficulties.items(), key=lambda x: x[1], reverse=True)
        sorted_subjects = [item[0] for item in sorted_subjects]
        
        # Distribute subjects across days
        for subject in sorted_subjects:
            time_needed = subject_time_allocation[subject]
            
            # Try to place the subject in available slots
            while time_needed > 0:
                # Find the best time slot across all days
                best_slot = None
                best_day = None
                max_available = 0
                
                for day, time_slots in self.available_time.items():
                    for slot_idx, slot in enumerate(time_slots):
                        start, end = slot["start"], slot["end"]
                        if start >= end:
                            continue  # Skip invalid time ranges
                        
                        # Calculate already allocated time for this specific time slot
                        allocated_time = 0
                        for session in self.schedule[day]:
                            if session.get('slot_idx') == slot_idx:
                                allocated_time += session['duration']
                        
                        # Calculate total available time for this slot in minutes
                        slot_total_minutes = (datetime.combine(datetime.today(), end) - 
                                            datetime.combine(datetime.today(), start)).total_seconds() / 60
                        
                        # Available time left in this slot
                        available = slot_total_minutes - allocated_time
                        
                        if available > max_available:
                            max_available = available
                            best_slot = slot_idx
                            best_day = day
                
                if best_day is None:
                    break  # No available time slots
                
                # Get the best time slot details
                best_time_slot = self.available_time[best_day][best_slot]
                start_time, end_time = best_time_slot["start"], best_time_slot["end"]
                slot_total_minutes = (datetime.combine(datetime.today(), end_time) - 
                                    datetime.combine(datetime.today(), start_time)).total_seconds() / 60
                
                # Calculate already allocated time for this specific time slot
                allocated_time = 0
                for session in self.schedule[best_day]:
                    if session.get('slot_idx') == best_slot:
                        allocated_time += session['duration']
                
                available_time = slot_total_minutes - allocated_time
                
                # Allocate time (maximum 2-hour sessions)
                session_duration = min(time_needed, available_time, 120)  # 120 minutes = 2 hours
                
                if session_duration > 30:  # Only create sessions longer than 30 minutes
                    # Calculate start time for this session
                    session_start = start_time
                    if allocated_time > 0:
                        # Find the end time of the last session in this slot
                        last_session_end = None
                        for session in self.schedule[best_day]:
                            if session.get('slot_idx') == best_slot:
                                if last_session_end is None or session['end'] > last_session_end:
                                    last_session_end = session['end']
                        
                        if last_session_end and last_session_end > session_start:
                            session_start = last_session_end
                    
                    # Ensure session doesn't exceed the slot end time
                    session_end_time = (datetime.combine(datetime.today(), session_start) + 
                                      timedelta(minutes=session_duration)).time()
                    
                    if session_end_time > end_time:
                        # Adjust session duration to fit within the slot
                        adjusted_duration = (datetime.combine(datetime.today(), end_time) - 
                                           datetime.combine(datetime.today(), session_start)).total_seconds() / 60
                        session_duration = adjusted_duration
                        session_end_time = end_time
                    
                    # Add session to schedule
                    self.schedule[best_day].append({
                        'subject': subject,
                        'start': session_start,
                        'duration': session_duration,
                        'end': session_end_time,
                        'slot_idx': best_slot
                    })
                    
                    time_needed -= session_duration
                else:
                    break  # Not enough time for a meaningful session