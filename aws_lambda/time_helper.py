from datetime import datetime, timezone, timedelta, date

TIMEZONE = timezone(timedelta(hours=8))
# Starts from recess week AY25/26 Sem 1
START_DATE = date(2025, 9, 22)
START_DATE_NUMBER = 20250922
WEEKS = [('Sem 1 Recess Week', False), ('Sem 1 Week 7', True), ('Sem 1 Week 8', True), ('Sem 1 Week 9', True), ('Sem 1 Week 10', True), ('Sem 1 Week 11', True), ('Sem 1 Week 12', True), ('Sem 1 Week 13', True), ('Sem 1 Reading Week', False), ('Sem 1 Exam Week 1', False), ('Sem 1 Exam Week 2', False), ('Sem 1 Vacation Week 1', False), ('Sem 1 Vacation Week 2', False), ('Sem 1 Vacation Week 3', False),
         ('Sem 1 Vacation Week 4', False), ('Sem 1 Vacation Week 5', False), ('Sem 2 Week 1', True), ('Sem 2 Week 2', True), ('Sem 2 Week 3', True), ('Sem 2 Week 4', True), ('Sem 2 Week 5', True), ('Sem 2 Week 6', True), ('Recess Week', False), ('Sem 2 Week 7', True), ('Sem 2 Week 8', True), ('Sem 2 Week 9', True), ('Sem 2 Week 10', True), ('Sem 2 Week 11', True), ('Sem 2 Week 12', True), ('Sem 2 Week 13', True)]


# Returns in the format: int 20250924
def get_current_date():
    return int(datetime.now(TIMEZONE).date().strftime('%Y%m%d'))


# Returns 24 hour format: int 1026
def get_current_time():
    return int(datetime.now(TIMEZONE).time().strftime('%H%M'))


# Returns unix timestamp in seconds: int 1758680762
def get_current_unix_timestamp():
    return int(datetime.now(TIMEZONE).timestamp())


# Returns name of week: Recess Week, Week 7 etc.
def get_current_week():
    current_date = datetime.now(TIMEZONE).date()
    return WEEKS[int((current_date - START_DATE).days / 7)][0]


# Returns if attendance is allowed in current week
def is_valid_attendance_week():
    current_date = datetime.now(TIMEZONE).date()
    idx = int((current_date - START_DATE).days / 7)

    if idx >= len(WEEKS):
        return False

    return WEEKS[idx][1]
