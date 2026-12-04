# INF601G - Advanced Programming in Python
# Kyle Horn
# Hermes Lab

import csv
import sys

# Define the path to the CSV file from command-line argument
file_path = sys.argv[1]

# Initialize counters and dictionaries
total_meetings = 0
total_minutes = 0
total_attendees = 0
total_enrolled = 0
course_attendance_totals = {}

# Dictionary to store course attendance rates
course_attendance_rates = {}
low_attendance_courses = []
long_meetings = []
empty_meetings = []

with open(file_path, 'r') as file:
    reader = csv.DictReader(file)
    for row in reader:
        total_meetings += 1
        total_minutes += int(row['duration_min'])
        total_attendees += int(row['attendees'])
        total_enrolled += int(row['enrolled'])

        # Calculate total attendees and enrolled per course
        course = row['course_name']
        if course not in course_attendance_totals:
            course_attendance_totals[course] = {'attendees': 0, 'enrolled': 0}

        course_attendance_totals[course]['attendees'] += int(row['attendees'])
        course_attendance_totals[course]['enrolled'] += int(row['enrolled'])

        # Check for long meetings
        if int(row['duration_min']) > 120:
            long_meetings.append({
                'meeting_id': row['meeting_id'],
                'course_name': row['course_name'],
                'instructor': row['instructor'],
                'date': row['date']
            })

        # Check for empty meetings
        if int(row['attendees']) == 0:
            empty_meetings.append({
                'meeting_id': row['meeting_id'],
                'course_name': row['course_name'],
                'instructor': row['instructor'],
                'date': row['date']
            })

# Flag courses with less than 50% average attendance
for course, totals in course_attendance_totals.items():
    attendance_rate = (totals['attendees'] / totals['enrolled']) * 100
    if attendance_rate < 50:
        low_attendance_courses.append(course)

# Calculate overall attendance rate
overall_attendance_rate = (total_attendees / total_enrolled) * 100

print(f'Total Meetings: {total_meetings}')
print(f'Total Minutes: {total_minutes}')
print(f'Total Attendees: {total_attendees}')
print(f'Total Enrolled: {total_enrolled}')
print(f'Overall Attendance Rate: {overall_attendance_rate:.2f}%')

# Print each course's average attendance
for course, totals in course_attendance_totals.items():
    attendance_rate = (totals['attendees'] / totals['enrolled']) * 100
    print(f'{course} Average Attendance: {attendance_rate:.2f}%')

print('Courses with less than 50% average attendance:', ', '.join(set(low_attendance_courses)))
print('Meetings over 120 minutes:')
for meeting in long_meetings:
    print(f'Meeting ID: {meeting['meeting_id']}, Course Name: {meeting['course_name']}, Instructor: {meeting['instructor']}, Date: {meeting['date']}')
print('Meetings with 0 attendees:')
for meeting in empty_meetings:
    print(f'Meeting ID: {meeting['meeting_id']}, Course Name: {meeting['course_name']}, Instructor: {meeting['instructor']}, Date: {meeting['date']}')