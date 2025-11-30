"""
Weekly Employee Schedule Maker
Author: Will
Date: November 2025

A command-line tool for creating weekly employee schedules with event assignments.
Reads employee data from CSV, collects weekly events interactively, and exports
a formatted schedule.
"""

import os
import pandas as pd
from datetime import datetime

# Constants for days of the week
# Reference: https://stackoverflow.com/questions/35745/how-can-i-create-a-list-of-days-in-python
DAYS_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def get_validated_input(prompt, validation_func, error_message):
    """
    Generic input validation loop to reduce code duplication.
    
    Args:
        prompt: String to display to user
        validation_func: Function that returns True if input is valid
        error_message: String to display on invalid input
        
    Returns:
        Validated user input string
        
    Reference: https://stackoverflow.com/questions/23294658/asking-the-user-for-input-until-they-give-a-valid-response
    """
    while True:
        user_input = input(prompt).strip()
        if validation_func(user_input):
            return user_input
        print(error_message)


def load_employee_data():
    """
    Locate and load employee.csv file with user-friendly path handling.
    
    Returns:
        DataFrame with employee data indexed by ID
        
    Reference: https://stackoverflow.com/questions/3430372/how-to-get-full-path-of-current-files-directory-in-python
    """
    print("=" * 60)
    print("STEP 1: Locate Employee Data")
    print("=" * 60)
    
    while True:
        current_dir = os.getcwd()
        print(f"\nCurrent directory: {current_dir}")
        
        user_path = input("Press [Enter] to use current directory, or paste a new path: ").strip('"').strip("'")
        
        # Use current directory if user presses Enter
        # Reference: https://stackoverflow.com/questions/5574702/how-to-print-to-stderr-in-python
        target_path = user_path if user_path else current_dir
        
        # Construct full path to employee.csv
        # Reference: https://stackoverflow.com/questions/7132861/building-full-path-filename-in-python
        csv_path = os.path.join(target_path, "employee.csv")
        
        # Check if file exists
        # Reference: https://stackoverflow.com/questions/82831/how-to-check-whether-a-file-exists
        if os.path.isfile(csv_path):
            os.chdir(target_path)
            # Load CSV and set ID as index
            # Reference: https://stackoverflow.com/questions/17071871/how-to-select-rows-from-a-dataframe-based-on-column-values
            df = pd.read_csv("employee.csv")
            df = df.set_index("ID")
            # Convert index to string for consistent comparison
            # Reference: https://stackoverflow.com/questions/22005911/convert-pandas-index-to-string
            df.index = df.index.astype(str)
            
            print("\n✓ Employee data loaded successfully:\n")
            print(df)
            print()
            return df
        else:
            print(f"\n✗ Error: employee.csv not found in {target_path}")
            print("Please try again.\n")


def ask_yes_no(question):
    """
    Ask a yes/no question with input validation.
    
    Args:
        question: Question string to display
        
    Returns:
        True for yes, False for no
        
    Reference: https://stackoverflow.com/questions/3041986/apt-command-line-interface-like-yes-no-input
    """
    valid_yes = ['y', 'yes']
    valid_no = ['n', 'no']
    
    while True:
        response = input(f"{question} (y/n): ").lower().strip()
        if response in valid_yes:
            return True
        elif response in valid_no:
            return False
        else:
            print("Please enter 'y' for yes or 'n' for no.")


def parse_time_input(time_string):
    """
    Parse various time input formats into standardized output.
    
    Args:
        time_string: User input time string
        
    Returns:
        Formatted time string (e.g., "9:30 AM") or None if invalid
        
    Reference: https://stackoverflow.com/questions/466345/converting-string-into-datetime
    Reference: https://stackoverflow.com/questions/8556398/strftime-formatting-with-leading-0-in-python
    """
    time_string = time_string.strip().lower().replace(" ", "")
    
    # Try multiple common time formats
    # Reference: https://stackoverflow.com/questions/4770191/strptime-or-strftime
    time_formats = [
        "%I:%M%p",      # 9:30am
        "%I%p",         # 9am
        "%H:%M",        # 14:30 (24-hour)
        "%H",           # 14 (24-hour)
    ]
    
    for fmt in time_formats:
        try:
            parsed_time = datetime.strptime(time_string, fmt)
            # Format consistently: "9:30 AM" or "9:00 AM"
            # Reference: https://stackoverflow.com/questions/904928/python-strftime-date-without-leading-0
            if fmt in ["%I:%M%p", "%H:%M"]:
                return parsed_time.strftime("%-I:%M %p")
            else:
                return parsed_time.strftime("%-I:00 %p")
        except ValueError:
            continue
    
    return None


def get_time_input():
    """
    Get validated time input from user.
    
    Returns:
        Formatted time string
    """
    while True:
        time_input = input("  Start time (e.g., 9:30am, 2pm, 14:30): ").strip()
        if not time_input:
            print("  Time cannot be empty.")
            continue
            
        parsed = parse_time_input(time_input)
        if parsed:
            return parsed
        else:
            print("  Invalid time format. Try: 9:30am, 2pm, or 14:30")


def collect_events_for_day(day_name):
    """
    Collect all events occurring on a specific day.
    
    Args:
        day_name: Name of the day (e.g., "Monday")
        
    Returns:
        List of event strings in format "Event Name: Time"
    """
    events = []
    
    print(f"\nAdd events for {day_name} (enter blank event name when done):")
    
    while True:
        event_name = input("  Event name: ").strip()
        
        # Empty input signals end of event entry
        if not event_name:
            break
            
        event_time = get_time_input()
        
        # Store as formatted string
        # Reference: https://stackoverflow.com/questions/8928240/convert-string-to-title-case-in-python
        event_string = f"{event_name.title()}: {event_time}"
        events.append(event_string)
        print(f"  ✓ Added: {event_string}")
    
    return events


def assign_employees_to_event(event_name, employee_ids, already_assigned):
    """
    Assign employees to a specific event.
    
    Args:
        event_name: Name of the event to assign employees to
        employee_ids: Valid employee ID index
        already_assigned: Set of employee IDs already assigned to this event
        
    Returns:
        List of employee IDs assigned to this event
        
    Reference: https://stackoverflow.com/questions/3462143/get-difference-between-two-lists
    """
    assigned = []
    
    print(f"\n→ Assigning employees to: {event_name}")
    print("  Enter employee IDs one at a time (blank to finish):")
    
    while True:
        employee_id = input("  Employee ID: ").strip()
        
        # Empty input signals end of assignment
        if not employee_id:
            break
        
        # Validate employee ID exists
        if employee_id not in employee_ids:
            print("  ✗ Invalid employee ID. Check the table above.")
            continue
        
        # Check if already assigned to ANY event on this day
        # Reference: https://stackoverflow.com/questions/7571635/fastest-way-to-check-if-a-value-exists-in-a-list
        if employee_id in already_assigned:
            print("  ✗ This employee is already assigned to an event today.")
            continue
        
        assigned.append(employee_id)
        already_assigned.add(employee_id)
        print(f"  ✓ Assigned employee {employee_id}")
    
    return assigned


def build_weekly_schedule(employee_df):
    """
    Main scheduling loop - collect events and assignments for entire week.
    
    Args:
        employee_df: DataFrame with employee information
        
    Returns:
        DataFrame with schedule columns added
        
    Reference: https://stackoverflow.com/questions/17071871/how-to-select-rows-from-a-dataframe-based-on-column-values
    """
    print("\n" + "=" * 60)
    print("STEP 2: Build Weekly Schedule")
    print("=" * 60)
    
    # Dictionary to store schedule: {day: {employee_id: event}}
    # Reference: https://stackoverflow.com/questions/2241891/how-to-initialize-a-dict-with-keys-from-a-list-and-empty-value-in-python
    schedule = {day: {} for day in DAYS_OF_WEEK}
    
    # Process each day
    for day in DAYS_OF_WEEK:
        print("\n" + "-" * 60)
        print(f"{day.upper()}")
        print("-" * 60)
        
        # Check if there are any events this day
        if not ask_yes_no(f"Are there any events on {day}?"):
            print(f"  No events scheduled for {day}.")
            continue
        
        # Collect all events for this day
        events = collect_events_for_day(day)
        
        if not events:
            print(f"  No events added for {day}.")
            continue
        
        # Track which employees are already working this day
        # Reference: https://stackoverflow.com/questions/1602934/check-if-a-given-key-already-exists-in-a-dictionary
        assigned_today = set()
        
        # Assign employees to each event
        for event in events:
            assigned_ids = assign_employees_to_event(event, employee_df.index, assigned_today)
            
            # Store assignments in schedule dictionary
            for emp_id in assigned_ids:
                schedule[day][emp_id] = event
    
    # Convert schedule dictionary to DataFrame columns
    # Reference: https://stackoverflow.com/questions/17839973/construct-pandas-dataframe-from-values-in-variables
    for day in DAYS_OF_WEEK:
        # Create Series for this day
        # Reference: https://stackoverflow.com/questions/26097916/convert-dictionary-to-pandas-dataframe
        day_series = pd.Series(schedule[day], name=day)
        
        # Reindex to match employee DataFrame and fill missing with "Off"
        # Reference: https://stackoverflow.com/questions/27032052/how-do-i-reindex-a-pandas-series
        day_series = day_series.reindex(employee_df.index, fill_value="Off")
        
        # Add as new column
        employee_df[day] = day_series
    
    # Reorder columns: days first, then employee info
    # Reference: https://stackoverflow.com/questions/13148429/how-to-change-the-order-of-dataframe-columns
    day_columns = [col for col in DAYS_OF_WEEK if col in employee_df.columns]
    other_columns = [col for col in employee_df.columns if col not in DAYS_OF_WEEK]
    employee_df = employee_df[day_columns + other_columns]
    
    return employee_df


def get_numeric_input(prompt, min_value, max_value):
    """
    Get validated numeric input within a range.
    
    Args:
        prompt: Question to ask user
        min_value: Minimum acceptable value
        max_value: Maximum acceptable value
        
    Returns:
        Validated integer as string, zero-padded to 2 digits
        
    Reference: https://stackoverflow.com/questions/5424716/how-to-check-if-string-input-is-a-number
    """
    while True:
        value = input(prompt).strip()
        
        # Check if numeric
        # Reference: https://stackoverflow.com/questions/354038/how-do-i-check-if-a-string-is-a-number-float
        if not value.isdigit():
            print(f"  Please enter a number between {min_value} and {max_value}.")
            continue
        
        num = int(value)
        
        # Validate range
        if min_value <= num <= max_value:
            # Zero-pad to 2 digits
            # Reference: https://stackoverflow.com/questions/134934/display-number-with-leading-zeros
            return str(num).zfill(2)
        else:
            print(f"  Please enter a number between {min_value} and {max_value}.")


def save_schedule_to_csv(schedule_df):
    """
    Save the completed schedule to a CSV file with standardized naming.
    
    Args:
        schedule_df: DataFrame containing the complete schedule
        
    Reference: https://stackoverflow.com/questions/16923281/writing-a-pandas-dataframe-to-csv-file
    """
    print("\n" + "=" * 60)
    print("STEP 3: Save Schedule")
    print("=" * 60)
    
    # Get date components with validation
    month = get_numeric_input("Month (1-12): ", 1, 12)
    day = get_numeric_input("Week-ending Sunday date (1-31): ", 1, 31)
    year = get_numeric_input("Year (2024-2030): ", 2024, 2030)
    
    # Construct filename
    # Reference: https://stackoverflow.com/questions/8475290/how-do-i-write-to-a-csv-file
    filename = f"{month}_{day}_{year}_Week_Ending_Schedule.csv"
    
    # Save to CSV
    # Reference: https://stackoverflow.com/questions/20845213/how-to-avoid-python-pandas-creating-an-index-in-a-saved-csv
    schedule_df.to_csv(filename, line_terminator='\n')
    
    # Display success message with full path
    # Reference: https://stackoverflow.com/questions/51520/how-to-get-an-absolute-file-path-in-python
    full_path = os.path.abspath(filename)
    print(f"\n✓ Schedule saved successfully!")
    print(f"  Location: {full_path}")
    print(f"  Filename: {filename}")


def main():
    """
    Main program execution flow.
    """
    print("=" * 60)
    print("WEEKLY EMPLOYEE SCHEDULE MAKER")
    print("=" * 60)
    print()
    
    try:
        # Load employee data
        employees = load_employee_data()
        
        # Build schedule interactively
        schedule = build_weekly_schedule(employees)
        
        # Display final schedule
        print("\n" + "=" * 60)
        print("COMPLETED SCHEDULE")
        print("=" * 60)
        print(schedule)
        
        # Save to file
        save_schedule_to_csv(schedule)
        
        print("\n" + "=" * 60)
        print("Schedule creation complete!")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
    except Exception as e:
        print(f"\n✗ An error occurred: {e}")
        print("Please check your input and try again.")


if __name__ == "__main__":
    main()
